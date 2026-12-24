"""把 20261224-* 各次取数整理成与 datapack 同列的增量，并与旧值逐日比对。只读旧 datapack，不改它。
输出到 ../../reports/：盘点、新增观测、重叠核对、交叉核对、补充序列、对照表。"""
import csv, json, re
from datetime import datetime, timedelta, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
RUNS, REP = HERE.parent, HERE.parents[1] / "reports"
PACK = HERE.parents[4] / "experiments/cn/2026-12-19-cn-macro-trial/runs/20261223-ledger/datapack"
PUB = RUNS / "20261224-public/raw"
CUT = "2026-12-24"
CST = timezone(timedelta(hours=8))
load = lambda p: json.loads(Path(p).read_text(encoding="utf-8"))
ms = lambda t: datetime.fromtimestamp(t / 1000, CST).strftime("%Y-%m-%d")
iso = lambda s: "-".join(x.zfill(2) for x in s.split("/"))
num = lambda x: None if x in (None, "", ".", "--", "---") else float(str(x).replace(",", ""))

cat = list(csv.DictReader(open(PACK / "catalog.csv", encoding="utf-8-sig")))
old, dup = {}, set()
for f in sorted((PACK / "series").glob("*.csv")):
    for r in csv.DictReader(open(f, encoding="utf-8-sig")):
        d = old.setdefault(r["series_id"], {})
        if r["期标"] in d:
            dup.add(r["series_id"])
        d[r["期标"]] = num(r["数值"])

new, src = {}, {}
def put(sid, series, source):
    new[sid] = {k: v for k, v in series.items() if v is not None and k <= CUT}
    src[sid] = source

# ---- Choice
ch, ex = load(RUNS / "20261224-choice/raw/choice.json"), load(RUNS / "20261224-choice/raw/extra.json")
def cc(block, code, ind="CLOSE"):
    b = block[code]
    return {iso(d): v for d, v in zip(b["dates"], b["data"][code][b["indicators"].index(ind)])}
for sid, code in dict(S189="000001.SH", S190="399006.SZ", S191="HSI.HI", S192="SPX.GI", S205="USDCNH.FX", S206="USDX.FX").items():
    put(sid, cc(ch["csd"], code), "Choice")
for sid, code in dict(S193="EMM00058124", S144="EMG00002651", S207="EMM01588169", S209="EMI01778678").items():
    put(sid, cc(ch["edb"], code, "RESULT"), "Choice")
for sid, code, ind in [("S159", "000985.CSI", "CLOSE"), ("S160", "000985.CSI", "PETTM"), ("S161", "000985.CSI", "DIVIDENDYIELDTTM"),
        ("S162", "000985.CSI", "TURN"), ("S163", "000300.SH", "PETTM"), ("S164", "000300.SH", "DIVIDENDYIELDTTM"), ("S165", "000300.SH", "TURN"),
        ("S166", "000906.SH", "PETTM"), ("S167", "000906.SH", "DIVIDENDYIELDTTM"), ("S168", "000906.SH", "TURN")]:
    put(sid, cc(ch["value"], code, ind), "Choice")
bycode = {r["代码"]: r for r in cat if r["来源"] == "Choice" and r["频率"] in "月季"}
for code in ch["monthly"]:
    if code in bycode:
        q = bycode[code]["频率"] == "季"
        put(bycode[code]["series_id"], {(f"{d[:4]}Q{(int(d[5:7])+2)//3}" if q else d[:7]): v for d, v in cc(ch["monthly"], code, "RESULT").items()}, "Choice")
put("S212", cc(ex["csd"], "NHII.NH"), "Choice（原 Wind）")

# ---- 中证官网；12-24 官网未出，用 Choice / 同花顺补收盘
csi = {}
for f in PUB.glob("csi-*.json"):
    for r in load(f)["data"]:
        d = r["tradeDate"]
        csi.setdefault(f.stem[4:], {})[f"{d[:4]}-{d[4:6]}-{d[6:]}"] = r
g = lambda c, k: {d: r[k] for d, r in csi[c].items()}
for a, b, c in [("S149", "S150", "H00300"), ("S151", "S152", "000300"), ("S153", "S154", "000906"), ("S155", "S156", "000922"), ("S157", "S158", "000688")]:
    put(a, g(c, "close"), "中证"); put(b, g(c, "tradingVol"), "中证")
