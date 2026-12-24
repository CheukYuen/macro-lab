"""长期风险收益表：月度收益算波动率、相关性、年化回报和夏普。取数与债券估算沿用资产定价表的 pricing.py。

2026-12-24 按 codex、agy 评审改版，意见见 ../20261224-discuss/task3-*.md。"""
import csv
import hashlib
import os
import re
import sys
from pathlib import Path
from statistics import correlation, mean, stdev

from macrolab import REPO, manifest

here = Path(__file__).resolve().parent
sys.path.insert(0, str(here.parent / "20261224-ledger"))
from pricing import any_ret, asof, load, month_ends, prices, times, used  # noqa: E402

reports = here.parents[1] / "reports"
LAST = "2026-11"
ends = month_ends(130, LAST)  # 2016-01 月末起，130 个月度收益
fx = load("美元兑人民币纽约午间参考汇率")  # 在岸即期存档只到 2024 年，长样本统一用这条
OIL, SPOT = "布伦特期货（折人民币）", "布伦特现货（折人民币）"
P = {**prices(), "恒生（折人民币）": times(load("恒生指数收盘"), fx), OIL: times(load("布伦特原油连续期货收盘", "Choice"), fx),
     SPOT: times(load("欧洲布伦特原油现货"), fx)}
del P["布伦特（折人民币）"]
P["科创50全收益"] = {d: v for d, v in P["科创50全收益"].items() if d >= "2019-12-31"}  # 来源文件另有 2015-12-16 的基点占位值
ASSETS = ["10年国债", "30年国债", "3年AAA中短票", "沪深300全收益", "中证红利全收益", "科创50全收益", "恒生（折人民币）", "沪金主连", OIL, "沪铜主连"]
SHORT = dict(zip([*ASSETS, SPOT, "现金"], ["10年国债", "30年国债", "3年AAA", "沪深300", "红利", "科创50", "恒生", "沪金", "布油期货", "沪铜", "布油现货", "现金"]))


def series(n):
    """{月份: 当月收益 %}，只留月初月末都有数据的月份。"""
    return {b[:7]: (asof(P[n], b) / asof(P[n], a) - 1) * 100 if n in P else any_ret(n, a, b)
            for a, b in zip(ends, ends[1:]) if n not in P or min(P[n]) <= a}


M = {n: series(n) for n in [*ASSETS, SPOT, "现金"]}
rows = []


def rec(table, item, field, value, unit, months):
    rows.append([table, item, field, round(value, 6), unit, months[0], months[-1], len(months)])
    return value


def cagr(v):
    x = 1.0
    for r in v:
        x *= 1 + r / 100
    return (x ** (12 / len(v)) - 1) * 100


def drawdown(levels):
    top, worst = 0.0, 0.0
    for x in levels:
        top = max(top, x)
        worst = min(worst, (x / top - 1) * 100)
    return worst


def nav(v):
    out = [1.0]
    for r in v:
        out.append(out[-1] * (1 + r / 100))
    return out


sg = lambda x, n=1: f"{x:+.{n}f}".replace("-", "−")
num = lambda x, n=1: f"{x:.{n}f}".replace("-", "−")


def md(head, body):
    line = lambda c: "| " + " | ".join(c) + " |"
    right = [i > 0 and any(re.fullmatch(r"[+−]?[\d.]+|\d+/\d+", r[i]) for r in body) for i in range(len(head))]
    return "\n".join([line(head), line(["---:" if r else "---" for r in right]), *map(line, body)])


allm = [e[:7] for e in ends[1:]]
W = {"3年": allm[-36:], "5年": allm[-60:], "2016–2021": allm[:-60]}
has = lambda n, ms: ms[0] in M[n]

# 1 回报、波动率、夏普、回撤
body = []
for n in ["现金", *ASSETS]:
    c = {}
    for w, ms in W.items():
        if not has(n, ms):
            continue
        v, e = [M[n][m] for m in ms], [M[n][m] - M["现金"][m] for m in ms]
        c["回报", w] = sg(rec("风险收益", n, f"{w}年化回报", cagr(v), "%", ms))
        if n != "现金":
            c["波动", w] = num(rec("风险收益", n, f"{w}年化波动率", stdev(v) * 12 ** 0.5, "%", ms))
            c["夏普", w] = sg(rec("风险收益", n, f"{w}夏普", mean(e) * 12 / (stdev(e) * 12 ** 0.5), "", ms), 2)
    if n != "现金" and has(n, W["5年"]):
        lv = [x for d, x in P[n].items() if ends[-61] <= d <= ends[-1]] if n in P else nav([M[n][m] for m in W["5年"]])
        c["回撤", "5年"] = num(rec("风险收益", n, "5年最大回撤", drawdown(lv), "%", W["5年"]))
    get = lambda k, w: c.get((k, w), "—")
    body.append([n, get("回报", "3年"), get("回报", "5年"), get("回报", "2016–2021"), get("波动", "3年"), get("波动", "5年"),
                 get("夏普", "3年"), get("夏普", "5年"), get("回撤", "5年")])
