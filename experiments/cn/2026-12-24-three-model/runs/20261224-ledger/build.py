"""生成资产定价表（给提示词用）和评分界线（只用于到期评分，不进提示词）。"""
import csv
import hashlib
import os
import re
from pathlib import Path

from macrolab import REPO, manifest
from pricing import ASOF, AAA, PAIRS, WINDOWS, any_ret, asof, breakevens, curve, load, pct_rank, prices, rel_vol, used, yield_vol

here = Path(__file__).resolve().parent
reports = here.parents[1] / "reports"
rows = []  # 长表：表,项目,指标,数值,单位,日期或区间


def rec(table, item, field, value, unit, when=ASOF):
    rows.append([table, item, field, round(value, 6), unit, when])
    return value


def md(head, body):
    line = lambda c: "| " + " | ".join(c) + " |"
    right = [re.match(r"[+−\d]", c) is not None and i > 0 for i, c in enumerate(body[0])]
    return "\n".join([line(head), line(["---:" if r else "---" for r in right]), *map(line, body)])


sg = lambda x, n=1: f"{x:+.{n}f}".replace("-", "−")
num = lambda x, n=1: f"{x:.{n}f}".replace("-", "−")

# 1 区间表现
names = ["现金", "10年国债", "30年国债", "3年国债", "3年AAA中短票", *prices()]
R = {(n, w): rec("区间收益", n, w, any_ret(n, a, ASOF), "%", f"{a}→{ASOF}") for n in names for w, a in WINDOWS.items()}
t_ret = md(["%", *WINDOWS], [[n, *(sg(R[n, w]) for w in WINDOWS)] for n in names])
X = {(p[0], w): rec("相对收益", p[0], w, R[p[1], w] - R[p[2], w], "百分点", f"{a}→{ASOF}") for p in PAIRS for w, a in WINDOWS.items()}
t_rel = md(["判断", "代表 − 基准", "层级", *WINDOWS],
           [[q, f"{a} − {b}", lv, *(sg(X[q, w]) for w in WINDOWS)] for q, a, b, lv in PAIRS])

# 2 当前水平与分位
def level(item, s, unit, start, n=2, scale=1, short="2021-12-16"):
    last = max(s)
    v = rec("水平与分位", item, "当前值", s[last] * scale, unit, last)
    long, _ = pct_rank(s, start)
    rec("水平与分位", item, "长样本分位", long, "%", f"{max(min(s), start)}→{last}")
    five = "—"
    if min(s) < short:
        q = pct_rank(s, short)[0]
        rec("水平与分位", item, "近5年分位", q, "%", f"{short}→{last}")
        five = num(q, 0)
    return [item, f"{num(v, n)}{unit}", last, num(long, 0), max(min(s), start)[:7], five]


H = ["指标", "当前值", "所属期", "分位%", "样本起点", "近 5 年分位%"]
B, S16 = "中债", "2016-01-01"
spread = lambda a, b: {d: (a[d] - b[d]) * 100 for d in a if d in b}
g = {k: load(f"国债收益率 {k}", B) for k in ("1Y", "3Y", "10Y", "30Y")}
t_bond = md(H, [
    level("1 年国债（现金基准）", g["1Y"], "%", S16), level("3 年国债", g["3Y"], "%", S16),
    level("10 年国债", g["10Y"], "%", S16), level("30 年国债", g["30Y"], "%", S16),
    level("10 年 − 1 年", spread(g["10Y"], g["1Y"]), "bp", S16, 0), level("30 年 − 10 年", spread(g["30Y"], g["10Y"]), "bp", S16, 0),
    level("3 年 AAA 中短票", load(AAA), "%", S16), level("3 年 AAA 利差", spread(load(AAA), g["3Y"]), "bp", S16, 0)])

pe, dy = load("沪深300市盈率 TTM", "Choice"), load("沪深300股息率 TTM", "Choice")
S21 = "2021-01"
on = lambda f, *ss: {d: f(*(asof(s, d) for s in ss)) for d in ss[0]}
end = lambda s: {d[:7]: v for d, v in s.items()}  # 每月最后一个值
M = lambda n: load(n, "Wind", "月")
mdy = {k: M(k + "股息率") for k in ("沪深300", "中证红利", "科创50")}
t_eq = md(H, [
    level("沪深300 市盈率 TTM", pe, "倍", S21), level("沪深300 股息率 TTM", dy, "%", S21),
    level("沪深300 盈利收益率 − 10 年国债", on(lambda p, y: 100 / p - y, pe, g["10Y"]), "百分点", S21),
    level("沪深300 股息率 − 10 年国债", on(lambda a, y: a - y, dy, g["10Y"]), "百分点", S21),
    *(level(f"{k} {f}（待核）", M(k + f), u, S21) for k in ("中证红利", "科创50") for f, u in (("市盈率", "倍"), ("股息率", "%"))),
    level("中证红利股息率 − 10 年国债（待核）", {m: v - end(g["10Y"])[m] for m, v in mdy["中证红利"].items()}, "百分点", S21),
    ["恒生指数估值、股息率", "**缺**", "—", "—", "—", "—"]])

