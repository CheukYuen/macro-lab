"""Offline replay. CLI arguments in manifest are relative to hithink-finance."""
import csv
import json
from datetime import datetime, timedelta, timezone
from pathlib import Path

from macrolab import ids, manifest

root = Path(__file__).resolve().parent
reports = root.parent.parent / "reports"
tables = ids.load("hithink")
cu, au, *indexes = [r["id"] for r in tables]
wind = next(x["id"] for x in ids.load("wind-extra") if x["query"] == "copper")
tz = timezone(timedelta(hours=8))
requests = []


def read(name, args):
    response = json.loads((root / "raw" / (name + ".json")).read_text(encoding="utf8"))
    assert response["ok"] and not response["meta"]["truncated"]
    assert response["command"] == ".".join(args.split()[:2])
    rows = response["data"]["item"]
    requests.append(dict(file=name + ".json", args=args + " --format json", rows=len(rows)))
    return rows


def daily(rows, key):
    data = {datetime.fromtimestamp(x[key] / 1000, tz).date().isoformat(): x for x in rows}
    assert len(data) == len(rows)
    return data


def reference(name):
    with (reports / name).open(encoding="utf8") as f:
        return list(csv.DictReader(f))


def save(name, header, rows):
    with (reports / name).open("w", encoding="utf8", newline="") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(header.split())
        writer.writerows(rows)


known = {x["thscode"] for x in read("main", "futures main-continuous")}
for q in "DR001 DR007 国债净融资 基础设施投资 全市场换手率 前瞻市盈率 中证全指 沪深300 中证800 南华工业品 CFETS 同业存单 全A".split():
    known.update(x["thscode"] for x in read("search-" + q, f"symbol search --q {q} --limit 10"))
for file, q in [("985", "000985"), ("all", "全A")]:
    known.update(x["thscode"] for x in read(file, f"symbol search --q {q} --asset-type a-share-index"))
assert set([cu, au, *indexes]) <= known
bars = {}
for file, code, start, end in [
    (cu, cu, 1704038400000, 1797350399999), (au, au, 1704038400000, 1797350399999),
    ("early", cu, 1420041600000, 1704038399999), ("retry", cu, 1796832000000, 1797264000000)
]:
    bars[file] = daily(read(file, f"futures daily --thscode {code} --start {start} --end {end}"), "timestamp")
assert not bars["early"].keys() & bars[cu].keys()
assert all(bars[cu][d] == x for d, x in bars["retry"].items())
bars[cu].update(bars["early"])
for codes, snap, hist in [(indexes[:2], "snapshot", "history"), (indexes[2:], "all-snapshot", "all-history-batch")]:
    arg = " --thscodes " + ",".join(codes)
    assert {x["thscode"] for x in read(snap, "index snapshot" + arg)} == set(codes)
    batch = read(hist, "index history-batch" + arg + " --start-ms 1704038400000 --end-ms 1797350399999")
    assert {x["thscode"] for x in batch} == set(codes)
    for x in batch:
        bars[x["thscode"]] = daily(x["item"], "date_ms")
        assert len(bars[x["thscode"]]) == 715
names = {x["id"]: x["name"] for x in tables}
save("补充-hithink.行情.csv", "日期 代码 名称 收盘 成交量原值 成交额原值",
     ([day, code, names[code], x["close_price"], x["volume"], x["turnover"]]
      for code in names for day, x in sorted(bars[code].items())))
refs = {
    cu: {datetime.strptime(x["期标"], "%Y%m%d").date().isoformat(): float(x["值"])
         for x in reference("补充-market.Wind.csv") if x["代码"] == wind},
    au: {x["日期"]: float(x["收盘元每克"]) for x in reference("追补-gap.黄金主连.csv")
         if "2024-01-01" <= x["日期"] <= "2026-12-15"}
}
diff = []
for code, ref in refs.items():
    assert len(ref) == 715 and set(ref) == set(bars[indexes[-1]])
    for day, value in sorted(ref.items()):
        price = bars[code].get(day, {}).get("close_price")
        if price != value:
            diff.append([day, code, price, "Wind" if code == cu else "新浪", value])
assert len(diff) == 98 and diff[0][:3] == ["2026-12-11", cu, None]
save("补充-hithink.差异.csv", "日期 代码 同花顺收盘 对照来源 对照收盘", diff)
for code, data in bars.items():
    print(code, len(data), min(data), max(data))
manifest.write(root, experiment="cross/2026-12-15-source-check", data_source="hithink",
               status="DONE_WITH_LIMITS", information_cutoff="2026-12-16 Asia/Shanghai，日线截至 12-15",
               requests=requests, limits=["行情无全市场换手率或前瞻PE，宏观序列未找到", "沪铜缺一天，黄金主连有97日差异"],
               history=["同花顺金融数据 API CLI 0.2.9，沪铜短窗重查仍缺 12-11。仅离线读取 Wind 和新浪对照。"],
               outputs=["../../reports/补充-hithink" + ext for ext in [".md", ".行情.csv", ".差异.csv"]])
