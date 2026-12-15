"""National Bureau of Statistics monthly series. Keep the response intact for archiving."""
import json
import re
from urllib.request import Request, urlopen

from macrolab import ids

URL = "https://data.stats.gov.cn/dg/website/publicrelease/web/external/stream/esData"


def monthly_request(group: str, start: str, end: str) -> Request:
    """Build a nationwide request for one registered table, e.g. cpi0, 202601, 202611."""
    if not all(re.fullmatch(r"[0-9]{4}(0[1-9]|1[0-2])", m) for m in (start, end)) or start > end:
        raise ValueError("需要按年月顺序传入 YYYYMM")
    rows = [r for r in ids.load("a-stock-data") if r["key"].startswith(group + "_") and r["catalog"]]
    if not rows or len({(r["catalog"], r["root"]) for r in rows}) != 1:
        raise ValueError(f"未登记或跨目录的统计局指标组 {group}")
    body = dict(cid=rows[0]["catalog"], indicatorIds=[r["id"] for r in rows],
                daCatalogId="", showType="1", rootId=rows[0]["root"],
                das=[dict(text="全国", value="000000000000")], dts=[f"{start}MM-{end}MM"])
    return Request(URL, data=json.dumps(body).encode(), headers={
        "Referer": "https://data.stats.gov.cn/dg/website/page.html",
        "Content-Type": "application/json", "User-Agent": "Mozilla/5.0"})


def monthly(group: str, start: str, end: str) -> bytes:
    """Return original JSON bytes. Blank cells are missing, including unpublished months."""
    req = monthly_request(group, start, end)
    with urlopen(req, timeout=40) as response:
        raw = response.read()
    payload = json.loads(raw)
    if payload.get("success") is not True or not payload.get("data"):
        raise ValueError(f"{group} 查询失败或未返回月份")
    expected = set(json.loads(req.data)["indicatorIds"])
    seen = set()
    for period in payload["data"]:
        if not start + "MM" <= period["code"] <= end + "MM":
            raise ValueError("返回月份超出范围")
        for cell in period["values"]:
            if cell["_id"] not in expected:
                raise ValueError("指标 ID 不匹配")
            if cell["value"] not in ("", None):
                seen.add(cell["_id"])
    if seen != expected:
        raise ValueError(f"区间内指标无有效值 {expected - seen}")
    return raw
