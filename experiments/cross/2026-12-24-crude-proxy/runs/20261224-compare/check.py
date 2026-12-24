"""独立核对：不引用 build.py 与 pricing.py，用 pandas 从 raw 重算，并与官网、新浪、同花顺、Wind 对照。"""
import json
import re
from pathlib import Path

import numpy as np
import pandas as pd

here = Path(__file__).resolve().parent
runs, repo = here.parent, here.parents[4]
src = repo / "experiments/cross/2026-12-15-source-check"
R = json.loads((here / "out/result.json").read_text(encoding="utf-8"))
out = {}

q = json.loads((runs / "20261224-choice/raw/choice.json").read_text())["csd"]
def quote(code):
    f = q[code]["full"]
    return pd.DataFrame(dict(zip(f["indicators"], f["data"][code])), index=pd.to_datetime(f["dates"])).dropna(subset=["CLOSE"])
def legs(kind, field):
    d = json.loads((runs / f"20261224-choice-2/raw/{kind}.json").read_text())["contracts"]
    return pd.DataFrame({c: pd.Series([r[1 + x["indicators"].index(field)] for r in x["rows"]], index=pd.to_datetime([r[0] for r in x["rows"]]), dtype=float)
                         for c, x in d.items() if x["rows"]}).sort_index()
B, S = quote("B00Y.ICE"), quote("SCM.INE")
f = pd.read_csv(src / "reports/补充-market.FRED.csv")
f = f[f["代码"] == "DEXCHUS"]
fx = pd.Series(pd.to_numeric(f["原始值"], errors="coerce").values, index=pd.to_datetime(f["期标"])).dropna()
on = lambda s: s * fx.reindex(s.index.union(fx.index)).ffill().reindex(s.index)
me = lambda s: s.groupby(s.index.to_period("M")).last().pct_change(fill_method=None)["2016-02":"2026-11"].dropna()

# 1 连续价：波动、相关、回撤、12 个月分歧
b, s = on(B["CLOSE"]), S["CLOSE"]
mb, ms = me(b), me(s)
for name, m, k in (("布伦特连续", mb, "布伦特连续"), ("上海原油主连", ms, "上海原油主连")):
    for w, n in (("3年", 36), ("5年", 60)):
        v = m[-n:]
        out[f"{k}|{w}"] = [round(((1 + v).prod() ** (12 / n) - 1) * 100 - R["risk"][f"{k}|{w}"]["ret"], 6), round(v.std() * 12 ** .5 * 100 - R["risk"][f"{k}|{w}"]["vol"], 6)]
v = mb["2016-02":"2021-11"]
out["布伦特 2016–2021 回报差"] = round(((1 + v).prod() ** (12 / len(v)) - 1) * 100 - R["risk"]["布伦特连续|2016–2021"]["ret"], 6)
out["相关 2018-04起 差"] = round(np.corrcoef(ms["2018-04":], mb["2018-04":])[0, 1] - R["corr"]["连续|2018-04起"], 6)

# 2 换月：另一套写法，用结算价；规则 (a) Choice 主力 (b) 固定规则，每月第 10 个交易日收盘换到当日持仓量最大的合约
def chain(px, main):
    main = main.str.upper().ffill()
    r = px.pct_change(fill_method=None)
    held = main.shift(1)
    return pd.Series([r.at[t, c] if isinstance(c, str) and t in r.index and c in r.columns else np.nan for t, c in held.items()], index=held.index)
fxr = fx.reindex(B.index.union(fx.index)).ffill().reindex(B.index).pct_change()
alt = {}
for kind, Q in (("brent", B), ("sc", S)):
    for field in ("CLOSE", "CLEAR"):
        L = legs(kind, field).reindex(Q.index)
        for t, c in Q["MAINFORCE"].str.upper().ffill().items():  # 逐合约缺日用当日连续价（即主力合约价）
            if isinstance(c, str) and c in L:
                L.at[t, c] = Q.at[t, field]
        alt[kind, "主力", field] = chain(L, Q["MAINFORCE"])
    # 固定规则：每月第 10 个交易日收盘，布伦特换到交割月为 M+3 的合约，上海换到 M+2，都避开当月底到期的合约
    n = Q.groupby(Q.index.to_period("M")).cumcount() + 1
    def target(t):
        p = t.to_period("M") + (3 if kind == "brent" else 2)
        return f"B{p.year % 100:02d}{'FGHJKMNQUVXZ'[p.month - 1]}.ICE" if kind == "brent" else f"SC{p.year % 100:02d}{p.month:02d}.INE"
    pick = pd.Series([target(t) if k == 10 else None for t, k in n.items()], index=Q.index, dtype=object).ffill()
    L = legs(kind, "CLEAR").reindex(Q.index).ffill(limit=12)  # 缺日前向填充，累计收益不受影响
    alt[kind, "固定日", "CLEAR"] = chain(L, pick)
