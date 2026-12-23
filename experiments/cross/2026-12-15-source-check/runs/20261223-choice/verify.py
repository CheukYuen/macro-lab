"""独立来源抽核，只用于核对，不进入台账。同花顺核 A 股两指数，FRED SP500 核标普500。"""
import subprocess
import urllib.request
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

from macrolab.sources import fred

raw = Path(__file__).resolve().parent / "raw"
tz = ZoneInfo("Asia/Shanghai")
ms = lambda *d: str(int(datetime(*d, tzinfo=tz).timestamp() * 1000))

if __name__ == "__main__":
    out = subprocess.run(["hithink-finance", "index", "history-batch", "--thscodes", "000001.SH,399006.SZ",
                          "--start-ms", ms(2024, 1, 1), "--end-ms", str(int(ms(2026, 12, 16)) - 1),
                          "--format", "json"], capture_output=True, text=True)
    (raw / "check-hithink.json").write_text(out.stdout, encoding="utf-8")
    print("hithink exit", out.returncode, len(out.stdout))
    # 加 coed，避免截止日之后的数据进入 raw。
    url = fred.URL.format(sid="SP500", start="2021-01-04") + "&coed=2026-12-15"
    with urllib.request.urlopen(url, timeout=30) as r:
        (raw / "check-SP500.csv").write_bytes(r.read())
