"""评审后的评分口径试算：每月第 10 个交易日按结算价换月，人民币本金，只把当日盈亏折成人民币，超额直接与 0 比。

布伦特换到 M+3、上海换到 M+2 的合约。当天计旧合约损益，次日起计新合约。换月日缺任一结算价则顺延；普通缺日跨日计算，不用连续价补。
"""
import json
from pathlib import Path

import numpy as np
import pandas as pd

here = Path(__file__).resolve().parent
runs, repo = here.parent, here.parents[4]
f = pd.read_csv(repo / "experiments/cross/2026-12-15-source-check/reports/补充-market.FRED.csv")
f = f[f["代码"] == "DEXCHUS"]
fx = pd.Series(pd.to_numeric(f["原始值"], errors="coerce").values, index=pd.to_datetime(f["期标"])).dropna()
q = json.loads((runs / "20261224-choice/raw/choice.json").read_text())["csd"]


def chain(kind, quote, ahead, start):
    d = json.loads((runs / f"20261224-choice-2/raw/{kind}.json").read_text())["contracts"]
    L = pd.DataFrame({c: pd.Series([r[2] for r in x["rows"]], index=pd.to_datetime([r[0] for r in x["rows"]]), dtype=float) for c, x in d.items() if x["rows"]})
    full = q[quote]["full"]
    days = pd.DatetimeIndex([t for t, c in zip(pd.to_datetime(full["dates"]), full["data"][quote][0]) if c is not None])
    days = days[days >= start]
    name = lambda p: f"B{p.year % 100:02d}{'FGHJKMNQUVXZ'[p.month - 1]}.ICE" if kind == "brent" else f"SC{p.year % 100:02d}{p.month:02d}.INE"
    px = lambda c, t: L.at[t, c] if t in L.index and pd.notna(L.at[t, c]) else None
    x = fx.reindex(days.union(fx.index)).ffill() if kind == "brent" else pd.Series(1.0, index=days)
    leg, last, count, due, late, gaps, out = name(days[0].to_period("M") + ahead - 1), None, {}, None, [], 0, {}
    for t in days:
        m = t.to_period("M")
        count[m] = count.get(m, 0) + 1
        if count[m] == 10:
            due = name(m + ahead)
        p, r = px(leg, t), 0.0
        if p is None:
            gaps += 1
        else:
            if last:
                r = (p / last[0] - 1) * x[t] / x[last[1]]
            last = (p, t)
            if due and px(due, t):
                if count[m] != 10:
                    late.append(str(t.date()))
                leg, due, last = due, None, (px(due, t), t)
        out[t] = r
    return pd.Series(out), dict(缺价日=gaps, 顺延换月=late)


out, M = {}, {}
for kind, quote, ahead in (("brent", "B00Y.ICE", 3), ("sc", "SCM.INE", 2)):
    r, info = chain(kind, quote, ahead, "2019-07-01")
    m = ((1 + r).groupby(r.index.to_period("M")).prod() - 1)[:"2026-11"]
    M[kind] = m
    nav = (1 + r[:"2026-11-30"]).cumprod()
    out[kind] = info | dict(年度={y: round(((1 + r[str(y)]).prod() - 1) * 100, 1) for y in range(2020, 2027)}, 近5年年化=round(((1 + m[-60:]).prod() ** .2 - 1) * 100, 1),
                            近12个月=round(((1 + m[-12:]).prod() - 1) * 100, 1), 看平界线=round(m[-24:].std() * 12 ** .5 * 20, 2),
                            近5年波动=round(m[-60:].std() * 12 ** .5 * 100, 1), 最大回撤=round((nav / nav.cummax() - 1).min() * 100, 1))
Y = pd.DataFrame({k: ((1 + m).rolling(12).apply(np.prod, raw=True) - 1).dropna() * 100 for k, m in M.items()})
band = pd.DataFrame({k: m.rolling(24).std() * 12 ** .5 * 20 for k, m in M.items()}).shift(12).dropna()  # 期初界线
c = lambda s, b: np.where(s > b, 1, np.where(s < -b, -1, 0))
Z = Y.reindex(band.index)
out["两者对比"] = dict(窗口数=len(Y), 胜负不同=int(((Y.brent > 0) != (Y.sc > 0)).sum()), 平均差=round((Y.brent - Y.sc).abs().mean(), 1), 布伦特更高的窗口=int((Y.brent > Y.sc).sum()),
                   月度相关=round(M["brent"].corr(M["sc"]), 3), 含看平三档_窗口数=len(Z), 三档不同=int((c(Z.brent, band.brent) != c(Z.sc, band.sc)).sum()),
                   一正一负=int((c(Z.brent, band.brent) * c(Z.sc, band.sc) == -1).sum()))
(here / "out/caliber.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
Y.round(3).to_csv(here / "out/caliber-12m.csv")
print(json.dumps(out, ensure_ascii=False, indent=1))