rows = {}
for k, r in alt.items():
    if k[0] == "brent":
        r = (1 + r) * (1 + fxr.reindex(r.index)) - 1
    rows["|".join(k)] = {y: round(((1 + r[str(y)]).prod() - 1) * 100, 1) for y in range(2020, 2027)} | {"空": int(r["2020":].isna().sum())}
out["换月调整各写法 年度%"] = rows

# 3 官网 vs Choice 各合约
bad, n, days, mainok, mt = [], 0, set(), 0, 0
F = {k: legs("sc", k) for k in ("CLOSE", "CLEAR", "VOLUME", "HQOI")}
diff = {k: 0 for k in F}
for p in sorted((runs / "20261224-ine/raw").glob("sc-*.jsonl")):
    for line in p.read_text(encoding="utf-8").splitlines():
        d = json.loads(line)
        if not d.get("rows"):
            continue
        t = pd.Timestamp(d["day"]); days.add(t)
        rs = [x for x in d["rows"] if re.fullmatch(r"\d{4}", str(x["DELIVERYMONTH"]).strip())]
        for x in rs:
            c = f"SC{x['DELIVERYMONTH'].strip()}.INE"
            for k, o in (("CLOSE", "CLOSEPRICE"), ("CLEAR", "SETTLEMENTPRICE"), ("VOLUME", "VOLUME"), ("HQOI", "OPENINTEREST")):
                if c not in F[k] or t not in F[k].index or pd.isna(F[k].at[t, c]) or x[o] in ("", None):
                    continue
                n += k == "CLOSE"
                ratio = F[k].at[t, c] / float(x[o]) if float(x[o]) else 1
                if abs(F[k].at[t, c] - float(x[o])) > 1e-6:
                    diff[k] += 1
                    if len(bad) < 12:
                        bad.append([d["day"], c, k, F[k].at[t, c], x[o]])
        top = max(rs, key=lambda x: float(x["VOLUME"] or 0))["DELIVERYMONTH"].strip()
        mt += 1; mainok += S.at[t, "MAINFORCE"].upper() == f"SC{top}.INE" if t in S.index else 0
out["官网对照"] = dict(天数=len(days), 合约日=n, 不一致=diff, 样例=bad, 主力等于当日成交量最大=[mainok, mt])

# 4 主连：同花顺、新浪；布伦特：新浪
h = json.loads((runs / "20261224-hithink/raw/SCZL.INE.json").read_text())["data"]["item"]
h = pd.Series({pd.Timestamp(x["timestamp"], unit="ms", tz="Asia/Shanghai").tz_localize(None).normalize(): x["close_price"] for x in h})
def sina(n, d, c):
    return pd.Series({pd.Timestamp(x[d]): float(x[c]) for x in json.loads(re.search(r"=\((.*)\);", (runs / f"20261224-sina/raw/{n}.txt").read_text(), re.S)[1])})
def cmp(x, y):
    j = pd.concat([x, y], axis=1, join="inner").dropna(); g = (j.iloc[:, 0] / j.iloc[:, 1] - 1).abs() * 100
    lo, hi = max(x.index.min(), y.index.min()), min(x.index.max(), y.index.max())
    return dict(重合=len(j), 不同=int((g > .01).sum()), 超1pct=int((g > 1).sum()), 超3pct=int((g > 3).sum()), 最大=[str(g.idxmax())[:10], round(g.max(), 2)],
                前者缺=[str(t)[:10] for t in y[lo:hi].index.difference(x.index)][:12], 后者缺=[str(t)[:10] for t in x[lo:hi].index.difference(y.index)][:12])
out["SC 主连 Choice-同花顺"] = cmp(S["CLOSE"], h)
out["SC 主连 Choice-新浪"] = cmp(S["CLOSE"], sina("SC0", "d", "c"))
oil = sina("OIL", "date", "close")
out["布伦特 Choice-新浪"] = cmp(B["CLOSE"], oil)
mo = me(on(oil))
j = pd.concat([mb, mo], axis=1, join="inner").dropna()
out["布伦特月度收益 Choice 对 新浪"] = dict(月数=len(j), 相关=round(j.corr().iloc[0, 1], 4), 最大差=[str((j.iloc[:, 0] - j.iloc[:, 1]).abs().idxmax()), round((j.iloc[:, 0] - j.iloc[:, 1]).abs().max() * 100, 2)],
                                    近5年回报=[round(((1 + x[-60:]).prod() ** .2 - 1) * 100, 2) for x in (mb, mo)], 近5年波动=[round(x[-60:].std() * 12 ** .5 * 100, 2) for x in (mb, mo)])

