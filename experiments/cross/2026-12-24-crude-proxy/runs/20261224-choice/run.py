"""Choice 一次登录：布伦特连续 EDB（分年，失败改分季）、按名称查期货代码、行情代码试取。每步原样落盘。"""
import json
import sys
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

from macrolab import ids
from macrolab.sources import choice

here = Path(__file__).resolve().parent
dest = here / "raw/choice.json"
EDB = "EMM01588169"
END = "2026-12-15"
NAMES = ["布伦特原油", "布伦特原油连续", "ICE布油", "布油连续", "ICE布油主力", "原油主连", "上海原油主力", "SC主力连续", "原油期货"]
GUESS = ["B00Y.ICE", "B00Y.IPE", "BRN00Y.ICE", "OIL00Y.ICE", "BC.ICE", "SCM.INE", "SC00Y.INE", "SC.INE", "SC0.INE", "SC2701.INE"]


def pack(r):
    return dict(error=f"{r.ErrorCode} {r.ErrorMsg}", codes=r.Codes, indicators=r.Indicators, dates=r.Dates, data=r.Data)


if __name__ == "__main__":
    assert EDB in ids.lookup()
    if dest.exists():
        sys.exit("raw 已存在，复测请另建运行目录")
    site = here / "out/site-packages"
    site.mkdir(parents=True, exist_ok=True)
    (site / "EmQuantAPI.pth").write_text(str(choice.SDK_DIR) + "\n")
    sys.path.insert(0, str(site))
    out = dict(began=datetime.now(ZoneInfo("Asia/Shanghai")).isoformat(timespec="seconds"), edb={}, secucode={}, csd={})
    save = lambda: dest.write_text(json.dumps(out, ensure_ascii=False, indent=1, default=str) + "\n", encoding="utf-8")
    with choice.session() as c:
        def edb(a, b):
            out["edb"][f"{a}~{b}"] = p = pack(c.edb(EDB, f"StartDate={a},EndDate={b}"))
            save()
            return p["error"].startswith("0 ")
        for y in range(2026, 2015, -1):
            if not edb(f"{y}-01-01", min(END, f"{y}-12-31")):
                for a, b in [("01-01", "03-31"), ("04-01", "06-30"), ("07-01", "09-30"), ("10-01", "12-31")]:
                    edb(f"{y}-{a}", f"{y}-{b}")
        codes = list(GUESS)
        for n in NAMES:
            err, s = c.secucode(n, "018,021", "")
            out["secucode"][n] = [err, s]
            if err == 0:
                codes += [e["secuCode"] + e["marketChar"] for e in json.loads(s)["data"]["entityList"]]
        save()
        for code in dict.fromkeys(codes):
            r = pack(c.csd(code, "CLOSE,CLEAR,VOLUME,HQOI,MAINFORCE", "2026-12-01", END, "Period=1,AdjustFlag=1,Order=1,Market=0"))
            out["csd"][code] = dict(probe=r)
            print(code, r["error"], str(r["data"])[:200])
            if r["error"].startswith("0 ") and any(v for x in r["data"].values() for v in x[0]):
                out["csd"][code]["full"] = pack(c.csd(code, "CLOSE,CLEAR,VOLUME,HQOI,MAINFORCE", "2016-01-01", END, "Period=1,AdjustFlag=1,Order=1,Market=0"))
            save()
    out["ended"] = datetime.now(ZoneInfo("Asia/Shanghai")).isoformat(timespec="seconds")
    save()
    for k, v in out["edb"].items():
        print(k, v["error"], len(v["dates"] or []))
    for k, v in out["secucode"].items():
        print(k, v[0], [(e["fullName"], e["secuCode"] + e["marketChar"]) for e in json.loads(v[1])["data"]["entityList"]] if v[0] == 0 else v[1][:100])