fill24 = dict(S149=cc(ex["csd"], "H00300.CSI"), S151=cc(ch["csd"], "000300.SH"), S153=cc(ch["value"], "000906.SH"),
              S155=cc(ch["csd"], "000922.SH"), S157=cc(ch["csd"], "000688.SH"))
filled = []
for sid, s in fill24.items():
    if CUT not in new[sid] and s.get(CUT):
        new[sid][CUT] = round(s[CUT], 2); filled.append((sid, CUT))

# ---- 债券曲线
html = load(PUB / "curve.json")["html"]
cb = {}
for tr in re.findall(r"<tr[^>]*>(.*?)</tr>", html, re.S):
    c = [re.sub(r"<[^>]+>|\s|&nbsp;", "", x) for x in re.findall(r"<t[dh][^>]*>(.*?)</t[dh]>", tr, re.S)]
    if len(c) >= 10 and re.fullmatch(r"\d{4}-\d\d-\d\d", c[1]):
        cb.setdefault(c[0], {})[c[1]] = [num(x) for x in c[2:]]
TEN = ["3M", "6M", "1Y", "3Y", "5Y", "7Y", "10Y", "30Y"]
gov = next(v for k, v in cb.items() if "国债" in k)
mtn = next(v for k, v in cb.items() if "中短期票据" in k)
G = {t: {d: v[i] for d, v in gov.items()} for i, t in enumerate(TEN)}
for i, t in enumerate(TEN):
    put(f"S{125+i}", G[t], "中债")
M3 = {d: v[3] for d, v in mtn.items()}
bp = lambda a, b: {d: round((a[d] - b[d]) * 100, 4) for d in a if a[d] is not None and b.get(d) is not None}
put("S133", M3, "中债"); put("S134", bp(G["10Y"], G["1Y"]), "中债"); put("S135", bp(M3, G["3Y"]), "中债")
mof = {s["ycDefName"]: {ms(t): v for t, v in s["seriesData"]} for s in load(PUB / "mof-curve.json")}
put("S136", mof["2年"], "财政部"); put("S137", bp(mof["10年"], mof["2年"]), "财政部")

# ---- 资金面：日报文字与货币网
dr1, dr7 = {}, {}
for f in sorted(PUB.glob("dr-*.json")):
    t = load(f)["excerpt"]; d = f.stem[3:]
    a = re.search(r"DR001[^%]*?报([\d.]+)%", t) or re.search(r"DR001加权([\d.]+)%", t) or re.search(r"DR001[^%]*?([\d.]+)%", t)
    b = re.search(r"DR007[^%]*?报([\d.]+)%", t) or re.search(r"DR007加权([\d.]+)%", t) or re.search(r"DR007[^%]*?([\d.]+)%", t)
    dr1[d], dr7[d] = float(a[1]), float(b[1])
for r in load(PUB / "cfets-prr.json")["records"]:
    if r["productCode"] in ("DR001", "DR007"):
        (dr1 if r["productCode"] == "DR001" else dr7)["20" + r["date"]] = float(r["weightedRate"])
put("S120", dr1, "货币网/市场日报（原 Wind）"); put("S118", dr7, "货币网/市场日报（原 Wind）")
put("S121", {d: round((v - 1.25) * 100, 2) for d, v in dr1.items()}, "计算（DR001−1.25%）")
cf = lambda c, y: {r["newDateValueCN"]: num(r["maturityYieldStr"]) for r in load(PUB / f"cfets-{c}.json")["records"] if float(r["yearTermStr"]) == y}
put("S116", cf("CYCC41B", 1), "货币网（原 Wind）")
off = load(PUB / "official.json")
omo = {}
for r in off:
    m = re.search(r"隔夜([\d.]+)%([\d.]+)亿元([\d.]+)亿元", r["text"]) if r["kind"] == "omo" else None
    if m:
        omo[r["date"]] = (float(m[1]), float(m[3]))
put("S119", {d: v[0] for d, v in omo.items()}, "人民银行"); put("S123", {d: v[1] for d, v in omo.items()}, "人民银行")
lpr = {r["TRADE_DATE"][:7]: r for r in load(PUB / "lpr.json")["result"]["data"]}
put("S115", {k: r["LPR5Y"] for k, r in lpr.items()}, "东方财富")

# ---- 财政、国债
t = next(r["text"] for r in off if r["kind"] == "budget")
def fis(name):
    m = re.search(re.escape(name) + r"([\d.]+)亿元，同比(增长|下降)([\d.]+)%", t)
    return float(m[1]), float(m[3]) * (1 if m[2] == "增长" else -1)
