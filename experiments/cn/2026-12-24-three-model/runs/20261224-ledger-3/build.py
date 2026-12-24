"""宏观面板：从已核对的数据包和 gap2 补数生成紧凑 CSV 块。设计意见见 ../20261224-discuss/task1-*.md。"""
import csv
import hashlib
import math
import os
from collections import defaultdict
from pathlib import Path
from statistics import mean

from macrolab import REPO, manifest

here = Path(__file__).resolve().parent
reports = here.parents[1] / "reports"
pack = REPO / "experiments/cn/2026-12-19-cn-macro-trial/runs/20261223-ledger/datapack"
gap = REPO / "experiments/cross/2026-12-15-source-check/reports"
files = [pack / "catalog.csv", *sorted((pack / "series").glob("*.csv")),
         gap / "补充-gap2.商品量价.csv", gap / "补充-gap2.出口指数.csv", gap / "补充-gap2.二手房网签.csv"]
rd = lambda p: csv.DictReader(p.open(encoding="utf-8-sig"))

S = defaultdict(dict)  # {(指标, 来源): {期标: 值}}
for p in files[1:]:
    if p.parent.name == "series" and not p.name.startswith("11_"):
        for r in rd(p):
            if r["数值"] not in ("", "."):
                S[r["指标"], r["来源"]][r["期标"]] = float(r["数值"])
for r in rd(files[-3]):
    for col, f in (("金额_亿美元", "金额"), ("数量_亿个", "数量")):
        if r[col]:
            S[r["商品"] + f, "海关"][r["期标"]] = float(r[col])
for r in rd(files[-2]):
    S["出口价格指数", "海关"][r["期标"]] = float(r["出口价格总指数_上年同月=100"])
    S["出口数量指数", "海关"][r["期标"]] = float(r["出口数量总指数_上年同月=100"])
for r in rd(files[-1]):
    S["二手房网签累计", "住建部"][r["期标_年内累计"]] = float(r["二手房网签面积_万平方米"])
    if r["官方同比_%"]:
        S["二手房网签累计同比", "住建部"][r["期标_年内累计"]] = float(r["官方同比_%"])


def s(name, source=None):
    hit = [v for (n, o), v in S.items() if n == name and source in (None, o)]
    assert len(hit) == 1, (name, source, [k for k in S if k[0] == name])
    return hit[0]


def prev(m, k=1):
    y, n = divmod(int(m[:4]) * 12 + int(m[5:]) - 1 - k, 12)
    return f"{y}-{n + 1:02d}"


months = [prev("2026-11", k) for k in range(22, -1, -1)]
yoy = lambda x: {m: (v / x[prev(m, 12)] - 1) * 100 for m, v in x.items() if prev(m, 12) in x}
minus = lambda a, b: {m: a[m] - b[m] for m in a if m in b}
plus = lambda *xs: {m: sum(x[m] for x in xs) for m in xs[0] if all(m in x for x in xs)}
mavg = lambda x: {m: mean(v for d, v in x.items() if d[:7] == m) for m in {d[:7] for d in x}}
mend = lambda x: {d[:7]: v for d, v in sorted(x.items())}
roll = lambda x, n: {m: sum(x[prev(m, k)] for k in range(n)) for m in x if all(prev(m, k) in x for k in range(n))}


def single(cum):
    """累计差分成单月；2 月为 1–2 月合计。"""
    return {m: v if m[5:] in ("01", "02") else v - cum[prev(m)] for m, v in cum.items() if m[5:] in ("01", "02") or prev(m) in cum}


blocks, detail = [], []


def fmt(v, n):
    t = f"{v:.{n}f}".rstrip("0").rstrip(".") if n else f"{v:.0f}"
    return "0" if t == "-0" else t


def block(title, rows, cols=months, head=None):
    lines = [",".join(["指标", "单位", *(head or [c[2:] for c in cols])])]
    for label, unit, data, n in rows:
        assert any(c in data for c in cols), label
        assert "," not in label
        lines.append(",".join([label, unit, *(fmt(data[c], n) if c in data else "" for c in cols)]))
        detail.extend([title, label, unit, c, repr(round(data[c], 6))] for c in cols if c in data)
    blocks.append((title, "```csv\n" + "\n".join(lines) + "\n```"))


