"""Wind 积分用尽后的替代来源：货币网曲线与指数、上金所、新浪、沪深交易所。已有文件跳过。"""
import json
import re
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import Request, urlopen

raw = Path(__file__).resolve().parent / "raw"
START, END = "2026-12-01", "2026-12-24"
cm = "https://www.chinamoney.com.cn/ags/ms/"
DAYS = [f"2026-12-{d:02}" for d in range(1, 25) if d not in (5, 6, 12, 13, 19, 20)]
CURVES = {"CYCC41B": "同业存单AAA", "CYCC82B": "中短票AAA", "CYCC82D": "中短票AA+", "CYCC82E": "中短票AA", "CYCC83E": "无担保企业债AA(2)", "CYCC000": "国债"}


def get(url, data=None, ref=None):
    with urlopen(Request(url, data=data, headers={"User-Agent": "Mozilla/5.0", "X-Requested-With": "XMLHttpRequest",
                                                  "Referer": ref or "/".join(url.split("/")[:3]) + "/"}), timeout=40) as r:
        return r.read()


def curve(code):  # 每页最多 50 行，翻页取全；只留 1 年和 3 年
    rows, page, pages = [], 1, 1
    while page <= pages:
        u = cm + "cm-u-bk-currency/ClsYldCurvHis?" + urlencode(dict(lang="CN", reference=1, bondType=code, startDate=START,
                                                                 endDate=END, termId=1, pageNum=page, pageSize=50))
        d = json.loads(get(u))
        pages = d["data"]["pageTotal"]
        rows += [x for x in d["records"] if float(x["yearTermStr"]) in (1.0, 3.0)]
        page += 1
    return json.dumps(dict(url=u, name=CURVES[code], note="逐页取全，仅留 1 年与 3 年行", records=rows), ensure_ascii=False)


def sina(name, url, key):
    t = get(url, ref="https://finance.sina.com.cn/").decode("gbk")
    rows = json.loads(re.search(r"\((\[.*\])\)", t, re.S)[1])
    return json.dumps(dict(url=url, note="全历史响应截取 2026-11-16 起", rows=[r for r in rows if r[key] >= "2026-11-16"]), ensure_ascii=False)


def sge():
    d = json.loads(get("https://www.sge.com.cn/graph/Dailyhq", b"instid=Au99.99"))
    return json.dumps(dict(url="https://www.sge.com.cn/graph/Dailyhq", body="instid=Au99.99", note="截取 2026-11-16 起；列为开、收、低、高",
                           time=[r for r in d["time"] if r[0] >= "2026-11-16"]), ensure_ascii=False)


def exchange(kind):
    out = {}
    for d in DAYS:
        u = (f"https://query.sse.com.cn/commonQuery.do?sqlId=COMMON_SSE_SJ_GPSJ_CJGK_MRGK_C&PRODUCT_CODE=01,02,03,11,17&type=inParams&SEARCH_DATE={d}"
             if kind == "sse" else f"https://www.szse.cn/api/report/ShowReport/data?SHOWTYPE=JSON&CATALOGID=1803_sczm&TABKEY=tab1&txtQueryDate={d}")
        x = json.loads(get(u, ref="https://www.sse.com.cn/" if kind == "sse" else None))
        out[d] = x["result"] if kind == "sse" else x[0]["data"]
    return json.dumps(out, ensure_ascii=False)


page = dict(startDate=START, endDate=END, pageNum=1, pageSize=50, lang="CN")
jobs = {f"cfets-{c}": (lambda c=c: curve(c)) for c in CURVES}
jobs |= {
    "cfets-frr": lambda: get(cm + "cm-u-bk-currency/FrrHis?" + urlencode(page)).decode(),
    "cfets-index": lambda: get(cm + "cm-u-bk-fx/RmbIdxHis?" + urlencode(page)).decode(),
    "cfets-prr": lambda: get("https://www.chinamoney.com.cn/r/cms/www/chinamoney/data/currency/prr-md.json").decode(),
    "sge-au9999": sge,
    "sina-CU0": lambda: sina("CU0", "https://stock2.finance.sina.com.cn/futures/api/jsonp.php/var%20_CU0=/InnerFuturesNewService.getDailyKLine?symbol=CU0", "d"),
    "sina-OIL": lambda: sina("OIL", "https://stock2.finance.sina.com.cn/futures/api/jsonp.php/var%20_X=/GlobalFuturesService.getGlobalFuturesDailyKLine?symbol=OIL", "date"),
    "sina-GC": lambda: sina("GC", "https://stock2.finance.sina.com.cn/futures/api/jsonp.php/var%20_X=/GlobalFuturesService.getGlobalFuturesDailyKLine?symbol=GC", "date"),
    "sse": lambda: exchange("sse"),
    "szse": lambda: exchange("szse"),
}


def run(k):
    p = raw / f"{k}.json"
    if p.exists():
        return k, "已有"
    try:
        p.write_text(jobs[k](), encoding="utf-8")
        return k, p.stat().st_size, p.read_text()[-260:]
    except Exception as e:
        return k, repr(e)


if __name__ == "__main__":
    with ThreadPoolExecutor(5) as ex:
        for r in ex.map(run, jobs):
            print(*r, flush=True)