t_rr = md(["资产", "回报% 3年", "回报% 5年", "回报% 2016–2021", "波动% 3年", "波动% 5年", "夏普 3年", "夏普 5年", "5年最大回撤%"], body)

# 2 相关性
rho = lambda a, b, ms: correlation([M[a][m] for m in ms], [M[b][m] for m in ms])
core = [n for n in ASSETS if n != OIL]
C = {(a, b): 1.0 if a == b else rec("相关性", f"{a}|{b}", "5年", rho(a, b, W["5年"]), "", W["5年"]) for i, a in enumerate(core) for b in core[:i + 1]}
t_c5 = md(["ρ", *(SHORT[n] for n in core)],
          [[SHORT[a], *("1" if a == b else sg(C[a, b], 2) if j < i else "" for j, b in enumerate(core))] for i, a in enumerate(core)])
fm = list(M[OIL])
t_oil = md(["ρ", *(SHORT[n] for n in core)], [["布油期货", *(sg(rec("相关性", f"{OIL}|{n}", "2024-02起", rho(OIL, n, fm), "", fm), 2) for n in core)]])
oil_vol = rec("风险收益", OIL, "2024-02起年化波动率", stdev(M[OIL].values()) * 12 ** 0.5, "%", fm)
oil_ret = rec("风险收益", OIL, "2024-02起年化回报", cagr(list(M[OIL].values())), "%", fm)
oil_dd = rec("风险收益", OIL, "2024-02起最大回撤", drawdown([x for d, x in P[OIL].items() if "2024-01-31" <= d <= ends[-1]]), "%", fm)
X = {n: [M[n][m] - M["沪深300全收益"][m] for m in W["5年"]] for n in ("中证红利全收益", "科创50全收益")}
style = rec("相关性", "中证红利全收益|科创50全收益", "5年相对沪深300", correlation(*X.values()), "", W["5年"])
SUB = {"2016-02 至 2021-11": allm[:-60], "2021-12 至 2024-05": allm[-60:-30], "2024-06 至 2026-11": allm[-30:]}
KEY = [("10年国债", "沪深300全收益"), ("10年国债", "沪金主连"), ("沪深300全收益", "沪金主连"), ("沪深300全收益", "沪铜主连"), ("沪金主连", "沪铜主连")]
t_sub = md(["组合", *SUB], [[f"{SHORT[a]} 与 {SHORT[b]}", *(sg(rec("分段相关性", f"{a}|{b}", k, rho(a, b, ms), "", ms), 2) for k, ms in SUB.items())] for a, b in KEY])

# 3 股市下跌时谁能扛
eq = M["沪深300全收益"]
down = [m for m in W["5年"] if eq[m] < 0]
bad = sorted(W["5年"], key=eq.get)[:12]
tail = []
for n in ["现金", *core]:
    row = [SHORT[n]]
    for k, ms in (("下跌月", down), ("最差12个月", bad)):
        v = [M[n][m] for m in ms]
        rows.append(["下跌表现", n, f"{k}平均", round(mean(v), 6), "%", W["5年"][0], LAST, len(ms)])
        rows.append(["下跌表现", n, f"{k}上涨次数", sum(x > 0 for x in v), "次", W["5年"][0], LAST, len(ms)])
        row += [sg(mean(v), 2), f"{sum(x > 0 for x in v)}/{len(ms)}"]
    tail.append(row)
t_tail = md(["资产", f"沪深300 下跌的 {len(down)} 个月：月均%", "上涨月数", "其中跌得最多的 12 个月：月均%", "上涨月数"], tail)
worst = eq[bad[-1]]

# 4 债券历史回报里有多少来自收益率下行
drop = {}
for t in ("10Y", "30Y"):
    s = load(f"国债收益率 {t}", "中债")
    drop[t] = (asof(s, ends[-61]), asof(s, ends[-1]), rec("债券回报来源", f"{t[:2]}年国债", "5年平均期初收益率", mean(asof(s, d) for d in ends[-61:-1]), "%", W["5年"]))
R5 = {n: cagr([M[n][m] for m in W["5年"]]) for n in ASSETS if has(n, W["5年"])}