# 季度
q = [f"{y}Q{i}" for y in range(2021, 2027) for i in range(1, 5)][:23]
income = s("居民人均可支配收入累计")
inc_yoy = {k: (v / income[f"{int(k[:4]) - 1}{k[4:]}"] - 1) * 100 for k, v in income.items() if f"{int(k[:4]) - 1}{k[4:]}" in income}
block("季度增长与产能", [
    ("实际GDP同比", "%", s("实际GDP同比"), 1), ("名义GDP同比", "%", s("名义GDP同比"), 1), ("GDP平减指数同比", "%", s("GDP隐含平减指数同比"), 1),
    ("工业产能利用率", "%", s("工业产能利用率"), 1), ("制造业产能利用率", "%", s("制造业产能利用率"), 1),
    ("居民人均可支配收入累计名义同比*", "%", inc_yoy, 1), ("城镇居民人均可支配收入累计实际同比", "%", s("城镇居民人均可支配收入实际累计同比"), 1)],
    q, [k[2:] for k in q])

# 年度锚
tsf, gov, off = s("社会融资规模增量"), s("社融 · 政府债券净融资"), s("社融 · 贷款核销增量")
exgov = minus(tsf, gov)
Y = [str(y) for y in range(2020, 2026)]
yr = lambda x, f: {y: f([v for m, v in x.items() if m[:4] == y]) for y in Y if len([1 for m in x if m[:4] == y]) == 12}
dec = lambda x: {y: x[f"{y}-12"] for y in Y if f"{y}-12" in x}
hh, co = s("住户中长期贷款余额"), s("企事业单位中长期贷款余额")
ymean = lambda x: {y: mean(v for d, v in x.items() if d[:4] == y) for y in Y if any(d[:4] == y for d in x)}
block("年度参照（2020–2025）", [
    ("社融增量", "万亿元", {k: v / 1e4 for k, v in yr(tsf, sum).items()}, 2), ("其中政府债券净融资", "万亿元", {k: v / 1e4 for k, v in yr(gov, sum).items()}, 2),
    ("社融扣除政府债券*", "万亿元", {k: v / 1e4 for k, v in yr(exgov, sum).items()}, 2),
    ("住户中长期贷款余额年末同比*", "%", dec(yoy(hh)), 1), ("企事业中长期贷款余额年末同比*", "%", dec(yoy(co)), 1),
    ("制造业PMI年均*", "点", yr(s("制造业PMI"), mean), 1), ("制造业PMI新出口订单年均*", "点", yr(s("制造业PMI新出口订单"), mean), 1),
    ("70城二手住宅价格同比中位数（12月）", "%", dec(s("70城二手住宅价格同比中位数")), 1),
    ("集成电路出口金额", "亿美元", yr(s("集成电路出口金额", "海关"), sum), 0), ("集成电路进口金额", "亿美元", yr(s("集成电路进口金额", "海关"), sum), 0),
    ("中国10年国债年均*", "%", ymean(s("国债收益率 10Y", "中债")), 2), ("美国10年国债年均*", "%", ymean(s("美国10年期国债收益率")), 2),
    ("美国10年实际收益率年均*", "%", ymean(s("美国10年期通胀保值国债实际收益率")), 2)], Y, Y)

block("生产、消费与就业", [
    ("工业增加值当月同比", "%", s("工业增加值同比"), 1), ("服务业生产指数当月同比", "%", s("服务业生产指数当月同比增速"), 1),
    ("社会消费品零售总额当月同比", "%", s("社会消费品零售总额同比"), 1), ("城镇调查失业率", "%", s("城镇调查失业率"), 1),
    ("16—24岁失业率（不含在校生）", "%", s("全国城镇青年失业率（16—24岁，不含在校生）"), 1), ("消费者信心指数", "点", s("消费者信心指数"), 1)])
