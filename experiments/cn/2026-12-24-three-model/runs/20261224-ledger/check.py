"""独立核对：不用 pricing.py 和台账，直接读来源 CSV，债券改用年金公式和数值久期。"""
import csv
import re
from datetime import date, timedelta
from pathlib import Path
from statistics import stdev

here = Path(__file__).resolve().parent
src = here.parents[3] / "cross/2026-12-15-source-check/reports"
own = here.parents[1] / "reports"
END = "2026-12-15"


def rd(f, day, val, **kw):
    out = {}
    for r in csv.DictReader((src / f).open(encoding="utf-8-sig")):
        if all(r[k] == v for k, v in kw.items()) and r[val]:
            d = re.sub(r"\D", "", r[day])
            out["-".join(x for x in (d[:4], d[4:6], d[6:]) if x)] = float(r[val])
    return out


def at(s, d):
    x = date.fromisoformat(d)
    while x.isoformat() not in s:
        x -= timedelta(1)
    return s[x.isoformat()]


cb = {k: rd("补充-market.中债.csv", "日期", k + "%") for k in ("1Y", "3Y", "7Y", "10Y", "30Y", "AAA中短票3Y")}
csi = lambda c: rd("补充-market.中证.csv", "日期", "收盘", 指数代码=c)
tr = lambda c: rd("补充-gap2.全收益.csv", "日期", "收盘", 代码=c)
spot = rd("补充-market.Wind.csv", "期标", "值", 代码="M0067855")
fx = lambda s: {d: v * at(spot, d) for d, v in s.items() if d >= "2024-01-02"}
S = {"沪深300全收益": csi("H00300"), "沪深300价格": csi("000300"), "中证红利全收益": tr("H00922"), "科创50全收益": tr("000688CNY01"),
     "恒生（折人民币）": fx(rd("补充-choice.行情.csv", "日期", "收盘", 代码="HSI.HI")),
     "布伦特（折人民币）": fx(rd("补充-choice.EDB.csv", "日期", "数值", 代码="EMM01588169")),
     "沪金主连": rd("追补-gap.黄金主连.csv", "日期", "收盘元每克"), "沪铜主连": rd("补充-hithink.行情.csv", "日期", "收盘", 代码="CUZL.SHF")}


