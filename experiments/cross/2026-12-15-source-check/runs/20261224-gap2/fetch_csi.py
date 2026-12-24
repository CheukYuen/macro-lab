"""中证官网日线：中证红利全收益、科创50全收益，截至 2026-12-15。已有 raw 时跳过。"""
import json
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import Request, urlopen

from macrolab import ids

raw = Path(__file__).resolve().parent / "raw"
CODES = [c for c, r in ids.lookup("market-csi").items() if r["name"] in ("中证红利全收益", "科创50全收益")]
assert len(CODES) == 2

for code in CODES:
    p = raw / f"csi-{code}.json"
    if p.exists():
        continue
    url = "https://www.csindex.com.cn/csindex-home/perf/index-perf?" + urlencode(
        dict(indexCode=code, startDate="20151216", endDate="20261215"))
    with urlopen(Request(url, headers={"Referer": "https://www.csindex.com.cn/", "User-Agent": "Mozilla/5.0"}), timeout=50) as r:
        body = r.read()
    rows = json.loads(body)["data"]
    assert rows and rows[-1]["tradeDate"] == "20261215", code
    p.write_bytes(body)
    print(code, rows[0]["indexNameCnAll"], len(rows), rows[0]["tradeDate"], rows[-1]["close"], len(body))