pmi = lambda x: s("制造业PMI" + x)
block("价格与PMI", [
    ("CPI同比", "%", s("CPI同比"), 1), ("核心CPI同比", "%", s("核心CPI同比"), 1), ("PPI同比", "%", s("PPI同比"), 1), ("PPI环比", "%", s("PPI环比"), 1),
    ("制造业PMI", "点", pmi(""), 1), ("PMI生产", "点", pmi("生产"), 1), ("PMI新订单", "点", pmi("新订单"), 1), ("PMI新出口订单", "点", pmi("新出口订单"), 1),
    ("PMI产成品库存", "点", pmi("产成品库存"), 1), ("服务业商务活动", "点", s("服务业商务活动指数"), 1), ("建筑业商务活动", "点", s("建筑业商务活动指数"), 1)])

ic = {k: s(f"集成电路{k}", "海关") for k in ("出口金额", "出口数量", "进口金额", "进口数量")}
pc_x, pc_m = (s(f"自动数据处理设备及其零部件{k}金额", "海关") for k in ("出口", "进口"))
unit = lambda k: {m: ic[k + "金额"][m] / ic[k + "数量"][m] for m in ic[k + "金额"] if m in ic[k + "数量"]}
block("外贸", [
    ("出口同比（美元）", "%", s("出口同比（美元）", "东方财富"), 1), ("进口同比（美元）", "%", s("进口同比（美元）", "东方财富"), 1),
    ("出口同比（人民币）", "%", s("出口同比（人民币）"), 1), ("进口同比（人民币）", "%", s("进口同比（人民币）"), 1),
    ("出口价格指数（上年同月=100）", "", s("出口价格指数", "海关"), 1), ("出口数量指数（上年同月=100）", "", s("出口数量指数", "海关"), 1),
    ("集成电路出口金额", "亿美元", ic["出口金额"], 0), ("集成电路出口数量同比*", "%", yoy(ic["出口数量"]), 1), ("集成电路出口单价同比*", "%", yoy(unit("出口")), 1),
    ("集成电路进口金额", "亿美元", ic["进口金额"], 0), ("集成电路进口数量同比*", "%", yoy(ic["进口数量"]), 1), ("集成电路进口单价同比*", "%", yoy(unit("进口")), 1),
    ("计算机及零部件出口金额", "亿美元", pc_x, 0), ("计算机及零部件进口金额", "亿美元", {m: v for m, v in pc_m.items() if len(m) == 7}, 0)])

prof, base = s("规上工业企业利润总额累计值"), s("规上工业企业利润总额上年同期累计值")
pm = {m: ((prof[m] - prof[prev(m)]) / (base[m] - base[prev(m)]) - 1) * 100 for m in prof if m[5:] != "02" and prev(m) in prof}
pm |= {m: (prof[m] / base[m] - 1) * 100 for m in prof if m[5:] == "02"}
city = defaultdict(lambda: defaultdict(dict))
for r in rd(pack / "series/11_housing_70cities_panel.csv"):
    city[r["指标"]][r["期标"]][r["城市"]] = float(r["数值"])
tier1 = lambda k: {m: mean(v[c] for c in ("北京", "上海", "广州", "深圳")) for m, v in city[k].items()}
block("投资、利润与地产", [
    ("制造业投资累计同比", "%", s("制造业投资累计同比"), 1), ("设备工器具购置投资累计同比", "%", s("设备工器具购置投资累计同比"), 1),
    ("基建投资累计同比（2025年不含电力）", "%", s("基建投资累计同比（不含电力）"), 1), ("基建投资累计同比（2026年含电力）", "%", s("基建投资累计同比（含电力）"), 1),
    ("房地产开发投资累计同比", "%", s("房地产开发投资累计同比"), 1), ("新建商品房销售面积累计同比", "%", s("新建商品房销售面积累计同比"), 1),
    ("规上工业利润累计同比", "%", s("规上工业企业利润总额累计增长"), 1), ("规上工业利润单月同比*", "%", pm, 1),
    ("二手房网签面积累计同比", "%", s("二手房网签累计同比", "住建部"), 1),
    ("70城二手住宅价格环比中位数", "%", s("70城二手住宅价格环比中位数"), 2), ("一线4城二手住宅价格环比均值*", "%", tier1("70城二手住宅价格环比"), 2),
    ("70城二手住宅价格同比中位数", "%", s("70城二手住宅价格同比中位数"), 1), ("一线4城二手住宅价格同比均值*", "%", tier1("70城二手住宅价格同比"), 1),
    ("70城二手住宅环比下跌城市数", "城", s("70城二手住宅价格下跌城市数"), 0)])