for name, lv, gr in [("1-11月，全国一般公共预算收入", "S067", "S068"), ("1-11月，全国一般公共预算支出", "S069", "S061"),
        ("1-11月，全国政府性基金预算收入", "S070", "S071"), ("1-11月，全国政府性基金预算支出", "S072", "S073"),
        ("国有土地使用权出让收入", "S074", "S075")]:
    a, b = fis(name); put(lv, {"2026-11": a}, "财政部"); put(gr, {"2026-11": b}, "财政部")
auc = []
for r in off:
    m = re.search(r"计划续?发行([\d.]+)亿元，实际续?发行面值金额([\d.]+)亿元", r["text"]) if r["kind"] == "auction" else None
    if m:
        kind = next(k for k in ("记账式附息", "记账式贴现", "超长期特别国债", "中央金融机构注资特别国债") if k in r["text"][r["text"].find("来源："):][:80])
        auc.append((r["date"], kind, float(m[1]), float(m[2])))
def month(rows):
    s = lambda k: round(sum(x[3] for x in rows if x[1] == k), 4)
    return [len(rows), round(sum(x[2] for x in rows), 4), round(sum(x[3] for x in rows), 4), s("记账式附息"), s("记账式贴现"),
            s("超长期特别国债"), s("中央金融机构注资特别国债"), 13000 + s("超长期特别国债"), 3000 + s("中央金融机构注资特别国债")]
SID = [f"S{i:03d}" for i in range(76, 85)]
for sid, v in zip(SID, month(auc)):
    put(sid, {"2026-12": v}, "财政部")
auc15 = dict(zip(SID, month([x for x in auc if x[0] <= "2026-12-15"])))

# ---- 统计局
for f, name, sid in [("service0", "累计同比", "S023"), ("service0", "当月同比", "S022"), ("trade0", "出口总值", "S019"), ("trade0", "进口总值", "S021"), ("youth", "16—24岁", "S024")]:
    put(sid, {f"{p['code'][:4]}-{p['code'][4:6]}": num(v["value"]) for p in load(PUB / f"nbs-{f}.json")["data"] for v in p["values"] if name in v["i_showname"]}, "统计局")

# ---- 交易所、上金所、同花顺、新浪
put("S146", {d: num(next(r["TRADE_AMT"] for r in v if r["PRODUCT_CODE"] == "17")) for d, v in load(PUB / "sse.json").items() if v}, "上交所官网（原 Wind）")
put("S147", {d: num(next(r["cjje"] for r in v if r["lbmc"] == "股票")) for d, v in load(PUB / "szse.json").items() if v}, "深交所官网（原 Wind）")
put("S213", {r[0]: r[2] for r in load(PUB / "sge-au9999.json")["time"]}, "上金所官网（原 Wind）")
hx = {i["thscode"]: i["item"] for i in load(RUNS / "20261224-hithink/raw/index.json")["data"]["item"]}
hs = lambda c, k: {ms(r["date_ms"]): r[k] for r in hx[c]}
put("S181", hs("000300.SH", "turnover"), "同花顺"); put("S182", hs("000906.SH", "turnover"), "同花顺")
for i, (c, k) in enumerate((c, k) for c in ("883421.TI", "883957.TI") for k in ("close_price", "volume", "turnover")):
    put(f"S{183+i}", hs(c, k), "同花顺")
hf = lambda c, k: {ms(r["timestamp"]): r[k] for r in load(RUNS / f"20261224-hithink/raw/{c}.json")["data"]["item"]}
for sid, k in dict(S210="close_price", S216="volume", S217="turnover").items():
    put(sid, hf("CUZL.SHF", k), "同花顺")
au = load(PUB / "sina-AU0.json")["rows"]
for sid, k in dict(S218="c", S219="v", S220="o", S221="h", S222="l", S223="p").items():
    put(sid, {r["d"]: num(r[k]) for r in au}, "新浪期货")
dec = [v for d, v in new["S218"].items() if d >= "2026-12-01"]
nov = [v for d, v in new["S218"].items() if d.startswith("2026-11")]
put("S224", {"2026-11": nov[-1], "2026-12": dec[-1]}, "新浪期货"); put("S225", {"2026-11": round(sum(nov) / len(nov), 5), "2026-12": round(sum(dec) / len(dec), 5)}, "新浪期货")

# ---- 海外与指数
def fred(c):
    return {r["observation_date"]: num(r[c]) for r in csv.DictReader(open(PUB / f"fred-{c}.csv"))}
