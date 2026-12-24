"""海关总署英文站快讯表 (6) 主要进口商品量值（美元），2024-02 至 2026-11。1–2 月合并发布，无 1 月表。已有文件跳过。"""
import re
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.request import Request, urlopen

raw = Path(__file__).resolve().parent / "raw/customs"
BASE = "http://english.customs.gov.cn/statics/report/preliminary{}.html"
MONTHS = dict(zip("Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split(), range(1, 13)))


def get(url):
    with urlopen(Request(url, headers={"User-Agent": "Mozilla/5.0"}), timeout=30) as r:
        return r.read()


def save(job):
    period, url = job
    p = raw / f"import-{period}.html"
    if not p.exists():
        p.write_bytes(get(url))
    return period


jobs = []
for year in (2024, 2025, 2026):
    index = get(BASE.format("" if year == 2026 else year)).decode("utf-8")
    row = next(r for r in re.findall(r"(?s)<tr.*?</tr>", index) if re.search(r"Major Imports? .*USD", r) and "Quantity" in r)
    jobs += [(f"{year}-{MONTHS[m]:02d}", u) for u, m in re.findall(r"href=[\"']?(http[^\s\"'>]+)[\"']?>\s*(\w{3})\.", row)
             if f"{year}-{MONTHS[m]:02d}" <= "2026-11"]
with ThreadPoolExecutor(3) as ex:
    done = list(ex.map(save, jobs))
(raw / "urls.csv").write_text("period,url\n" + "".join(f"{p},{u}\n" for p, u in jobs), encoding="utf-8")
print(len(done), done)