G, F = s("一般公共预算支出累计"), s("政府性基金预算支出累计")
g, f = s("一般公共预算支出累计同比"), s("政府性基金预算支出累计同比")
both = {m: ((G[m] + F[m]) / (G[m] / (1 + g[m] / 100) + F[m] / (1 + f[m] / 100)) - 1) * 100 for m in G if m in F and m in g and m in f}
spend = single(plus(G, F))
block("财政与政府债", [
    ("一般公共预算收入累计同比", "%", s("一般公共预算收入累计同比"), 1), ("一般公共预算支出累计同比", "%", g, 1),
    ("政府性基金收入累计同比", "%", s("政府性基金预算收入累计同比"), 1), ("政府性基金支出累计同比", "%", f, 1), ("土地出让收入累计同比", "%", s("国有土地使用权出让收入累计同比"), 1),
    ("两本账支出合计累计同比*", "%", both, 1), ("两本账支出合计单月同比*", "%", yoy(spend), 1),
    ("新增专项债发行累计", "亿元", s("新增专项债券累计"), 0), ("地方再融资债发行累计", "亿元", s("地方再融资债券累计"), 0),
    ("超长期特别国债发行累计", "亿元", s("中央国债 · 超长期特别累计"), 0)])

block("货币与信用", [
    ("社融存量同比", "%", s("社会融资规模存量同比"), 1), ("M2同比", "%", s("M2同比", "Choice") if ("M2同比", "Choice") in S else s("M2同比"), 1), ("M1同比", "%", s("M1同比"), 1),
    ("社融增量", "亿元", tsf, 0), ("其中政府债券净融资", "亿元", gov, 0), ("其中人民币贷款", "亿元", s("社融 · 人民币贷款增量"), 0),
    ("其中企业债券", "亿元", s("社融 · 企业债券增量"), 0), ("其中贷款核销", "亿元", off, 0),
    ("住户中长期贷款余额同比*", "%", yoy(hh), 2), ("企事业中长期贷款余额同比*", "%", yoy(co), 1),
    ("1年AAA同业存单收益率（月末）", "%", mend(s("1年AAA同业存单收益率")), 2), ("DR007（月均）*", "%", mavg(s("DR007")), 2), ("DR001（月均）*", "%", mavg(s("DR001")), 2),
    ("1年LPR", "%", s("1年LPR"), 2)])

hhf, cof, bill = (s(f"新增人民币贷款 · {k}") for k in ("居民户中长期", "企(事)业单位中长期", "企(事)业单位票据融资"))
flows = [("社融增量", tsf), ("政府债券净融资", gov), ("社融扣除政府债券", exgov), ("人民币贷款（社融口径）", s("社融 · 人民币贷款增量")),
         ("企业债券净融资", s("社融 · 企业债券增量")), ("贷款核销", off), ("居民中长期贷款（新增人民币贷款口径）", hhf), ("企事业中长期贷款（新增人民币贷款口径）", cof), ("票据融资（新增人民币贷款口径）", bill)]
L = "2026-11"
cols = ["近12个月", "上年同期", "增减", "近3个月", "上年同期3个月", "3个月增减"]
rows = []
for n, x in flows:
    a, b, c, d = roll(x, 12)[L], roll(x, 12)[prev(L, 12)], roll(x, 3)[L], roll(x, 3)[prev(L, 12)]
    rows.append((n, "亿元", dict(zip(cols, (a, b, a - b, c, d, c - d))), 0))
block("信用流量：近12个月与近3个月（截至2026-11）*", rows, cols, cols)

