"""一次登录取四条 EDB 日线，2021-01-04 至 2026-12-15，补 10 月中旬至 12 月 1 日的空档。已有 raw 时拒绝覆盖。"""
import json
import sys
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

from macrolab import ids
from macrolab.sources import choice

here = Path(__file__).resolve().parent
dest = here / "raw/edb.json"
START, END = "2021-01-04", "2026-12-15"
CODES = ["EMM00058124", "EMG00002651", "EMM01588169", "EMI01778678"]

if __name__ == "__main__":
    known = ids.lookup()
    assert all(known[c]["frequency"] == "日" for c in CODES)
    if dest.exists():
        sys.exit("raw 已存在，复测请另建运行目录")
    sys.path.insert(0, str(here / "out/site-packages"))  # fetch.py 已在此写入 EmQuantAPI.pth
    now = lambda: datetime.now(ZoneInfo("Asia/Shanghai")).isoformat(timespec="seconds")
    began = now()
    values, errors, windows = {}, {}, []
    with choice.session() as c:
        # 首次整段请求四条均报 10000013（raw/edb-failed-1.json）。先用短区间探测，通了再按年分段。
        _, probe = choice.edb(c, CODES[:1], "2026-10-01", END)
        if probe:
            errors = {"probe": probe}
        else:
            for year in range(2021, 2027):
                a, b = max(START, f"{year}-01-01"), min(END, f"{year}-12-31")
                got, bad = choice.edb(c, CODES, a, b)
                windows.append([a, b])
                for code, block in got.items():
                    values.setdefault(code, []).append(block)
                if bad:
                    errors[a] = bad
    dest.write_text(json.dumps(dict(function="c.edb", codes=CODES, start=START, end=END, retrieved_from=began,
                                    retrieved_to=now(), errors=errors, windows=windows, values=values),
                               ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print({k: [(len(b["dates"]), b["dates"][0], b["dates"][-1]) for b in v] for k, v in values.items()}, "errors:", errors)
