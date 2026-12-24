"""公开源取数：中债、财政部曲线、中证、新浪、上期所、FRED、东方财富、货币网、统计局。已有文件跳过。"""
import json
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import Request, urlopen

from macrolab import ids
from macrolab.sources import fred, nbs

raw = Path(__file__).resolve().parent / "raw"
START, END = "2026-12-01", "2026-12-24"
UA = {"User-Agent": "Mozilla/5.0", "Content-Type": "application/json"}
jobs = {}
jobs["curve"] = (f"https://yield.chinabond.com.cn/cbweb-pbc-web/pbc/historyQuery?startDate={START}&endDate={END}&gjqx=0&qxId=ycqx&locale=cn_ZH", "", "html")
jobs["mof-curve"] = ("https://yield.chinabond.com.cn/cbweb-czb-web/czb/czbQueryYz?" + urlencode(
    dict(zblx="yz", gjqx="2,3,10", startTime=START, endTime=END, locale="cn_ZH", qxmc=1), safe=","), "", "json")
for c in ids.lookup("market-csi"):
    jobs["csi-" + c] = ("https://www.csindex.com.cn/csindex-home/perf/index-perf?" + urlencode(
        dict(indexCode=c, startDate="20261201", endDate="20261224")), "https://www.csindex.com.cn/", "json")
jobs["sina-AU0"] = ("https://stock2.finance.sina.com.cn/futures/api/jsonp.php/var%20_AU0=/InnerFuturesNewService.getDailyKLine?symbol=AU0", "https://finance.sina.com.cn/", "sina")
for d in ("20261211", "20261215", "20261223", "20261224"):
    jobs["shfe-" + d] = (f"https://www.shfe.com.cn/data/tradedata/future/dailydata/kx{d}.dat", "https://www.shfe.com.cn/", "json")
em = "https://datacenter-web.eastmoney.com/api/data/v1/get?"
jobs["lpr"] = (em + urlencode(dict(reportName="RPTA_WEB_RATE", columns="TRADE_DATE,LPR1Y,LPR5Y", sortColumns="TRADE_DATE",
               sortTypes=-1, pageNumber=1, pageSize=6, source="WEB", client="WEB")), "https://data.eastmoney.com/", "json")
cm = "https://www.chinamoney.com.cn/ags/ms/"
jobs["ccpr"] = (cm + "cm-u-bk-ccpr/CcprHisNew?" + urlencode(dict(startDate=START, endDate=END, currency="USD/CNY", pageNum=1, pageSize=50)),
                "https://www.chinamoney.com.cn/chinese/bkccpr/", "json")


def get(item):
    key, (url, ref, kind) = item
    p = raw / f"{key}.json"
    if p.exists():
        return key, "已有"
    try:
        with urlopen(Request(url, headers={**UA, "Referer": ref or url}), timeout=60) as r:
            body = r.read()
        if kind == "json":
            json.loads(body)
            p.write_bytes(body)
        elif kind == "sina":  # 只留 2026-11 起，全历史已在 20261216-gap
            t = body.decode("gbk")
            rows = json.loads(t[t.index("(") + 1:t.rindex(")")])
            body = json.dumps(dict(url=url, note="全历史响应截取 2026-11-01 起", rows=[x for x in rows if x["d"] >= "2026-11-01"]), ensure_ascii=False)
            p.write_text(body)
        else:
            p.write_text(json.dumps(dict(url=url, html=body.decode()), ensure_ascii=False))
        return key, len(body)
    except Exception as e:
        return key, repr(e)


def one_fred(sid):
    if (raw / f"fred-{sid}.csv").exists():
        return sid, "已有"
    try:
        p = fred.download(sid, "2026-10-01", raw)
        p = p.rename(raw / f"fred-{sid}.csv")
        return sid, p.read_text().splitlines()[-2:]
    except Exception as e:
        return sid, repr(e)


def one_nbs(g):
    p = raw / f"nbs-{g}.json"
    if p.exists():
        return g, "已有"
    try:
        p.write_bytes(nbs.monthly(g, "202609", "202611"))
        return g, p.stat().st_size
    except Exception as e:
        return g, repr(e)


if __name__ == "__main__":
    with ThreadPoolExecutor(4) as ex:
        for r in ex.map(get, jobs.items()):
            print(*r, flush=True)
        # SP500、VIXCLS 只作核对；其余是 fred.csv 以外的补充，见报告
        extra = ["SP500", "VIXCLS", "DFEDTARU", "DFEDTARL", "DGS30", "T10YIE"]
        for r in ex.map(one_fred, [*ids.lookup("fred"), *extra]):
            print(*r, flush=True)
        groups = dict.fromkeys(r["key"].split("_")[0] for r in ids.load("a-stock-data") if r.get("catalog"))
        for r in ex.map(one_nbs, groups):
            print(*r, flush=True)
