"""Wind EDB：按 ID 检索日频利率、信用、汇率、商品与月频韩国出口。逐个查询，遇积分不足即停。已有文件跳过。"""
import json
import shutil
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory

from macrolab import REPO, ids

raw = Path(__file__).resolve().parent / "raw"
gap = {r["key"]: r["id"] for r in ids.load("market-gap")}
extra = ids.load("wind-extra")
of = lambda *q: [r["id"] for r in extra if r["query"] in q]
batches = {
    "rates": of("rates") + [r["id"] for r in ids.load("wind-overnight")],
    "credit": of("credit") + [gap[k] for k in ("aa", "aaa", "gov")],
    "fx": of("fx", "copper"),
    "margin": of("margin"),
    "korea": of("korea"),
}
with TemporaryDirectory() as tmp:
    cli = Path(tmp) / "wind"
    shutil.copytree(REPO / ".agents/skills/wind-mcp-skill", cli, ignore=shutil.ignore_patterns("update-*", "config.json"))
    for key, codes in batches.items():
        dest = raw / f"wind-{key}.json"
        if dest.exists():
            continue
        q = dict(question=",".join(codes), beginDate="2026-09-01" if key == "korea" else "2026-12-01", endDate="2026-12-24")
        r = subprocess.run(["node", "scripts/cli.mjs", "call", "economic_data", "query_economic_indicator_data",
                            json.dumps(q, ensure_ascii=False)], cwd=cli, capture_output=True, text=True, timeout=55)
        d = json.loads(r.stdout)
        if r.returncode or d.get("ok") is False or d.get("isError"):
            (raw / f"wind-{key}-failed.json").write_text(r.stdout, encoding="utf-8")
            print(key, "FAILED", r.stdout[:400])
            break
        dest.write_text(r.stdout, encoding="utf-8")
        for m in json.loads(d["content"][0]["text"]).get("metrics", []):
            print(key, m["meta"]["code"], m["meta"]["name"], len(m["date"]), m["date"][-1:], m["value"][-1:])
