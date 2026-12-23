"""离线整理 Choice 六个行情日线和四条 EDB 日线，核对后替换台账中的旧样本，并重建台账和总览。"""
import csv
import hashlib
import importlib.util
import json
import os
from datetime import datetime
from decimal import Decimal as D
from pathlib import Path
from zoneinfo import ZoneInfo

from macrolab import REPO, ids, manifest

here = Path(__file__).resolve().parent
raw = here / "raw"
baseline = here.parent / "20261216-update/run.py"
spec = importlib.util.spec_from_file_location("catalog_update", baseline)
update = importlib.util.module_from_spec(spec)
spec.loader.exec_module(update)
catalog = update.catalog  # 台账生成逻辑沿用 20261216-catalog-2，页面模板沿用 20261216-update
reports = catalog.reports
request = json.loads((raw / "request.json").read_bytes())
CUTOFF = "2026-12-15"
MISSING = {"USDCNH.FX": ["2021-10-25", "2022-01-27"],
           "USDX.FX": ["2021-06-29", "2021-10-25", "2022-01-26"]}


def closes(path):
    """{代码: {日期: 收盘}}，去掉非交易日空值，遇重复日期报错。"""
    result = {}
    with path.open(encoding="utf-8") as f:
        for r in csv.DictReader(f):
            day = r["DATES"].replace("/", "-")
            seen = result.setdefault(r["CODES"], {})
            assert day not in seen, (r["CODES"], day)
            seen[day] = r["CLOSE"]
    return {c: {t: v for t, v in s.items() if v} for c, s in result.items()}


EDB_NOTES = {
    "EMG00002651": "",
    "EMM00058124": "",
    "EMM01588169": "。与 Wind 重叠 95 日中 24 日不同，多在月末换月前后，不拼接",
    "EMI01778678": "。19 日收盘与前一日相同，疑似沿用前值",
}


def edb():
    """按年分段的 EDB 返回值合并为 {代码: {日期: 值}}。"""
    data = json.loads((raw / "edb.json").read_bytes())
    result = {}
    for code, blocks in data["values"].items():
        s = result.setdefault(code, {})
        for block in blocks:
            for t, v in zip(block["dates"], block["data"][code][0], strict=True):
                day = t.replace("/", "-")
                assert day not in s and v is not None, (code, day)
                s[day] = str(v)
    return data, {c: dict(sorted(s.items())) for c, s in result.items()}


def earlier(code):
    """10 月和 12 月 15 日两次 Choice 样本。"""
    october = json.loads((catalog.old / "edb.json").read_bytes())[code]
    december = json.loads((here.parent / "20261215-choice/raw" / (code + ".json")).read_bytes())["values"][code]
    return {t.replace("/", "-"): str(v) for x in (october, december)
            for t, v in zip(x["dates"], x["data"][code][0], strict=True) if v is not None}


def fred_csv(name):
    with (raw / name).open(encoding="utf-8") as f:
        return {t: v for t, v in list(csv.reader(f))[1:] if v not in ("", ".")}


def replace(path, key, unit, field, code, note, region, points):
    """就地换掉台账中的旧样本，行序不变。"""
    old = catalog.series[key]
    assert (old["region"], old["unit"]) == (region, unit), key
    old.update(dates=set(), files=set(), columns=set(), codes=set(), notes=set())
    old.pop("sample")
    for t, v in points:
        catalog.put(path, t, v, key[0], key[1], "日", catalog.C, unit, field, code, note, region=region)


def hithink():
    data = json.loads((raw / "check-hithink.json").read_bytes())
    assert data["ok"] and not data["meta"]["truncated"]
    return {x["thscode"]: {datetime.fromtimestamp(b["date_ms"] / 1000, ZoneInfo("Asia/Shanghai")).date().isoformat(): b["close_price"]
                           for b in x["item"]} for x in data["data"]["item"]}


def compare(series, other):
    """独立来源抽核：同一区间日期须一致，返回重合天数和最大差。"""
    first = min(other)
    assert {t for t in series if t >= first} == set(other)
    return dict(from_date=first, days=len(other),
                max_abs_diff=float(max(abs(D(series[t]) - D(str(v))) for t, v in other.items())))


