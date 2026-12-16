"""Offline catalog of validated observations. No vendor or network calls."""
import csv
import hashlib
import json
import math
import os
from collections import defaultdict
from datetime import date
from decimal import Decimal
from pathlib import Path

from macrolab import REPO, ids, manifest

here = Path(__file__).resolve().parent
reports = here.parents[1] / "reports"
runs = here.parent
old = REPO / "experiments/cn/2026-10-macro-report/runs/20261016-choice/raw"
ledger = reports / "数据台账.csv"
page = reports / "数据总览.html"
inputs = set()
series = {}
issues = []
N, P, M, C, W, B, I, T, S = "统计局 人民银行 财政部 Choice Wind 中债 中证 同花顺 新浪期货".split()
G, A, H, F, L, R, D, E, U, X = "增长与就业 物价与景气 投资与地产 财政与政府债 货币与信用 政策与资金面 债券与利差 股票与估值 汇率与海外 商品与黄金".split()
groups = [G, A, H, F, L, R, D, E, U, X]


def read(path):
    inputs.add(path)
    return path.read_text(encoding="utf-8-sig")


def rows(file):
    path = file if isinstance(file, Path) else reports / (file + ".csv")
    data = csv.DictReader(read(path).splitlines())
    for row in data:
        yield path, row[data.fieldnames[0]], row