for sid, c in dict(S198="DEXCHUS", S199="DFF", S200="DFII10", S201="DGS10", S202="DGS2", S203="DTWEXBGS", S214="DCOILBRENTEU").items():
    put(sid, fred(c), "FRED")
for sid, c in dict(S197="CPIAUCNS", S204="PAYEMS", S215="PCOPPUSDM").items():
    put(sid, {k[:7]: v for k, v in fred(c).items()}, "FRED")
put("S195", {r["showDate"]: num(r["cfetsIndexRateStr"]) for r in load(PUB / "cfets-index.json")["records"]}, "货币网（原 Wind）")

# ======== 比对
def write(name, head, rows):
    with open(REP / name, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f, lineterminator="\n"); w.writerow(head); w.writerows(rows)
fmt = lambda v: "" if v is None else (str(int(v)) if float(v).is_integer() else repr(round(v, 6)))
meta = {r["series_id"]: r for r in cat}
MONTH_REPLACE = set(SID) | {"S224", "S225"}          # 12 月未完月，重算后替换旧值
STOP = {"S117": "2026-11-02 起政策利率改隔夜，7 天固定利率序列停更", "S122": "同 S117，仅有 10 月末两日"}
WIND = "Wind 积分用尽，取不到；没有口径相同的公开来源"
NOREL = {**{f"S{i:03d}": WIND for i in [124, *range(138, 144)]}, "S145": WIND, "S194": WIND + "（新浪在岸价 12-15 与 Wind 不同，不拼接）",
         "S208": WIND + "；同标的看 S207", "S211": WIND + "；同标的看 S210"}
MON = {**{f"S{i:03d}": "统计局 12-27 发布 1–11 月工业利润" for i in (13, 14, 15)}, **{f"S{i:03d}": "11 月地方债数据财政部未发布" for i in (62, 64, 65, 66)},
       "S028": "11 月值 Choice 未更新", "S215": "IMF 11 月铜价"}
inv, add, over = [], [], []
for r in cat:
    sid = r["series_id"]; o = old[sid]; n = new.get(sid, {}); last = max(o)
    common = sorted(set(o) & set(n)); rep = sid in MONTH_REPLACE
    ck = [d for d in common if not (rep and d == "2026-12")]
    diffs = [(d, o[d], n[d]) for d in ck if o[d] is None or abs(o[d] - n[d]) > max(1e-6, abs(o[d]) * 1e-7)]
    fresh = [d for d in sorted(n) if d > last or (d not in o and d >= "2026-12-01") or (rep and d == "2026-12")]
    if sid not in dup:
        for d in fresh:
            s = src[sid] + ("" if (sid, d) not in filled else "；当日取 Choice")
            s += "；该日只有两位小数" if d == "2026-12-18" and sid in ("S118", "S120", "S121") else ""
            act = "替换" if d in o else ("补空" if d < last else "追加")
            add.append([sid, r["指标"], d, fmt(n[d]), r["单位"], s, act])
    if ck and sid not in dup:
        mx = max((abs(b - a) for _, a, b in diffs if a is not None), default=0)
        over.append([sid, r["指标"], r["来源"], src[sid], len(ck), ck[0], ck[-1], len(diffs), fmt(mx), "; ".join(f"{d} {fmt(a)}→{fmt(b)}" for d, a, b in diffs[:6])])
    daily = r["频率"] in "日周"
    if fresh:
        st, why = "已更新", ""
        if daily and max(n) < CUT and sid not in STOP: why = f"来源最新只到 {max(n)}"
    elif sid in STOP: st, why = "停更", STOP[sid]
    elif sid in NOREL: st, why = "未更新", NOREL[sid]
    elif sid in MON: st, why = "无新发布", MON[sid]
    elif r["频率"] in "季年": st, why = "无新发布", "12-16 至 12-24 没有新一期"
    elif not daily: st, why = "无新发布", "11 月值已在旧数据中，12 月值明年 1 月发布"
    else: st, why = "未更新", "待查"
    inv.append([sid, r["指标"], r["频率"], r["来源"], last, "是" if (daily and sid not in STOP) or fresh else "否", max(list(o) + fresh), st, src.get(sid, "") if fresh else "", len(fresh), "是" if n else "否", why])
write("盘点.csv", ["series_id", "指标", "频率", "原来源", "旧截止", "12-16后应有新值", "新截止", "结果", "本次来源", "新增观测数", "本次是否重取", "说明"], inv)
write("新增观测.csv", ["series_id", "指标", "期标", "数值", "单位", "来源", "处理"], add)
write("重叠核对.csv", ["series_id", "指标", "旧来源", "新来源", "重叠期数", "首", "末", "不一致期数", "最大绝对差", "不一致明细（旧→新，至多6条）"], over)