block("外部与汇率", [
    ("美国有效联邦基金利率（月末）", "%", mend(s("有效联邦基金利率")), 2), ("美国2年国债（月末）", "%", mend(s("美国2年期国债收益率")), 2),
    ("美国10年国债（月末）", "%", mend(s("美国10年期国债收益率")), 2), ("美国10年实际收益率（月末）", "%", mend(s("美国10年期通胀保值国债实际收益率")), 2),
    ("美国CPI同比（未季调）*", "%", yoy(s("美国城市消费者CPI未季调指数")), 1),
    ("美国非农就业月增（季调）*", "千人", {m: v - s("美国非农就业人数季调水平")[prev(m)] for m, v in s("美国非农就业人数季调水平").items() if prev(m) in s("美国非农就业人数季调水平")}, 0),
    ("美元指数（月末）", "点", mend(s("美元指数收盘")), 1), ("美元兑人民币在岸即期（月末）", "", mend(s("美元兑人民币在岸即期")), 3),
    ("CFETS人民币汇率指数（月末）", "点", mend(s("CFETS人民币汇率指数")), 1), ("VIX（月末）", "点", mend(s("标准普尔500波动率指数(VIX)")), 1)])

daily = [("3年AAA中短票利差", "bp", s("中证3年AAA中短票利差"), 0), ("3年AA+中短票利差", "bp", s("中证3年AA+中短票利差"), 0), ("3年AA企业债利差", "bp", s("中证3年AA企业债利差"), 0),
         ("DR007", "%", s("DR007"), 2), ("DR001", "%", s("DR001"), 2), ("1年AAA同业存单", "%", s("1年AAA同业存单收益率"), 2),
         ("美国2年国债", "%", s("美国2年期国债收益率"), 2), ("美国10年国债", "%", s("美国10年期国债收益率"), 2), ("美国10年实际收益率", "%", s("美国10年期通胀保值国债实际收益率"), 2),
         ("标普500", "点", s("标普500收盘"), 0), ("VIX", "点", s("标准普尔500波动率指数(VIX)"), 1), ("美元指数", "点", s("美元指数收盘"), 1),
         ("CFETS人民币汇率指数", "点", s("CFETS人民币汇率指数"), 1), ("沪深300", "点", s("沪深300收盘"), 0), ("恒生指数", "点", s("恒生指数收盘"), 0)]
marks = ["2026-06-30", "2026-09-30", "2026-10-30", "2026-11-30", "2026-12-15"]
at = lambda x, d: x[max(k for k in x if k <= d)]
block("市场读数：到12月中旬*", [(n, u, {d: at(x, d) for d in marks}, k) for n, u, x, k in daily], marks, [d[2:] for d in marks])

gapm = sorted(minus(pmi("生产"), pmi("新订单")).values())
note = {
    "季度增长与产能": "收入名义同比由累计金额自算。统计局公布的收入增速口径前后不一，没有采用。收入两行一个是全国名义、一个是城镇实际，不能相减推算通胀。",
    "年度参照（2020–2025）": "供判断季节性和所处位置。本面板大多只有 23 个月，不足以算历史分位。",
    "生产、消费与就业": "工业增加值、社零的 1、2 月合并发布，单月留空；服务业 2025-02 是 1—2 月合计。社零是名义额，不含大部分服务消费。",
    "价格与PMI": f"PMI 生产与新订单的差，2021 年以来 {len(gapm)} 个月的中位数为 {gapm[len(gapm) // 2]:.1f} 点，差值为正很常见。",
    "外贸": "海关价格、数量指数为人民币口径，只到 2026-10。集成电路单价＝金额÷数量，含产品结构变化，不能当作同款涨价。计算机没有数量。计算机进口 1、2 月合计：2025 年 120 亿美元，2026 年 203 亿美元，2025 年没有分月。",
    "投资、利润与地产": "累计同比不能相减推算单月。基建两种口径不能拼接。利润单月同比用统计局同时公布的上年可比基数计算，10 月官方直接公布的是 +20.1%。二手房网签含非住宅，与新房口径不同，2026-07 前没有月度值。一线 4 城为简单平均。",
    "财政与政府债": "财政收支只到 2026-10。两本账之间有调拨，合计未抵消；累计同比按官方增速反推基数，单月同比直接用公布的累计额差分，2 月为 1—2 月合计。债券为发行额，不等于已拨付或形成实物工作量。",
    "货币与信用": "社融、信贷余额、新增贷款是三套口径，不能互相加减。DR007 自 2026-11-02 起不再对应主要政策利率：操作品种由 7 天逆回购（1.40%）改为隔夜逆回购（1.25%），两者期限不同，不能直接相减。",
    "信用流量：近12个月与近3个月（截至2026-11）*": "增减为与上年同期相比。扣除政府债券后仍含贷款核销和票据，不等于私人部门融资需求。",
    "市场读数：到12月中旬*": "取当日或之前最近一个交易日的收盘值，美国序列最后一个观测多为 12-14。AAA、AA+ 是中短期票据，AA 是企业债，券种不同，等级之间不能精确相减。信用利差为中证估值，定价表用中债估值，两者不能混算。",
    "外部与汇率": "美国 CPI 缺 2025-10，非农为调查人数的变化。韩国出口读数异常，未列入。",
}
assert set(note) == {t for t, _ in blocks}
extract = list(rd(here / "raw/发布稿摘录.csv"))
lines = ["主题,指标,所属期,数值,单位", *(",".join(r[k] for k in ("主题", "指标", "期标", "数值", "单位")) for r in extract)]
blocks.append(("统计局发布稿的补充读数", "```csv\n" + "\n".join(lines) + "\n```"))
note[blocks[-1][0]] = "台账没有的读数，人工摘自统计局 2026-12-15 国民经济、房地产两份发布稿和 11-27 工业利润发布稿，原文存在本次运行的 raw 目录。累计同比为官方可比口径。"

