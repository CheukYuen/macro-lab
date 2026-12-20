"""Recompute first-issue diagnostics strictly within the pinned 82-series panel."""
import csv
import hashlib
import json
from collections import Counter
from decimal import Decimal as D
from pathlib import Path

HERE = Path(__file__).resolve().parent
OLD = HERE.parent / "20261219-ledger"
PIN = "4f9bdccbea19ae013f068786f391929e79588dc48424c45bb39fe2b7084aa27d"
FILES = ("panel_macro.csv", "panel_market_latest.csv", "panel_market_monthly.csv")
STATES = ("仅订单达线", "两项均低于线", "两项均达线", "仅服务达线")
# Analyst judgements, never estimated from the rolling counts.
PRIOR = (35, 30, 20, 15)


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def verify():
    old = OLD / "run_manifest.json"
    if digest(old) != PIN:
        raise ValueError("原版清单指纹变化，停止复写")
    meta = json.loads(old.read_text(encoding="utf-8"))
    for rec in meta["outputs"]:
        if digest(OLD / rec["path"]) != rec["sha256"]:
            raise ValueError("原版文件变化：" + rec["path"])
    return meta


def rows(path):
    with path.open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def csv_out(name, headers, records):
    with (HERE / name).open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(headers)
        w.writerows(records)


def bond_excess(y10, y1, shift_bp):
    """100-face par, annual coupon, hold one year. Return in bp vs 1Y held to maturity."""
    exit_yield = y10 + shift_bp / 10000
    pv = sum(y10 / (1 + exit_yield) ** k for k in range(1, 10))
    pv += (1 + exit_yield) ** -9
    return (y10 + pv - 1 - y1) * 10000


def threshold(y10, y1, friction=0):
    lo, hi = -100, 100
    assert bond_excess(y10, y1, lo) > friction > bond_excess(y10, y1, hi)
    for _ in range(55):
        mid = (lo + hi) / 2
        if bond_excess(y10, y1, mid) > friction:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