# ======== 交叉核对：另一来源
sina = lambda n: {r["date"]: num(r["close"]) for r in load(PUB / f"sina-{n}.json")["rows"]}
cu0 = {r["d"]: num(r["c"]) for r in load(PUB / "sina-CU0.json")["rows"]}
fxs = lambda n: {x.split(",")[0]: num(x.split(",")[4]) for x in (PUB / f"sina-{n}.json").read_text().split("|")[1:]}
hsi = {r[0]: num(r[2]) for r in load(PUB / "qq-HSI.json")["data"]["hkHSI"]["day"]}
frr = {}
for r in load(PUB / "cfets-frr.json")["records"]:
    frr[r["lfiProducDate"]] = r
def shfe(day, prod):  # 当日成交量最大的合约
    q = [x for x in load(PUB / f"shfe-{day.replace('-','')}.json")["o_curinstrument"] if x["PRODUCTID"].strip() == prod and str(x["DELIVERYMONTH"]).isdigit()]
    return max(q, key=lambda x: num(x["VOLUME"]) or 0)
SH = ["2026-12-11", "2026-12-15", "2026-12-23", "2026-12-24"]
pairs = [("沪深300收盘", new["S151"], "中证", hs("000300.SH", "close_price"), "同花顺"), ("沪深300收盘", {d: round(v, 2) for d, v in cc(ch["csd"], "000300.SH").items() if v}, "Choice", hs("000300.SH", "close_price"), "同花顺"),
    ("恒生指数", new["S191"], "Choice", hsi, "腾讯"), ("标普500", new["S192"], "Choice", fred("SP500"), "FRED"), ("VIX", new["S144"], "Choice", fred("VIXCLS"), "FRED"),
    ("美元指数", new["S206"], "Choice", fxs("DINIW"), "新浪"), ("离岸人民币", new["S205"], "Choice", fxs("USDCNH"), "新浪"),
    ("布伦特连续收盘", new["S207"], "Choice", sina("OIL"), "新浪"), ("COMEX黄金", new["S209"], "Choice", sina("GC"), "新浪"),
    ("沪铜主连", new["S210"], "同花顺", cu0, "新浪"), ("沪金主连", new["S218"], "新浪", hf("AUZL.SHF", "close_price"), "同花顺"),
    ("沪铜主连", new["S210"], "同花顺", {d: num(shfe(d, "cu_f")["CLOSEPRICE"]) for d in SH}, "上期所主力合约"),
    ("沪金主连", new["S218"], "新浪", {d: num(shfe(d, "au_f")["CLOSEPRICE"]) for d in SH}, "上期所主力合约"),
    ("Au99.99", new["S213"], "上金所", cc(ex["csd"], "AU9999.SGE"), "Choice"),
    ("国债10Y", G["10Y"], "中债", mof["10年"], "财政部"), ("国债3Y", G["3Y"], "中债", mof["3年"], "财政部"),
    ("国债10Y", G["10Y"], "中债", cf("CYCC000", 10), "货币网"), ("国债3Y", G["3Y"], "中债", cf("CYCC000", 3), "货币网"),
    ("1年LPR", {k: v for k, v in new["S113"].items()}, "Choice", {k: r["LPR1Y"] for k, r in lpr.items()}, "东方财富")]
xc = []
for n, a, sa, b, sb in pairs:
    c = sorted(d for d in set(a) & set(b) if a[d] is not None and b[d] is not None and d >= "2026-12-01") if n != "1年LPR" else sorted(set(a) & set(b))
    df = [(d, a[d], b[d]) for d in c if round(abs(a[d] - b[d]), 6) > 0.0100001 * (1 if a[d] > 20 else .01)]
    mx = max((abs(a[d] - b[d]) for d in c), default=0)
    e = c[-1] if c else ""
    xc.append([n, sa, sb, len(c), e, fmt(a[e]) if e else "", fmt(b[e]) if e else "", len(df), fmt(mx), "; ".join(f"{d} {fmt(x)}/{fmt(y)}" for d, x, y in df[:8])])
write("交叉核对.csv", ["指标", "来源A", "来源B", "共同期数", "最近共同日", "A值", "B值", "不一致期数", "最大绝对差", "不一致明细"], xc)