text = f"""# 长期风险收益表 · 截至 {LAST} 月末

信息截止 2026-12-16。由[脚本](../runs/20261224-ledger-2/build.py)生成，勿手改；未四舍五入的数值见[明细](长期风险收益表-台账.csv)。资产同[资产定价表](资产定价表-台账.md)，人民币计，用月度收益年化。12 个月以内的涨跌一律看定价表。

**读法**

- **这是历史，不是预期回报。** 10 年、30 年国债近 5 年年化 {num(R5['10年国债'])}%、{num(R5['30年国债'])}%，同期平均期初收益率只有 {num(drop['10Y'][2], 2)}%、{num(drop['30Y'][2], 2)}%。其余主要来自收益率下行：10 年由 {num(drop['10Y'][0], 2)}% 到 {num(drop['10Y'][1], 2)}%，30 年由 {num(drop['30Y'][0], 2)}% 到 {num(drop['30Y'][1], 2)}%。
- **换一段时间，排名就变。** 对照第 1 节“5年”和“2016–2021”两列。
- **夏普只能粗看。** 单个 5 年夏普的标准误约 ±0.4，3 年约 ±0.6。

## 1. 回报、波动、夏普与回撤

{t_rr}

- **窗口：** 3 年、5 年均截至 {LAST}；2016–2021 指 {W['2016–2021'][0]} 至 {W['2016–2021'][-1]}，共 {len(W['2016–2021'])} 个月。“—”表示数据不够长。
- **夏普**＝月均超额收益（减 1 年期国债）×12 ÷ 年化波动，用算术平均；回报用复利。所以回报低于现金时，夏普仍可能略高于 0，如科创50 近 5 年。
- **布伦特期货**只有 2024-02 以来 {len(fm)} 个月：年化回报 {sg(oil_ret)}%，波动 {num(oil_vol)}%，最大回撤 {num(oil_dd)}%。
- **最大回撤：** 债券按月末值，其余按每日收盘。

## 2. 相关性

**近 5 年**（{W['5年'][0]} 至 {LAST}，60 个月）

{t_c5}

**布伦特期货**（2024-02 起，{len(fm)} 个月）

{t_oil}

**红利与科创50** 各自减去沪深300 后，相关性为 {sg(style, 2)}：两者相对大盘的表现常常相反。

**分段看是否稳定**

{t_sub}

## 3. 股市下跌时，其他资产表现如何

近 5 年，按沪深300全收益的月度涨跌挑出下跌月份。最差的 12 个月，单月跌幅至少约 {num(abs(worst))}%。

{t_tail}

## 4. 局限

- **债券收益是曲线估算值，不是真实指数：** 每月按平价买入固定期限的债券，月末重估后换新券。10 年、30 年计入骑乘。3 年 AAA 未计骑乘，也不含违约、赎回冲击造成的变现损失，风险被低估。
- **与定价表算法不同：** 定价表一直持有同一只券，现金利率期初锁定；本表每月换券、重设现金利率。判断未来 12 个月时用定价表。
- **恒生** 不含分红，不能和 A 股全收益指数直接比回报；港元按盯住美元处理。
- **沪金、沪铜、布伦特期货** 为未复权连续价格，含换月跳空。布伦特现货没有列入：同样 {len(fm)} 个月，它的年化波动达 {num(rec('参考', SPOT, '2024-02起年化波动率', stdev(M[SPOT][m] for m in fm) * 12 ** 0.5, '%', fm), 0)}%，不能代表期货。
- **折人民币** 用纽约午间汇率，因为在岸即期存档只到 2024 年。2024 年以来两者月末最多差约 0.3%。
- **税费、融资成本** 未计入。
"""
name = "长期风险收益表-台账"
(reports / f"{name}.md").write_text(text, encoding="utf-8")
with (reports / f"{name}.csv").open("w", encoding="utf-8", newline="") as f:
    csv.writer(f, lineterminator="\n").writerows([["表", "项目", "指标", "数值", "单位", "起始月", "截止月", "月数"], *rows])
manifest.write(here, experiment="cn/2026-12-24-three-model", data_source="ledger", status="DONE_WITH_LIMITS",
               information_cutoff="2026-12-16 Asia/Shanghai", requests=[],
               history=["离线计算，无网络调用。", "首版经 codex、agy 评审后改版：删 1 年列、最长样本、现货油、12 月补表和十项相对收益，增两段对照、日度回撤和下跌月表现。"],
               limits=["布伦特期货仅自 2024 年", "债券收益为曲线估算，AAA 未计骑乘、违约和变现损失", "恒生为价格指数，自 2021 年起",
                       "期货为未复权连续价格", "折人民币用纽约午间汇率"],
               inputs={str(p.relative_to(REPO)): hashlib.sha256(p.read_bytes()).hexdigest()
                       for p in sorted(used | {here / "build.py", here.parent / "20261224-ledger/pricing.py"})},
               outputs=[os.path.relpath(reports / f"{name}.{x}", here) for x in ("md", "csv")])
