"""同花顺 CLI：沪铜、沪金主连与四个指数，2026-12-01 至 12-24。已有文件跳过。"""
import json
import subprocess
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

from macrolab import ids

raw = Path(__file__).resolve().parent / "raw"
tz = ZoneInfo("Asia/Shanghai")
a, b = (str(int(datetime(2026, 12, d, h, m, tzinfo=tz).timestamp() * 1000)) for d, h, m in ((1, 0, 0), (24, 23, 59)))
rows = ids.load("hithink")
jobs = {r["id"]: ["futures", "daily", "--thscode", r["id"], "--start", a, "--end", b] for r in rows if r["query"] == "futures.daily"}
jobs["index"] = ["index", "history-batch", "--thscodes", ",".join(r["id"] for r in rows if r["query"] != "futures.daily"), "--start-ms", a, "--end-ms", b]


def get(item):
    key, args = item
    p = raw / f"{key}.json"
    if not p.exists():
        r = subprocess.run(["hithink-finance", *args, "--format", "json"], capture_output=True, text=True, timeout=50)
        d = json.loads(r.stdout)
        if r.returncode or not d["ok"]:
            return key, "FAILED", r.stdout[:300]
        p.write_text(r.stdout, encoding="utf-8")
    return key, len(p.read_text())


with ThreadPoolExecutor(3) as ex:
    for r in ex.map(get, jobs.items()):
        print(*r)
