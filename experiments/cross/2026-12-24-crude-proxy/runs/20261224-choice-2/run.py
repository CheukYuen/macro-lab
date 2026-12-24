"""Choice 一次登录：布伦特与上海原油各合约日线（收盘、结算、成交量、持仓）。每个合约取到期前约 14 个月。"""
import json
import sys
from datetime import date, datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

from macrolab.sources import choice

here = Path(__file__).resolve().parent
raw = here / "raw"
END = date(2026, 12, 15)
FIELDS = "CLOSE,CLEAR,VOLUME,HQOI"
LETTER = "FGHJKMNQUVXZ"


def jobs():
    for y in range(2016, 2028):
        for m in range(1, 13):
            if (2016, 3) <= (y, m) <= (2027, 6):
                yield "brent", f"B{y % 100:02d}{LETTER[m - 1]}.ICE", date(y, m, 1)
            if (2018, 9) <= (y, m) <= (2027, 6):
                yield "sc", f"SC{y % 100:02d}{m:02d}.INE", date(y, m, 1)


if __name__ == "__main__":
    if any(raw.glob("*.json")):
        sys.exit("raw 已存在，复测请另建运行目录")
    site = here / "out/site-packages"
    site.mkdir(parents=True, exist_ok=True)
    (site / "EmQuantAPI.pth").write_text(str(choice.SDK_DIR) + "\n")
    sys.path.insert(0, str(site))
    now = lambda: datetime.now(ZoneInfo("Asia/Shanghai")).isoformat(timespec="seconds")
    out = {k: dict(began=now(), fields=FIELDS, errors={}, contracts={}) for k in ("brent", "sc")}
    with choice.session() as c:
        for kind, code, month in jobs():
            a, b = max(date(2016, 1, 1), month - timedelta(days=430)), min(END, month + timedelta(days=31))
            r = c.csd(code, FIELDS, a.isoformat(), b.isoformat(), "Period=1,AdjustFlag=1,Order=1,Market=0")
            if r.ErrorCode:
                out[kind]["errors"][code] = f"{r.ErrorCode} {r.ErrorMsg}"
                continue
            rows = [[t, *v] for t, v in zip(r.Dates, zip(*r.Data[code])) if any(x is not None for x in v)]
            out[kind]["contracts"][code] = dict(indicators=r.Indicators, rows=rows)
    for k, v in out.items():
        v["ended"] = now()
        (raw / f"{k}.json").write_text(json.dumps(v, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
        n = [len(x["rows"]) for x in v["contracts"].values()]
        print(k, len(n), "合约", sum(n), "行；空合约", [c for c, x in v["contracts"].items() if not x["rows"]], "错误", v["errors"])
