"""第二次登录：布伦特 2 月/3 月合约（核对换月），以及 Wind 无积分后 DR、在岸即期、南华、现货金的 Choice 行情代码试取。"""
import json
import sys
from pathlib import Path

from fetch import END, START, here, pack
from macrolab.sources import choice

dest = here / "raw/extra.json"
CONTRACTS = ["B27G.ICE", "B27H.ICE"]
GUESS = ["DR007.IB", "DR001.IB", "USDCNY.IB", "USDCNY.FX", "USDCNYSP.IB", "NHII.NH", "NHII.NHF", "NHII.SPI", "AU9999.SGE",
         "HSCEI.HI", "HSTECH.HI", "H00300.CSI", "H00922.CSI", "B00Y.ICE"]
if dest.exists():
    sys.exit("raw 已存在")
sys.path.insert(0, str(here / "out/site-packages"))
out = dict(start=START, end=END, csd={}, lookup={})
opt = "Period=1,AdjustFlag=1,Order=1,Market=0"
with choice.session() as c:
    for code in CONTRACTS:
        out["csd"][code] = pack(c.csd(code, "CLOSE,CLEAR,VOLUME,HQOI", START, END, opt))
    for code in GUESS:
        out["csd"][code] = pack(c.csd(code, "CLOSE", START, END, opt))
    for q in ("DR007", "美元兑人民币", "南华工业品指数", "存款类机构质押式回购"):
        err, s = c.secucode(q, "", "")
        out["lookup"][q] = [err, s]
dest.write_text(json.dumps(out, ensure_ascii=False, indent=1, default=str) + "\n", encoding="utf-8")
for k, v in out["csd"].items():
    d = list((v["data"] or {}).values())
    print(k, v["error"], [(t[5:], *x) for t, x in zip(v["dates"] or [], zip(*d[0])) if x[0] is not None][-8:] if d else "")
for k, v in out["lookup"].items():
    print(k, str(v)[:500])