# ======== 补充序列：不在 datapack 内
sup = []
def s(name, d, unit, source, note=""):
    sup.extend([name, k, fmt(v), unit, source, note] for k, v in sorted(d.items()) if v is not None and k >= "2026-12-01")
for c, n in (("B00Y.ICE", "布伦特连续"), ("B27G.ICE", "布伦特2027年2月合约"), ("B27H.ICE", "布伦特2027年3月合约")):
    b = ch["csd"] if c == "B00Y.ICE" else ex["csd"]
    s(n + "收盘", cc(b, c), "美元/桶", "Choice " + c); s(n + "结算", cc(b, c, "CLEAR"), "美元/桶", "Choice " + c)
for c, n in (("CYCC82B", "中短票AAA"), ("CYCC82D", "中短票AA+"), ("CYCC82E", "中短票AA"), ("CYCC83E", "无担保企业债AA(2)"), ("CYCC000", "国债")):
    s(f"货币网3年{n}到期收益率", cf(c, 3), "%", "货币网 " + c, "与中证曲线（S124、S138–143）不是同一条，不拼接")
for c, n in (("HSCEI.HI", "恒生中国企业指数"), ("HSTECH.HI", "恒生科技指数"), ("H00922.CSI", "中证红利全收益")):
    s(n, cc(ex["csd"], c), "点", "Choice " + c)
s("科创50全收益", g("000688CNY01", "close"), "点", "中证 000688CNY01")
for c, n in (("DGS30", "美国30年期国债收益率"), ("DFEDTARU", "联邦基金目标上限"), ("DFEDTARL", "联邦基金目标下限"), ("T10YIE", "美国10年盈亏平衡通胀率")):
    s(n, fred(c), "%", "FRED " + c)
write("补充序列.csv", ["名称", "期标", "数值", "单位", "来源", "说明"], sup)

# ======== 对照表
def upto(sid, day):
    m = {**old[sid], **{d: v for d, v in new.get(sid, {}).items() if d not in old[sid]}} if day == CUT else old[sid]
    if day == CUT and sid in MONTH_REPLACE: m = {**m, "2026-12": new[sid]["2026-12"]}
    k = [d for d in m if d <= day and m[d] is not None]
    return (max(k), m[max(k)]) if k else ("", None)
cmp_ = []
for r in cat:
    sid = r["series_id"]
    if sid in dup or r["频率"] not in "日周" or sid in STOP: continue
    # 旧值统一取 12-15（或之前最近一日）；旧数据没到 12-15 的，用本次补上的 12-15
    m = {**new.get(sid, {}), **old[sid]}
    k = [d for d in m if d <= "2026-12-15" and m[d] is not None]; d0 = max(k); d1, v1 = upto(sid, CUT)
    v0 = m[d0]; u = r["单位"]
    dv = v1 - v0
    ch_ = f"{dv*100:+.2f}bp" if u == "%" and sid not in ("S145", "S161", "S162", "S164", "S165", "S167", "S168") else (f"{dv:+.2f}bp" if u == "bp" else (f"{dv:+.4f}pct" if u == "%" else f"{dv/v0*100:+.2f}%"))
    cmp_.append([sid, r["指标"], u, d0, fmt(v0), d1, fmt(v1), ch_ if d1 != d0 else "未更新"])
write("对照表.csv", ["series_id", "指标", "单位", "基期", "基期值", "最新日", "最新值", "变化"], cmp_)

if __name__ == "__main__":
    from collections import Counter
    print("重复期标(面板)", dup); print(Counter(x[7] for x in inv), "新增", len(add), Counter(x[6] for x in add), "补充", len(sup))
    print("拍卖至12-15复算 vs 旧", [(k, v, old[k]["2026-12"]) for k, v in auc15.items() if abs(v - old[k]["2026-12"]) > 1e-6] or "一致", "| 至12-24", month(auc))
    print("待查", [x[:2] for x in inv if x[-1] == "待查"])
    print("DR", dr1, dr7); print("OMO", omo)
    print("== 重叠不一致"); [print(x) for x in over if x[7]]
    print("重叠合计", len(over), "条", sum(x[4] for x in over), "期")
    print("== 交叉"); [print(x) for x in xc]
    print("== 对照"); [print(*x) for x in cmp_]
    print("== 新月度"); [print(*x) for x in add if len(x[2]) == 7]
    print("== 未到12-24"); [print(x[0], x[1], x[6], x[11]) for x in inv if x[2] in "日周" and x[6] < CUT]
