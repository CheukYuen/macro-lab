"""布伦特按美元计（用户 2026-12-24 定）：连续价的风险收益，和固定日换月、结算价口径的收益。不折人民币。"""
import json
from pathlib import Path

import pandas as pd

here = Path(__file__).resolve().parent
src = (here / "caliber.py").read_text(encoding="utf-8").split("out, M = {}, {}")[0]
exec(compile(src, "caliber.py", "exec"))  # 复用 chain 的换月规则
fx[:] = 1.0  # 不折汇

full = q["B00Y.ICE"]["full"]
p = pd.Series(full["data"]["B00Y.ICE"][0], index=pd.to_datetime(full["dates"]), dtype=float).dropna()
m = p.groupby(p.index.to_period("M")).last().pct_change()["2016-02":"2026-11"]
ann = lambda v: round(((1 + v).prod() ** (12 / len(v)) - 1) * 100, 1)
vol = lambda v: round(v.std() * 12 ** .5 * 100, 1)
dd = lambda s: round((s / s.cummax() - 1).min() * 100, 1)
end = lambda y: p[:f"{y}-12-31"].iloc[-1]
r, info = chain("brent", "B00Y.ICE", 3, "2019-07-01")
h = ((1 + r).groupby(r.index.to_period("M")).prod() - 1)[:"2026-11"]
out = dict(连续价=dict(回报3年=ann(m[-36:]), 回报5年=ann(m[-60:]), 回报2016至2021=ann(m[:-60]), 波动3年=vol(m[-36:]), 波动5年=vol(m[-60:]),
                     回撤5年=dd(p["2021-11-30":"2026-11-30"]), 年度={y: round((end(y) / end(y - 1) - 1) * 100, 1) for y in range(2017, 2027)}),
           计换月=dict(年度={y: round(((1 + r[str(y)]).prod() - 1) * 100, 1) for y in range(2020, 2027)}, 回报5年=ann(h[-60:]), 波动5年=vol(h[-60:]),
                     近12个月=round(((1 + h[-12:]).prod() - 1) * 100, 1), 看平界线=round(h[-24:].std() * 12 ** .5 * 20, 1)))
(here / "out/usd.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
print(json.dumps(out, ensure_ascii=False, indent=1))
