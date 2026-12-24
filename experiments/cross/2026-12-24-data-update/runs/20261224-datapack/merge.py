"""把 ../../reports/新增观测.csv 并入 20261223-ledger 的 datapack，在本目录 datapack/ 写出截至 2026-12-24 的完整新版。
旧包只读。人民币出口、进口同比等历史值差异沿用旧值，不替换。"""
import csv, re, shutil
from collections import defaultdict
from datetime import date
from pathlib import Path
from macrolab import manifest

HERE = Path(__file__).resolve().parent
OLD = HERE.parents[4] / "experiments/cn/2026-12-19-cn-macro-trial/runs/20261223-ledger/datapack"
OUT, REP = HERE / "datapack", HERE.parents[1] / "reports"

def read(p, enc="utf-8"):
    with open(p, encoding=enc, newline="") as f:
        return list(csv.DictReader(f))
def write(p, rows):
    with open(p, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, list(rows[0]), lineterminator="\n"); w.writeheader(); w.writerows(rows)
def sub(text, a, b):
    assert a in text, a
    return text.replace(a, b)

add = defaultdict(list)
for r in read(REP / "新增观测.csv", "utf-8-sig"):
    add[r["series_id"]].append(r)
cat = read(OLD / "catalog.csv"); by = {r["series_id"]: r for r in cat}
if OUT.exists():
    shutil.rmtree(OUT)
shutil.copytree(OLD, OUT)

full, total = {}, 0
for f in sorted((OUT / "series").glob("*.csv")):
    rows = read(f)
    groups = defaultdict(list)
    for r in rows:
        groups[r["series_id"]].append(r)
    out = []
    for sid, g in groups.items():
        if sid in add:
            d = {r["期标"]: r for r in g}
            assert len(d) == len(g)
            for n in add[sid]:
                assert (n["期标"] in d) == (n["处理"] == "替换"), n
                s = n["来源"]
                s = "Choice" if "当日取 Choice" in s else s.replace("（原 Wind）", "")
                assert n["指标"] == g[0]["指标"] and n["单位"] == g[0]["单位"]
                d[n["期标"]] = {**g[0], "期标": n["期标"], "数值": n["数值"], "来源": s}
            g = [d[k] for k in sorted(d)]
            full[sid] = g
        out += g
    write(f, out); total += len(out)
assert set(full) == set(add)

SW = {"S116": "货币网", "S118": "市场日报与货币网（12-18 只有两位小数）", "S120": "市场日报与货币网（12-18 只有两位小数）", "S121": "市场日报与货币网 DR001 计算（12-18 只有两位小数）",
      "S146": "上交所官网", "S147": "深交所官网（两位小数）", "S195": "货币网", "S212": "Choice NHII.NH（两位小数）", "S213": "上金所官网"}
panel = {r["series_id"]: r for r in read(OLD / "summary_panel.csv")}
snap = {r["series_id"]: r for r in read(OLD / "historical_monthly_snapshots.csv")}
for sid, g in full.items():
    c, p = by[sid], panel[sid]
    keys = [r["期标"] for r in g]
    c["截止日"], c["有效观测数"] = keys[-1], str(len(keys))
    if c["频率"] in "日周":
        tail = [date.fromisoformat(k) for k in keys if k >= "2026-11-20"]
        old_gap = int(re.search(r"\d+", c["最长断档"].replace("最大自然日间隔", ""))[0])
        assert max((b - a).days for a, b in zip(tail, tail[1:])) <= old_gap, (sid, old_gap)
    else:
        for r in g:
            if r["期标"] in p: p[r["期标"]] = r["数值"]
    n = c["限制与口径"]
    if sid in ("S210", "S216", "S217"):
        c["最长断档"] = c["最长断档"].replace("缺2026-12-11; 另缺", "缺").replace("; 缺2026-12-11", "")
        n = re.sub(r"缺 2026-12-11[；。]", "", n)
        assert "2026-12-11" not in n + c["最长断档"], (n, c["最长断档"])
    n = n.replace("12 月仅至 15 日", "12 月仅至 24 日").replace("2026-12 截至 15 日", "2026-12 截至 24 日")
    ex = []
    if sid in SW: ex.append(f"2026-12-15 及以前为 Wind，其后新增值取自{SW[sid]}")
    if sid in ("S149", "S151", "S153", "S155", "S157"): ex.append("2026-12-24 收盘取自 Choice")
    if sid == "S207": ex.append("2026-12-18 起由 2027 年 2 月合约换为 3 月合约，两者当日差 2.30 美元，跨换月涨幅不能直接用")
    n = "；".join([x for x in [n] if x != "台账未附限制" or not ex] + ex)
    c["限制与口径"] = n
    p.update({"最新期": keys[-1], "最新值": g[-1]["数值"]})
by["S211"]["限制与口径"] = sub(by["S211"]["限制与口径"], "同花顺少 2026-12-11，", "")
for sid in ("S124", *(f"S{i}" for i in range(138, 144)), "S145", "S194", "S208", "S211"):
    by[sid]["限制与口径"] += "；Wind 积分用尽，未更新到 2026-12-24"
for sid, p in panel.items():
    for k in ("截止日", "有效观测数", "最长断档"): p[k] = by[sid][k]
    snap[sid]["截止日"] = by[sid]["截止日"]
