"""生成第 1 期试写的展示页（离线单文件 HTML）。

从仓库根目录运行：
    uv run python experiments/cn/2026-12-19-cn-macro-trial/runs/20261219-ledger/build_html.py
图表数据全部读本目录的面板 CSV；文字判断摘自同期报告，改报告后需同步改本脚本的 TEXT 部分。
"""
import csv
import json
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE.parent.parent / "reports" / "中国宏观分析试写-202612-台账.html"


def load(name, key, period, value):
    d = defaultdict(dict)
    for r in csv.DictReader(open(HERE / name, encoding="utf-8")):
        if r[value] not in ("", None):
            d[r[key]][r[period]] = float(r[value])
    return d


MACRO = load("panel_macro.csv", "row", "period", "value")
DMACRO = load("derived_macro.csv", "name", "period", "value")
MKT = load("panel_market_monthly.csv", "row", "month", "mean")
DMKT = load("derived_market.csv", "name", "date_or_month", "value")


def months(a, b):
    y, m = map(int, a.split("-"))
    out = []
    while f"{y:04d}-{m:02d}" <= b:
        out.append(f"{y:04d}-{m:02d}")
        m += 1
        if m == 13:
            y, m = y + 1, 1
    return out


def ser(src, key, name, x, rnd=2):
    d = src[key]
    return {"name": name, "src": key, "values": [round(d[p], rnd) if p in d else None for p in x]}


def fmt1(charts):
    """国内宏观序列统一保留 1 位小数显示。"""
    for k in ("g_prod", "g_pmi", "p_yoy", "p_mom", "r_prop", "r_fisc", "e_prof", "x_trade", "x_order"):
        charts[k]["fmt"] = 1


M25 = months("2025-01", "2026-11")
M26 = months("2026-01", "2026-11")
MK = months("2025-11", "2026-12")
MK_LABEL = {"2026-12": "2026-12（至 12-15）"}

CHARTS = {
    "g_prod": dict(title="生产：工业与服务业同比", unit="%", x=M25, kind="line",
                   note="1–2 月合并发布，不单列。台账行 4、24。",
                   series=[ser(MACRO, "4", "工业增加值同比", M25), ser(MACRO, "24", "服务业生产指数同比", M25)]),
    "g_pmi": dict(title="调查：PMI 扩散指数", unit="点", x=M25, kind="line", ref=[50, "荣枯线 50"],
                  note="扩散指数，低于 50 为收缩。台账行 27、39、40。",
                  series=[ser(MACRO, "27", "制造业 PMI", M25), ser(MACRO, "39", "新订单", M25),
                          ser(MACRO, "40", "服务业商务活动", M25)]),
    "p_yoy": dict(title="价格：同比", unit="%", x=M25, kind="line", ref=[0, "0"],
                  note="核心 CPI 2026-01 起才有。台账行 36、34、47。",
                  series=[ser(MACRO, "36", "PPI 同比", M25), ser(MACRO, "34", "CPI 同比", M25),
                          ser(MACRO, "47", "核心 CPI 同比", M25)]),
    "p_mom": dict(title="价格动能：PPI 环比", unit="%", x=M25, kind="bar",
                  note="上月 = 100 指数减 100。台账行 46。",
                  series=[ser(MACRO, "46", "PPI 环比", M25)]),
    "c_credit": dict(title="社融结构：同比多增额", unit="亿元", x=M26, kind="bar", fmt=0,
                     note="当月流量减上年同月。非政府债部分 = 社融增量 − 政府债净融资，仍含国企等融资。台账行 108、115。",
                     series=[ser(DMACRO, "社融 · 政府债券净融资同比多增额", "政府债净融资", M26, 0),
                             ser(DMACRO, "非政府债部分同比多增额", "非政府债部分", M26, 0)]),
    "c_spread": dict(title="信用定价：3 年 AAA 中短票利差", unit="bp", x=MK, kind="line", xlabel=MK_LABEL, fmt=1,
                     note="日度月均，同源中债曲线。台账行 152。",
                     series=[ser(MKT, "152", "AAA 中短票 − 国债 3Y", MK)]),
    "r_prop": dict(title="地产与土地：累计同比", unit="%", x=M25, kind="line", ref=[0, "0"],
                   note="累计口径，跨年重新起算。财政数据至 2026-10。台账行 59、58、87。",
                   series=[ser(MACRO, "59", "新建商品房销售面积", M25), ser(MACRO, "58", "房地产开发投资", M25),
                           ser(MACRO, "87", "土地出让收入", M25)]),
    "r_fisc": dict(title="财政支出：累计同比", unit="%", x=M25, kind="line", ref=[0, "0"],
                   note="两本预算有调入调出，不相加。台账行 71、85。",
                   series=[ser(MACRO, "71", "一般公共预算支出", M25), ser(MACRO, "85", "政府性基金预算支出", M25)]),
    "e_prof": dict(title="利润与投资：累计同比", unit="%", x=M25, kind="line", ref=[0, "0"],
                   note="不得相减推当月。设备购置与制造业投资范围不同。台账行 17、52、56。",
                   series=[ser(MACRO, "17", "工业企业利润总额", M25), ser(MACRO, "52", "制造业投资", M25),
                           ser(MACRO, "56", "设备工器具购置", M25)]),
    "x_trade": dict(title="外贸金额：人民币计价同比", unit="%", x=M25, kind="line",
                    note="金额口径，未拆量价。台账行 7、8。",
                    series=[ser(MACRO, "7", "出口", M25), ser(MACRO, "8", "进口", M25)]),
    "x_order": dict(title="中国接单：新出口订单", unit="点", x=M25, kind="line", ref=[50, "荣枯线 50"],
                    note="台账行 29。",
                    series=[ser(MACRO, "29", "新出口订单", M25)]),
    "x_brent": dict(title="输入成本：布伦特现货月均", unit="美元/桶", x=MK, kind="line", xlabel={"2026-12": "2026-12（至 12-08）"},
                    note="FRED 现货，12 月仅 6 个观测日。台账行 240。",
                    series=[ser(DMKT, "布伦特原油美元价格_月均", "布伦特", MK)]),
    "x_nanhua": dict(title="国内工业品：南华工业品指数月均", unit="点", x=MK, kind="line", xlabel=MK_LABEL, fmt=0,
                     note="台账行 238。",
                     series=[ser(MKT, "238", "南华工业品", MK, 0)]),
    "x_us": dict(title="美国利率：月均", unit="%", x=MK, kind="line", xlabel={"2026-12": "2026-12（至 12-14）"},
                 note="无 FOMC 目标区间记录，只看执行利率。台账行 225、227。",
                 series=[ser(MKT, "225", "有效联邦基金利率", MK), ser(MKT, "227", "美债 10Y", MK),
                         ser(MKT, "147", "中债 10Y", MK)]),
    "x_fx": dict(title="汇率：美元兑人民币月均", unit="人民币/美元", x=MK, kind="line", xlabel=MK_LABEL, fmt=3,
                 note="数值下降 = 人民币升值。台账行 220。",
                 series=[ser(MKT, "220", "美元兑人民币在岸即期", MK, 4)]),
}

