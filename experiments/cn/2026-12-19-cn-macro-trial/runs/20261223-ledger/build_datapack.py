"""由仓库存档离线构建标准化宏观与市场数据包（datapack/）。

只读本仓库文件，只用标准库，不联网；同样输入得到逐字节相同的输出。
每条序列都与《数据台账.csv》的起止期、观测数、样例值核对，不符即报错退出。

运行：uv run --with pandas --with numpy python <本文件>
"""

import csv
import json
import re
from collections import Counter, defaultdict
from datetime import date, timedelta
from decimal import Decimal, InvalidOperation
from functools import lru_cache
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[4]
CHECK = "experiments/cross/2026-12-15-source-check"
REPORTS = f"{CHECK}/reports"
OUT = HERE / "datapack"
CUTOFF = "2026-12-16"

CATEGORY_FILES = {
    "增长与就业": "01_growth_labor.csv",
    "物价与景气": "02_prices_pmi.csv",
    "投资与地产": "03_investment_property.csv",
    "财政与政府债": "04_fiscal_govbond.csv",
    "货币与信用": "05_money_credit.csv",
    "政策与资金面": "06_policy_liquidity.csv",
    "债券与利差": "07_bonds_spreads.csv",
    "股票与估值": "08_equities_valuation.csv",
    "汇率与海外": "09_fx_overseas.csv",
    "商品与黄金": "10_commodities_gold.csv",
}
PANEL_FILE = "11_housing_70cities_panel.csv"
PANEL_NAMES = {"70城二手住宅价格环比", "70城二手住宅价格同比"}
MONTHS = [f"{y}-{m:02d}" for y in (2024, 2025, 2026) for m in range(1, 13)]
HIST_MONTHS = [f"{y}-{m:02d}" for y in range(2016, 2024) for m in range(1, 13)]

# (指标, 来源) -> 剔除理由。依据 step2a 核查报告表 2.1 与任务规则。
DROPPED = {
    ("实际GDP同比", "Choice"): "与统计局重复",
    ("制造业PMI", "Choice"): "与统计局重复",
    ("制造业PMI新出口订单", "Choice"): "与统计局重复",
    ("非制造业商务活动指数", "Choice"): "与统计局重复",
    ("CPI同比", "统计局"): "与 Choice 重复且较短",
    ("工业产能利用率", "Wind"): "与统计局重复",
    ("制造业投资累计同比", "Wind"): "与统计局重复且较短",
    ("一般公共预算支出累计同比", "Choice"): "与财政部重复",
    ("新增专项债券累计", "Choice"): "与财政部重复",
    ("1年LPR", "东方财富"): "与 Choice 重复且较短",
    ("7天逆回购固定利率", "人民银行"): "仅 2 日，与 Wind 重复",
    ("隔夜逆回购固定利率", "Wind"): "与人民银行重复且少 1 日",
    ("国债收益率 3Y", "财政部"): "与中债重复",
    ("国债收益率 10Y", "财政部"): "与中债重复",
    ("沪深300收盘", "Choice"): "与中证重复",
    ("沪深300收盘", "同花顺"): "与中证重复",
    ("沪深300成交量", "同花顺"): "与中证重复",
    ("中证800收盘", "Choice"): "与中证重复",
    ("中证800收盘", "同花顺"): "与中证重复",
    ("中证800成交量", "同花顺"): "与中证重复",
    ("中证红利收盘", "Choice"): "停在 2026-10-16，改用中证",
    ("科创50收盘", "Choice"): "停在 2026-10-16，改用中证",
    ("沪深300全收益月末", "Wind"): "与中证重复",
    ("沪金主连收盘", "同花顺"): "国内黄金只用新浪 AU0",
    ("沪金主连成交量", "同花顺"): "国内黄金只用新浪 AU0",
    ("沪金主连成交额", "同花顺"): "国内黄金只用新浪 AU0",
    ("沪金最大成交量合约收盘", "上期所"): "仅三个抽查日",
    ("沪金最大成交量合约成交量", "上期所"): "仅三个抽查日",
}

# ---------------------------------------------------------------- 读取与解析