P = prices()
t_com = md(H, [
    level("沪金主连", P["沪金主连"], " 元/克", S16), level("COMEX 黄金连续", load("COMEX黄金连续期货收盘"), " 美元/盎司", S16, 0),
    level("美国 10 年期实际收益率", load("美国10年期通胀保值国债实际收益率"), "%", S16),
    level("布伦特期货", load("布伦特原油连续期货收盘", "Choice"), " 美元/桶", S16),
    level("布伦特期货（折人民币）", P["布伦特（折人民币）"], " 元/桶", S16, 0), level("沪铜主连", P["沪铜主连"], " 元/吨", S16, 0),
    level("美元兑人民币在岸即期", load("美元兑人民币在岸即期"), "", S16, 4)])

# 3 盈亏平衡
E = breakevens()
st = E.pop("静态收益")
for k, (a, b) in E.items():
    rec("盈亏平衡", k, "不计骑乘", a, "bp")
    b is None or rec("盈亏平衡", k, "计骑乘", b, "bp")
for k, (a, b) in st.items():
    rec("静态收益", k, "不计骑乘", a, "%")
    b is None or rec("静态收益", k, "计骑乘", b, "%")
pp = lambda s: {d: v / 100 for d, v in s.items()}  # bp 换回百分点，与收益率同单位
vol = {k: rec("收益率波动", k, "近24个月月度变动年化", yield_vol(s), "bp", "2024-11→2026-11")
       for k, s in {"10年": g["10Y"], "AAA": load(AAA), "30−10利差": pp(spread(g["30Y"], g["10Y"])),
                    "AAA利差": pp(spread(load(AAA), g["3Y"]))}.items()}
two = lambda k: [num(E[k][0]), "—" if E[k][1] is None else num(E[k][1])]
t_be = md(["比较", "什么变化会抹平优势", "不计骑乘 bp", "计骑乘 bp", "该变量近 24 个月年化波动 bp"], [
    ["10 年国债 对 现金", "国债曲线平行上移", *two("10Y对现金"), num(vol["10年"], 0)],
    ["30 年 对 10 年国债", "国债曲线平行上移", *two("30Y对10Y_平行上移"), num(vol["10年"], 0)],
    ["30 年 对 10 年国债", "10 年不动，只有 30 年上行", *two("30Y对10Y_仅30Y上行"), num(vol["30−10利差"], 0)],
    ["3 年 AAA 对 3 年国债", "利差走阔", *two("AAA对3Y国债_利差走阔"), num(vol["AAA利差"], 0)],
    ["3 年 AAA 对 现金", "AAA 收益率上行", *two("AAA对现金_收益率上行"), num(vol["AAA"], 0)]])
t_st = md(["曲线不变时的 12 个月收益 %", "不计骑乘", "计骑乘"],
          [[{"10Y": "10 年国债", "30Y": "30 年国债", "AAA": "3 年 AAA 中短票", "3Y国债": "3 年国债"}.get(k, k), num(a, 2), "—" if b is None else num(b, 2)] for k, (a, b) in st.items()])
y1 = curve(ASOF)[1]
m_last = max(mdy["沪深300"])
eq = [("沪深300 对 现金", y1 - dy[max(dy)], "价格涨跌", "股息率 TTM，Choice", ASOF),
      ("中证红利 对 沪深300", mdy["沪深300"][m_last] - mdy["中证红利"][m_last], "相对沪深300的价格涨跌", "两边均用 Wind 股息率，待核", m_last),
      ("科创50 对 沪深300", mdy["沪深300"][m_last] - mdy["科创50"][m_last], "相对沪深300的价格涨跌", "同上", m_last),
      *((f"{k} 对 现金", y1, "人民币价格涨跌", "无票息；未计换月", ASOF) for k in ("沪金主连", "布伦特", "沪铜主连"))]
for k, v, f, _, d in eq:
    rec("持平所需价格变动", k, f, v, "%", d)
t_eq_be = md(["比较", "12 个月持平所需变动 %", "含义", "依据"], [[k, sg(v), f, why] for k, v, f, why, _ in eq])