if __name__ == "__main__":
    names = ids.lookup("choice-market")
    new, old = closes(raw / "market_close.csv"), closes(catalog.old / "market_close.csv")
    assert list(new) == request["codes"] and not request["errors"]
    checks = {}
    for code, s in new.items():
        days, before = sorted(s), old[code]
        assert days[0] == "2021-01-04" and days[-1] == CUTOFF, (code, days[0], days[-1])
        overlap = [t for t in days if min(before) <= t <= max(before)]
        assert overlap == sorted(before)
        diff = [t for t in overlap if D(s[t]) != D(before[t])]
        moves = [(float(D(s[b]) / D(s[a]) - 1) * 100, b) for a, b in zip(days, days[1:])]
        top = max(moves, key=lambda x: abs(x[0]))
        checks[code] = dict(name=names[code]["name"], start=days[0], end=days[-1], days=len(days),
                            overlap=[overlap[0], overlap[-1]], overlap_days=len(overlap), mismatches=diff,
                            largest_move=[top[1], round(top[0], 2)], missing_weekdays=MISSING.get(code, []))
        assert not diff and not set(MISSING.get(code, [])) & set(days)
    for code, other in hithink().items():
        checks[code]["check_hithink"] = compare(new[code], other)
    checks["SPX.GI"]["check_fred"] = compare(new["SPX.GI"], fred_csv("check-SP500.csv"))

    request_edb, macro = edb()
    assert set(macro) == set(EDB_NOTES)
    for code, s in macro.items():
        days, before = list(s), earlier(code)
        assert days[0] == "2024-01-02" and days[-1] == CUTOFF
        diff = [t for t in before if D(s[t]) != D(before[t])]
        gap = max((datetime.fromisoformat(b) - datetime.fromisoformat(a)).days for a, b in zip(days, days[1:]))
        assert not diff and gap <= 11
        checks[code] = dict(name=ids.lookup()[code]["name"], start=days[0], end=days[-1], days=len(days),
                            overlap_days=len(before), mismatches=diff, longest_gap_calendar_days=gap,
                            filled_days=sum("2026-10-16" <= t < "2026-12-01" and t not in before for t in days),
                            repeats=[b for a, b in zip(days, days[1:]) if D(s[a]) == D(s[b])])
    checks["EMG00002651"]["check_fred"] = compare(macro["EMG00002651"], fred_csv("check-VIXCLS.csv"))

    table = reports / "补充-choice.行情.csv"
    with table.open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow("日期 代码 名称 收盘 单位".split())
        w.writerows([t, c, names[c]["name"], v, names[c]["unit"]] for c in new for t, v in sorted(new[c].items()))

    update.employment()
    update.trade()
    update.housing()
    quotes = {}
    for p, t, r in catalog.rows("补充-choice.行情"):
        quotes.setdefault(r["代码"], []).append((t, r["收盘"]))
    for code, points in quotes.items():
        note = "2026-12-23 取数，已取代 10 月样本，重叠期一致"
        if code in MISSING:
            note += "。缺 " + "、".join(MISSING[code]) + "，未填补"
        name = names[code]["name"]
        key = (catalog.U if "美元" in name else catalog.E, name + "收盘", "日", catalog.C)
        replace(p, key, names[code]["unit"], "收盘", code, note, names[code]["region"], points)
    table_edb = reports / "补充-choice.EDB.csv"
    keys = {code: next(k for k, x in catalog.series.items() if k[3] == catalog.C and code in x["codes"]) for code in macro}
    with table_edb.open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow("日期 代码 名称 数值 单位".split())
        w.writerows([t, c, keys[c][1], v, catalog.series[keys[c]]["unit"]] for c in macro for t, v in macro[c].items())
    catalog.inputs.add(table_edb)
    for code, s in macro.items():
        x = catalog.series[keys[code]]
        replace(table_edb, keys[code], x["unit"], "数值", code,
                "2026-12-23 取数，已补 10 月中旬至 12 月 1 日空档。2024 年以前请求报错，未取到" + EDB_NOTES[code],
                x["region"], s.items())
    catalog.build()
    catalog.here = baseline.parent
    catalog.render()

    files = catalog.inputs | {baseline, update.baseline, here / "run.py", here / "fetch.py", here / "verify.py", here / "fetch_edb.py",
                              baseline.parent / "template.html", reports.parent / "README.md",
                              REPO / "docs/data-ids/choice-market.csv"}
    files -= {table, table_edb}
    outputs = [table, table_edb, reports / "补充-choice.md", *update.outputs]
    manifest.write(here, experiment="cross/2026-12-15-source-check", data_source="choice",
                   status="DONE_WITH_LIMITS", information_cutoff="2026-12-15 各市场当日收盘",
                   retrieved_at=[request["retrieved_from"], request_edb["retrieved_to"]],
                   requests=[request, {k: v for k, v in request_edb.items() if k != "values"},
                             dict(file="check-hithink.json", args="index history-batch --thscodes 000001.SH,399006.SZ",
                                  note="2024-01-02 至 2026-12-15，仅核对"),
                             dict(file="check-SP500.csv", url="https://fred.stlouisfed.org/graph/fredgraph.csv"
                                  "?id=SP500&cosd=2021-01-04&coed=2026-12-15", note="仅核对"),
                             dict(file="check-VIXCLS.csv", url="https://fred.stlouisfed.org/graph/fredgraph.csv"
                                  "?id=VIXCLS&cosd=2024-01-02&coed=2026-12-15", note="仅核对")],
                   checks=checks,
                   history=["六个行情序列一次登录取完，无报错。",
                            "四条 EDB 首次按 2021-01-04 起整段请求，均报 10000013，见 raw/edb-failed-1.json。"
                            "第二次登录按年分段，2024 至 2026 年成功，2021 至 2023 年仍报 10000013，未再重试。",
                            "各来源均在 2026-12-23 取数，请求截止日均为 2026-12-15。"],
                   limits=["取数日晚于截止日，若供应商事后修订历史值，无法从本次结果识别",
                           "恒生指数、离岸人民币、美元指数没有做独立来源逐日核对",
                           "离岸人民币缺 2 个工作日，美元指数缺 3 个，未填补",
                           "Choice 未说明外汇日收盘的截取时点",
                           "四条 EDB 序列 2021 至 2023 年未取到，原因未确定",
                           "布油连续合约与 Wind 有 24 日不同，COMEX 黄金有 19 日与前一日相同"],
                   inputs={str(p.relative_to(REPO)): hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(files)},
                   outputs=[os.path.relpath(p, here) for p in outputs])
    print(json.dumps(checks, ensure_ascii=False, indent=1))