TEXT = {
    "summary": [
        ("增长仍为正，但动能放缓、覆盖面偏窄",
         "工业增加值同比 5.5% → 4.6%（2026-09 → 11），服务业生产 4.8% → 4.3%。出口同比仍在两位数，消费、制造业投资、地产与基建没有接力。"),
        ("工业品同比涨幅仍高，近期价格动能转弱",
         "PPI 同比 5.3%，环比由 +1.2% 转为 −0.3%；核心 CPI 0.8%，产能利用率低于上年。更像成本推动而非需求拉动，归因待核。"),
        ("6–12 个月：低速增长、内需偏弱、工业品涨幅回落",
         "替代 A 为出口接单与财政带动局部修复，替代 B 为放缓扩散到就业和价格。下次看新出口订单与服务业 PMI、财政支出、非政府债部分社融。"),
    ],
    "axes": [
        dict(axis="增长", state="局部确认", level="放缓", now="实际 GDP 同比 4.5%（2026Q3），制造业 PMI 49.4",
             dirn="工业、服务业生产同比连续放缓；制造业 PMI 升 0.1 点，服务业 PMI 降 0.3 点",
             counter="Q3 GDP 环比 0.9% → 1.2%；建筑业 PMI 回升 1.5 点；出口同比仍高"),
        dict(axis="价格", state="局部确认", level="分化、动能回落", now="PPI 同比 5.3%，平减指数 1.44%（Q3），核心 CPI 0.8%",
             dirn="PPI 环比 +1.2% → +0.7% → −0.3%；核心 CPI 环比 −0.1%",
             counter="平减指数同比已转正；布伦特 12 月初回到 101 美元"),
    ],
    "modules": [
        ("经济增长", "局部确认", "仍增长但放缓，内需覆盖偏窄"),
        ("通胀与价格", "局部确认", "工业与消费分化，近期动能回落；成本归因待核"),
        ("居民", "局部确认", "就业趋稳、实际收入年内回升；支出偏弱，证据不足"),
        ("企业", "变化待核", "生产先于订单，库存阶段未定；利润与投资背离"),
        ("房地产与财政", "局部确认", "地产下行持续；财政融资先行、支出偏弱，对冲证据不足"),
        ("货币与信用", "局部确认", "资金平稳；信用偏弱且分化，信用利差走阔"),
        ("全球需求与贸易", "证据不足", "海外终端缺数据；中国接单收缩、出口同比高位放缓"),
        ("全球金融", "局部确认", "美国执行利率上移、美元走强；政策动作待补"),
        ("全球供给与成本", "变化待核", "油铜先涨后落，与 PPI 环比转负同步；供需归因证据不足"),
        ("内外传导", "传导待核", "进口成本、贸易待核；汇率利率、跨境资金为外部风险情景"),
        ("重大事件", "未登记", "本期未纳入事件资料"),
    ],
    "splits": [
        dict(title="资金平稳，信用偏弱", charts=["c_credit", "c_spread"],
             text="DR001 贴近隔夜逆回购利率，国债与存单收益率下行；但非政府债部分社融 11 月同比少增 9828 亿元，3 年 AAA 中短票利差升到 52 bp。企业中长贷同比多增 2900 亿元，住户中长贷继续净减。",
             next="12 月非政府债部分社融；企业中长贷是否与投资同步改善"),
        dict(title="地产偏弱，财政融资先行", charts=["r_prop", "r_fisc"],
             text="销售面积、开发投资降幅继续扩大，70 城二手住宅上涨城市只剩 4 个。政府债净融资连续 3 个月同比多增，但一般预算支出累计仅增 1.0%，基金支出 −13.8%，含电力基建 −6.0%。",
             next="11 月财政支出与项目实物量；区分新增与再融资"),
        dict(title="生产先于订单，利润与投资背离", charts=["e_prof"],
             text="生产 PMI 50.5、新订单 49.4 持平，库存指数回升不代表实际库存增加。利润累计增长 16.0%，制造业投资累计 −3.7%，设备购置 +8.5% 但放缓。",
             next="实际销售与存货；利润行业分布与利润率；企业中长贷用途"),
        dict(title="出口同比高，出口订单收缩", charts=["x_trade", "x_order"],
             text="人民币出口同比 23.4%，新出口订单连续两月低于 50，美国非农 11 月月增 −6 千人。缺购买方数据，不用出口自证外需；韩国出口 100.3% 的读数待核。",
             next="出口量价拆分；主要买方销售与进口"),
    ],
    "channels": [
        ("进口成本", "传导待核", "油价、铜价回落与 PPI 环比转负同步；国内地产基建偏弱也可能压低金属价格，缺进口单价与购进价格"),
        ("贸易", "传导待核", "中国订单 10 月先走弱，美国非农 11 月才转负，时间顺序不支持“海外先变”"),
        ("汇率与利率", "外部风险情景", "中美 10 年利差月均 −344 bp，但近 3 个月人民币对美元基本持平、CFETS 升 4.4%，国内利率继续下行"),
        ("跨境资金", "外部风险情景", "缺结售汇、涉外收付与国际收支分项，方向未知"),
    ],
    "scen": [
        ("主情景", "低速增长、内需偏弱、工业品涨幅回落", "新出口订单仍低于 50，社零与制造业投资不改善，PPI 环比续负", "新订单与服务业 PMI 同时回到 50 以上，社零、服务业生产加快"),
        ("替代 A", "出口接单与财政带动局部修复", "新出口订单回到 50 以上并有海外买方佐证；财政支出加快，建筑业回到 50 以上，含电力基建降幅收窄", "财政支出仍弱，或出口仅由价格支撑"),
        ("替代 B", "放缓扩散到就业和价格", "出口同比随订单走弱，失业率回升，PPI 与核心 CPI 环比同步走弱", "就业稳定，企业中长贷与投资同步回升"),
    ],
    "pricing": [
        ("10 年国债", "1.50%", "1 个月 −11 bp，12 个月 −35 bp", "与内需偏弱方向一致；历史分位待补"),
        ("10Y − 1Y 期限利差", "42 bp", "12 个月 −4 bp", "曲线变化不大"),
        ("3 年 AAA 中短票利差", "52 bp", "1 个月 +9 bp", "与资金平稳、信用弱的分歧一致"),
        ("美元兑人民币", "6.698", "3 个月 −0.2%，12 个月 −5.0%", "人民币对美元基本持平，对一篮子走强"),
        ("沪铜主连 / 南华工业品", "90000 元/吨 / 3701 点", "3 个月 −15.9% / −12.4%", "与 PPI 环比转负同步"),
    ],
    "confidence": [("增长放缓", "中"), ("地产下行", "中"), ("信用分化", "中低"), ("价格归因", "低"),
                   ("财政对冲", "低"), ("外需", "低"), ("外部金融传导", "低")],
    "limits": [
        "面板为 2026-12-16 存档版本，未还原各发布日初值与修订链。",
        "缺进口单价与购进价格、实际存货、GDP 支出贡献、FOMC 目标区间、海外信用利差、跨境资金流量。",
        "韩国出口同比 2026-11 为 100.3%，待核；离岸人民币止于 2026-10-15；VIX 缺 2026-11；布伦特止于 2026-12-08。",
        "股票、黄金与全收益指数不在本期范围，不含资产评级、仓位与收益预测。",
    ],
}

fmt1(CHARTS)

TEMPLATE = (HERE / "page_template.html").read_text(encoding="utf-8")
html = TEMPLATE.replace("/*__DATA__*/null", json.dumps({"charts": CHARTS, "text": TEXT}, ensure_ascii=False))
OUT.write_text(html, encoding="utf-8")
print("wrote", OUT, len(html))
