"""独立核对：不用 build.py，也不用它读的长表；公布值对照数据包宽表，加工行用另一种算法从宽表和来源 CSV 重算。"""
import csv
import re
from pathlib import Path

here = Path(__file__).resolve().parent
exp = here.parents[1]
pack = exp.parent / "2026-12-19-cn-macro-trial/runs/20261223-ledger/datapack"
src = exp.parents[1] / "cross/2026-12-15-source-check/reports"
W = {}
for f in ("historical_monthly_snapshots.csv", "summary_panel.csv"):
    for r in csv.DictReader((pack / f).open(encoding="utf-8-sig")):
        W.setdefault((r["指标"], r["来源"]), {}).update({k: float(v) for k, v in r.items() if re.fullmatch(r"\d{4}-\d\d", k) and v})


def w(n, o=None):
    hit = [v for (a, b), v in W.items() if a == n and o in (None, b)]
    if n == "M2同比":
        hit = sorted(hit, key=len)[-1:]
    assert len(hit) == 1, (n, len(hit))
    return hit[0]


mv = lambda m, k: "{}-{:02d}".format(*(lambda t: (t // 12, t % 12 + 1))(int(m[:4]) * 12 + int(m[5:]) - 1 - k))
raw = lambda f: list(csv.DictReader((src / f).open(encoding="utf-8-sig")))
trade = {(r["商品"], r["期标"]): r for r in raw("补充-gap2.商品量价.csv")}
num = lambda k, m, c: float(trade[k, m][c])
base = {"实际GDP同比": "实际GDP同比", "名义GDP同比": "名义GDP同比", "GDP平减指数同比": "GDP隐含平减指数同比", "工业增加值当月同比": "工业增加值同比",
        "服务业生产指数当月同比": "服务业生产指数当月同比增速", "社会消费品零售总额当月同比": "社会消费品零售总额同比",
        "16—24岁失业率（不含在校生）": "全国城镇青年失业率（16—24岁，不含在校生）", "城镇居民人均可支配收入累计实际同比": "城镇居民人均可支配收入实际累计同比",
        "基建投资累计同比（2025年不含电力）": "基建投资累计同比（不含电力）", "基建投资累计同比（2026年含电力）": "基建投资累计同比（含电力）",
        "规上工业利润累计同比": "规上工业企业利润总额累计增长", "70城二手住宅环比下跌城市数": "70城二手住宅价格下跌城市数", "政府性基金收入累计同比": "政府性基金预算收入累计同比", "政府性基金支出累计同比": "政府性基金预算支出累计同比",
        "土地出让收入累计同比": "国有土地使用权出让收入累计同比", "新增专项债发行累计": "新增专项债券累计", "地方再融资债发行累计": "地方再融资债券累计",
        "超长期特别国债发行累计": "中央国债 · 超长期特别累计", "社融存量同比": "社会融资规模存量同比", "社融增量": "社会融资规模增量", "其中政府债券净融资": "社融 · 政府债券净融资",
        "其中人民币贷款": "社融 · 人民币贷款增量", "其中企业债券": "社融 · 企业债券增量", "其中贷款核销": "社融 · 贷款核销增量",
        "1年AAA同业存单收益率（月末）": "1年AAA同业存单收益率", "美国有效联邦基金利率（月末）": "有效联邦基金利率", "美国2年国债（月末）": "美国2年期国债收益率",
        "美国10年国债（月末）": "美国10年期国债收益率", "美国10年实际收益率（月末）": "美国10年期通胀保值国债实际收益率", "美元指数（月末）": "美元指数收盘",
        "美元兑人民币在岸即期（月末）": "美元兑人民币在岸即期", "CFETS人民币汇率指数（月末）": "CFETS人民币汇率指数", "VIX（月末）": "标准普尔500波动率指数(VIX)",
        "PMI生产": "制造业PMI生产", "PMI新订单": "制造业PMI新订单", "PMI新出口订单": "制造业PMI新出口订单", "PMI产成品库存": "制造业PMI产成品库存",
        "服务业商务活动": "服务业商务活动指数", "建筑业商务活动": "建筑业商务活动指数"}
flow = {"社融增量": "社会融资规模增量", "政府债券净融资": "社融 · 政府债券净融资", "人民币贷款（社融口径）": "社融 · 人民币贷款增量", "企业债券净融资": "社融 · 企业债券增量",
        "贷款核销": "社融 · 贷款核销增量", "居民中长期贷款（新增人民币贷款口径）": "新增人民币贷款 · 居民户中长期",
        "企事业中长期贷款（新增人民币贷款口径）": "新增人民币贷款 · 企(事)业单位中长期", "票据融资（新增人民币贷款口径）": "新增人民币贷款 · 企(事)业单位票据融资"}
G, F, g, f = (w(x) for x in ("一般公共预算支出累计", "政府性基金预算支出累计", "一般公共预算支出累计同比", "政府性基金预算支出累计同比"))
P, B = w("规上工业企业利润总额累计值"), w("规上工业企业利润总额上年同期累计值")
two = lambda m: G[m] + F[m] - (0 if m[5:] == "02" else G[mv(m, 1)] + F[mv(m, 1)])
cities = {}
for r in raw("追补-housing.城市.csv"):
    name = next(v for k, v in r.items() if "城市" in k)
    if name in ("北京", "上海", "广州", "深圳"):
        d = re.sub(r"\D", "", next(v for k, v in r.items() if k in ("月份", "期标", "日期")))[:6]
        for c in ("环比", "同比"):
            cities.setdefault((c, f"{d[:4]}-{d[4:]}"), []).append(float(r[c + "%"]))


LONG = [r for p in sorted((pack / "series").glob("0*.csv")) + sorted((pack / "series").glob("10*.csv")) for r in csv.DictReader(p.open(encoding="utf-8-sig"))]


def period(name, prefix, how):
    """按前缀取某年或某月的全部观测，流量求和、日度求均值；与 build.py 的字典写法无关。"""
    v = [float(r["数值"]) for r in LONG if r["指标"] == name and r["期标"].startswith(prefix) and r["数值"] not in ("", ".")]
    return sum(v) if how == "sum" else sum(v) / len(v)


INDEX = {r["期标"]: r for r in raw("补充-gap2.出口指数.csv")}
RESALE = {r["期标_年内累计"]: r for r in raw("补充-gap2.二手房网签.csv")}
AVG = {"制造业PMI年均": "制造业PMI", "制造业PMI新出口订单年均": "制造业PMI新出口订单", "中国10年国债年均": "国债收益率 10Y",
       "美国10年国债年均": "美国10年期国债收益率", "美国10年实际收益率年均": "美国10年期通胀保值国债实际收益率"}


def derived(t, n, m):
    if n in ("DR001（月均）", "DR007（月均）"):
        return period(n[:5], m, "mean")
    if n in ("出口价格指数（上年同月=100）", "出口数量指数（上年同月=100）"):
        return float(INDEX[m][f"出口{n[2:4]}总指数_上年同月=100"])
    if n == "二手房网签面积累计同比":
        return float(RESALE[m]["官方同比_%"])
    if n == "居民人均可支配收入累计名义同比":
        q = lambda y: period("居民人均可支配收入累计", f"{y}Q{int(m[5:]) // 3}", "sum")
        return (q(int(m[:4])) / q(int(m[:4]) - 1) - 1) * 100
    if t.startswith("年度参照"):
        if n in AVG:
            return period(AVG[n], m, "mean")
        if n.startswith("70城"):
            return period("70城二手住宅价格同比中位数", m + "-12", "sum")
        if n.startswith("集成电路"):
            return sum(num(n[:6], f"{m}-{i:02d}", "金额_亿美元") for i in range(1, 13)) if (n[:6], m + "-01") in trade else period(n, m, "sum")
        if n in ("社融增量", "其中政府债券净融资", "社融扣除政府债券"):
            a, b = period("社会融资规模增量", m, "sum") / 1e4, period("社融 · 政府债券净融资", m, "sum") / 1e4
            return {"社": a, "其": b}[n[0]] if n != "社融扣除政府债券" else a - b
    if n.startswith("两本账支出合计累计"):
        return (sum(x[m] for x in (G, F)) / sum(x[m] / (1 + z[m] / 100) for x, z in ((G, g), (F, f))) - 1) * 100
    if n.startswith("两本账支出合计单月"):
        return (two(m) / two(mv(m, 12)) - 1) * 100
    if n.startswith("规上工业利润单月"):
        q = mv(m, 1)
        return (P[m] / B[m] - 1) * 100 if m[5:] == "02" else ((P[m] - P[q]) / (B[m] - B[q]) - 1) * 100
    if n.startswith(("住户中长期贷款余额", "企事业中长期贷款余额")):
        x = w("住户中长期贷款余额" if n[0] == "住" else "企事业单位中长期贷款余额")
        m = m if "-" in m else m + "-12"
        return (x[m] - x[mv(m, 12)]) / x[mv(m, 12)] * 100
    if n.startswith("一线4城"):
        v = cities["环比" if "环比" in n else "同比", m]
        assert len(v) == 4
        return sum(v) / 4
    if n.startswith("集成电路") and "同比" in n:
        k, c = n[:6], "数量_亿个" if "数量" in n else "单价"
        q = mv(m, 12)
        val = lambda z: num(k, z, "数量_亿个") if c != "单价" else num(k, z, "金额_亿美元") / num(k, z, "数量_亿个")
        return (val(m) / val(q) - 1) * 100
    if n.startswith("美国CPI"):
        x = w("美国城市消费者CPI未季调指数")
        return (x[m] / x[mv(m, 12)] - 1) * 100
    if n.startswith("美国非农"):
        x = w("美国非农就业人数季调水平")
        return x[m] - x[mv(m, 1)]
    return None


ok = skip = 0
skipped = set()
rows = list(csv.DictReader((exp / "reports/宏观面板-台账.csv").open(encoding="utf-8")))
for r in rows:
    t, n, m, v = r["表"], r["指标"], r["所属期或列"], float(r["数值"])
    key, mine = re.sub(r"\*$", "", n), None
    if t.startswith("信用流量"):
        k, sh, dif = (3 if "3个月" in m else 12), (12 if m.startswith("上年") else 0), "增减" in m
        z = lambda sh: sum((w("社会融资规模增量")[mv("2026-11", sh + i)] - w("社融 · 政府债券净融资")[mv("2026-11", sh + i)]) if n == "社融扣除政府债券"
                           else w(flow[n])[mv("2026-11", sh + i)] for i in range(k))
        mine = z(0) - z(12) if dif else z(sh)
    elif t.startswith("市场读数"):
        source = {"3年": "中证" + key, "1年": key + "收益率", "DR": key, "标普": "标普500收盘", "VI": "标准普尔500波动率指数(VIX)", "美元": "美元指数收盘", "CF": key, "沪深": "沪深300收盘", "恒生": "恒生指数收盘",
                  "美国": {"美国2年国债": "美国2年期国债收益率", "美国10年国债": "美国10年期国债收益率", "美国10年实际收益率": "美国10年期通胀保值国债实际收益率"}.get(key)}[key[:2]]
        mine = float(sorted((r["期标"], r["数值"]) for r in LONG if r["指标"] == source and r["数值"] not in ("", ".") and r["期标"] <= m)[-1][1])
    else:
        if "Q" in m:
            m = f"{m[:4]}-{int(m[-1]) * 3:02d}"
        mine = derived(t, key, m)
        if mine is None and re.fullmatch(r"\d{4}-\d\d", m):
            if "计算机" in n or n in ("集成电路出口金额", "集成电路进口金额"):
                mine = num(n.replace("计算机及零部件", "自动数据处理设备及其零部件").replace("金额", ""), m, "金额_亿美元")
            else:
                name = base.get(n, n)
                if any(k[0] == name for k in W):
                    mine = w(name, "东方财富" if "（美元）" in n else None).get(m)
    if mine is None:
        skip += 1
        skipped.add((t, n))
        continue
    assert abs(mine - v) < 1e-5 * max(1, abs(v)), (r, mine)
    ok += 1
quotes = list(csv.DictReader((here / "raw/发布稿摘录.csv").open(encoding="utf-8")))
for r in quotes:
    body, k, v = re.sub(r"\s", "", (here / "raw" / (r["来源文件"] + ".txt")).read_text(encoding="utf-8")), r["原文片段"], r["数值"].lstrip("-")
    assert k in body and (v in k or "1.0倍" in k) and (not r["数值"].startswith("-") or "下降" in k or "-" + v in k), r
body = re.sub(r"\s", "", (here / "raw/统计局-20261127-工业利润.txt").read_text(encoding="utf-8"))
panel = (exp / "reports/宏观面板-台账.md").read_text(encoding="utf-8")
sector = [x.split(",") for x in panel.split("行业,营业收入（亿元）")[1].split("```")[0].split("\n")[1:] if x]
for n, a, b, p, q in sector:
    assert re.search(re.escape(n + a + b) + r"[\d.\-]+" + re.escape(p + ("" if "亏损" in q else q)), body), n
assert len(sector) == 42 and abs(sum(float(x[3]) for x in sector[1:]) - float(sector[0][3])) < 1
print(f"分行业利润 {len(sector)} 行与原文一致，分项合计等于总计")
print(f"发布稿摘录 {len(quotes)} 条与原文一致")
print(f"通过 {ok} 个数，未覆盖 {skip} 个", "；".join(sorted(n for _, n in skipped)))
assert not skip