def pv(c, y, T, f):
    """先算下一付息日的净现值（年金公式），再折回今天。"""
    n = -int(-(T * f) // 1)
    i, w = y / 100 / f, T * f - (n - 1)
    ann = (1 - (1 + i) ** -(n - 1)) / i
    return (c / f * (1 + ann) + 100 * (1 + i) ** -(n - 1)) / (1 + i) ** w


def hpr(c, y, T, h, f):
    return pv(c, y, T - h, f) + int(h * f + 1e-9) * c / f - 100


def roll(d, T):
    a, b = (("7Y", 7), ("10Y", 10)) if T <= 10 else (("10Y", 10), ("30Y", 30))
    ya, yb = at(cb[a[0]], d), at(cb[b[0]], d)
    return ya + (yb - ya) * (T - a[1]) / (b[1] - a[1])


def r(n, a, b):
    h = (date.fromisoformat(b) - date.fromisoformat(a)).days / 365
    if n == "现金":
        return at(cb["1Y"], a) * h
    if n in ("3年国债", "3年AAA中短票"):
        k = "3Y" if "国债" in n else "AAA中短票3Y"
        return hpr(at(cb[k], a), at(cb[k], b), 3, h, 1)
    if "国债" in n:
        T = int(n[:2])
        return hpr(at(cb[f"{T}Y"], a), roll(b, T - h), T, h, 2)
    return (at(S[n], b) / at(S[n], a) - 1) * 100


got = {(x["表"], x["项目"], x["指标"]): (float(x["数值"]), x["日期或区间"]) for x in csv.DictReader((own / "资产定价表-台账.csv").open(encoding="utf-8"))}
bands = list(csv.DictReader((own / "评分界线-台账.csv").open(encoding="utf-8")))
n = worst = 0


def cmp(key, mine, tol=1e-4):
    global n, worst
    d = abs(got[key][0] - mine)
    n, worst = n + 1, max(worst, d)
    assert d <= tol, (key, got[key], mine)


pair = {b["判断"]: (b["代表"], b["基准"]) for b in bands}
for (t, item, f), (v, span) in got.items():
    if t in ("区间收益", "相对收益"):
        a = span.split("→")[0]
        cmp((t, item, f), r(item, a, END) if t == "区间收益" else r(pair[item][0], a, END) - r(pair[item][1], a, END))

y = {k: v[END] for k, v in cb.items()}
# 盈亏平衡：把定价表给出的 bp 代回去，两边收益应相等
q = lambda k, f="不计骑乘": got["盈亏平衡", k, f][0] / 100
ten = lambda x, e: hpr(y["10Y"], e + x, 10, 1, 2)
thirty = lambda x, e: hpr(y["30Y"], e + x, 30, 1, 2)
three = lambda x: hpr(y["AAA中短票3Y"], y["AAA中短票3Y"] + x, 3, 1, 1)
for f, e10, e30 in (("不计骑乘", y["10Y"], y["30Y"]), ("计骑乘", roll(END, 9), roll(END, 29))):
    for left, right in ((ten(q("10Y对现金", f), e10), y["1Y"]),
                        (thirty(q("30Y对10Y_平行上移", f), e30), ten(q("30Y对10Y_平行上移", f), e10)),
                        (thirty(q("30Y对10Y_仅30Y上行", f), e30), ten(0, e10))):
        assert abs(left - right) < 1e-4, (f, left, right)
        n += 1
assert abs(three(q("AAA对3Y国债_利差走阔")) - y["3Y"]) < 1e-4 and abs(three(q("AAA对现金_收益率上行")) - y["1Y"]) < 1e-4

# 水平与分位
rank = lambda s, a: 100 * sum(v <= s[max(s)] for d, v in s.items() if d >= a) / sum(d >= a for d in s)
hs = lambda c: {d: v for d, v in rd("追补-gap.指数.csv", "日期", c, 代码="000300.SH").items() if d <= END}
val = lambda name, c: rd("补充-market.估值.csv", "月份", c, 名称=name)
for item, s, a in (("10 年国债", cb["10Y"], "2016"), ("3 年 AAA 利差", {d: round((v - cb["3Y"][d]) * 100, 6) for d, v in cb["AAA中短票3Y"].items()}, "2016"),
                   ("沪深300 市盈率 TTM", hs("PE_TTM"), "2021"), ("沪深300 股息率 TTM", hs("股息率TTM%"), "2021"),
                   ("中证红利 市盈率（待核）", val("中证红利", "市盈率(倍)"), "2021"), ("科创50 股息率（待核）", val("科创50", "股息率%"), "2021"),
                   ("沪金主连", S["沪金主连"], "2016"), ("沪铜主连", S["沪铜主连"], "2016"), ("布伦特期货（折人民币）", S["布伦特（折人民币）"], "2016")):
    cmp(("水平与分位", item, "当前值"), s[max(s)])
    cmp(("水平与分位", item, "长样本分位"), rank(s, a), 0.05)

# 评分界线
me = [f"{2024 + (10 + i) // 12}-{(10 + i) % 12 + 1:02d}" for i in range(25)]
last = [(date(int(m[:4]) + int(m[5:]) // 12, int(m[5:]) % 12 + 1, 1) - timedelta(1)).isoformat() for m in me]
for b in bands:
    v = stdev(r(b["代表"], p, e) - r(b["基准"], p, e) for p, e in zip(last, last[1:])) * 12 ** 0.5
    assert abs(v - float(b["相对收益年化波动率_%"])) < 0.006 and abs(0.2 * v - float(b["看平界线_±百分点"])) < 0.006, (b, v)
print(f"通过：{n} 项收益、盈亏平衡和分位，{len(bands)} 条评分界线；最大差 {worst:.6f}")
