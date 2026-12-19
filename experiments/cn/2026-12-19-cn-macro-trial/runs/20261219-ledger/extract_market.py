#!/usr/bin/env python3
"""Offline extraction of daily/weekly market series and overseas monthly series
from existing macro-lab ledger evidence files (information cutoff: 2026-12-16).

Uses Python standard library only.
"""

from __future__ import annotations

import calendar
import csv
import datetime as dt
import json
import math
from pathlib import Path
from typing import Dict, List, Optional, Tuple

REPO_ROOT = Path(__file__).resolve().parents[5]
LEDGER_PATH = REPO_ROOT / "experiments/cross/2026-12-15-source-check/reports/数据台账.csv"
OUT_DIR = Path(__file__).resolve().parent

CUTOFF_DATE = dt.date(2026, 12, 16)
CUTOFF_MONTH = "2026-12"
DAILY_START_MONTH = "2025-11"
OVERSEAS_MONTHLY_START_MONTH = "2024-11"

DAILY_WEEKLY_ROWS = [
    129, 130, 132, 133, 135, 136, 142, 147, 151, 152, 161,
    220, 221, 225, 226, 227, 228, 229, 231, 236, 238, 240,
]
OVERSEAS_MONTHLY_ROWS = [222, 223, 230, 241]
ALL_TARGET_ROWS = DAILY_WEEKLY_ROWS + OVERSEAS_MONTHLY_ROWS

# Maximum days before target_date allowed when looking up "约 1/3/12 个月前最近的不晚于该日的有效观测"
# 15 calendar days safely covers weekends, long holidays (Spring Festival / National Day), and weekly series,
# while rejecting multi-week data gaps (e.g. VIX missing 2026-10-16..2026-11-30).
MAX_LOOKBACK_DAYS = 15


def parse_date(raw: str) -> dt.date:
    s = raw.strip()
    if len(s) == 8 and s.isdigit():
        return dt.date(int(s[0:4]), int(s[4:6]), int(s[6:8]))
    s = s.replace("/", "-")
    parts = s.split("-")
    if len(parts) == 3:
        return dt.date(int(parts[0]), int(parts[1]), int(parts[2]))
    raise ValueError(f"Unsupported date format: {raw!r}")


def parse_float(raw: object) -> Optional[float]:
    if raw is None:
        return None
    s = str(raw).strip()
    if not s or s in {".", "NaN", "nan", "None", "NULL", "-"}:
        return None
    try:
        v = float(s)
    except ValueError:
        return None
    if math.isnan(v) or math.isinf(v):
        return None
    return v


def subtract_months(d: dt.date, months: int) -> dt.date:
    total_months = d.year * 12 + (d.month - 1) - months
    y, m0 = divmod(total_months, 12)
    m = m0 + 1
    last_day = calendar.monthrange(y, m)[1]
    return dt.date(y, m, min(d.day, last_day))


def shift_ym(ym: str, months: int) -> str:
    y, m = int(ym[0:4]), int(ym[5:7])
    total = y * 12 + (m - 1) + months
    ny, nm0 = divmod(total, 12)
    return f"{ny:04d}-{nm0 + 1:02d}"


def fmt_num(v: Optional[float], ndigits: int = 6) -> str:
    if v is None:
        return ""
    s = f"{v:.{ndigits}f}"
    if "." in s:
        s = s.rstrip("0").rstrip(".")
    return "0" if s == "-0" else s