write(OUT / "catalog.csv", cat); write(OUT / "summary_panel.csv", list(panel.values())); write(OUT / "historical_monthly_snapshots.csv", list(snap.values()))

m = (OLD / "metadata.md").read_text(encoding="utf-8")
for a, b in [
    ("- 信息截止日为 `2026-12-16`。所有观测的日期或所属期均不晚于该日。\n", "- 信息截止日为 `2026-12-24`。本版在截至 `2026-12-16` 的旧包上并入 `2026-12-24` 取得的新增观测；旧包原件未改。\n- 226 条中 106 条有新值，107 条无新发布，11 条因 Wind 积分用尽未更新，2 条停更。各序列截止日见 `catalog.csv`。海外行情多为 `2026-12-23`，美债为 `2026-12-22`。\n- 旧来源取不到、改由其他来源续接的序列，明细中 `来源` 列按行标明，`catalog.csv` 的 `来源` 仍写旧来源并在限制中说明。\n- 重叠期与旧值不同的历史读数沿用旧值，未替换。\n"),
    ("由 `build_datapack.py` 离线生成", "旧包由 `build_datapack.py` 离线生成，本版由 `merge.py` 并入增量"),
    ("- 10 条 Choice 日线于 2026-12-23 取数，读数截至 `2026-12-15`：", "- 10 条 Choice 日线截至 `2026-12-15` 的读数于 2026-12-23 取得，其后读数于 2026-12-24 取得："),
    ("包内没有 `2026-12-16` 之后的数据。", "包内没有 `2026-12-24` 之后的数据。"),
    ("明细合计 181,670 行", f"明细合计 {total:,} 行"),
    ("中央国债月度表 9 条（至 12 月 15 日）、沪金主连月末与月均收盘 2 条（至 12 月 15 日）、2026 年地方专项债预期目标（年频）。", "中央国债月度表 9 条（至 12 月 24 日）、沪金主连月末与月均收盘 2 条（至 12 月 24 日）、LPR 2 条、2026 年地方专项债预期目标（年频）。"),
    ("`2026-12` 列有值的只有三类", "`2026-12` 列有值的只有四类"),
    ("财政收支、土地出让收入与地方债发行截至 `2026-10`。", "财政收支、土地出让收入截至 `2026-11`，地方债发行截至 `2026-10`。"),
    ("`2026-12` 仅统计至 12 月 15 日", "`2026-12` 仅统计至 12 月 24 日"),
    ("始于 `2023-12`，截至 `2026-10`。", "始于 `2023-12`，截至 `2026-11`。"),
    ("统计局（至 `2026-10`）的出口、进口同比重叠期合计 44 个读数", "统计局（至 `2026-11`）的出口、进口同比，截至 `2026-10` 的重叠期合计 44 个读数"),
    ("采用中证来源，截至 `2026-12-15`。", "采用中证来源，截至 `2026-12-23`；`2026-12-24` 收盘取自 Choice，成交量缺当日。"),
    ("`2026-12` 为截至 15 日的未完月", "`2026-12` 为截至 24 日的未完月"),
    ("始于 2015 年，缺 `2026-12-11`，另缺 ", "始于 2015 年，缺 "),
    ("FRED 欧洲布伦特为现货价格，截至 `2026-12-08`。", "FRED 欧洲布伦特为现货价格，截至 `2026-12-22`。Choice 连续价 `2026-12-18` 起由 2027 年 2 月合约换为 3 月合约，两者当日差 2.30 美元。"),
    ("无 `2026-11` 财政收支，无专项债", "无专项债"),
]:
    m = sub(m, a, b)
(OUT / "metadata.md").write_text(m, encoding="utf-8")

# ---- 读回核对
new, old = {}, {}
for root, d in ((OUT, new), (OLD, old)):
    for f in sorted((root / "series").glob("*.csv")):
        for r in read(f):
            k = (r["series_id"], r["期标"], r.get("城市", "")); assert k not in d, k; assert r["数值"]; float(r["数值"])
            d[k] = (r["数值"], r["来源"], r["单位"])
rep = {(r["series_id"], r["期标"], "") for g in add.values() for r in g if r["处理"] == "替换"}
assert set(old) <= set(new) and len(new) - len(old) == sum(r["处理"] != "替换" for g in add.values() for r in g)
assert all(new[k] == old[k] for k in old if k not in rep)
assert all(new[(r["series_id"], r["期标"], "")][0] == r["数值"] for g in add.values() for r in g)
cnt, last = defaultdict(int), {}
for sid, k, _ in new:
    assert k <= "2026-12-24" or len(k) != 10
    cnt[sid] += 1; last[sid] = max(last.get(sid, ""), k)
for r in read(OUT / "catalog.csv"):
    assert (r["有效观测数"], r["截止日"]) == (str(cnt[r["series_id"]]), last[r["series_id"]]), r
print("核对通过：旧", len(old), "新", len(new), "替换", len(rep), "条目", len(cat))

lim = ["11 条 Wind 序列停在 12-14 或 12-15", "历史值差异沿用旧值", "美债、全收益指数、估值没有独立来源核对"]
manifest.write(HERE, experiment="cross/2026-12-24-data-update", data_source="derived", status="DONE_WITH_LIMITS", information_cutoff="2026-12-24",
    requests="无网络请求；旧 datapack + reports/新增观测.csv", limits=lim, outputs=[str(p.relative_to(HERE)) for p in sorted(OUT.rglob("*")) if p.is_file()])