def calculate():
    verify()
    macro, latest, monthly = (rows(OLD / f) for f in FILES)
    m = {(int(r["row"]), r["period"]): D(r["value"]) for r in macro}
    q = {int(r["row"]): r for r in latest}
    assert len(m) == len(macro) and len(q) == len(latest) == 26
    assert len({i for i, _ in m}) == 56 and not {i for i, _ in m}.intersection(q)
    assert all(r["last_date"] <= "2026-12-16" for r in latest + monthly)
    assert all(p <= ("2026Q3" if "Q" in p else "2026-11") for _, p in m)

    def flow(i, year, start, end):
        return sum(m[i, f"{year}-{month:02}"] for month in range(start, end + 1))

    def latest_value(i):
        assert q[i]["last_date"] == "2026-12-15"
        return float(q[i]["last"])

    evidence = []

    def record(name, interval, value, unit, formula):
        evidence.append((name, interval, value, unit, formula))

    for start, end in ((1, 8), (9, 11), (6, 11), (1, 11), (11, 11)):
        interval = f"{start}–{end}月" if start != end else "11月"
        name = ("社融", "政府债", "扣除政府债后的社融", "住户中长贷", "企事业中长贷", "企事业票据")
        data = []
        for year in (2025, 2026):
            a, g, h, e, b = [flow(i, year, start, end) for i in (108, 115, 122, 123, 124)]
            data.append((a, g, a - g, h, e, b))
            record("政府债占社融增量", f"{year}年{interval}", round(g / a * 100, 3), "%", "Σ115 / Σ108 × 100")
        for n, src, last, now in zip(name, ("108", "115", "108−115", "122", "123", "124"), *data):
            record(n, "2025年" + interval, last, "亿元", "Σ(" + src + ")")
            record(n, "2026年" + interval, now, "亿元", "Σ(" + src + ")")
            record(n + "同比多增", "2026年" + interval, now - last, "亿元", "Σ(" + src + ") − 上年同期")
    for i, name in ((73, "新增专项债发行"), (78, "地方再融资债发行")):
        for start in (1, 9):
            amounts = []
            for year in (2025, 2026):
                amt = m[i, f"{year}-10"] - (m[i, f"{year}-08"] if start == 9 else 0)
                amounts.append(amt)
                record(name, f"{year}年{start}–10月", amt, "亿元", f"行{i}，10月累计" + ("减8月累计" if start == 9 else ""))
            record(name + "同比多发", f"2026年{start}–10月", amounts[1] - amounts[0], "亿元", f"行{i}，2026年同期减2025年同期")

    def ppi(months):
        factor = D(1)
        for month in months:
            factor *= 1 + m[46, month] / 100
        return factor

    base = ppi(["2025-12", "2026-01", "2026-02", "2026-03"])
    now = 1 + m[36, "2026-11"] / 100
    full = ppi(["2025-12"] + [f"2026-{month:02}" for month in range(1, 12)])
    assert abs(full - now) < D("0.0005")
    record("PPI累计变化", "2025-12至2026-03", round((base-1)*100, 5), "%", "行46逐月环比连乘")
    record("PPI累计变化", "2026-08至2026-11", round((ppi([f"2026-{i:02}" for i in range(8,12)])-1)*100, 5), "%", "行46逐月环比连乘")
    record("PPI环比还原同比", "2026-11", round((full-1)*100, 5), "%", "行46连续12月连乘，核对36")
    for assumption in (0, 1, 3):
        yoy = (now * (1 + D(assumption) / 100) / base - 1) * 100
        record("PPI同比压力测试", "2027-03", round(yoy, 4), "%", f"36/46，假设2026年12月至2027年3月累计变动{assumption}%")
    for amount in (0, 5, 10):
        # Dividend yield 2% is an assumption. Both alternatives must use the same horizon.
        need = ((D("1.05") - D("0.02")) / (1 - D(amount)/100) - 1) * 100
        record("股票每股盈利所需增速", "假设持有一年", round(need, 4), "%", f"示例，目标5%、现金分红率2%、市盈率压缩{amount}%")
    # Using decimal sums avoids moving an equality across a PMI threshold.
    periods = sorted(p for i, p in m if i == 39)
    assert periods == [f"{2024 + (8+i)//12}-{(8+i)%12+1:02}" for i in range(27)]
    windows = []
    for j in range(2, len(periods)):
        months = periods[j-2:j+1]
        windows.append(tuple(sum(m[i, p] for p in months) for i in (39, 40)))
    for line in map(D, ("49.8", "50", "50.2")):
        counts = Counter((a >= 3*line, b >= 3*line) for a, b in windows)
        for s, flag in zip(STATES, [(True, False), (False, False), (True, True), (False, True)]):
            record(s, "2024-11至2026-11滚动3月", counts[flag], "个窗口", f"39、40 分别三月均值 ≥ {line}")
    for i in (4, 5, 7, 24, 29, 39, 40, 41):
        for year in (2025, 2026):
            record(f"行{i}三月均值", f"{year}年9–11月", round(flow(i, year, 9, 11) / 3, 4),
                   "点" if i in (29, 39, 40, 41) else "%", "三个月简单平均，不代表季度同比")
    ref = Counter((a >= 150, b >= 150) for a, b in windows)
    modes = [(True, False), (False, False), (True, True), (False, True)]
    assert sum(PRIOR) == 100 and all(0 <= p <= 100 for p in PRIOR)
    for s, p in zip(STATES, PRIOR):
        record(s + "主观权重", "2027年9–11月", p, "%", "研究假设，39与40各自三个月之和≥150，缺失不结算")

    def score(distribution, outcome):
        return round(sum((prob - int(i == outcome))**2 for i, prob in enumerate(distribution)), 4)

    forecasts = []
    empirical = [ref[k] / len(windows) for k in modes]
    for i, state in enumerate(STATES):
        forecasts.append((state, PRIOR[i], ref[modes[i]], len(windows), score([v/100 for v in PRIOR], i),
                          score([.25] * 4, i), score(empirical, i)))
    csv_out("scenarios.csv", ("2027年9–11月结果", "主观概率%", "既有窗口次数", "全部窗口数",
                          "本版条件分数", "等权条件分数", "样本频率条件分数"), forecasts)
    record("建筑业商务活动均值", "2026年9–11月", round(flow(38, 2026, 9, 11)/3, 5), "点", "行38，比较用原和147.8")
    record("新增住户中长贷基准", "2025-12至2026-02", m[122, "2025-12"] + flow(122, 2026, 1, 2), "亿元", "行122，三个月合计")
    record("企事业票据加中长贷同比多增", "2026年9–11月",
           sum(flow(i, 2026, 9, 11)-flow(i, 2025, 9, 11) for i in (123, 124)), "亿元", "行123+124（只覆盖两项）")
    record("社融同比缺口算术抵消比例", "2026年9–11月",
           round(100*(flow(115, 2026, 9, 11)-flow(115, 2025, 9, 11)) /
           ((flow(108, 2025, 9, 11)-flow(115, 2025, 9, 11))-(flow(108, 2026, 9, 11)-flow(115, 2026, 9, 11))), 4),
           "%", "政府债多增额 / 非政府债部分少增额")
    y10, y1 = latest_value(147) / 100, latest_value(142) / 100
    assert abs((y10-y1)*10000 - latest_value(151)) < 1e-8
    for friction in (0, 5, 10):
        shift = threshold(y10, y1, friction)
        record("长债相对持平所需的退出收益率变化", "持有1年", round(shift, 5), "bp", f"142/147，增量成本{friction}bp，年付息平价券")
    for shift in (-20, -10, -5, 0, 5, 10, 20):
        record("长债相对1年债收益", "持有1年", round(bond_excess(y10, y1, shift), 4), "bp", f"142/147，退出9年收益率较起始10年变化{shift}bp")
    policy = float(q[133]["last"])
    assert q[133]["last_date"] == "2026-12-16"
    record("一年国债低于隔夜政策利率", "2026-12-15/16", round((policy-y1*100)*100, 4), "bp", "133减142，期限不同")
    for front in (0, 3, 6):
        required = (y1*100*12-front*policy)/(12-front)
        record("滚动现金后续所需年化净收益率", "持有1年", round(required, 5), "%",
               f"行142，简单计息，假设前{front}个月现金净年化等于行133，非产品报价")
    for up in (10, 20):
        win, lose = bond_excess(y10, y1, -10), bond_excess(y10, y1, up)
        record("长债相对短债持平所需下行情景概率", "持有1年", round(-100 * lose / (win-lose), 4),
               "%", f"仅假设退出收益率较买入下行10bp或上行{up}bp，零成本")
    spread = latest_value(152)
    for dur in (2, 2.5, 3):
        for drag in (0, 10):
            record("信用利差可承受走阔", "持有半年", round((spread/2-drag)/dur, 4), "bp", f"行152，利差久期{dur}，合计损失与成本{drag}bp，零相对滚降")
    for shift in (-10, 0, float(q[152]["chg_1m"]), 10, 20):
        record("信用相对匹配国债收益", "持有半年", round(spread/2-2.5*shift, 4), "bp", f"行152，利差变化{shift}bp，久期2.5，忽略损失成本与相对滚降")
    for rec in monthly:
        if rec["row"] == "152" and rec["month"] >= "2026-10":
            record("中债3年AAA中短票利差月均", "截至" + rec["last_date"], rec["mean"], "bp", "152，月内有效日均值")
    csv_out("evidence.csv", ("指标", "期间", "结果", "单位", "原台账行与算法或假设"), evidence)
    return dict(y10=y10, y1=y1, spread=spread, prior=PRIOR)


if __name__ == "__main__":
    print(calculate())