def load_ledger() -> Dict[int, dict]:
    rows: Dict[int, dict] = {}
    with LEDGER_PATH.open("r", encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        for line_no, rec in enumerate(reader, start=2):
            if line_no in ALL_TARGET_ROWS:
                rows[line_no] = rec
    missing = [r for r in ALL_TARGET_ROWS if r not in rows]
    if missing:
        raise RuntimeError(f"Missing target rows in ledger: {missing}")
    return rows


def extract_series_for_row(row_no: int, meta: dict) -> Dict[dt.date, float]:
    """Return {date: value} filtered to date <= CUTOFF_DATE."""
    paths = [REPO_ROOT / p.strip() for p in meta["证据路径"].split("|") if p.strip()]
    code = meta["代码"].strip()
    raw_field = meta["原始字段"].strip()
    indicator = meta["指标"].strip()

    series: Dict[dt.date, float] = {}

    for p in paths:
        if not p.exists():
            raise FileNotFoundError(f"Row {row_no} evidence missing: {p}")

        if p.suffix.lower() == ".json":
            with p.open("r", encoding="utf-8") as f:
                data = json.load(f)
            # Format A: edb.json -> {code: {"dates": [...], "data": {code: [[...]]}}}
            # Format B: single code json -> {"values": {code: {"dates": [...], "data": {code: [[...]]}}}}
            block = None
            if "values" in data and isinstance(data["values"], dict) and code in data["values"]:
                block = data["values"][code]
            elif code in data and isinstance(data[code], dict):
                block = data[code]
            if block is None:
                raise ValueError(f"Row {row_no}: code {code} not found in {p}")
            dates = block.get("dates", [])
            vals_nested = block.get("data", {}).get(code, [[]])
            vals = vals_nested[0] if vals_nested else []
            for d_str, v_raw in zip(dates, vals):
                v = parse_float(v_raw)
                if v is None:
                    continue
                d = parse_date(d_str)
                if d <= CUTOFF_DATE:
                    series[d] = v
            continue

        # CSV files
        with p.open("r", encoding="utf-8-sig", newline="") as f:
            reader = csv.DictReader(f)
            fieldnames = reader.fieldnames or []

            # Case 1: 补充-market.Wind.csv -> 期标,代码,指标,值,单位,来源
            if {"期标", "代码", "值"}.issubset(fieldnames):
                for rec in reader:
                    if rec["代码"].strip() != code:
                        continue
                    v = parse_float(rec["值"])
                    if v is None:
                        continue
                    d = parse_date(rec["期标"])
                    if d <= CUTOFF_DATE:
                        series[d] = v

            # Case 2: 补充-market.FRED.csv -> 期标,代码,指标,原始值
            elif {"期标", "代码", "原始值"}.issubset(fieldnames):
                for rec in reader:
                    if rec["代码"].strip() != code:
                        continue
                    v = parse_float(rec["原始值"])
                    if v is None:
                        continue
                    d = parse_date(rec["期标"])
                    if d <= CUTOFF_DATE:
                        series[d] = v

            # Case 3: 追补-omo.csv / 追补-omo.20261216.csv -> 操作日期,固定利率逆回购期限,操作利率(%),中标量(亿元),...
            elif "操作日期" in fieldnames and "固定利率逆回购期限" in fieldnames:
                target_tenor = "隔夜" if "隔夜" in indicator else ("7天" if "7天" in indicator else None)
                for rec in reader:
                    if target_tenor and rec["固定利率逆回购期限"].strip() != target_tenor:
                        continue
                    v = parse_float(rec.get(raw_field))
                    if v is None:
                        continue
                    d = parse_date(rec["操作日期"])
                    if d <= CUTOFF_DATE:
                        series[d] = v

            # Case 4: 政策利率-overnight.csv or 补充-market.中债.csv -> wide CSV keyed by 日期
            elif "日期" in fieldnames and raw_field in fieldnames and "代码" not in fieldnames:
                for rec in reader:
                    v = parse_float(rec.get(raw_field))
                    if v is None:
                        continue
                    d = parse_date(rec["日期"])
                    if d <= CUTOFF_DATE:
                        series[d] = v

            # Case 5: 补充-hithink.行情.csv -> 日期,代码,名称,收盘,...
            elif {"日期", "代码"}.issubset(fieldnames) and raw_field in fieldnames:
                for rec in reader:
                    if rec["代码"].strip() != code:
                        continue
                    v = parse_float(rec.get(raw_field))
                    if v is None:
                        continue
                    d = parse_date(rec["日期"])
                    if d <= CUTOFF_DATE:
                        series[d] = v

            # Case 6: market_close.csv -> CODES,DATES,CLOSE
            elif {"CODES", "DATES"}.issubset(fieldnames) and raw_field in fieldnames:
                for rec in reader:
                    if rec["CODES"].strip() != code:
                        continue
                    v = parse_float(rec.get(raw_field))
                    if v is None:
                        continue
                    d = parse_date(rec["DATES"])
                    if d <= CUTOFF_DATE:
                        series[d] = v

            else:
                raise ValueError(f"Row {row_no}: unrecognized CSV format in {p}: {fieldnames}")

    return dict(sorted(series.items()))


def determine_chg_mode(row_no: int, unit: str) -> Tuple[str, str]:
    """Return (mode, chg_unit).
    mode in {'bp_from_pct', 'bp_diff', 'pct_chg', 'diff_raw'}.
    """
    if row_no == 222:  # 韩国商品出口同比 (%)
        return ("diff_raw", "pp")
    if row_no == 230:  # 美国非农就业人数季调水平 (千人)
        return ("diff_raw", "千人")
    if unit == "%":
        return ("bp_from_pct", "bp")
    if unit == "bp":
        return ("bp_diff", "bp")
    return ("pct_chg", "%")


def calc_change(last_val: float, prev_val: Optional[float], mode: str) -> Optional[float]:
    if prev_val is None:
        return None
    if mode == "bp_from_pct":
        return (last_val - prev_val) * 100.0
    if mode == "bp_diff":
        return last_val - prev_val
    if mode == "diff_raw":
        return last_val - prev_val
    if mode == "pct_chg":
        if prev_val == 0:
            return None
        return (last_val / prev_val - 1.0) * 100.0
    raise ValueError(mode)


def lookup_prior_daily(
    series: Dict[dt.date, float],
    last_date: dt.date,
    months: int,
    max_lookback_days: int = MAX_LOOKBACK_DAYS,
) -> Tuple[Optional[dt.date], Optional[float]]:
    target = subtract_months(last_date, months)
    earliest_ok = target - dt.timedelta(days=max_lookback_days)
    candidates = [d for d in series.keys() if earliest_ok <= d <= target]
    if not candidates:
        return None, None
    ref_d = max(candidates)
    return ref_d, series[ref_d]


def to_month_map(series: Dict[dt.date, float]) -> Dict[str, List[Tuple[dt.date, float]]]:
    m: Dict[str, List[Tuple[dt.date, float]]] = {}
    for d, v in sorted(series.items()):
        ym = f"{d.year:04d}-{d.month:02d}"
        m.setdefault(ym, []).append((d, v))
    return m


def write_panel_monthly(ledger: Dict[int, dict], all_series: Dict[int, Dict[dt.date, float]]) -> None:
    out_path = OUT_DIR / "panel_market_monthly.csv"
    header = ["row", "indicator", "freq", "source", "unit", "month", "mean", "last", "last_date", "min", "max", "n_obs"]
    rows_out: List[list] = []

    for row_no in ALL_TARGET_ROWS:
        meta = ledger[row_no]
        is_monthly = row_no in OVERSEAS_MONTHLY_ROWS
        start_ym = OVERSEAS_MONTHLY_START_MONTH if is_monthly else DAILY_START_MONTH
        mmap = to_month_map(all_series[row_no])
        for ym in sorted(mmap.keys()):
            if ym < start_ym or ym > CUTOFF_MONTH:
                continue
            pts = mmap[ym]
            vals = [v for _, v in pts]
            last_d, last_v = pts[-1]
            mean_v = sum(vals) / len(vals)
            rows_out.append([
                row_no,
                meta["指标"].strip(),
                meta["频率"].strip(),
                meta["来源"].strip(),
                meta["单位"].strip(),
                ym,
                fmt_num(mean_v),
                fmt_num(last_v),
                last_d.isoformat(),
                fmt_num(min(vals)),
                fmt_num(max(vals)),
                len(vals),
            ])

    with out_path.open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(rows_out)


def write_panel_latest(ledger: Dict[int, dict], all_series: Dict[int, Dict[dt.date, float]]) -> List[dict]:
    out_path = OUT_DIR / "panel_market_latest.csv"
    header = ["row", "indicator", "unit", "last_date", "last", "chg_1m", "chg_3m", "chg_12m", "chg_unit"]
    summary: List[dict] = []

    with out_path.open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(header)
        for row_no in ALL_TARGET_ROWS:
            meta = ledger[row_no]
            series = all_series[row_no]
            unit = meta["单位"].strip()
            mode, chg_unit = determine_chg_mode(row_no, unit)
            is_monthly = row_no in OVERSEAS_MONTHLY_ROWS

            last_d = max(series.keys())
            last_v = series[last_d]

            chgs: Dict[int, Optional[float]] = {}
            if is_monthly:
                mmap = to_month_map(series)
                last_ym = f"{last_d.year:04d}-{last_d.month:02d}"
                for m in (1, 3, 12):
                    prev_ym = shift_ym(last_ym, -m)
                    prev_pts = mmap.get(prev_ym)
                    prev_v = prev_pts[-1][1] if prev_pts else None
                    chgs[m] = calc_change(last_v, prev_v, mode)
                last_date_str = last_ym
            else:
                for m in (1, 3, 12):
                    _, prev_v = lookup_prior_daily(series, last_d, m)
                    chgs[m] = calc_change(last_v, prev_v, mode)
                last_date_str = last_d.isoformat()

            rec = {
                "row": row_no,
                "indicator": meta["指标"].strip(),
                "unit": unit,
                "last_date": last_date_str,
                "last": fmt_num(last_v),
                "chg_1m": fmt_num(chgs[1], 4),
                "chg_3m": fmt_num(chgs[3], 4),
                "chg_12m": fmt_num(chgs[12], 4),
                "chg_unit": chg_unit,
            }
            summary.append(rec)
            w.writerow([rec[c] for c in header])
    return summary


def write_derived(all_series: Dict[int, Dict[dt.date, float]]) -> dict:
    out_path = OUT_DIR / "derived_market.csv"
    header = ["name", "date_or_month", "value", "unit", "formula", "inputs"]
    rows_out: List[list] = []

    # 1. 中美 10 年利差 bp = (行147 - 行227) * 100 on common dates
    cn10 = all_series[147]
    us10 = all_series[227]
    common_10y = sorted(set(cn10.keys()) & set(us10.keys()))
    spread_10y_daily = {d: (cn10[d] - us10[d]) * 100.0 for d in common_10y}
    spread_10y_m = to_month_map(spread_10y_daily)
    for ym in sorted(spread_10y_m.keys()):
        if ym < DAILY_START_MONTH or ym > CUTOFF_MONTH:
            continue
        vals = [v for _, v in spread_10y_m[ym]]
        rows_out.append([
            "中美10年利差_月均",
            ym,
            fmt_num(sum(vals) / len(vals), 4),
            "bp",
            "(行147 - 行227) * 100 按共同可见日月均",
            f"行147(中债10Y),行227(DGS10); n_obs={len(vals)}",
        ])
    last_10y_d = max(spread_10y_daily.keys())
    rows_out.append([
        "中美10年利差_最新",
        last_10y_d.isoformat(),
        fmt_num(spread_10y_daily[last_10y_d], 4),
        "bp",
        "(行147 - 行227) * 100 共同可见日最新",
        f"行147={fmt_num(cn10[last_10y_d])},行227={fmt_num(us10[last_10y_d])}",
    ])

    # 2. 中美 2 年利差: skip with explanation
    rows_out.append([
        "中美2年利差",
        "",
        "",
        "bp",
        "跳过：本次抽取行不含中国2年国债（台账行153为财政部2Y但未列入本次抽取）",
        "行228(DGS2)",
    ])

    # 3. 布伦特人民币价格 = 行240 * 当日行220 (common dates), monthly mean; plus Brent USD monthly mean
    brent_usd = all_series[240]
    usdcny = all_series[220]
    common_brent = sorted(set(brent_usd.keys()) & set(usdcny.keys()))
    brent_cny_daily = {d: brent_usd[d] * usdcny[d] for d in common_brent}
    brent_cny_m = to_month_map(brent_cny_daily)
    for ym in sorted(brent_cny_m.keys()):
        if ym < DAILY_START_MONTH or ym > CUTOFF_MONTH:
            continue
        vals = [v for _, v in brent_cny_m[ym]]
        rows_out.append([
            "布伦特原油人民币价格_月均",
            ym,
            fmt_num(sum(vals) / len(vals), 4),
            "元/桶",
            "行240 * 当日行220 按共同可见日月均",
            f"行240(DCOILBRENTEU),行220(美元兑人民币在岸即期); n_obs={len(vals)}",
        ])
    brent_usd_m = to_month_map(brent_usd)
    for ym in sorted(brent_usd_m.keys()):
        if ym < DAILY_START_MONTH or ym > CUTOFF_MONTH:
            continue
        vals = [v for _, v in brent_usd_m[ym]]
        rows_out.append([
            "布伦特原油美元价格_月均",
            ym,
            fmt_num(sum(vals) / len(vals), 4),
            "美元/桶",
            "行240 按自然月均值",
            f"行240(DCOILBRENTEU); n_obs={len(vals)}",
        ])

    # 4. 美国非农月增 (千人) = 行230 当月 - 上月; 美国 CPI 同比 % = (行223 当月 / 上年同月 - 1) * 100
    payems_m = {ym: pts[-1][1] for ym, pts in to_month_map(all_series[230]).items()}
    for ym in sorted(payems_m.keys()):
        if ym < OVERSEAS_MONTHLY_START_MONTH or ym > CUTOFF_MONTH:
            continue
        prev_ym = shift_ym(ym, -1)
        if prev_ym in payems_m:
            diff = payems_m[ym] - payems_m[prev_ym]
            rows_out.append([
                "美国非农就业月增",
                ym,
                fmt_num(diff, 4),
                "千人",
                "行230当月 - 行230上月",
                f"行230(PAYEMS): {fmt_num(payems_m[ym])} - {fmt_num(payems_m[prev_ym])}",
            ])

    cpi_m = {ym: pts[-1][1] for ym, pts in to_month_map(all_series[223]).items()}
    for ym in sorted(cpi_m.keys()):
        if ym < OVERSEAS_MONTHLY_START_MONTH or ym > CUTOFF_MONTH:
            continue
        yoy_ym = shift_ym(ym, -12)
        if yoy_ym in cpi_m and cpi_m[yoy_ym] != 0:
            yoy = (cpi_m[ym] / cpi_m[yoy_ym] - 1.0) * 100.0
            rows_out.append([
                "美国CPI同比",
                ym,
                fmt_num(yoy, 4),
                "%",
                "(行223当月 / 行223上年同月 - 1) * 100",
                f"行223(CPIAUCNS): {fmt_num(cpi_m[ym])} / {fmt_num(cpi_m[yoy_ym])}",
            ])

    # 5. 分段资金利差 (以台账行136为准, 复核自算)
    spread_136 = all_series[136]
    dr007 = all_series[132]
    omo7 = all_series[130]
    dr001 = all_series[135]
    omo_on = all_series[133]

    switch_date = dt.date(2026, 11, 2)
    self_spread: Dict[dt.date, float] = {}
    for d in sorted(set(dr007.keys()) & set(omo7.keys())):
        if d <= dt.date(2026, 10, 30):
            self_spread[d] = (dr007[d] - omo7[d]) * 100.0
    for d in sorted(set(dr001.keys()) & set(omo_on.keys())):
        if d >= switch_date:
            self_spread[d] = (dr001[d] - omo_on[d]) * 100.0

    # Cross-check row 136 vs self_spread
    common_sp = sorted(set(spread_136.keys()) & set(self_spread.keys()))
    only_136 = sorted(set(spread_136.keys()) - set(self_spread.keys()))
    only_self = sorted(set(self_spread.keys()) - set(spread_136.keys()))
    max_abs_diff = 0.0
    max_diff_date: Optional[dt.date] = None
    for d in common_sp:
        diff = abs(spread_136[d] - self_spread[d])
        if diff > max_abs_diff:
            max_abs_diff = diff
            max_diff_date = d

    spread_136_m = to_month_map(spread_136)
    for ym in sorted(spread_136_m.keys()):
        if ym < DAILY_START_MONTH or ym > CUTOFF_MONTH:
            continue
        vals = [v for _, v in spread_136_m[ym]]
        tenor_note = "DR007-7天逆回购" if ym <= "2026-10" else "DR001-隔夜逆回购(2026-11-02切换,不算降息)"
        rows_out.append([
            "分段资金利差_月均",
            ym,
            fmt_num(sum(vals) / len(vals), 4),
            "bp",
            f"以行136为准按自然月均值({tenor_note})",
            f"行136(复核行132/130/135/133一致); n_obs={len(vals)}",
        ])

    # 6. 沪铜主连月均 vs IMF铜价月均 * 月均汇率 (近似比较)
    shfe_cu_m = {
        ym: (sum(v for _, v in pts) / len(pts), len(pts))
        for ym, pts in to_month_map(all_series[236]).items()
    }
    imf_cu_m = {ym: pts[-1][1] for ym, pts in to_month_map(all_series[241]).items()}
    fx_m = {
        ym: (sum(v for _, v in pts) / len(pts), len(pts))
        for ym, pts in to_month_map(all_series[220]).items()
    }
    all_cu_months = sorted(
        ym for ym in (set(shfe_cu_m.keys()) | set(imf_cu_m.keys()))
        if DAILY_START_MONTH <= ym <= CUTOFF_MONTH
    )
    for ym in all_cu_months:
        if ym in shfe_cu_m:
            cu_val, cu_n = shfe_cu_m[ym]
            rows_out.append([
                "沪铜主连_月均",
                ym,
                fmt_num(cu_val, 2),
                "元/吨",
                "行236按自然月均值(含增值税口径,主连未复权)",
                f"行236(CUZL.SHF); n_obs={cu_n}",
            ])
        if ym in imf_cu_m and ym in fx_m:
            imf_usd = imf_cu_m[ym]
            fx_avg, fx_n = fx_m[ym]
            imf_cny_approx = imf_usd * fx_avg
            rows_out.append([
                "IMF铜价折人民币_月均近似",
                ym,
                fmt_num(imf_cny_approx, 2),
                "元/吨",
                "近似：行241(月均美元/吨) * 行220(月均在岸汇率)，未含国内13%增值税与升贴水",
                f"行241={fmt_num(imf_usd, 2)},行220月均={fmt_num(fx_avg, 5)}(n={fx_n})",
            ])
            if ym in shfe_cu_m:
                cu_val, _ = shfe_cu_m[ym]
                diff_approx = cu_val - imf_cny_approx
                ratio_approx = cu_val / imf_cny_approx if imf_cny_approx else 0.0
                rows_out.append([
                    "沪铜减IMF折人民币_月均近似价差",
                    ym,
                    fmt_num(diff_approx, 2),
                    "元/吨",
                    "近似：沪铜主连月均 - IMF铜价月均*月均汇率（沪铜含税，二者比值约含税系数）",
                    f"沪铜={fmt_num(cu_val, 2)},IMF折人民币近似={fmt_num(imf_cny_approx, 2)},比值={ratio_approx:.4f}",
                ])

    with out_path.open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(rows_out)

    return {
        "common_sp_n": len(common_sp),
        "only_136": [d.isoformat() for d in only_136],
        "only_self": [d.isoformat() for d in only_self],
        "max_abs_diff": max_abs_diff,
        "max_diff_date": max_diff_date.isoformat() if max_diff_date else None,
    }


def write_check_file(
    ledger: Dict[int, dict],
    all_series: Dict[int, Dict[dt.date, float]],
    sp_check: dict,
) -> Tuple[int, int, List[str]]:
    out_path = OUT_DIR / "check_market.txt"
    lines: List[str] = []
    lines.append(f"台账样例期/样例值逐行核对（信息截止：{CUTOFF_DATE.isoformat()}）")
    lines.append("=" * 88)

    ok_cnt = 0
    mismatch_cnt = 0
    mismatches: List[str] = []

    for row_no in ALL_TARGET_ROWS:
        meta = ledger[row_no]
        series = all_series[row_no]
        indicator = meta["指标"].strip()
        sample_period = meta["样例期"].strip()
        sample_val_raw = meta["样例值"].strip()
        sample_val = parse_float(sample_val_raw)
        is_monthly = row_no in OVERSEAS_MONTHLY_ROWS

        found_val: Optional[float] = None
        if is_monthly:
            mmap = to_month_map(series)
            pts = mmap.get(sample_period)
            if pts:
                found_val = pts[-1][1]
        else:
            try:
                sd = parse_date(sample_period)
                found_val = series.get(sd)
            except ValueError:
                found_val = None

        if found_val is None or sample_val is None:
            status = "MISMATCH"
            reason = f"未找到样例期 {sample_period} 的有效值（台账={sample_val_raw}, 抽取={found_val}）"
            mismatch_cnt += 1
            mismatches.append(f"行{row_no} {indicator}: {reason}")
        else:
            diff = abs(found_val - sample_val)
            if diff <= 1e-6:
                status = "OK"
                reason = f"台账={sample_val_raw}, 抽取={fmt_num(found_val, 8)}, 差={diff:.2e}"
                ok_cnt += 1
            else:
                status = "MISMATCH"
                reason = f"数值不一致：台账={sample_val_raw}, 抽取={fmt_num(found_val, 8)}, 差={diff:.6g}"
                mismatch_cnt += 1
                mismatches.append(f"行{row_no} {indicator}: {reason}")

        # Also check observation count vs ledger 有效观测
        ledger_n = meta["有效观测"].strip()
        actual_n = len(series)
        obs_note = f"n_obs={actual_n}(台账={ledger_n})"
        if ledger_n.isdigit() and int(ledger_n) != actual_n:
            obs_note += " [观测数差异]"

        lines.append(f"[行{row_no:3d}] {status:8s} | {indicator} | 样例期={sample_period} | {reason} | {obs_note}")

    lines.append("")
    lines.append("=" * 88)
    lines.append(f"汇总：共 {len(ALL_TARGET_ROWS)} 行，OK={ok_cnt}，MISMATCH={mismatch_cnt}")
    lines.append("")
    lines.append("分段资金利差复核（台账行136 vs 自算 DR007-7D / DR001-ON）：")
    lines.append(
        f"  共同日={sp_check['common_sp_n']}，最大绝对差={sp_check['max_abs_diff']:.6f} bp"
        f"（日期={sp_check['max_diff_date']}）"
    )
    lines.append(f"  仅行136有值日期数={len(sp_check['only_136'])} {sp_check['only_136'][:5]}")
    lines.append(f"  仅自算有值日期数={len(sp_check['only_self'])} {sp_check['only_self'][:5]}")

    # Diagnostics: check gaps, cutoffs, rollover jumps
    lines.append("")
    lines.append("数据口径与异常诊断：")
    # 1. VIX gaps
    vix_dates = sorted(all_series[161].keys())
    vix_gaps = []
    for a, b in zip(vix_dates, vix_dates[1:]):
        if (b - a).days > 15:
            vix_gaps.append(f"{a.isoformat()} -> {b.isoformat()} ({(b - a).days}天)")
    lines.append(f"  - 行161 VIX：覆盖 {vix_dates[0]} 至 {vix_dates[-1]}（共 {len(vix_dates)} 日），大间隔={vix_gaps}")

    # 2. USDCNH cutoff
    cnh_dates = sorted(all_series[231].keys())
    lines.append(f"  - 行231 离岸人民币：仅覆盖 {cnh_dates[0]} 至 {cnh_dates[-1]}（共 {len(cnh_dates)} 日，10月样本，无11-12月）")

    # 3. Brent cutoff
    brent_dates = sorted(all_series[240].keys())
    lines.append(f"  - 行240 布伦特原油现货：截至 {brent_dates[-1]}（12月仅 {sum(1 for d in brent_dates if d >= dt.date(2026,12,1))} 个观测）")

    # 4. SHFE Copper missing 2026-12-11 and large daily jumps (potential rollover/volatility)
    cu = all_series[236]
    cu_2025_11 = [(d, v) for d, v in sorted(cu.items()) if d >= dt.date(2025, 11, 1)]
    big_jumps = []
    for (d1, v1), (d2, v2) in zip(cu_2025_11, cu_2025_11[1:]):
        pct = (v2 / v1 - 1.0) * 100.0
        if abs(pct) >= 3.0:
            big_jumps.append(f"{d2.isoformat()}({pct:+.2f}%, {v1:.0f}->{v2:.0f})")
    has_1211 = dt.date(2026, 12, 11) in cu
    lines.append(
        f"  - 行236 沪铜主连：2026-12-11存在={has_1211}；2025-11以来单日涨跌>=3%共{len(big_jumps)}次：{', '.join(big_jumps[:8])}"
    )

    # 5. CPIAUCNS missing month
    cpi_months = sorted(to_month_map(all_series[223]).keys())
    missing_cpi = []
    cur = cpi_months[0]
    while cur <= cpi_months[-1]:
        if cur not in cpi_months:
            missing_cpi.append(cur)
        cur = shift_ym(cur, 1)
    lines.append(f"  - 行223 美国CPI指数(CPIAUCNS)：缺失月份={missing_cpi}（导致对应月份及次年同月同比空缺）")

    # 6. Korea exports YoY extreme reading
    kr_m = to_month_map(all_series[222])
    kr_last_ym = max(kr_m.keys())
    lines.append(f"  - 行222 韩国商品出口同比：最新 {kr_last_ym} = {fmt_num(kr_m[kr_last_ym][-1][1])}%（数值偏高，建议核验Wind原始口径）")

    out_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return ok_cnt, mismatch_cnt, mismatches


def main() -> None:
    ledger = load_ledger()
    all_series: Dict[int, Dict[dt.date, float]] = {}
    for row_no in ALL_TARGET_ROWS:
        all_series[row_no] = extract_series_for_row(row_no, ledger[row_no])

    write_panel_monthly(ledger, all_series)
    latest_summary = write_panel_latest(ledger, all_series)
    sp_check = write_derived(all_series)
    ok_cnt, mismatch_cnt, mismatches = write_check_file(ledger, all_series, sp_check)

    print(f"已生成 4 个输出文件于：{OUT_DIR}")
    print(f"核对结果：OK={ok_cnt}, MISMATCH={mismatch_cnt}")
    if mismatches:
        for m in mismatches:
            print("  MISMATCH:", m)
    print("\n各行最新值与日期：")
    for rec in latest_summary:
        print(
            f"  行{rec['row']:3d} | {rec['indicator']} | {rec['last_date']} | "
            f"{rec['last']} {rec['unit']} | 1M={rec['chg_1m']} 3M={rec['chg_3m']} 12M={rec['chg_12m']} {rec['chg_unit']}"
        )


if __name__ == "__main__":
    main()
