"""离线比较：布伦特连续折人民币 与 上海原油主连。读各取数运行的 raw，结果写 raw 之外的 reports/*.csv 与 out/result.json。"""
import csv
import json
import re
import sys
from pathlib import Path
from statistics import correlation, mean, stdev

from macrolab import REPO

sys.dont_write_bytecode = True
here = Path(__file__).resolve().parent
runs, reports = here.parent, here.parents[1] / "reports"
sys.path.insert(0, str(REPO / "experiments/cn/2026-12-24-three-model/runs/20261224-ledger"))
from pricing import asof, cash, load, month_ends  # noqa: E402  口径与长期风险收益表一致

iso = lambda t: "-".join(p.zfill(2) for p in t.replace("-", "/").split("/"))
LAST = "2026-11"
fx = load("美元兑人民币纽约午间参考汇率")
quote = json.loads((runs / "20261224-choice/raw/choice.json").read_bytes())["csd"]


def cont(code):
    f = quote[code]["full"]
    rows = (dict(zip(f["indicators"], v)) for v in zip(*f["data"][code]))
    return {iso(t): r for t, r in zip(f["dates"], rows) if r["CLOSE"] is not None}


def contracts(kind):
    d = json.loads((runs / f"20261224-choice-2/raw/{kind}.json").read_bytes())["contracts"]
    return {c: {iso(r[0]): dict(zip(x["indicators"], r[1:])) for r in x["rows"]} for c, x in d.items() if x["rows"]}


def held(chain, legs, start):
    """每日收益取前一日收盘所持合约自己的涨跌，当日收盘换到新主力。返回 (净值, 换月明细)。"""
    days = [t for t in sorted(chain) if t >= start]
    main = {}
    for t in days:  # 主力字段偶有空值，沿用前一日
        main[t] = (chain[t]["MAINFORCE"] or main[max(main)]).upper()
    # 布伦特有 22 个主力合约日缺逐合约价（主要在 2021 年 2–3 月、9 月），当日连续价就是主力合约价，直接采用。
    price = lambda leg, t: chain[t]["CLOSE"] if main[t] == leg else legs[leg][t]["CLOSE"]
    level, out, rolls = 1.0, {days[0]: 1.0}, []
    for a, b in zip(days, days[1:]):
        level *= price(main[a], b) / price(main[a], a)
        out[b] = level
        if main[a] != main[b]:
            old, new = price(main[a], b), price(main[b], b)
            rolls.append([b, main[a], main[b], old, new, (new / old - 1) * 100])
    return out, rolls


brent, sc = cont("B00Y.ICE"), cont("SCM.INE")
BL, SL = contracts("brent"), contracts("sc")
cny = lambda s: {t: v * asof(fx, t) for t, v in s.items()}
close = lambda s: {t: r["CLOSE"] for t, r in s.items()}
bh, brolls = held(brent, BL, "2019-06-17")
sh, srolls = held(sc, SL, "2018-03-26")
P = {"布伦特连续": cny(close(brent)), "上海原油主连": close(sc), "布伦特换月调整": cny(bh), "上海原油换月调整": sh}
ends = month_ends(130, LAST)
M = {n: {b[:7]: (asof(s, b) / asof(s, a) - 1) * 100 for a, b in zip(ends, ends[1:]) if min(s) <= a} for n, s in P.items()}
M["现金"] = {b[:7]: cash(a, b) for a, b in zip(ends, ends[1:])}
allm = [e[:7] for e in ends[1:]]


def cagr(v):
    x = 1.0
    for r in v:
        x *= 1 + r / 100
    return (x ** (12 / len(v)) - 1) * 100


def dd(s, a, b):
    top, worst = (0, ""), (0, "", "")
    for t in sorted(s):
        if a <= t <= b:
            top = max(top, (s[t], t))
            worst = min(worst, ((s[t] / top[0] - 1) * 100, top[1], t))
    return worst


