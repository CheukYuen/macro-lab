"""Choice 一次登录：指数估值、行情收盘、布伦特、EDB 日频与可能有新值的月频。窗口含 12-01 起的重叠期。每步落盘。"""
import json
import sys
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

from macrolab import ids
from macrolab.sources import choice

here = Path(__file__).resolve().parent
dest = here / "raw/choice.json"
START, END = "2026-12-01", "2026-12-24"
BRENT = "B00Y.ICE"  # 见 2026-12-24-crude-proxy，尚未登记进 ID 表
DAILY = ["EMM00058124", "EMG00002651", "EMM01588169", "EMI01778678"]


def pack(r):
    return dict(error=f"{r.ErrorCode} {r.ErrorMsg}", codes=r.Codes, indicators=r.Indicators, dates=r.Dates, data=r.Data)


if __name__ == "__main__":
    if dest.exists():
        sys.exit("raw 已存在，复测请另建运行目录")
    site = here / "out/site-packages"
    site.mkdir(parents=True, exist_ok=True)
    (site / "EmQuantAPI.pth").write_text(str(choice.SDK_DIR) + "\n")
    sys.path.insert(0, str(site))
    now = lambda: datetime.now(ZoneInfo("Asia/Shanghai")).isoformat(timespec="seconds")
    out = dict(began=now(), start=START, end=END, csd={}, value={}, edb={}, monthly={})
    save = lambda: dest.write_text(json.dumps(out, ensure_ascii=False, indent=1, default=str) + "\n", encoding="utf-8")
    gap = {r["key"]: r["id"] for r in ids.load("market-gap")}
    monthly = [r["id"] for r in ids.load() if r["status"] == "ok" and r["frequency"] in ("月", "季")]
    plain = "Period=1,AdjustFlag=1,Order=1,Market=0"
    with choice.session() as c:
        for code in ids.lookup("choice-market"):
            out["csd"][code] = pack(c.csd(code, "CLOSE", START, END, plain))
        out["csd"][BRENT] = pack(c.csd(BRENT, "CLOSE,CLEAR,VOLUME,HQOI,MAINFORCE", START, END, plain))
        save()
        for k in ("all", "hs", "zz"):
            out["value"][gap[k]] = pack(c.csd(gap[k], "CLOSE,TURN,PETTM,DIVIDENDYIELDTTM", START, END,
                                              "Period=1,Order=1,AdjustFlag=1,DelType=1,FillData=0,Market=CNSESH"))
        save()
        for i in DAILY:
            out["edb"][i] = pack(c.edb(i, f"StartDate={START},EndDate={END}"))
        save()
        for i in monthly:
            out["monthly"][i] = pack(c.edb(i, f"StartDate=2026-06-01,EndDate={END}"))
        out["ended"] = now()
        save()
    for part in ("csd", "value", "edb", "monthly"):
        for k, v in out[part].items():
            print(part, k, v["error"], (v["dates"] or [])[-3:], str([x[0][-3:] for x in (v["data"] or {}).values()])[:150])
