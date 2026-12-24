"""五类资产定价表：只读台账登记的证据文件，算区间涨跌、估值分位和 12 个月盈亏平衡点。"""
import csv
import re
from bisect import bisect_right
from calendar import monthrange
from datetime import date
from functools import cache
from statistics import stdev

from macrolab import REPO

LEDGER = REPO / "experiments/cross/2026-12-15-source-check/reports/数据台账.csv"
ASOF = "2026-12-15"
used = {LEDGER}


@cache
def ledger():
    with LEDGER.open(encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


@cache
def load(name, source=None, freq="日"):
    """{日期: 值}。默认取台账首选来源，也可点名来源。"""
    row, = [r for r in ledger() if r["指标"] == name and r["频率"] == freq
            and (r["来源"] == source if source else r["来源排序"] == "1")]
    codes = {c.strip() for c in row["代码"].split("|")} - {""}
    out = {}
    for path in row["证据路径"].split(" | "):
        used.add(REPO / path)
        with (REPO / path).open(encoding="utf-8-sig") as f:
            for r in csv.DictReader(f):
                code = next((r[k] for k in ("代码", "指数代码", "返回代码") if k in r), None)
                if codes and code is not None and code not in codes:
                    continue
                day = next(r[k] for k in ("日期", "期标", "月份") if k in r).replace("/", "-")
                if re.fullmatch(r"\d{8}", day):
                    day = f"{day[:4]}-{day[4:6]}-{day[6:]}"
                col = next(k for k in (row["原始字段"], "值", "原始值") if k in r)
                if r[col] not in ("", ".") and day[:len(ASOF)] <= ASOF:
                    out[day] = float(r[col])
    assert out and max(out) == row["截止"], (name, max(out), row["截止"])
    return dict(sorted(out.items()))


def asof(s, day, stale=15):
    """不晚于 day 的最近一个值；超过 15 天没有数据就报错。"""
    days = list(s)
    i = bisect_right(days, day) - 1
    assert i >= 0 and (date.fromisoformat(day) - date.fromisoformat(days[i])).days <= stale, (day, days[max(i, 0)])
    return s[days[i]]


def back(months, day=ASOF):
    y, m = divmod(int(day[:4]) * 12 + int(day[5:7]) - 1 - months, 12)
    return f"{y}-{m + 1:02d}-{min(int(day[8:]), monthrange(y, m + 1)[1]):02d}"


def times(a, b):
    """两条序列相乘，b 取不晚于当日的最近值。"""
    out, days, i = {}, list(b), -1
    for d, v in a.items():
        while i + 1 < len(days) and days[i + 1] <= d:
            i += 1
        if i >= 0:
            assert (date.fromisoformat(d) - date.fromisoformat(days[i])).days <= 15, d
            out[d] = v * b[days[i]]
    return out


# ---------- 债券：按收益率曲线重估一只平价买入的债券 ----------
TERMS = {1: "1Y", 3: "3Y", 5: "5Y", 7: "7Y", 10: "10Y", 30: "30Y"}
AAA = "中债3年AAA中短票收益率"


def curve(day):
    return {t: asof(load(f"国债收益率 {k}", "中债"), day) for t, k in TERMS.items()}


def interp(c, t):
    ks = sorted(c)
    if t <= ks[0]:
        return c[ks[0]]
    hi = next(k for k in ks if k >= t)
    lo = max(k for k in ks if k < t)
    return c[lo] + (c[hi] - c[lo]) * (t - lo) / (hi - lo)


def dirty(coupon, y, term, f):
    """剩余 term 年、每年付息 f 次的全价，coupon 和 y 为百分数。"""
    n = int(term * f + 1 - 1e-9)
    ts = [term - k / f for k in range(n)]
    v = 1 + y / 100 / f
    return sum(coupon / f * v ** (-f * t) for t in ts) + 100 * v ** (-f * term)


def hold(coupon, end_yield, term, h, f):
    """平价买入、持有 h 年的收益率（%），票息不再投资。"""
    paid = int(h * f + 1e-9) * coupon / f
    return dirty(coupon, end_yield, term - h, f) + paid - 100


def bond(term, start, end, credit=False):
    """从 start 持有到 end 的估算收益；国债期末按剩余期限在曲线上插值。

    3 年国债是 AAA 的基准；AAA 缺短端曲线算不了骑乘，所以两边都用 3 年点，差额只反映利差。"""
    h = (date.fromisoformat(end) - date.fromisoformat(start)).days / 365
    f = 2 if term >= 10 else 1
    if credit:
        return hold(asof(load(AAA), start), asof(load(AAA), end), term, h, f)
    return hold(curve(start)[term], curve(end)[3] if term == 3 else interp(curve(end), term - h), term, h, f)


def cash(start, end):
    h = (date.fromisoformat(end) - date.fromisoformat(start)).days / 365
    return curve(start)[1] * h


def solve(fn, lo=-500.0, hi=500.0):
    """fn 随 bp 单调下降，求零点。"""
    assert fn(lo) > 0 > fn(hi)
    for _ in range(80):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if fn(mid) > 0 else (lo, mid)
    return lo


def breakevens(day=ASOF):
    c, a = curve(day), asof(load(AAA), day)
    y1, y3, y10, y30 = c[1], c[3], c[10], c[30]
    r10 = lambda x, roll: hold(y10, (interp(c, 9) if roll else y10) + x / 100, 10, 1, 2)
    r30 = lambda x, roll: hold(y30, (interp(c, 29) if roll else y30) + x / 100, 30, 1, 2)
    r3 = lambda x: hold(y3, y3 + x / 100, 3, 1, 1)
    rc = lambda x: hold(a, a + x / 100, 3, 1, 1)
    return {
        "10Y对现金": [solve(lambda x: r10(x, k) - y1) for k in (0, 1)],
        "30Y对10Y_平行上移": [solve(lambda x: r30(x, k) - r10(x, k)) for k in (0, 1)],
        "30Y对10Y_仅30Y上行": [solve(lambda x: r30(x, k) - r10(0, k)) for k in (0, 1)],
        "AAA对3Y国债_利差走阔": [solve(lambda x: rc(x) - r3(0)), None],
        "AAA对现金_收益率上行": [solve(lambda x: rc(x) - y1), None],
        "静态收益": {"10Y": [r10(0, 0), r10(0, 1)], "30Y": [r30(0, 0), r30(0, 1)], "AAA": [rc(0), None], "3Y国债": [r3(0), None], "现金": [y1, None]},
    }


# ---------- 价格类 ----------
@cache
def prices():
    usd = load("美元兑人民币在岸即期")
    return {
        "沪深300全收益": load("沪深300全收益收盘"), "沪深300价格": load("沪深300收盘", "中证"),
        "中证红利全收益": load("中证红利全收益收盘"), "科创50全收益": load("科创50全收益收盘"),
        "恒生（折人民币）": times(load("恒生指数收盘"), usd),  # 港元按盯住美元处理
        "沪金主连": load("沪金主连收盘"), "布伦特（折人民币）": times(load("布伦特原油连续期货收盘"), usd),
        "沪铜主连": load("沪铜主连收盘")}


def ret(s, a, b):
    return (asof(s, b) / asof(s, a) - 1) * 100


# (结论, 代表, 基准, 层级)
PAIRS = [("持有长期国债", "10年国债", "现金", "主"), ("再拉长期限", "30年国债", "10年国债", "类内"),
         ("信用利差补偿", "3年AAA中短票", "3年国债", "主"), ("A股整体", "沪深300全收益", "现金", "主"),
         ("红利", "中证红利全收益", "沪深300全收益", "类内"), ("科技成长", "科创50全收益", "沪深300全收益", "类内"),
         ("港股", "恒生（折人民币）", "沪深300价格", "类内"), ("黄金", "沪金主连", "现金", "主"),
         ("原油", "布伦特（折人民币）", "现金", "主"), ("铜", "沪铜主连", "现金", "主")]


def any_ret(name, a, b):
    if name == "现金":
        return cash(a, b)
    if name == "3年AAA中短票":
        return bond(3, a, b, credit=True)
    if m := re.fullmatch(r"(\d+)年国债", name):
        return bond(int(m[1]), a, b)
    return ret(prices()[name], a, b)


WINDOWS = {"1个月": back(1), "3个月": back(3), "6个月": back(6), "今年以来": "2025-12-31", "12个月": back(12)}


def month_ends(n, last="2026-11"):
    y, m = map(int, last.split("-"))
    out = []
    for i in range(n, -1, -1):
        yy, mm = divmod(y * 12 + m - 1 - i, 12)
        out.append(f"{yy}-{mm + 1:02d}-{monthrange(yy, mm + 1)[1]}")
    return out


def rel_vol(asset, bench):
    e = month_ends(24)
    return stdev(any_ret(asset, a, b) - any_ret(bench, a, b) for a, b in zip(e, e[1:])) * 12 ** 0.5


def pct_rank(s, start):
    """当前值在 start 以来样本中的百分位：不高于当前值的观测占比。"""
    v = [x for d, x in s.items() if d >= start]
    return 100 * sum(x <= v[-1] for x in v) / len(v), len(v)


def yield_vol(s):
    e = month_ends(24)
    return stdev((asof(s, b) - asof(s, a)) * 100 for a, b in zip(e, e[1:])) * 12 ** 0.5
