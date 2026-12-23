"""一次登录取六个日线收盘，2021-01-04 至 2026-12-15。已有 raw 时拒绝覆盖。"""
import json
import sys
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

from macrolab import ids
from macrolab.sources import choice

here = Path(__file__).resolve().parent
raw = here / "raw"
START, END = "2021-01-04", "2026-12-15"
CODES = ["000001.SH", "399006.SZ", "HSI.HI", "SPX.GI", "USDCNH.FX", "USDX.FX"]

if __name__ == "__main__":
    known = ids.lookup("choice-market")
    assert all(c in known for c in CODES)
    if (raw / "request.json").exists():
        sys.exit("raw 已存在，复测请另建运行目录")
    raw.mkdir(exist_ok=True)
    # macOS 版 SDK 靠 site-packages 里的 EmQuantAPI.pth 找动态库。
    site = here / "out/site-packages"
    site.mkdir(parents=True, exist_ok=True)
    (site / "EmQuantAPI.pth").write_text(str(choice.SDK_DIR) + "\n")
    sys.path.insert(0, str(site))
    now = lambda: datetime.now(ZoneInfo("Asia/Shanghai")).isoformat(timespec="seconds")
    began = now()
    with choice.session() as c:
        frame, errors = choice.closes(c, CODES, START, END)
    request = dict(function="c.csd", field="CLOSE", codes=CODES, start=START, end=END,
                   options="Period=1,AdjustFlag=1,Order=1,Market=0,Ispandas=1",
                   retrieved_from=began, retrieved_to=now(), errors=errors)
    (raw / "request.json").write_text(json.dumps(request, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    if len(frame):
        frame.to_csv(raw / "market_close.csv", index=False)
        print(frame.groupby("CODES")["CLOSE"].agg(["size", "count"]))
    print("errors:", errors)