def period(t, freq):
    t = t.replace("/", "").replace("-", "")
    if freq == "年":
        return t[:4]
    if freq == "季":
        return t if "Q" in t else t[:4] + "Q" + str((int(t[4:6])+2)//3)
    if freq == "月":
        return date(int(t[:4]), int(t[4:6]), 1).isoformat()[:7]
    return date.fromisoformat(t).isoformat()


def start(t):
    if "Q" in t:
        return date(int(t[:4]), 3*int(t[-1])-2, 1)
    return date.fromisoformat(t + {4:"-01-01", 7:"-01", 10:""}[len(t)])


def put(path, t, value, group, name, freq, source, unit, column, code="", note="",
        member="", region="中国", calc=False):
    if value in ("", None, ".") or not math.isfinite(float(value)):
        return
    key = group, name, freq, source
    r = series.setdefault(key, dict(region=region, unit=unit, calc=calc, dates=set(),
                                    files=set(), columns=set(), codes=set(), notes=set()))
    assert (region, unit) == (r["region"], r["unit"]), key
    stamp = period(t, freq)
    r["dates"].add((stamp, member))
    # Prefer Beijing for the 70-city panel. For repeated snapshots the last
    # input at the same period wins (October Choice is processed first).
    key_sample = (stamp, member == "北京", member)
    if "sample" not in r or key_sample >= r["sample"][0]:
        r["sample"] = (key_sample, str(value), str(path.relative_to(REPO)))
    r["files"].add(str(path.relative_to(REPO)))
    r["columns"].add(column)
    if code:
        r["codes"].add(code)
    if note:
        r["notes"].add(note)


def wide(file, group, freq, source, specs, note="", prefix=""):
    for path, t, row in rows(file):
        for col, name, unit, *calc in specs:
            put(path, t, row[col], group, prefix+name, freq, source, unit, col,
                note=note, calc=bool(calc))


# Explicit crosswalks keep unlike definitions separate even if labels are similar.
choice = {
    "增长": G, "收入": G, "就业": G, "外贸": G, "景气": A, "价格": A,
    "投资": H, "地产": H, "财政": F, "信用": L, "利率": R,
    "汇率": U, "商品": X, "风险": E
}
aliases = {
    "GDP:不变价:同比":"实际GDP同比", "PMI":"制造业PMI", "PMI:新出口订单":"制造业PMI新出口订单",
    "非制造业PMI:商务活动":"非制造业商务活动指数", "出口金额:同比":"出口同比（人民币）",
    "进口金额:同比":"进口同比（人民币）", "贷款市场报价利率(LPR):1年":"1年LPR",
    "财政预算支出:累计同比":"一般公共预算支出累计同比",
    "发行地方政府债券:按用途划分:发行新增专项债券:累计值":"新增专项债券累计",
    "固定资产投资完成额:制造业:累计同比":"制造业投资累计同比",
    "城镇固定资产投资完成额:基础设施(不含电力):累计同比":"基建投资累计同比（不含电力）",
    "期货收盘价(连续):ICE布油":"布伦特原油连续期货收盘",
    "期货收盘价(连续):COMEX黄金":"COMEX黄金连续期货收盘",
    "PPI:全部工业品:同比":"PPI同比",
}
prior = json.loads(read(old/"edb.json"))
for meta in ids.load():
    code, freq = meta["id"], meta["frequency"]
    path = runs/"20261215-choice/raw"/(code+".json")
    data = json.loads(read(path))
    if not data["values"]:
        assert meta["status"] == "no_data"
        issues.append((meta["name"], freq, C, code, "未返回", "仅有元数据，未计入实取", path))
        continue
    label = meta["name"].removeprefix("(停止)").removeprefix("中国:")
    group = choice[meta["dimension"]]
    name = aliases.get(label, label.replace(":", ""))
    unit = data["meta"]["Data"][code][2][0] or "点"
    if unit == "USD/CNY":
        unit = "人民币/美元"
    note = "该 ID 停更" if meta["status"] == "discontinued" else ""
    if name == "M1同比":
        note = "涉及 M1 口径调整，跨期比较须核对"
    if name == "工业增加值同比":
        note = "1–2 月合并发布"
    for f, block in [(old/"edb.json",prior.get(code)), (path,data["values"][code])]:
        if block:
            for t, val in zip(block["dates"],block["data"][code][0],strict=True):
                put(f,t,val,group,name,freq,C,unit,label,code,note,
                    region="美国" if "VIX" in name else "全球" if group==X else "中国")

nbs = {
    "国内生产总值当季值":(G,"GDP当季现价","亿元"),
    "国内生产总值指数":(G,"实际GDP同比","%"),
    "国内生产总值环比增长速度":(G,"GDP环比","%"),
    "居民人均可支配收入累计值":(G,"居民人均可支配收入累计","元"),
    "居民人均可支配收入累计增长":(G,"居民人均可支配收入累计增长","%"),
    "工业产能利用率制造业当季值":(A,"制造业产能利用率","%"),
    "工业产能利用率当季值":(A,"工业产能利用率","%"),
    "制造业采购经理指数":(A,"制造业PMI","%"),
    "设备工器具购置固定资产投资额累计增长":(H,"设备工器具购置投资累计同比","%"),
}
for p,t,r in rows("补充-nbs.原始序列"):
    k = r["指标"].split(" ")[0]
    if k.startswith("利润总额"):
        g,n,u = G,"规上工业企业"+k,"%" if "增长" in k else "亿元"
    elif k in nbs:
        g,n,u = nbs[k]
    else:
        g,n,u = A,k if "商务活动" in k else "制造业PMI"+k.removesuffix("指数"),"%"
    note = "当季指数减 100" if k=="国内生产总值指数" else "历年实际增速口径待核" if k.endswith("收入累计增长") else ""
    val = Decimal(r["数值"]) - 100 if k=="国内生产总值指数" else r["数值"]
    put(p,t,val,g,n,"季" if "Q" in t else "月",N,u,r["指标"],r["ID"],note,calc=(k=="国内生产总值指数"))
wide("补充-nbs.GDP",G,"季",N,[("名义同比%","名义GDP同比","%",1),("隐含平减指数同比%","GDP隐含平减指数同比","%",1)])
wide("补充-nbs.PMI",A,"月",N,[("新订单减库存点数","制造业PMI新订单减库存","点",1)])
wide("补充-nbs.发布补录",H,"月",N,[("累计同比%","设备工器具购置投资累计同比","%")])
wide("追补-gap.投资发布",H,"月",N,[
    ("制造业投资累计同比%","制造业投资累计同比","%"),
    ("基建不含电力累计同比%","基建投资累计同比（不含电力）","%"),
    ("现行基建累计同比%","基建投资累计同比（含电力）","%")],"按发布稿，基建新旧口径分列")
lookup = {x["key"].split("_",1)[-1]:x["id"] for x in ids.load("a-stock-data")}
for p,t,r in rows("月度补充-a-stock-data"):
    k = r["原指标或系列"]
    if "价格指数" in k:
        g = A
        n = ("核心CPI" if "不包括" in k else "PPI" if "出厂" in k else "CPI")+("同比" if "上年" in k else "环比")
    elif "LPR" in k:
        g,n = R,k
    elif "总值" in k:
        g,n = G,k[:2]+"同比（美元）"
    elif "服务业" in k:
        g,n = G,k.split(" ")[0]
    else:
        g,n = H,{"制造":"制造业投资","房地":"房地产开发投资","新建":"新建商品房销售面积"}[k[:2]]+"累计同比"
    put(p,t,r["百分数值"],g,n,"月","东方财富" if g==R else N,"%",k,lookup["lpr" if g==R else k],calc=("价格指数" in k))

for p,t,r in rows("追补-housing.城市"):
    for k in ["环比%","同比%"]:
        put(p,t,r[k],H,"70城二手住宅价格"+k[:2],"月",N,"%",k,member=r["城市"],note="城市面板，按城市和月份计观测",calc=True)
wide("追补-housing.涨跌",H,"月",N,[(k+"城市","70城二手住宅价格"+k+"城市数","城",1) for k in ["上涨","持平","下跌"]])
for p,t,r in rows("补充-fiscal"):
    for k,v in r.items():
        if k=="所属月" or k.endswith(("日期","网址")):
            continue
        n = k.removeprefix("全国").replace("同比%","累计同比") if "%" in k else k.removeprefix("全国")+"累计"
        put(p,t,v,F,n,"月",M,"%" if "%" in k else "亿元",k,note="预算与基金收支 1–2 月合并" if "债券" not in k else "发行额，未扣还本")
for file,freq in [("追补-central","月"),("追补-central.annual","年")]:
    for p,t,r in rows(file):
        for k,v in list(r.items())[1:]:
            if k!="来源":
                put(p,t,v,F,"中央国债 · "+k,freq,M,"份" if k=="公告数" else "亿元",k,
                    note="按公告月汇总，12 月仅至 15 日，非全口径" if freq=="月" else "年度口径",calc=(freq=="月" or k=="发行减还本"))
for p,t,r in rows("补充-pboc"):
    for k,v in list(r.items())[1:]:
        n = k if k.endswith(("余额","增量")) else "社融 · "+k+"净融资" if k=="政府债券" else "社融 · "+k+"增量"
        put(p,t,v,L,n,"月",P,"亿元",k)

wind = ids.lookup("wind-extra")
wind_names = {
    "期货收盘价(活跃合约):阴极铜":(X,"沪铜主连收盘","同花顺少 2026-12-11，重合 714 日收盘相同"),
    "中国:中短票据到期收益率(AA+):3年":(D,"中证3年AA+中短票收益率",""),
    "中国:工业产能利用率:当季值":(A,"工业产能利用率",""),
    "CFETS:即期汇率:美元兑人民币":(U,"美元兑人民币在岸即期","按美元兑人民币报价标注，原接口未标单位"),
    "南华工业品指数":(X,"南华工业品指数",""),
    "CFETS人民币汇率指数":(U,"CFETS人民币汇率指数",""),
    "上海金交所:收盘价:黄金现货:Au9999":(X,"黄金现货 Au99.99 收盘","仅供对照，国内黄金采用沪金主连"),
    "韩国:出口金额:商品贸易:同比":(U,"韩国商品出口同比","全球景气代理"),
    "中国:两融交易额占A股交易额比重":(E,"两融交易额占A股交易额比重","新闻整理"),
    "上证所:股票成交金额":(E,"上交所股票成交额","含非 A 股"),
    "深交所:股票成交金额":(E,"深交所股票成交额","含非 A 股"),
    "中国:同业存单到期收益率(AAA):1年":(R,"1年AAA同业存单收益率",""),
    "中国:逆回购利率:7天":(R,"7天逆回购固定利率","2026-10-30 后停止续填"),
    "DR007":(R,"DR007","11 月起保留作跨期观察"),
    "上证所:A股:换手率":(E,"上证A股换手率","仅上交所"),
}
for p,t,r in rows("补充-market.Wind"):
    code,k = r["代码"],r["指标"]
    if "新增人民币贷款" in k:
        g,n,note = L,"新增人民币贷款 · "+k.split(":")[3]+k.split(":")[4],"当月流量"
    else:
        g,n,note = wind_names[k]
    put(p,t,r["值"],g,n,wind[code]["frequency"],W,r["单位"] or "人民币/美元",k,code,note,
        region="全球" if "韩国" in n else "中国")
early = {
    "期货收盘价(连续):IPE布油":(X,"布伦特原油连续期货收盘"),
    "中国:固定资产投资完成额:制造业:累计同比":(H,"制造业投资累计同比"),
    "中国:固定资产投资完成额:基础设施建设(Wind衍生计算):累计同比":(H,"基建投资累计同比（Wind衍生）")
}
for file in ["rates","invest"]:
    path = runs/"20261215-wind/raw"/(file+".json")
    for item in json.loads(json.loads(read(path))["content"][0]["text"])["metrics"]:
        m = item["meta"]
        if m["name"] not in early:
            continue
        g,n = early[m["name"]]
        for t,v in zip(item["date"],item["value"],strict=True):
            put(path,t,v,g,n,m["freq"],W,m["unit"],m["name"],m["code"],
                "未确认可替代统计局口径" if "衍生" in n else "", region="全球" if g==X else "中国")
for x in ids.load("wind-overnight"):
    col,n = ("DR001(%)","DR001") if x["key"]=="dr001" else ("隔夜逆回购(%)","隔夜逆回购固定利率")
    for p,t,r in rows("政策利率-overnight"):
        put(p,t,r[col],R,n,"日",W,"%",col,x["id"])
wide("政策利率-overnight",R,"日",W,[("同期限利差(bp)","资金利率减同期限政策利率","bp",1)],"2026-11-02 从7天切换至隔夜，不计作降息")
for file in ["追补-omo","追补-omo.20261216"]:
    for p,t,r in rows(file):
        for k,n,u in [("操作利率(%)","固定利率","%"),("中标量(亿元)","中标量","亿元")]:
            put(p,t,r[k],R,r["固定利率逆回购期限"]+"逆回购"+n,"日",P,u,k,note="仅固定利率操作日")

wide("补充-market.中债",D,"日",B,[
    *((term+"%","国债收益率 "+term,"%") for term in "3M 6M 1Y 3Y 5Y 7Y 10Y 30Y".split()),
    ("AAA中短票3Y%","中债3年AAA中短票收益率","%"),
    ("10Y-1Y(bp)","国债利差 10Y−1Y","bp",1),
    ("AAA中短票-国债3Y(bp)","中债3年AAA中短票利差","bp",1)])
wide("追补-gap.国债",D,"日",M,[
    *(("财政部"+term+"年%","国债收益率 "+term+"Y","%") for term in ["2","3","10"]),
    ("10年减2年bp","国债利差 10Y−2Y","bp",1)],"与中债10年在 2024-01-04 差 0.01 bp")
gap_ids = {x["key"]:x for x in ids.load("market-gap")}
for k,term in [("gov","国债"),("aa","AA企业债"),("aaa","AAA中短票")]:
    for p,t,r in rows("追补-gap.中证信用"):
        col = term+"3Y%"
        put(p,t,r[col],D,"中证3年"+term+"收益率","日",W,"%",col,gap_ids[k]["id"])
wide("追补-gap.中证信用",D,"日",W,[(t+"利差bp","中证3年"+t+"利差","bp",1)
    for t in ["AA企业债","AAA中短票","AA+中短票"]],"相对中证同期限国债，与中债分列")

fred = ids.lookup("fred")
for p,t,r in rows("补充-market.FRED"):
    code,n = r["代码"],r["指标"]
    assert n==fred[code]["name"]
    monthly = any(s in n for s in ["CPI","非农","月均"])
    unit = next((v for k,v in [("指数","点"),("非农","千人"),("铜","美元/吨"),("原油","美元/桶"),("汇率","人民币/美元")] if k in n),"%")
    g = X if "铜" in n or "原油" in n else U
    put(p,t,r["原始值"],g,n,"月" if monthly else "日","FRED",unit,n,code,region="全球" if g==X else "美国")
eq = {x["id"]:x["name"] for x in ids.load("market-csi")}
for p,t,r in rows("补充-market.中证"):
    code = r["指数代码"]
    for col,u in [("收盘","点"),("成交股数","股")]:
        put(p,t,r[col],E,eq[code]+("成交量" if u=="股" else col),"日",I,u,col,code,"保留零成交记录")
eq2 = {x["id"]:x["name"] for x in gap_ids.values()}
for p,t,r in rows("追补-gap.指数"):
    code = r["代码"]
    for col,n,u in [("收盘","收盘","点"),("PE_TTM","市盈率 TTM","倍"),("股息率TTM%","股息率 TTM","%"),("换手率%","换手率","%")]:
        note = ("部分日期为空" if eq2[code]=="沪深300" else "不能代替全市场换手率") if n=="换手率" else ""
        put(p,t,r[col],E,eq2[code]+n,"日",C,u,col,code,note)
for p,t,r in rows("补充-market.估值"):
    for col,u in [("市盈率(倍)","倍"),("股息率%","%")]:
        put(p,t,r[col],E,r["名称"]+col[:3],"月",W,u,col,r["返回代码"],"算法未确认，不能当作前瞻或 TTM")
wide("补充-market.股债",E,"月",W,[("沪深300全收益","沪深300全收益月末","点"),("中债新综合财富总值","中债新综合财富总值月末","点"),
    ("月收益相关12M","股债收益相关性 12M","系数",1),("月收益相关36M","股债收益相关性 36M","系数",1)],"Wind 按名称匹配，债券代码待独立核验")
for p,t,r in rows("补充-hithink.行情"):
    base = r["名称"]
    g = X if "主连" in base else E
    for col,n,u in [("收盘","收盘",{"沪铜主连":"元/吨","沪金主连":"元/克"}.get(base,"点")),
                    ("成交量原值","成交量","手" if g==X else "股"),("成交额原值","成交额","元")]:
        note = {"沪铜主连":"缺 2026-12-11","沪金主连":"与新浪收盘差异 97 日，禁止直接拼接"}.get(base,"成交额不代表换手率")
        if g == X and col != "收盘":
            note += "。单位按合约和成交额推定，接口未标"
        put(p,t,r[col],g,base+n,"日",T,u,col,r["代码"],note)
for p,t,r in rows("追补-gap.黄金主连"):
    for k,v in list(r.items())[2:]:
        put(p,t,v,X,"沪金主连"+k.replace("元每克",""),"日",S,"手" if "量" in k else "元/克",k,r["代码"],"主用 AU0，未复权，换月跳空影响涨跌幅")
wide("追补-gap.黄金月度",X,"月",S,[("末次收盘","沪金主连月末收盘","元/克",1),("平均收盘","沪金主连月均收盘","元/克",1),
    ("末价同比%","沪金主连月末收盘同比","%",1)],"2026-12 未完月，末价同比未计算")
for p,t,r in rows("追补-gap.上期所核对"):
    for k,u in [("交易所收盘","元/克"),("交易所成交量","手")]:
        put(p,t,r[k],X,"沪金最大成交量合约"+k[3:],"日","上期所",u,k,r["交割月"],"仅三个抽查日")
old_names = ids.lookup("choice-market")
for p,_,r in rows(old/"market_close.csv"):
    code = r["CODES"]
    meta = old_names[code]
    n = meta["name"]
    g = U if "美元" in n else E
    put(p,r["DATES"],r["CLOSE"],g,n+"收盘","日",C,meta["unit"],
        "CLOSE",code,"10 月样本" if code not in eq2 else "",region=meta["region"])
# The original market run compared all these month ends with Wind within 0.01.
ends = {}
for p,t,r in rows("补充-market.中证"):
    if eq[r["指数代码"]]=="沪深300全收益" and t<"20261201":
        ends[t[:6]]=max(ends.get(t[:6],("",0,"")), (t,float(r["收盘"]),r["指数代码"]))
for path,t,r in rows("补充-market.股债"):
    day,value,code = ends[t.replace("-","")]
    assert abs(value-float(r["沪深300全收益"]))<=0.01
    put(reports/"补充-market.中证.csv",day,value,E,"沪深300全收益月末","月",I,"点","收盘",code,
        "日线取完整月末，逐月核对 Wind 误差不超过 0.01 点",calc=True)

gaps = [
    ("A股全市场换手率","日","沪深京成交额缺匹配分母，中证全指仅作代理"),
    ("沪深300、中证800 前瞻 PE","未定","已有 TTM 和月度市盈率，均不能填补前瞻口径"),
    ("2026 年中央国债全口径净融资","年","招标面值与社融政府债净融资均不能替代"),
    ("早期 DR001","日","缺 2021-12-15 前的历史，当前已取部分另列"),
    ("跨指标历史首发与修订版次","多频","部分有发布日期，未建立完整的历史版本库"),
]
for name,freq,note in gaps:
    issues.append((name,freq,"","","待补",note,reports.parent/"README.md"))


def describe(freq, dates):
    days = sorted({t for t,_ in dates})
    if freq in ("日","周"):
        pauses = [(a,b) for a,b in zip(days,days[1:]) if (start(b)-start(a)).days>21]
        return ("存在超过 21 天的间隔，如 %s 至 %s" % pauses[0]) if pauses else "未按交易或发布日历逐期核对"
    a,b = map(start,[days[0],days[-1]])
    count = ((b.year-a.year)*12 + b.month-a.month)//{"月":1,"季":3,"年":12}[freq]+1
    return "区间内各期有值" if len(days)==count else f"区间内 {count-len(days)} 期无独立值（含合并发布）"


def rank(item):
    src,r = item
    a,b = min(r["dates"])[0],max(r["dates"])[0]
    return ((start(b)-start(a)).days,len(r["dates"]),b,src!=W)


def build():
    by_name = defaultdict(dict)
    for (g,n,f,s),r in series.items():
        by_name[g,n,f][s]=r
    with ledger.open("w",encoding="utf-8-sig",newline="") as out:
        wr = csv.writer(out, lineterminator="\n")
        wr.writerow("区域 分类 指标 频率 来源 起始 截止 有效观测 期数 单位 来源排序 Wind依赖 Wind独有期数 方式 状态 连续性说明 限制 代码 原始字段 证据路径 样例期 样例值 样例城市 样例文件".split())
        for g,n,f in sorted(by_name,key=lambda k:groups.index(k[0])):
            srcs = by_name[g,n,f]
            alt = set().union(*(x["dates"] for s,x in srcs.items() if s!=W))
            only = len(srcs[W]["dates"]-alt) if W in srcs else 0
            dep = "仅Wind" if not alt else "部分日期仅Wind" if only else "另有Wind" if W in srcs else "无Wind"
            for i,(s,r) in enumerate(sorted(srcs.items(),key=rank,reverse=True),1):
                days = {t for t,_ in r["dates"]}
                status = "停更" if "该 ID 停更" in r["notes"] else "已获取"
                (sample_period, _, city), value, sample_file = r["sample"]
                assert sample_period == max(days)
                wr.writerow([r["region"],g,n,f,s,min(days),max(days),len(r["dates"]),len(days),
                             r["unit"],i,dep,only,"计算或汇总" if r["calc"] else "观测",status,
                             describe(f,r["dates"]),*[" | ".join(sorted(r[k])) for k in ("notes","codes","columns","files")],
                             sample_period, value, city, sample_file])
        for n,f,s,c,status,note,path in issues:
            wr.writerow(["跨区域" if f=="多频" else "中国","验证记录",n,f,s,"","",0,0,"","","","","",status,"",note,c,"",str(path.relative_to(REPO)),"","","",""])


def render():
    with ledger.open(encoding="utf-8-sig") as f:
        records = list(csv.DictReader(f))
    for r in records:
        r["证据路径"]=[os.path.relpath(REPO/p,reports) for p in r["证据路径"].split(" | ")]
    payload = json.dumps(records,ensure_ascii=False,separators=(",",":")).replace("<",r"\u003c")
    template = (here/"template.html").read_text(encoding="utf8")
    page.write_text(template.replace("/*RECORDS*/",payload),encoding="utf8")


if __name__=="__main__":
    build()
    render()
    inputs.update(REPO/"docs/data-ids"/(n+".csv") for n in
                  ["choice-edb","wind-extra","wind-overnight","market-gap","market-csi","fred","a-stock-data","choice-market"])
    inputs.update([here/"run.py",here/"template.html",reports.parent/"README.md"])
    manifest.write(here,experiment="cross/2026-12-15-source-check",data_source="catalog",
                   status="DONE_WITH_LIMITS",information_cutoff="2026-12-16 Asia/Shanghai",
                   requests=[],history=["离线读取两个实验的有效观测，无网络调用"],
                   inputs={str(p.relative_to(REPO)):hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(inputs)},
                   limits=["按同口径和频率去重，历史覆盖不代表实时权限或首发版次","Wind 按来源计，不推算积分"],
                   outputs=[os.path.relpath(p,here) for p in (ledger,page)])