@lru_cache(maxsize=None)
def read_csv(name):
    path = name if name.startswith("experiments/") else f"{REPORTS}/{name}"
    with open(REPO / path, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


@lru_cache(maxsize=None)
def read_json(path):
    with open(REPO / path, encoding="utf-8") as f:
        return json.load(f, parse_float=Decimal, parse_int=Decimal)


def num(raw):
    """转 Decimal；空值返回 None，非数值直接报错。"""
    if raw is None:
        return None
    if isinstance(raw, Decimal):
        return raw
    text = str(raw).strip()
    if not text:
        return None
    try:
        value = Decimal(text)
    except InvalidOperation as exc:
        raise ValueError(f"无法解析数值: {raw!r}") from exc
    if not value.is_finite():
        raise ValueError(f"非有限数值: {raw!r}")
    return value


def fmt(value):
    """十进制原值输出：不用科学计数法，去掉多余的尾零。"""
    text = format(value, "f")
    if "." in text:
        text = text.rstrip("0").rstrip(".")
    return "0" if text in ("-0", "") else text


def period(raw, freq):
    """统一期标：日/周 YYYY-MM-DD，月 YYYY-MM，季 YYYYQn，年 YYYY。"""
    text = str(raw).strip()
    if freq == "季" and re.fullmatch(r"\d{4}Q[1-4]", text):
        return text
    digits = re.sub(r"[-/]", "", text)
    if not re.fullmatch(r"\d{4}|\d{6}|\d{8}", digits):
        raise ValueError(f"无法解析期标: {raw!r}")
    year = digits[:4]
    if freq == "年":
        return year
    month = int(digits[4:6])
    if not 1 <= month <= 12:
        raise ValueError(f"无法解析月份: {raw!r}")
    if freq == "季":
        if month % 3:
            raise ValueError(f"季频期标不在季末月: {raw!r}")
        return f"{year}Q{month // 3}"
    if freq == "月":
        return f"{year}-{month:02d}"
    if freq in ("日", "周"):
        return date(int(year), month, int(digits[6:8])).isoformat()
    raise ValueError(f"未知频率: {freq}")


def collect(pairs, freq):
    """(原期标, 原值) -> {期标: Decimal}；去空值，禁止重复期标。"""
    out = {}
    for raw_period, raw_value in pairs:
        value = num(raw_value)
        if value is None:
            continue
        key = period(raw_period, freq)
        if key in out:
            raise ValueError(f"重复期标 {key}")
        out[key] = value
    return dict(sorted(out.items()))


def wide(name, column, freq, where=None):
    rows = read_csv(name)
    date_col = next(iter(rows[0]))
    if column not in rows[0]:
        raise KeyError(f"{name} 无列 {column}")
    return collect(((r[date_col], r[column]) for r in rows if where is None or where(r)), freq)


def choice_block(block, code, freq):
    return collect(zip(block["dates"], block["data"][code][0], strict=True), freq)


# ---------------------------------------------------------------- 按来源文件取数

REVISIONS = {}  # Choice 双路径重叠期中数值不同的期标


def load_choice_json(row):
    code, freq, merged = row["代码"], row["频率"], {}
    # 台账路径顺序为 edb.json（10 月快照）在前，12 月单指标快照在后并覆盖前者。
    paths = sorted(split_paths(row), key=lambda p: "20261215-choice" in p)
    for path in paths:
        obj = read_json(path)
        new = choice_block(obj["values"][code] if "values" in obj else obj[code], code, freq)
        diff = [p for p in merged if p in new and merged[p] != new[p]]
        if diff:
            REVISIONS[code] = sorted(diff)
        merged.update(new)
    return dict(sorted(merged.items()))


def load_wind_json(row):
    path = split_paths(row)[0]
    inner = json.loads(read_json(path)["content"][0]["text"], parse_float=Decimal, parse_int=Decimal)
    hits = [m for m in inner["metrics"] if m["meta"]["code"] == row["代码"]]  # 白名单，排除预测序列
    if len(hits) != 1:
        raise ValueError(f"{row['代码']} 命中 {len(hits)} 条")
    return collect(zip(hits[0]["date"], hits[0]["value"], strict=True), row["频率"])


def load_nbs_raw(row):
    freq, code = row["频率"], row["代码"]
    out = wide("补充-nbs.原始序列.csv", "数值", freq, lambda r: r["ID"] == code)
    if row["指标"] == "实际GDP同比":  # 上年同期=100 的指数
        out = {p: v - 100 for p, v in out.items()}
    if row["指标"] == "设备工器具购置投资累计同比":
        extra = wide("补充-nbs.发布补录.csv", "累计同比%", freq, lambda r: r["指标"] == "设备工器具购置投资")
        if set(out) & set(extra):
            raise ValueError("设备工器具补录与原始序列重叠")
        out.update(extra)
    return dict(sorted(out.items()))


def load_omo(row):
    term = "隔夜" if "隔夜" in row["指标"] else "7天"
    out = {}
    for name in ("追补-omo.csv", "追补-omo.20261216.csv"):
        part = wide(name, row["原始字段"], "日", lambda r: r["固定利率逆回购期限"] == term)
        if set(out) & set(part):
            raise ValueError("OMO 两文件重叠")
        out.update(part)
    return dict(sorted(out.items()))


def load_csi(row):
    code, column = row["代码"], row["原始字段"]
    daily = wide("补充-market.中证.csv", column, "日", lambda r: r["指数代码"] == code)
    if row["频率"] == "日":
        return daily
    # 全收益月末：每月最后一个交易日，排除未完月 2026-12
    return {k: v for k, v in month_last(daily).items() if k < CUTOFF[:7]}


def month_last(daily):
    out = {}
    for day, value in sorted(daily.items()):
        out[day[:7]] = value
    return out


def load(row):
    """按台账一行取出完整历史序列。"""
    paths, freq, code = split_paths(row), row["频率"], row["代码"]
    field, name = row["原始字段"], Path(paths[-1]).name
    if "20261215-wind/raw/" in paths[0]:
        return load_wind_json(row)
    if any(p.endswith(".json") for p in paths):
        return load_choice_json(row)
    names = {Path(p).name for p in paths}
    if "补充-nbs.原始序列.csv" in names:
        return load_nbs_raw(row)
    if "追补-omo.csv" in names:
        return load_omo(row)
    if name == "补充-market.中证.csv":
        return load_csi(row)
    if name == "月度补充-a-stock-data.csv":
        return wide(name, "百分数值", freq, lambda r: r["原指标或系列"] == field)
    if name == "追补-gap.投资发布.csv":
        return wide(name, field.split(" | ")[-1], freq)
    if name == "补充-update.美元进出口.csv":
        return wide(name, field, freq, lambda r: r["方向"] == row["指标"][:2])
    if name == "补充-market.估值.csv":  # 必须按名称过滤：沪深300的返回代码中途切换
        index = re.sub(r"(市盈率|股息率)$", "", row["指标"])
        return wide(name, field, freq, lambda r: r["名称"] == index)
    if name == "补充-market.Wind.csv":
        return wide(name, "值", freq, lambda r: r["代码"] == code)
    if name == "补充-market.FRED.csv":
        return wide(name, "原始值", freq, lambda r: r["代码"] == code)
    if name in ("补充-choice.EDB.csv", "补充-choice.行情.csv", "补充-hithink.行情.csv", "追补-gap.指数.csv"):
        return wide(name, field.split(" | ")[-1], freq, lambda r: r["代码"] == code)
    if name == "market_close.csv":  # 仅用于核对已剔除的重复来源
        return collect(((r["DATES"], r["CLOSE"]) for r in read_csv(paths[-1]) if r["CODES"] == code), freq)
    if name in WIDE_FILES:
        return wide(name, field, freq)
    raise ValueError(f"未处理的来源文件: {name}")


WIDE_FILES = {
    "政策利率-overnight.csv", "补充-fiscal.csv", "补充-market.中债.csv", "补充-market.股债.csv",
    "补充-nbs.GDP.csv", "补充-nbs.PMI.csv", "补充-pboc.csv", "补充-update.就业.csv",
    "补充-update.房价.csv", "追补-central.annual.csv", "追补-central.csv", "追补-gap.上期所核对.csv",
    "追补-gap.中证信用.csv", "追补-gap.国债.csv", "追补-gap.黄金主连.csv", "追补-gap.黄金月度.csv",
    "追补-housing.涨跌.csv",
}


def split_paths(row):
    return [p.strip() for p in row["证据路径"].split("|")]


def load_panel(row):
    out = {}
    for r in read_csv("追补-housing.城市.csv"):
        key = (period(r["月份"], "月"), r["城市"])
        if key in out:
            raise ValueError(f"重复城市月 {key}")
        out[key] = num(r[row["原始字段"]])
    if None in out.values():
        raise ValueError("70 城面板有空值")
    return dict(sorted(out.items()))


# ---------------------------------------------------------------- 断档与附注


def month_range(first, last):
    y, m = map(int, first.split("-"))
    while (key := f"{y}-{m:02d}") <= last:
        yield key
        y, m = (y + 1, 1) if m == 12 else (y, m + 1)


def zero_volume_days(row):
    """零成交的休市日记录：中证三只指数的 2018-06-18，AU0 的三个日期。"""
    if row["频率"] != "日":
        return []
    if row["来源"] == "中证":
        src, vol, where = "补充-market.中证.csv", "成交股数", lambda r: r["指数代码"] == row["代码"]
    elif row["代码"] == "AU0":
        src, vol, where = "追补-gap.黄金主连.csv", "成交量", None
    else:
        return []
    return [d for d, v in wide(src, vol, "日", where).items() if v == 0]


# 已核对的非节假日缺失日（脚本断言确实缺失）。沪铜、沪金、两融以中证沪深300交易日为参照。
MISSING_DAYS = {
    ("沪铜", "同花顺"): (["2026-12-11"], ["2021-09-14", "2021-09-15", "2021-09-27", "2021-10-22", "2022-03-11"]),
    ("布伦特原油连续期货收盘", "Choice"): (["2026-09-07", "2026-11-26"], []),
    ("美元兑离岸人民币收盘", "Choice"): (["2021-10-25", "2022-01-27"], []),
    ("美元指数收盘", "Choice"): (["2021-06-29", "2021-10-25", "2022-01-26"], []),
    ("沪金主连", "新浪期货"): (["2019-04-22"], []),
    ("两融交易额占A股交易额比重", "Wind"): (["2024-10-21"], []),
}


def missing_days(row):
    if row["频率"] != "日":
        return [], []
    for (prefix, source), days in MISSING_DAYS.items():
        if row["指标"].startswith(prefix) and row["来源"] == source:
            return days
    return [], []


def longest_gap(row, keys):
    """在起始期至截止日的完整历史上计算最长断档。"""
    freq = row["频率"]
    if freq == "月":
        have = set(keys)
        missing = [m for m in month_range(keys[0], keys[-1]) if m not in have]
        if not missing:
            return "0个月"
        if all(m.endswith("-01") for m in missing):
            return "0个月（1-2月合并发布）"
        run = best = 0
        for m in month_range(keys[0], keys[-1]):
            run = 0 if m in have else run + 1
            best = max(best, run)
        tail = "；1-2月合并发布，当月值不单列" if all(m[-2:] in ("01", "02") for m in missing) else ""
        return f"{best}个月（如缺{'、'.join(missing)}{tail}）"
    if freq in ("季", "年"):
        idx = [int(k[:4]) * 4 + int(k[-1]) if freq == "季" else int(k) for k in keys]
        best = max((b - a - 1 for a, b in zip(idx, idx[1:])), default=0)
        return f"{best}{freq}"
    ghosts = set(zero_volume_days(row))
    days = [date.fromisoformat(k) for k in keys if k not in ghosts]
    best = max((b - a).days for a, b in zip(days, days[1:]))
    if freq == "周":
        return f"最大间隔{best}自然日"
    parts = [f"最大自然日间隔{best}天"]
    main, extra = missing_days(row)
    present = [d for d in main + extra if d in keys or not keys[0] < d < keys[-1]]
    if present:
        raise ValueError(f"{row['指标']} 附注的缺失日实际有值或不在区间内: {present}")
    if main:
        parts.append("缺" + ",".join(main))
    if extra:
        parts.append("另缺" + ",".join(extra))
    if ghosts:
        parts.append(f"{','.join(sorted(ghosts))}为零成交休市日记录，未计为交易观测")
    if "逆回购" in row["指标"] and row["来源"] == "人民银行":
        parts.append("仅固定利率操作日")
    if row["指标"] == "7天逆回购固定利率" and row["来源"] == "Wind":
        # 以同源 DR007 的有值日期为参照
        ref = wide("补充-market.Wind.csv", "值", "日", lambda r: r["代码"] == "M1006337")
        absent = [d for d in ref if keys[0] < d < keys[-1] and d not in keys]
        parts.append(f"区间内有{len(absent)}个DR007有值日无读数")
    if row["指标"] == "资金利率减同期限政策利率":
        parts.append("仅有同期限操作利率的日期")
    return "; ".join(parts)


NO_ADJ = "未复权主力连续价格，换月价格跳变不是实际持仓收益"
PRICE_ONLY = "价格指数，不含分红"
EXTRA_NOTES = {
    ("工业增加值同比", "Choice"): "当月同比，1、2 月均无单独读数",
    ("社会消费品零售总额同比", "Choice"): "名义金额增速；当月同比，1、2 月均无单独读数",
    ("社会消费品零售总额累计同比", "Choice"): "名义金额增速",
    ("服务业生产指数当月同比增速", "统计局"): "2025-02 有读数，2026-01、2026-02 无读数",
    ("规上工业企业利润总额累计增长", "统计局"): "官方累计同比含可比口径调整，与两列累计金额直接相除可能不同",
    ("名义GDP同比", "统计局"): "由当季现价 GDP 计算",
    ("GDP隐含平减指数同比", "统计局"): "由名义与实际同比推算，受源数据四舍五入影响",
    ("居民人均可支配收入累计增长", "统计局"): "2026Q3 读数与官方实际增速一致",
    ("城镇居民人均可支配收入实际累计同比", "Choice"): "实际增速，城镇口径",
    ("制造业PMI新订单减库存", "统计局"): "新订单指数减产成品库存指数",
    ("基建投资累计同比（不含电力）", "统计局"): "止于 2025-12，与含电力口径不拼接",
    ("基建投资累计同比（含电力）", "统计局"): "始于 2026-02，与不含电力口径不拼接",
    ("设备工器具购置投资累计同比", "统计局"): "2026-11 取自发布稿补录；统计范围与制造业投资不同",
    ("政府预期目标地方专项债", "Choice"): "年度预算目标，非实际发行额",
    ("7天逆回购固定利率", "Wind"): "自 2026-11-02 起政策利率改为隔夜期限，两序列不拼接",
    ("隔夜逆回购固定利率", "人民银行"): "始于 2026-11-02；与 7 天期限不同，不拼接，切换不计作降息",
    ("7天逆回购中标量", "人民银行"): "仅含 2026-10-29、2026-10-30 两日",
    ("恒生指数收盘", "Choice"): f"{PRICE_ONLY}；无独立来源逐日核对",
    ("标普500收盘", "Choice"): f"{PRICE_ONLY}；12-15 收盘约在北京时间 12-16 清晨",
    ("上证指数收盘", "Choice"): PRICE_ONLY,
    ("创业板指收盘", "Choice"): PRICE_ONLY,
    ("中证全指收盘", "Choice"): PRICE_ONLY,
    ("沪深300收盘", "中证"): PRICE_ONLY,
    ("中证800收盘", "中证"): PRICE_ONLY,
    ("中证红利收盘", "中证"): PRICE_ONLY,
    ("科创50收盘", "中证"): PRICE_ONLY,
    ("同花顺全A(沪深)收盘", "同花顺"): PRICE_ONLY,
    ("同花顺全A(沪深京)收盘", "同花顺"): PRICE_ONLY,
    ("沪深300全收益收盘", "中证"): "全收益指数，含分红",
    ("沪深300全收益月末", "中证"): "全收益指数，含分红；不含未完月 2026-12",
    ("沪深300换手率", "Choice"): "2021-01-04 至 2023-10-18 源表为空，未计入",
    ("美元兑离岸人民币收盘", "Choice"): "2026-10-20 与 10-21 收盘相同；未说明收盘时点",
    ("美元指数收盘", "Choice"): "未说明收盘时点",
    ("韩国商品出口同比", "Wind"): "2026-06 至 2026-11 读数为 63.4%–100.3%，口径待核",
    ("美国城市消费者CPI未季调指数", "FRED"): "指数水平，未季调；缺 2025-10",
    ("美国非农就业人数季调水平", "FRED"): "季调人数水平，非当月新增",
    ("布伦特原油连续期货收盘", "Wind"): "与 Choice 换月日不同，不拼接",
    ("欧洲布伦特原油现货", "FRED"): "现货价格，与连续期货口径不同",
    ("沪铜主连收盘", "同花顺"): NO_ADJ + "；与 Wind 分列不拼接；另缺 5 个 2021–2022 年交易日，见最长断档",
    ("沪铜主连收盘", "Wind"): NO_ADJ + "；始于 2024 年，含 2026-12-11；与同花顺分列不拼接",
    ("沪铜主连成交量", "同花顺"): "另缺 5 个 2021–2022 年交易日，见最长断档",
    ("沪铜主连成交额", "同花顺"): "另缺 5 个 2021–2022 年交易日，见最长断档",
    ("沪金主连月末收盘", "新浪期货"): f"{NO_ADJ}；2026-12 截至 15 日",
    ("沪金主连月均收盘", "新浪期货"): f"{NO_ADJ}；2026-12 截至 15 日",
    ("沪金主连月末收盘同比", "新浪期货"): NO_ADJ,
    ("COMEX黄金连续期货收盘", "Choice"): "连续期货价格",
}


# 改写台账原有附注：去掉用途性描述，或改为与本序列对应的表述
LEDGER_NOTE_OVERRIDES = {
    ("韩国商品出口同比", "Wind"): "",
    ("国债收益率 2Y", "财政部"): "财政部曲线；中债来源无 2 年期",
    ("国债利差 10Y−2Y", "财政部"): "两端均取财政部曲线；财政部 10 年与中债 10 年仅在 2024-01-04 差 0.01 bp",
}


def notes(row, series):
    base = LEDGER_NOTE_OVERRIDES.get((row["指标"], row["来源"]), row["限制"]).rstrip("。")
    parts = [base] if base else []
    extra = EXTRA_NOTES.get((row["指标"], row["来源"]))
    if extra:
        parts.append(extra)
    if row["分类"] == "债券与利差" and row["指标"].startswith("中证"):
        parts.append("中证曲线，经 Wind 取得；AA 为企业债，AAA、AA+ 为中短票")
    if row["代码"] in REVISIONS:
        periods = REVISIONS[row["代码"]]
        parts.append(f"两次快照重叠期有 {len(periods)} 期数值不同（{'、'.join(periods)}），取 2026-12-15 快照")
    ghosts = [d for d in zero_volume_days(row) if d in series]
    if ghosts:
        parts.append(f"有效观测数含零成交休市日记录 {len(ghosts)} 条（{'、'.join(ghosts)}）")
    if row["代码"] == "AU0" and "2008-07-20" in series:
        parts.append("2008-07-20 为周日而有读数，未核实")
    seen = list(dict.fromkeys(p for p in parts if p))
    return "；".join(seen) or "台账未附限制"


# ---------------------------------------------------------------- 核对


def check_cutoff(keys, label):
    for key in keys:
        if re.fullmatch(r"\d{4}-\d{2}-\d{2}", key):
            ok = key <= CUTOFF
        elif re.fullmatch(r"\d{4}-\d{2}", key):
            ok = key <= CUTOFF[:7]
        elif re.fullmatch(r"\d{4}Q[1-4]", key):
            ok = key <= "2026Q3"
        else:
            ok = bool(re.fullmatch(r"\d{4}", key)) and key <= CUTOFF[:4]
        assert ok, f"{label} 期标越界或格式错误: {key}"


def check_ledger(row, series):
    """与台账的起止、观测数、样例值逐条核对。"""
    keys = list(series)
    label = f"{row['指标']}/{row['频率']}/{row['来源']}"
    assert keys, f"{label} 无数据"
    assert (keys[0], keys[-1]) == (row["起始"], row["截止"]), f"{label} 起止 {keys[0]}..{keys[-1]} 与台账不符"
    assert len(keys) == int(row["有效观测"]), f"{label} 观测 {len(keys)} 与台账 {row['有效观测']} 不符"
    sample, want = series[row["样例期"]], num(row["样例值"])
    assert sample == want, f"{label} 样例值 {sample} 与台账 {want} 不符"


def compare_dropped(dropped, kept):
    """打印剔除来源与保留来源的重叠差异，供复核；不影响输出。"""
    primary = {}
    for row, series in kept:
        primary.setdefault((row["指标"], row["频率"]), (row, series))
    print("\n剔除来源的重叠核对（剔除来源 vs 保留来源）")
    for row in dropped:
        hit = primary.get((row["指标"], row["频率"]))
        reason = DROPPED[(row["指标"], row["来源"])]
        if hit is None:
            print(f"  {row['指标']} / {row['来源']}: {reason}")
            continue
        old, new = load(row), hit[1]
        common = [p for p in old if p in new]
        diffs = [abs(old[p] - new[p]) for p in common]
        print(f"  {row['指标']} / {row['来源']} vs {hit[0]['来源']}: 重叠 {len(common)}，"
              f"不同 {sum(d != 0 for d in diffs)}，最大差 {fmt(max(diffs, default=Decimal(0)))}；{reason}")


def check_facts(kept):
    """metadata.md 与附注中写到的数字，逐项由数据验证。"""
    s = {(r["指标"], r["频率"], r["来源"]): v for r, v in kept}
    hi, wi = s["沪铜主连收盘", "日", "同花顺"], s["沪铜主连收盘", "日", "Wind"]
    both = set(hi) & set(wi)
    assert len(both) == 714 and all(hi[d] == wi[d] for d in both)
    assert sorted(set(wi) - set(hi)) == ["2026-12-11"]
    trading = set(s["沪深300收盘", "日", "中证"])
    main, extra = MISSING_DAYS[("沪铜", "同花顺")]
    lost = {d for d in trading if min(hi) < d < max(hi)} - set(hi)
    assert lost == set(main + extra), lost
    gold = s["沪金主连收盘", "日", "新浪期货"]
    assert trading - set(gold) == {"2019-04-22"}
    margin = s["两融交易额占A股交易额比重", "日", "Wind"]
    assert {d for d in trading if min(margin) < d < max(margin)} - set(margin) == {"2024-10-21"}
    bc, bw = s["布伦特原油连续期货收盘", "日", "Choice"], s["布伦特原油连续期货收盘", "日", "Wind"]
    both = set(bc) & set(bw)
    assert (len(both), sum(bc[d] != bw[d] for d in both)) == (95, 24)
    usd = 0
    for side in ("出口同比（美元）", "进口同比（美元）"):
        a, b = s[side, "月", "东方财富"], s[side, "月", "统计局"]
        usd += sum(a[p] != b[p] for p in set(a) & set(b))
    assert usd == 30, usd
    comex = list(s["COMEX黄金连续期货收盘", "日", "Choice"].values())
    assert sum(a == b for a, b in zip(comex, comex[1:])) == 19
    cnh = s["美元兑离岸人民币收盘", "日", "Choice"]
    assert cnh["2026-10-20"] == cnh["2026-10-21"]
    korea = list(s["韩国商品出口同比", "月", "Wind"].values())[-6:]
    assert (min(korea), max(korea), korea[-1]) == (Decimal("63.4"), Decimal("100.3"), Decimal("100.3"))
    omo7, omo1 = s["7天逆回购固定利率", "日", "Wind"], s["隔夜逆回购固定利率", "日", "人民银行"]
    assert (max(omo7), omo7["2026-10-30"]) == ("2026-10-30", Decimal("1.4"))
    assert min(omo1) == "2026-11-02" and set(omo1.values()) == {Decimal("1.25")}
    assert s["居民人均可支配收入累计增长", "季", "统计局"]["2026Q3"] == Decimal("4.4")
    assert s["城镇居民人均可支配收入实际累计同比", "季", "Choice"]["2026Q3"] == Decimal("3.6")
    assert "2025-10" not in s["美国城市消费者CPI未季调指数", "月", "FRED"]
    assert len(s["基建投资累计同比（Wind衍生）", "月", "Wind"]) == 4
    names = " ".join(k[0] for k in s)
    for absent in ("REIT", "PPIRM", "购进价格", "前瞻", "市净率", "恒生科技", "货币基金", "固定资产投资总额"):
        assert absent not in names, f"缺口清单写明缺失，但包内存在: {absent}"


def check_outputs(catalog, summary, hist_summary, long_rows):
    """重新读回写出的文件，查空值、期标、一致性。"""
    bad = {"nan", "none", "null", "inf", "-inf", "nat"}
    seen = Counter()
    for path in sorted((OUT / "series").glob("*.csv")):
        with open(path, encoding="utf-8", newline="") as f:
            for r in csv.DictReader(f):
                assert all(v and v.strip().lower() not in bad for v in r.values()), (path.name, r)
                num(r["数值"])
                check_cutoff([r["期标"]], path.name)
                seen[r["series_id"], path.name] += 1
    assert {p.name for p in (OUT / "series").glob("*.csv")} == {*CATEGORY_FILES.values(), PANEL_FILE}
    assert sum(seen.values()) == long_rows
    with open(OUT / "catalog.csv", encoding="utf-8", newline="") as f:
        cat = list(csv.DictReader(f))
    assert len(cat) == len(catalog) == len({r["series_id"] for r in cat})
    for r in cat:
        assert all(v and v.lower() not in bad for v in r.values()), r
        assert seen[r["series_id"], Path(r["明细文件"]).name] == int(r["有效观测数"]), r
    with open(OUT / "summary_panel.csv", encoding="utf-8", newline="") as f:
        panel = list(csv.DictReader(f))
    assert len(panel) == len(summary) == len(cat) - len(PANEL_NAMES)
    december = Counter()
    for r in panel:
        assert all(r[c] for c in list(r)[:13]), r
        assert r["截止日"] == r["最新期"], r
        cells = {m: r[m] for m in MONTHS if r[m]}
        assert not any(v.lower() in bad for v in cells.values()), r
        for v in cells.values():
            num(v)
        if "2026-12" in cells:
            december[r["频率"]] += 1
            assert r["频率"] in ("月", "年"), r
    with open(OUT / "historical_monthly_snapshots.csv", encoding="utf-8", newline="") as f:
        hpanel = list(csv.DictReader(f))
    assert len(hpanel) == len(hist_summary) == len(summary)
    for r in hpanel:
        assert all(r[c] for c in list(r)[:9]), r
        hcells = {m: r[m] for m in HIST_MONTHS if r[m]}
        assert not any(v.lower() in bad for v in hcells.values()), r
        for v in hcells.values():
            num(v)
    return december


# ---------------------------------------------------------------- 输出


def write_csv(path, header, rows):
    with open(path, "w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(header)
        writer.writerows(rows)


def panel_cells(freq, series, months=MONTHS):
    if freq == "月":
        by_month = series
    elif freq == "季":
        by_month = {f"{p[:4]}-{int(p[-1]) * 3:02d}": v for p, v in series.items()}
    elif freq == "年":
        by_month = {f"{p}-12": v for p, v in series.items()}
    else:  # 日、周：每月最后一个有效读数；2026-12 未完月留空
        by_month = {m: v for m, v in month_last(series).items() if m < CUTOFF[:7]}
    return [fmt(by_month[m]) if m in by_month else "" for m in months]


def main():
    ledger = read_csv("数据台账.csv")
    valid = [r for r in ledger if r["分类"] != "验证记录" and r["状态"] != "停更"]
    dropped = [r for r in valid if (r["指标"], r["来源"]) in DROPPED]
    rows = [r for r in valid if (r["指标"], r["来源"]) not in DROPPED]
    assert len(dropped) == len(DROPPED), "剔除清单与台账不是一一对应"
    order = list(CATEGORY_FILES)
    rows.sort(key=lambda r: order.index(r["分类"]))  # 稳定排序，类内保持台账顺序

    (OUT / "series").mkdir(parents=True, exist_ok=True)
    kept, catalog, summary, hist_summary = [], [], [], []
    long_by_file, panel_rows = defaultdict(list), []
    for i, row in enumerate(rows, 1):
        sid = f"S{i:03d}"
        is_panel = row["指标"] in PANEL_NAMES
        if is_panel:
            cells = load_panel(row)
            keys = sorted({k[0] for k in cells})
            cities = {k[1] for k in cells}
            assert len(cities) == 70 and len(cells) == 70 * len(keys) == int(row["有效观测"])
            assert (keys[0], keys[-1]) == (row["起始"], row["截止"])
            sample = cells[row["样例期"], row["样例城市"]]
            assert sample == num(row["样例值"]), row["指标"]
            count, file, note = len(cells), PANEL_FILE, notes(row, {}) + f"；70 城 × {len(keys)} 个月"
            panel_rows += [(sid, row["指标"], p, c, fmt(v), row["单位"], row["来源"]) for (p, c), v in cells.items()]
        else:
            series = load(row)
            check_ledger(row, series)
            kept.append((row, series))
            keys, count, file = list(series), len(series), CATEGORY_FILES[row["分类"]]
            note = notes(row, series)
            long_by_file[file] += [
                (sid, row["指标"], p, fmt(v), row["单位"], row["来源"]) for p, v in series.items()
            ]
        check_cutoff(keys, row["指标"])
        gap = longest_gap(row, keys)
        code = row["代码"] or f"无代码（源表列：{row['原始字段']}）"
        base = [sid, row["区域"], row["分类"], row["指标"], row["频率"], row["单位"], row["来源"]]
        catalog.append([*base, code, keys[0], keys[-1], count, gap, note, f"series/{file}"])
        if not is_panel:
            summary.append([*base, keys[0], keys[-1], count, gap, keys[-1], fmt(series[keys[-1]]),
                            *panel_cells(row["频率"], series, MONTHS)])
            hist_summary.append([*base, keys[0], keys[-1],
                                 *panel_cells(row["频率"], series, HIST_MONTHS)])

    check_facts(kept)

    long_header = ["series_id", "指标", "期标", "数值", "单位", "来源"]
    for file in CATEGORY_FILES.values():
        write_csv(OUT / "series" / file, long_header, long_by_file[file])
    write_csv(OUT / "series" / PANEL_FILE, [*long_header[:3], "城市", *long_header[3:]], panel_rows)
    write_csv(OUT / "catalog.csv", ["series_id", "区域", "分类", "指标", "频率", "单位", "来源", "代码", "起始期",
                                    "截止日", "有效观测数", "最长断档", "限制与口径", "明细文件"], catalog)
    write_csv(OUT / "summary_panel.csv", ["series_id", "区域", "分类", "指标", "频率", "单位", "来源", "起始期",
                                          "截止日", "有效观测数", "最长断档", "最新期", "最新值", *MONTHS], summary)
    write_csv(OUT / "historical_monthly_snapshots.csv",
              ["series_id", "区域", "分类", "指标", "频率", "单位", "来源", "起始期", "截止日", *HIST_MONTHS],
              hist_summary)
    long_rows = sum(map(len, long_by_file.values())) + len(panel_rows)
    (OUT / "metadata.md").write_text(
        METADATA.format(n_cat=len(catalog), n_sum=len(summary), n_obs=f"{long_rows:,}", cutoff=CUTOFF),
        encoding="utf-8")

    december = check_outputs(catalog, summary, hist_summary, long_rows)
    compare_dropped(dropped, kept)
    print(f"\n台账 {len(ledger)} 行；有效 {len(valid)}；剔除重复来源 {len(dropped)}；保留 {len(rows)}")
    print(f"catalog {len(catalog)} 行；summary_panel {len(summary)} 行；明细 {long_rows} 行")
    for file in CATEGORY_FILES.values():
        ids = {r[0] for r in long_by_file[file]}
        print(f"  {file}: {len(ids)} 条序列，{len(long_by_file[file])} 行")
    print(f"  {PANEL_FILE}: {len({r[0] for r in panel_rows})} 条序列，{len(panel_rows)} 行")
    latest = max(p for r, s in kept if r["频率"] in "日周" for p in s)
    print(f"频率分布 {dict(Counter(r['频率'] for r in rows))}；最晚日期 {latest}；2026-12 列有值 {dict(december)}")
    print("Choice 两次快照有修订:", {k: len(v) for k, v in REVISIONS.items()})
    print("核对全部通过")


METADATA = """\
# 宏观与市场数据包说明

本文件只写定义、口径和缺失项，不含分析判断。

## 一、概览与信息截止日

- 信息截止日为 `{cutoff}`。所有观测的日期或所属期均不晚于该日。
- 数据取自仓库存档，由 `build_datapack.py` 离线生成。存档为历史快照版本，未建立逐期历史首发值与完整修订版次库。
- 10 条 Choice 日线于 2026-12-23 取数，读数截至 `2026-12-15`：上证指数、创业板指、恒生指数、标普500、美元兑离岸人民币、美元指数、VIX、美元兑人民币中间价、布伦特原油连续、COMEX 黄金连续。包内没有 `2026-12-16` 之后的数据。

| 文件 | 内容 |
|---|---|
| `catalog.csv` | {n_cat} 条序列的目录，含代码、起止、观测数、断档、限制与明细文件位置 |
| `summary_panel.csv` | {n_sum} 条序列的近期宽表，`2024-01` 至 `2026-12` 每月一列；不含 70 城分城市明细 |
| `historical_monthly_snapshots.csv` | {n_sum} 条序列的早期宽表，`2016-01` 至 `2023-12` 每月一列（填法与 `summary_panel.csv` 相同，供快速查阅 2024 年以前历史原值） |
| `series/01`–`10` | 按分类存放的完整历史（含全部日度明细与 2016 年以前数据），长表格式 |
| `series/11_housing_70cities_panel.csv` | 70 城二手住宅价格环比、同比的分城市明细 |

明细合计 {n_obs} 行。

### 宽表的填法

- 只填原始观测，不含分位数、盈亏平衡或新增的衍生利差。源表已有的利差和相关系数照录。
- 月频：填入所属月。1–2 月合并发布的序列，`YYYY-01` 留空。
- 季频：Q1 至 Q4 分别填入 `03`、`06`、`09`、`12` 月列。年频填入 `12` 月列。
- 日频、周频：填入当月最后一个有效读数。`2026-12` 未完月，留空，最近读数见 `最新期` 和 `最新值`。
- `2026-12` 列有值的只有三类：中央国债月度表 9 条（至 12 月 15 日）、沪金主连月末与月均收盘 2 条（至 12 月 15 日）、2026 年地方专项债预期目标（年频）。

### 两个字段的定义

- `截止日`：该序列最后一个有效观测的日期或所属期，按原频率精度填写。
- `最长断档`：在 `起始期` 至 `截止日` 的完整历史上计算，不按月末抽样计算。月、季、年频为连续缺失的期数；日、周频为相邻两次有效观测之间的最大自然日数，包含周末和节假日。春节等长假会使中国市场日频序列的间隔达到 10 天以上。
- 日频序列另列已核对的非节假日缺失日，未逐一按各市场交易日历核对。

## 二、统计口径与断点

### 累计与合并发布

- 统计局与财政部多数月度累计和当月序列 1–2 月合并发布，无独立 1 月值。工业增加值和社会消费品零售总额的当月同比，1 月、2 月均无单独读数。
- 累计同比不能直接相减推算单月同比。同口径累计金额可差分得到单月值。
- 工业利润官方累计同比含可比口径调整，与累计金额直接相除的结果可能不同。

### 快照合并

- 12 条 Choice 月频序列由两次快照合并，重叠期以 2026-12-15 快照为准。人民币计价出口、进口同比与城镇调查失业率在重叠期分别有 2、5、7 期数值不同，期标见 `catalog.csv`。

### 政策利率

- 截至 `2026-10-30`，为 7 天逆回购固定利率（`1.40%`）配对 `DR007`。自 `2026-11-02` 起，为隔夜逆回购固定利率（`1.25%`）配对 `DR001`，`DR007` 保留作跨期观察。
- 期限切换不计作降息，两条原序列不拼接。`资金利率减同期限政策利率` 在切换日前后所用期限不同。
- 人民银行来源的逆回购序列只含固定利率操作日，7 天期中标量仅有 `2026-10-29`、`2026-10-30` 两日。`2026-11-13` 另有 3,000 亿元 7 天期逆回购，未公告单一利率，未纳入。
- Wind 来源的 7 天逆回购固定利率在部分工作日无读数，未填补。

### 固定资产投资

- 基建投资 `2025` 年及以前为不含电力口径，止于 `2025-12`；`2026` 年起为含电力的现行口径，始于 `2026-02`。两口径分列，不拼接。
- 另有 Wind 衍生基建序列，仅 4 期，未确认可替代统计局口径。
- 制造业投资与设备工器具购置投资的统计范围不同。

### 财政与政府债

- 财政收支、土地出让收入与地方债发行截至 `2026-10`。
- 地方新增债、专项债与再融资债为发行额，未扣还本。
- 一般公共预算与政府性基金两本账之间存在调拨。土地出让收入已包含在政府性基金预算收入中。
- 中央国债月度表按公告月汇总，非全口径。`2026-12` 仅统计至 12 月 15 日，为未完月。
- 中央国债年度表只有 2024、2025 两年，发行减还本为年度流量差。

### 社融与信贷

- 社融中的人民币贷款、信贷收支表的贷款余额、Wind 新增人民币贷款分项流量，是三种不同统计口径。
- `M1` 涉及口径调整。

### 居民收入与消费

- 全国居民人均可支配收入累计增长（`2026Q3` 为 `4.4%`）与城镇居民人均可支配收入实际累计同比（`2026Q3` 为 `3.6%`）为实际增速口径，前者历年口径待核。
- 社会消费品零售总额为名义金额增速。
- 青年失业率为 16—24 岁、不含在校生的新口径，始于 `2023-12`，截至 `2026-10`。

### 美元计价进出口

- 东方财富（至 `2026-11`）与统计局（至 `2026-10`）的出口、进口同比重叠期合计 44 个读数，其中 30 个不同，原因未定，分列未拼接。

### 房价与销售

- 70 城环比、同比中位数按各城等权计算，不是全国指数，未按交易量加权。
- 全国新建商品住宅均价由累计销售额除以累计销售面积得到，受成交结构影响，不是单月或同质价格。

### 债券与信用利差

- 中债与中证的收益率及信用利差分列，不拼接。中证曲线经 Wind 取得。
- `AAA`、`AA+` 曲线为中短票，`AA` 曲线为企业债，券种不同。
- 中证 AA+ 中短票始于 `2024-01-02`，其余中证曲线始于 `2021-12-15`。
- 中债新综合财富总值为月末序列，截至 `2026-11`；指数按名称匹配，代码待独立核验。股债收益相关性由该序列与沪深300全收益的月收益计算。
- 中债曲线、同业存单与 DR 利率在周末调休工作日也有读数。

### 股票指数与估值

- 仅沪深300有含分红的全收益指数（`H00300`）。中证800、中证红利、科创50、上证指数、创业板指、中证全指、同花顺全A、恒生指数、标普500 均为不含分红的价格指数。
- 中证红利与科创50日线采用中证来源，截至 `2026-12-15`。
- `H00300`、中证800、中证红利在 `2018-06-18` 存在休市日零成交记录。明细中保留该行，计算断档时不计为交易观测。
- Choice 日度市盈率与股息率（沪深300、中证800、中证全指）为 `TTM` 口径。指数点位加权与市盈率样本篮子口径未必一致。
- Wind 月度市盈率与股息率（沪深300、中证800、中证红利、科创50，截至 `2026-11`）算法未确认，不能直接当作 TTM 或前瞻口径跨源比较。
- 沪深300换手率始于 `2023-10-19`，此前源表为空。上证A股换手率只含上交所。
- 同花顺成交额单位为元；Wind 上交所、深交所股票成交额单位为亿元，含非 A 股。
- 两融交易额占比由新闻整理，截至 `2026-12-14`，缺 `2024-10-21`。

### 商品、黄金

- 国内黄金主用新浪期货沪金主连（`AU0`）。沪金（`AU0`）与沪铜主连均为未复权主力连续价格，换月价格跳变不是实际持仓收益。
- 沪金月度表的 `2026-12` 为截至 15 日的未完月。`Au99.99` 为现货对照。
- `AU0` 日线缺 `2019-04-22`；`2015-09-03`、`2015-10-01`、`2017-01-02` 为零成交休市日记录；`2008-07-20` 为周日而有读数，未核实。
- 沪铜主连同花顺序列始于 2015 年，缺 `2026-12-11`，另缺 `2021-09-14`、`2021-09-15`、`2021-09-27`、`2021-10-22`、`2022-03-11`（对照沪深300交易日）。Wind 序列始于 2024 年，含 `2026-12-11`。两者重合 714 日收盘相同，分列未拼接。
- 布伦特原油连续期货 Choice 与 Wind 换月日存在差异，重叠 95 日中 24 日不同，分列未拼接。FRED 欧洲布伦特为现货价格，截至 `2026-12-08`。
- COMEX 黄金连续有 19 个交易日收盘与前一日完全相同，疑似沿用前值。
- VIX、美元兑人民币中间价、布伦特原油连续（Choice）、COMEX 黄金连续均始于 `2024-01-02`，此前年份未取到。

### 外汇与海外

- 离岸人民币 `2026-10-20` 与 `2026-10-21` 收盘相同。Choice 未说明外汇收盘时点。
- 美国城市消费者 CPI 为未季调指数水平，缺 `2025-10`。
- 美国非农就业为季调人数水平，单位千人，不是当月新增。
- 韩国商品出口同比 `2026-11` 读数为 `100.3%`，`2026-06` 至 `2026-11` 读数在 63%–100% 之间，口径待核。

## 三、已知数据缺口

- **港股**：有价格指数（恒生指数收盘），无市盈率、市净率、股息率等估值序列，也无全收益指数；无恒生科技、恒生国企及 AH 溢价序列。
- **REITs**：完全没有数据，无价格、全收益或分派率序列。
- **现金类**：无货币基金收益指数或回购可投资收益指数。
- **债券类**：无分期限国债财富指数，也无分评级、分期限信用债财富指数；无 AA- 及以下低等级、城投债与产业债细分利差；无国开债收益率；无 2026 年中央国债全口径净融资。
- **A 股**：除沪深300外，中证800、中证红利、科创50、创业板指、中证全指等均无全收益指数；无市净率（PB）或 ROE；上证指数、创业板指无估值序列；无分行业、消费及小盘等细分指数；无 A 股全市场精确换手率。
- **美股**：标普500无估值序列和全收益指数。
- **大宗商品**：无黑色系单品（如螺纹钢、铁矿石、焦煤）及南华黑色、能化、农产品分项指数；商品与黄金期货均无展期复权总回报指数。
- **外汇类**：无远期掉期点、隐含汇兑收益及银行代客结售汇、跨境资金流动序列。
- **贸易与价格**：无出口分商品与分国别、进口单价与数量、工业生产者购进价格（PPIRM）、PPI 生产资料与生活资料拆分。
- **工业企业**：无规上工业企业营业收入、产成品存货、应收账款。
- **投资与地产**：无固定资产投资总额；无新开工、竣工、待售面积、房企到位资金；无 70 城新建商品住宅价格；无租金序列。
- **信贷价格**：无新发放贷款加权平均实际利率与个人住房贷款利率。
- **财政**：无 `2026-11` 财政收支，无专项债实际支出或实物工作量。
- **海外**：无 FOMC 联邦基金目标利率区间，无海外信用利差。
- **预期与前瞻口径**：无机构一致预期与前瞻估值/盈利数据。
"""

if __name__ == "__main__":
    main()
