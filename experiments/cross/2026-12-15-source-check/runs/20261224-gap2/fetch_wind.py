"""Wind EDB：重点商品量价与全国二手房网签面积。ID 取自 docs/data-ids/wind-trade-housing.csv，已有 raw 时跳过。"""
import csv
import json
import shutil
import subprocess
from collections import defaultdict
from pathlib import Path
from tempfile import TemporaryDirectory

from macrolab import REPO

raw = Path(__file__).resolve().parent / "raw"
groups = defaultdict(list)
for r in csv.DictReader(open(REPO / "docs/data-ids/wind-trade-housing.csv", encoding="utf-8")):
    groups[r["query"]].append(r["id"])

with TemporaryDirectory() as tmp:
    cli = Path(tmp) / "wind"
    shutil.copytree(REPO / ".agents/skills/wind-mcp-skill", cli, ignore=shutil.ignore_patterns("update-*", "config.json"))
    for key, codes in groups.items():
        dest = raw / f"wind-{key}.json"
        if dest.exists():
            continue
        q = dict(question=",".join(codes), beginDate="2021-01-01", endDate="2026-12-15")
        r = subprocess.run(["node", "scripts/cli.mjs", "call", "economic_data", "query_economic_indicator_data",
                            json.dumps(q, ensure_ascii=False)], cwd=cli, capture_output=True, text=True, timeout=55)
        d = json.loads(r.stdout)
        if r.returncode or d.get("ok") is False or d.get("isError"):
            (raw / f"wind-{key}-failed.json").write_text(r.stdout, encoding="utf-8")
            print(key, "FAILED", r.stdout[:300])
            continue
        dest.write_text(r.stdout, encoding="utf-8")
        print(key, len(r.stdout))
