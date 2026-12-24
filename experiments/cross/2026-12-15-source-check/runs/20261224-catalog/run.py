"""离线把 gap2 补数并入台账：沿用 20261223-choice 的全部序列，再加商品量价、出口指数、二手房网签、两只全收益。"""
import hashlib
import importlib.util
import json
import os
from pathlib import Path

from macrolab import DATA_IDS, REPO, ids, manifest

here = Path(__file__).resolve().parent
baseline = here.parent / "20261223-choice/run.py"
spec = importlib.util.spec_from_file_location("catalog_choice", baseline)
choice = importlib.util.module_from_spec(spec)
spec.loader.exec_module(choice)
update, catalog, reports = choice.update, choice.catalog, choice.reports
CUSTOMS = "海关总署"


def december_choice():
    """重放 20261223-choice 的替换步骤，数据取自它已核对过的两张 CSV。"""
    names, quotes, macro, paths = ids.lookup("choice-market"), {}, {}, {}
    for p, t, r in catalog.rows("补充-choice.行情"):
        quotes.setdefault(r["代码"], []).append((t, r["收盘"]))
        paths["行情"] = p
    for code, points in quotes.items():
        note = "2026-12-23 取数，已取代 10 月样本，重叠期一致"
        if code in choice.MISSING:
            note += "。缺 " + "、".join(choice.MISSING[code]) + "，未填补"
        name = names[code]["name"]
        key = (catalog.U if "美元" in name else catalog.E, name + "收盘", "日", catalog.C)
        choice.replace(paths["行情"], key, names[code]["unit"], "收盘", code, note, names[code]["region"], points)
    for p, t, r in catalog.rows("补充-choice.EDB"):
        macro.setdefault(r["代码"], []).append((t, r["数值"]))
        paths["EDB"] = p
    for code, points in macro.items():
        key = next(k for k, x in catalog.series.items() if k[3] == catalog.C and code in x["codes"])
        x = catalog.series[key]
        choice.replace(paths["EDB"], key, x["unit"], "数值", code,
                       "2026-12-23 取数，已补 10 月中旬至 12 月 1 日空档。2024 年以前请求报错，未取到" + choice.EDB_NOTES[code],
                       x["region"], points)


def gap2():
    before = set(catalog.series)
    wind = {(r["name"]): r["id"] for r in ids.load("wind-trade-housing")}
    code = lambda *words: next(i for n, i in wind.items() if all(w in n for w in words))
    goods = {"集成电路出口": ("集成电路", "出口"), "集成电路进口": ("集成电路", "进口"),
             "自动数据处理设备及其零部件出口": ("自动数据处理", "出口")}
    for p, _, r in catalog.rows("补充-gap2.商品量价"):
        item, t = r["商品"], r["期标"]
        if "至" in t:
            continue  # 1–2 月合并值不作单月登记
        imported = item not in goods
        source = CUSTOMS if imported else catalog.W
        note = ("海关英文站快讯表。2024、2025 年 1–2 月只有合并值，未登记为单月" if imported
                else "海关快讯数，经 Wind")
        for col, suffix, unit, kind in (("金额_亿美元", "金额", "亿美元", "金额"), ("数量_亿个", "数量", "亿个", "数量")):
            c = "" if imported or not r[col] else code(*goods[item], kind)
            catalog.put(p, t, r[col], catalog.G, item + suffix, "月", source, unit, col, c, note)
        catalog.put(p, t, r["单价_美元每个_自算"], catalog.G, item + "单价", "月", source, "美元/个", "单价_美元每个_自算",
                    note="金额除以数量，受产品结构影响，不是同款价格", calc=True)
    for p, t, r in catalog.rows("补充-gap2.出口指数"):
        for col, name, word in (("出口价格总指数_上年同月=100", "出口价格总指数", "价格"),
                                ("出口数量总指数_上年同月=100", "出口数量总指数", "数量")):
            catalog.put(p, t, r[col], catalog.G, name, "月", catalog.W, "上年同月=100", col, code("指数", word))
    for p, t, r in catalog.rows("补充-gap2.二手房网签"):
        note = "年内累计，含非住宅。2026-07 取自经济日报引述的住建部数据，2025 年及以前只有全年值"
        catalog.put(p, t, r["二手房网签面积_万平方米"], catalog.H, "全国二手房网签面积累计", "月", catalog.N, "万平方米",
                    "二手房网签面积_万平方米", note=note)
        catalog.put(p, t, r["官方同比_%"], catalog.H, "全国二手房网签面积累计同比", "月", catalog.N, "%", "官方同比_%", note=note)
    for p, _, r in catalog.rows("补充-gap2.全收益"):
        if r["代码"] == "000688CNY01" and r["日期"] < "2019-12-31":
            continue  # 中证接口在 2015-12-16 返回一个基点占位值，不是行情
        name = ids.lookup("market-csi")[r["代码"]]["name"]
        catalog.put(p, r["日期"], r["收盘"], catalog.E, name + "收盘", "日", catalog.I, "点", "收盘", r["代码"], "含分红再投资")
    return sorted(k[1] for k in set(catalog.series) - before)


if __name__ == "__main__":
    update.employment()
    update.trade()
    update.housing()
    december_choice()
    added = gap2()
    catalog.build()
    catalog.here = here.parent / "20261216-update"  # 页面模板
    catalog.render()
    files = catalog.inputs | {baseline, choice.baseline, update.baseline, here / "run.py", catalog.here / "template.html",
                              *(DATA_IDS / f"{n}.csv" for n in ("choice-market", "market-csi", "wind-trade-housing"))}
    manifest.write(here, experiment="cross/2026-12-15-source-check", data_source="catalog",
                   status="DONE_WITH_LIMITS", information_cutoff="2026-12-16 Asia/Shanghai", requests=[],
                   added=added, history=["离线重建，无网络调用。只新增 gap2 的序列，原有各行内容不变。"],
                   limits=["二手房网签没有月度历史", "计算机进口 1–2 月合并值未登记", "Wind 商品序列 11 月值在 12-18 有更新"],
                   inputs={str(p.relative_to(REPO)): hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(files)},
                   outputs=[os.path.relpath(p, here) for p in (catalog.ledger, catalog.page)])
    print(json.dumps(added, ensure_ascii=False, indent=1))
