"""核对用独立来源：腾讯恒指、新浪汇率、美国财政部收益率曲线、统计局青年失业率、货币市场日报（DR）。已有文件跳过。"""
import html
import json
import re
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.request import Request, urlopen

from macrolab import ids
from macrolab.sources import nbs

raw = Path(__file__).resolve().parent / "raw"
tsy = "https://home.treasury.gov/resource-center/data-chart-center/interest-rates/daily-treasury-rates.csv/2026/all?type={}&field_tdr_date_value=2026&page&_format=csv"
# 东方财富行情接口断开连接，改用腾讯（恒指）和新浪（离岸人民币、美元指数）
fx = "https://vip.stock.finance.sina.com.cn/forex/api/jsonp.php/var%20_X=/NewForexService.getDayKLine?symbol="
urls = {"qq-HSI": "https://web.ifzq.gtimg.cn/appstock/app/hkfqkline/get?param=hkHSI,day,,,20,qfq",
        "sina-USDCNH": fx + "fx_susdcnh", "sina-DINIW": fx + "DINIW",
        "tsy-nominal": tsy.format("daily_treasury_yield_curve"), "tsy-real": tsy.format("daily_treasury_real_yield_curve")}
news = {"2026-12-15": "https://finance.eastmoney.com/a/202612153956015435.html",
        "2026-12-16": "https://finance.eastmoney.com/a/202612163957050740.html",
        "2026-12-17": "https://www.cnfin.com/hb-lb/detail/20261217/4510599_1.html",
        "2026-12-18": "http://news.10jqka.com.cn/20261218/c683050637.shtml",
        "2026-12-21": "https://www.cnfin.com/yw-lb/detail/20261221/4511953_1.html",
        "2026-12-22": "https://www.21jingji.com/article/20261222/herald/16b4e8954b43680c7db1e85595f2daa3.html",
        "2026-12-23": "https://m.21jingji.com/article/20261223/herald/77f9189641faa2c515298a0a1cf23f6f.html"}


def get(u, data=None):
    with urlopen(Request(u, data=data, headers={"User-Agent": "Mozilla/5.0", "Content-Type": "application/json",
                                                "Referer": "/".join(u.split("/")[:3]) + "/"}), timeout=40) as r:
        return r.read().decode("utf8", "replace")


def dr(day):
    t = re.sub(r"\s+", "", html.unescape(re.sub(r"(?s)<script.*?</script>|<style.*?</style>|<[^>]+>", "", get(news[day]))))
    hit = re.search(r"(DR001.{0,12}加权.{0,150}?DR007.{0,70})", t)
    return dict(url=news[day], excerpt=hit[1])


def youth(_):
    r = next(x for x in ids.load("nbs-update") if x["key"] == "jobs0")
    body = dict(cid=r["catalog"], indicatorIds=[r["id"]], daCatalogId="", showType="1", rootId=r["root"],
                das=[dict(text="全国", value="000000000000")], dts=["202609MM-202611MM"])
    return json.loads(get(nbs.URL, json.dumps(body).encode()))


def run(job):
    key, f, arg = job
    p = raw / (key + (".csv" if key.startswith("tsy") else ".json"))
    if p.exists():
        return key, "已有"
    try:
        x = f(arg)
        if key.startswith("sina"):  # 全历史很长，只留 2026-12 起
            x = "|".join(["截取 2026-12-01 起"] + [r for r in re.search(r'\("(.*)"\)', x, re.S)[1].split("|") if r >= "2026-12-01"])
        p.write_text(x if isinstance(x, str) else json.dumps(x, ensure_ascii=False), encoding="utf-8")
        return key, p.read_text()[:330]
    except Exception as e:
        return key, repr(e)


jobs = [(k, get, u) for k, u in urls.items()] + [("dr-" + d, dr, d) for d in news] + [("nbs-youth", youth, None)]
with ThreadPoolExecutor(5) as ex:
    for r in ex.map(run, jobs):
        print(*r, flush=True)
