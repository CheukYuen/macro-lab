"""Offline extension of the December catalog using archived observations."""
import csv
import hashlib
import html
import importlib.util
import json
import os
import re
from collections import defaultdict
from decimal import Decimal as D
from pathlib import Path
from statistics import median

from macrolab import REPO, DATA_IDS, ids, manifest

here = Path(__file__).resolve().parent
raw = here / "raw"
baseline = here.parent / "20261216-catalog-2/run.py"
spec = importlib.util.spec_from_file_location("catalog_dec16", baseline)
catalog = importlib.util.module_from_spec(spec)
spec.loader.exec_module(catalog)
reports = catalog.reports
outputs = [catalog.ledger, catalog.page, reports/"补充-update.md"]
registry = {r["key"]:r for r in ids.load("nbs-update")}


def load(name):
    return json.loads((raw / (name + ".json")).read_bytes())


def monthly(key):
    code = registry[key]["id"]
    result = {}
    for r in load(key+"_values")["data"]:
        cell, = r["values"]
        assert cell["_id"] == code
        if cell["value"] not in ("",None):
            result[r["code"][:6]] = D(str(cell["value"]))
    return result


def save(name, fields, data):
    path = reports / ("补充-update."+name+".csv")
    with path.open("w",encoding="utf-8",newline="") as f:
        writer = csv.writer(f,lineterminator="\n")
        writer.writerow(fields)
        writer.writerows(data)
    outputs.append(path)
    return path


def employment():
    youth = monthly("jobs0")
    assert len(youth)==35 and min(youth)=="202312" and max(youth)=="202610"
    assert "不包含在校生" in load("jobs0_values")["data"][0]["values"][0]["_name"]
    field = "全国城镇青年失业率（16—24岁，不含在校生）"
    p = save("就业",["月份",field+"%"],sorted(youth.items()))
    for t,v in youth.items():
        catalog.put(p,t,v,catalog.G,field,"月",catalog.N,"%",field+"%",registry["jobs0"]["id"],
                    "新口径始于 2023-12。2026-11 尚无值，不接旧口径。")


def trade():
    em = {r["REPORT_DATE"][:7].replace("-",""):r for r in load("customs")["result"]["data"]}
    assert len(em)==23 and min(em)=="202501" and max(em)=="202611"
    assert all(not c["value"] for r in load("trade")["data"] if r["code"]=="202611MM" for c in r["values"])
    nbs = {(t,r["原指标或系列"][:2]):D(r["百分数值"]) for _,t,r in catalog.rows("月度补充-a-stock-data")
           if "总值同比增长" in r["原指标或系列"]}
    table = []
    for k,label in [("EXIT_BASE","出口"),("IMPORT_BASE","进口")]:
        growth = (em["202611"][k]/em["202511"][k]-1)*100
        assert round(growth,1)==em["202611"][k+"_SAME"]
        for t,r in sorted(em.items()):
            value = D(str(r[k+"_SAME"]))
            other = nbs.get((t,label))
            table.append([t,label,value,other,value-other if other is not None else None])
    assert len(nbs)==44 and sum(bool(r[-1]) for r in table)==30
    p = save("美元进出口",["月份","方向","东方财富当月同比%","统计局当月同比%","差值百分点"],table)
    code = next(r["id"] for r in ids.load("update-sources") if r["key"]=="customs")
    for t,label,v,_,_ in table:
        catalog.put(p,t,v,catalog.G,label+"同比（美元）","月","东方财富","%","东方财富当月同比%",code,
                    "按美元计价。两项合计 44 个重叠值中有 30 个不同，原因未定，不拼接。")


def housing():
    area,sales = monthly("area"),monthly("sales")
    assert area.keys()==sales.keys() and len(area)==64 and max(area)=="202610"
    text = "".join(html.unescape(re.sub("<[^>]*>","",load("release")["html"])).split())
    for key,data in [("面积（万平方米）",area),("额（亿元）",sales)]:
        hits = set(re.findall("新建商品房销售"+key+r"[0-9.+%-]+其中：住宅(\d+)-",text))
        number, = hits
        data["202611"] = D(number)
    city = defaultdict(dict)
    for _,t,r in catalog.rows("追补-housing.城市"):
        city[t][r["城市"]] = (D(r["环比%"]),D(r["同比%"]))
    assert len(city)==71 and all(len(v)==70 for v in city.values())
    rows = []
    for t,cities in sorted(city.items()):
        price = round(sales[t]*10000/area[t],2) if t in sales else None
        rows.append([t,area.get(t),sales.get(t),price,*[median(x[i] for x in cities.values()) for i in (0,1)]])
    columns = ["全国新建商品住宅累计销售面积","全国新建商品住宅累计销售额","全国新建商品住宅累计成交均价",
               "70城二手住宅价格环比中位数","70城二手住宅价格同比中位数"]
    units = ["万平方米","亿元","元/平方米","%","%"]
    p = save("房价",["月份"]+[f"{n}（{u}）" for n,u in zip(columns,units)],rows)
    for t,*values in rows:
        for i,(v,n,u) in enumerate(zip(values,columns,units)):
            note = ("年初至当月累计，1–2 月合并。2026 年 11 月取自发布表 1。" if i<3
                    else "各城涨跌幅的中位数，非全国指数，未按交易量加权。")
            if i==2:
                note += "住宅销售额除以销售面积，受成交结构影响，非单月或同质价格。"
            code = registry[("area","sales")[i]]["id"] if i<2 else ""
            catalog.put(p,t,v,catalog.H,n,"月",catalog.N,u,f"{n}（{u}）",code,note,calc=i>=2)


if __name__=="__main__":
    employment()
    trade()
    housing()
    catalog.build()
    catalog.here = here  # Use this version’s local HTML template.
    catalog.render()
    files = catalog.inputs | {baseline, here/"run.py", here/"fetch.py", here/"template.html",
                              here/"requests.json",reports.parent/"README.md"}
    files.update(DATA_IDS/(name+".csv") for name in ["choice-edb","wind-extra","wind-overnight",
        "market-gap","market-csi","fred","a-stock-data","choice-market","nbs-update","update-sources"])
    manifest.write(here,experiment="cross/2026-12-15-source-check",data_source="nbs-eastmoney",
                   status="DONE_WITH_LIMITS",information_cutoff="2026-12-16 Asia/Shanghai",
                   requests=json.loads((here/"requests.json").read_bytes()),
                   history=["统计局11月美元进出口为空，另取东方财富。住宅11月采用原发布表1。"],
                   inputs={str(p.relative_to(REPO)):hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(files)},
                   limits=["青年失业率至10月","进出口历史有差异","成交均价受结构影响，70城为样本"],
                   outputs=[os.path.relpath(p,here) for p in outputs])