# 5 Wind 的分歧是不是换月时点不同
d = json.loads((src / "runs/20261215-wind/raw/rates.json").read_text()); d = json.loads(d["content"][0]["text"])
m = next(x for x in (d.get("metrics") or d["data"]["metrics"]) if x["meta"]["code"] == "S0202720")
W = pd.Series(pd.to_numeric(pd.Series(m["value"])).values, index=pd.to_datetime(pd.Series(m["date"]).astype(str)))
L = legs("brent", "CLOSE")
g = []
for t, w in W.items():
    c = B["CLOSE"].get(t)
    if c is not None and abs(c - w) > .005:
        hit = [k for k in L if t in L.index and abs((L.at[t, k] if pd.notna(L.at[t, k]) else 0) - w) <= .011]
        g.append([str(t)[:10], c, B.at[t, "MAINFORCE"], w, hit])
out["Wind 分歧"] = g

# 6 看平界线：过去 24 个月年化波动 ×0.2（现金的波动可忽略）；12 个月结论差异
out["24月波动×0.2"] = {k: round(x[-24:].std() * 12 ** .5 * 100 * .2, 2) for k, x in (("布伦特", mb), ("上海", ms))}
hb = (1 + ((1 + alt["brent", "主力", "CLOSE"]) * (1 + fxr) - 1)["2019-07":]).groupby(lambda t: t.to_period("M")).prod()[:"2026-11"] - 1
hs = (1 + alt["sc", "主力", "CLOSE"]["2019-07":]).groupby(lambda t: t.to_period("M")).prod()[:"2026-11"] - 1
y = lambda x: ((1 + x).rolling(12).apply(np.prod, raw=True) - 1).dropna() * 100
Y = pd.DataFrame({"布连": y(mb["2019-07":]), "布持": y(hb), "沪连": y(ms["2019-07":]), "沪持": y(hs)})
sg = lambda a, z: [int(((Y[a] > 1.5) != (Y[z] > 1.5)).sum()), len(Y), round((Y[a] - Y[z]).abs().mean(), 1), round((Y[a] - Y[z]).abs().max(), 1), str((Y[a] - Y[z]).abs().idxmax())]
out["12个月窗口[方向不同,窗口数,平均差,最大差,时点]（门槛 1.5%）"] = {"布伦特 连续 对 持有": sg("布连", "布持"), "上海 连续 对 持有": sg("沪连", "沪持"), "布伦特 对 上海（连续）": sg("布连", "沪连"), "布伦特 对 上海（持有）": sg("布持", "沪持")}
out["固定日规则 12个月 2026-11"] = {k: round((((1 + alt[k, "固定日", "CLEAR"]) * (1 + (fxr if k == "brent" else 0)))["2025-12-01":"2026-11-30"].prod() - 1) * 100, 1) for k in ("brent", "sc")}
cn = {k: Q["CLOSE"]["2025-12-31":].iloc[[0, -1]].tolist() for k, Q in (("brent", B), ("sc", S))}
out["2026 分解"] = dict(首尾连续价=cn, 汇率变动=round((on(B["CLOSE"]) / B["CLOSE"])["2025-12-31":].iloc[[0, -1]].pct_change().iloc[-1] * 100, 2))
out["最新12个月"] = Y.iloc[-1].round(1).to_dict()
out["换月调整 5年差"] = [round(((1 + hb[-60:]).prod() ** .2 - 1) * 100 - R["risk"]["布伦特换月调整|5年"]["ret"], 4), round(((1 + hs[-60:]).prod() ** .2 - 1) * 100 - R["risk"]["上海原油换月调整|5年"]["ret"], 4)]
# 7 异步：周度、和布伦特错一日
wk = lambda x: x.resample("W-FRI").last().pct_change(fill_method=None)["2018-04":"2026-11"].dropna()
out["周度相关"] = {"同日": round(pd.concat([wk(s), wk(b)], axis=1, sort=True).corr().iloc[0, 1], 3), "布伦特取前一日": round(pd.concat([wk(s), wk(b.shift(1))], axis=1, sort=True).corr().iloc[0, 1], 3)}
(here / "out/check.json").write_text(json.dumps(out, ensure_ascii=False, indent=1, default=str), encoding="utf-8")
for k, v in out.items():
    print(k, json.dumps(v, ensure_ascii=False, default=str))