SINCE = [m for m in allm if m >= "2018-04"]
HELD = [m for m in allm if m >= "2019-07"]
W = {"3年": allm[-36:], "5年": allm[-60:], "2016–2021": allm[:-60], "2018-04起": SINCE, "2019-07起": HELD}
risk = {}
for n in P:
    for w, ms in W.items():
        if ms[0] in M[n]:
            v = [M[n][m] for m in ms]
            e = [M[n][m] - M["现金"][m] for m in ms]
            a = ends[ends.index(next(x for x in ends if x[:7] == ms[0])) - 1]
            risk[f"{n}|{w}"] = dict(ret=cagr(v), vol=stdev(v) * 12 ** .5, sharpe=mean(e) * 12 ** .5 / stdev(e), dd=dd(P[n], a, ends[-1] if ms[-1] == LAST else max(x for x in ends if x[:7] == ms[-1])))
A, B = "上海原油主连", "布伦特连续"
corr = {}
for x, y, tag in ((A, B, "连续"), ("上海原油换月调整", "布伦特换月调整", "换月调整")):
    for w, ms in W.items():
        if ms[0] in M[x] and ms[0] in M[y]:
            corr[f"{tag}|{w}"] = correlation([M[x][m] for m in ms], [M[y][m] for m in ms])
for y in range(2018, 2027):
    ms = [m for m in SINCE if m[:4] == str(y)]
    corr[f"连续|{y}"] = correlation([M[A][m] for m in ms], [M[B][m] for m in ms])
roll12 = {SINCE[i]: correlation([M[A][m] for m in SINCE[i - 11:i + 1]], [M[B][m] for m in SINCE[i - 11:i + 1]]) for i in range(11, len(SINCE))}
END = "2026-12-15"
year = {}
for y in range(2016, 2027):
    a, b = f"{y - 1}-12-31", min(END, f"{y}-12-31")
    year[y] = {n: (asof(s, b) / asof(s, a) - 1) * 100 for n, s in P.items() if min(s) <= a}
# 12 个月滚动：方向与相对现金的胜负是否一致
flip = []
for i in range(11, len(SINCE)):
    ms = SINCE[i - 11:i + 1]
    r = {n: (1 + cagr([M[n][m] for m in ms]) / 100 - 1) * 100 for n in (A, B, "现金")}
    flip.append([ms[-1], r[A], r[B], r["现金"], (r[A] > r["现金"]) != (r[B] > r["现金"])])
# 价差：上海主连减布伦特连续（元/桶），及比值
common = [t for t in sorted(P[A]) if t in brent]
prem = {t: (P[A][t] / P[B][t] - 1) * 100 for t in common}
mdiff = {m: M[A][m] - M[B][m] for m in SINCE}
res = dict(risk=risk, corr=corr, roll12_min=min((v, k) for k, v in roll12.items()), roll12_last=roll12[LAST], year=year,
           flips=[f for f in flip if f[4]], n12=len(flip), max12=max(flip, key=lambda f: abs(f[1] - f[2])),
           absdiff12=mean(abs(f[1] - f[2]) for f in flip),
           prem=dict(mean=mean(prem.values()), max=max((v, k) for k, v in prem.items()), min=min((v, k) for k, v in prem.items()), last=[common[-1], prem[common[-1]]]),
           mdiff_top=sorted(mdiff.items(), key=lambda x: -abs(x[1]))[:8], mdiff_absmean=mean(map(abs, mdiff.values())),
           rolls=dict(brent=len(brolls), sc=len(srolls), sc_top=sorted(srolls, key=lambda r: -abs(r[5]))[:6], brent_top=sorted(brolls, key=lambda r: -abs(r[5]))[:6]),
           last=dict(brent=brent[END], sc=sc[END]))
(here / "out").mkdir(exist_ok=True)
(here / "out/result.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")


def table(name, head, rows):
    with (reports / name).open("w", encoding="utf-8", newline="") as f:
        csv.writer(f, lineterminator="\n").writerows([head, *rows])


table("月度收益-choice.csv", ["月份", *P, "现金"], [[m, *(round(M[n][m], 4) if m in M[n] else "" for n in [*P, "现金"])] for m in allm])
table("换月明细-choice.csv", ["品种", "日期", "旧合约", "新合约", "旧合约收盘", "新合约收盘", "新比旧%"],
      [["布伦特", *r[:5], round(r[5], 4)] for r in brolls] + [["上海原油", *r[:5], round(r[5], 4)] for r in srolls])
print(json.dumps(res, ensure_ascii=False, indent=0))