text = f"""# 五类资产定价表 · 截至 {ASOF}

信息截止 2026-12-16。由[脚本](../runs/20261224-ledger/build.py)生成，勿手改；未四舍五入的数值见[明细](资产定价表-台账.csv)。代表与基准按[五类资产的代表与比较基准](../../../../docs/五类资产的代表与比较基准.md)。

## 1. 区间表现

**相对基准，百分点**

{t_rel}

**各自收益，%**（人民币计）

{t_ret}

## 2. 当前水平与历史分位

分位是样本期内不高于当前值的观测占比。收益率、利差分位低，表示票息或补偿薄；市盈率分位高，表示相对自身历史偏贵。

**债券**

{t_bond}

**股票**

{t_eq}

**黄金与商品**（价格分位只说明价格高低，不是估值）

{t_com}

## 3. 12 个月盈亏平衡点

**债券。** 不计骑乘指期末仍用今天同期限的收益率；计骑乘指期末按剩余期限在今天的曲线上取值。变动超过该 bp，优势就没了。

{t_be}

{t_st}

**股票与商品。** 假设股息率不变，持有 12 个月后与基准打平所需的价格变动。负数表示可以承受的跌幅。

{t_eq_be}

## 4. 缺失与待核

- **恒生：** 没有估值、股息率和全收益，所以没有盈亏平衡点，只能与沪深300价格指数比涨跌。折人民币用在岸即期汇率，并按港元盯住美元处理，港元在兑换区间内的波动（最多约 1.3%）没有计入。
- **中证红利、科创50 估值：** 来自 Wind 月度值，截至 {m_last}，算法未核对，只能与自身历史比。不能据此断言贵贱。
- **沪深300 市盈率：** 可能按总市值汇总，与指数的自由流通加权不是同一篮子。[此前试写](../../2026-12-19-cn-macro-trial/reports/中国宏观分析试写-202612-v0.4-opus-台账.md)发现，2026 年下半年两者明显偏离。不要用“点位跌幅 − 市盈率降幅”推利润变化。
- **股票估值样本从 2021 年开始**，约 6 年，分位参考性有限。COMEX 黄金和布伦特期货只有 2024 年以来的数据，COMEX 有 19 日收盘与前一日相同，疑似沿用前值。
- **沪金、沪铜、布伦特** 都是未复权的连续价格，涨跌不等于实际持仓收益。
- **布伦特现货与期货差距很大：** 12-08 现货 {num(load('欧洲布伦特原油现货')['2026-12-08'], 1)}、期货 {num(load('布伦特原油连续期货收盘', 'Choice')['2026-12-08'], 1)} 美元/桶。本表一律用期货，两者不能混用。

## 5. 口径

- **区间起点**取起始日或之前最近的交易日：1 个月 {WINDOWS['1个月']}，3 个月 {WINDOWS['3个月']}，6 个月 {WINDOWS['6个月']}，今年以来 2025-12-31，12 个月 {WINDOWS['12个月']}。
- **现金**为期初 1 年期国债收益率按天数折算。
- **债券收益是估算值，不是真实指数：** 期初按平价买入，期末用剩余期限在中债曲线上插值重估，加已付票息。10 年、30 年每年付息两次，其余一次。3 年 AAA 只有单一期限，算不了骑乘，所以它和作基准的 3 年国债都不计骑乘；也不计违约损失。
- **折人民币**一律用美元兑人民币在岸即期。
- **税费、融资成本、换月成本**均未计入。
"""
(reports / "资产定价表-台账.md").write_text(text, encoding="utf-8")
with (reports / "资产定价表-台账.csv").open("w", encoding="utf-8", newline="") as f:
    csv.writer(f, lineterminator="\n").writerows([["表", "项目", "指标", "数值", "单位", "日期或区间"], *rows])
with (reports / "评分界线-台账.csv").open("w", encoding="utf-8", newline="") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow(["判断", "代表", "基准", "层级", "相对收益年化波动率_%", "看平界线_±百分点"])
    for q, a, b, lv in PAIRS:
        v = rel_vol(a, b)
        w.writerow([q, a, b, lv, round(v, 2), round(0.2 * v, 2)])

outs = ["资产定价表-台账.md", "资产定价表-台账.csv", "评分界线-台账.csv"]
manifest.write(here, experiment="cn/2026-12-24-three-model", data_source="ledger", status="DONE_WITH_LIMITS",
               information_cutoff="2026-12-16 Asia/Shanghai", requests=[],
               history=["离线计算，无网络调用。"],
               limits=["恒生无估值、股息率、全收益和港元汇率", "中证红利、科创50估值算法未核对", "债券收益为曲线估算",
                       "期货为未复权连续价格", "股票估值样本自 2021 年起"],
               inputs={str(p.relative_to(REPO)): hashlib.sha256(p.read_bytes()).hexdigest()
                       for p in sorted(used | {here / "build.py", here / "pricing.py"})},
               outputs=[os.path.relpath(reports / o, here) for o in outs])