raw = (here / "raw/统计局-20261127-工业利润.txt").read_text(encoding="utf-8").split("表3　2026年1-10月份")[1].split("\n注：")[0].split("\n")
raw = [x.strip() for x in raw if x.strip()]
raw = raw[raw.index("总计"):]
lines = ["行业,营业收入（亿元）,营业收入同比%,利润总额（亿元）,利润总额同比%"]
for i in range(0, len(raw), 7):
    n, a, b_, _, _, p, q_ = raw[i:i + 7]
    lines.append(",".join((n.replace(",", "、"), a, b_, p, "上年同期亏损" if "注" in q_ else q_)))
blocks.append(("规上工业分行业营业收入和利润（2026年1—10月累计）", "```csv\n" + "\n".join(lines) + "\n```"))
note[blocks[-1][0]] = "统计局 2026-11-27 发布稿表 3 全部行业。同比为可比口径，不能用两年公布额直接相除；分项合计与总计可能因四舍五入略有出入。"

text = f"""# 宏观面板 · 截至 2026-11

信息截止 2026-12-16。由[脚本](../runs/20261224-ledger-3/build.py)生成，勿手改；未四舍五入的数值见[明细](宏观面板-台账.csv)。

- 带 * 的行由代码加工，算法写在行名或表下；其余为公布值。空格表示没有数据或尚未公布。
- 列名为年月，如 26-11 是 2026 年 11 月。全部是 2026-12-16 前可见的存档值，未还原历次修订。
- 加工行只为省去重复计算，不代表重点或结论。

""" + "\n\n".join(f"## {i}. {t}\n\n{b}\n\n{note[t]}" for i, (t, b) in enumerate(blocks, 1)) + "\n"
name = "宏观面板-台账"
(reports / f"{name}.md").write_text(text, encoding="utf-8")
with (reports / f"{name}.csv").open("w", encoding="utf-8", newline="") as fo:
    csv.writer(fo, lineterminator="\n").writerows([["表", "指标", "单位", "所属期或列", "数值"], *detail])
manifest.write(here, experiment="cn/2026-12-24-three-model", data_source="ledger", status="DONE_WITH_LIMITS",
               information_cutoff="2026-12-16 Asia/Shanghai", requests=[], history=["离线计算，无网络调用。"],
               limits=["存档快照，未还原首发值", "财政收支只到 2026-10", "多数月度序列只有 23 个月，不算分位", "二手房网签 2026-07 前无月度值"],
               inputs={str(p.relative_to(REPO)): hashlib.sha256(p.read_bytes()).hexdigest() for p in [*files, *sorted((here / "raw").iterdir()), here / "build.py"]},
               outputs=[os.path.relpath(reports / f"{name}.{x}", here) for x in ("md", "csv")])
