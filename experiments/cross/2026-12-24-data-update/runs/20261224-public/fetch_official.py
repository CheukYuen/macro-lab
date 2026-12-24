"""央行公开市场公告、财政部收支与地方债、中央国债公告的列表与新发布页。网页缓存在 out/，命中字段在 build.py 里落 raw。"""
import hashlib
import html
import json
import re
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.parse import urljoin
from urllib.request import Request, urlopen

from macrolab import ids

here = Path(__file__).resolve().parent
SINCE, END = "2026-12-01", "2026-12-24"


def load(url):
    p = here / "out" / hashlib.sha256(url.encode()).hexdigest()
    if not p.exists():
        with urlopen(Request(url, headers={"User-Agent": "Mozilla/5.0"}), timeout=30) as r:
            p.write_bytes(r.read())
    return p.read_text("utf8")


def clean(url):
    return re.sub(r"\s+", "", html.unescape(re.sub("<[^>]+>", "", load(url))))


def pages():
    omo = "https://www.pbc.gov.cn/zhengcehuobisi/125207/125213/125431/125475/index.html"
    for href, title, day in re.findall(r'<a href="([^"]+)"[^>]+title="([^"]+)" istitle="true">.*?</a>.*?class="hui12">([0-9-]+)', load(omo)):
        yield "omo", title, day, urljoin(omo, href)
    src = {r["id"]: r["url"] for t in ("fiscal", "central") for r in ids.load(t)}
    for kind in ("budget", "debt", "auction"):
        for n in range(4 if kind == "auction" else 1):
            u = src[kind] + (f"index_{n}.htm" if n else "")
            for href, title, day in re.findall(r'href="([^"]+)"\s+title="([^"]+)"[^>]*>.*?</a>\s*<span>([0-9-]+)', load(u)):
                yield kind, title, day, urljoin(u, href)


if __name__ == "__main__":
    docs = [dict(kind=k, title=t, date=d, url=u) for k, t, d, u in pages() if SINCE <= d <= END]
    with ThreadPoolExecutor(3) as ex:
        for d, text in zip(docs, ex.map(clean, [d["url"] for d in docs])):
            d["sha256_html"] = hashlib.sha256(load(d["url"]).encode()).hexdigest()
            d["text"] = text
            print(d["kind"], d["date"], d["title"], len(text))
    (here / "raw/official.json").write_text(json.dumps(docs, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
