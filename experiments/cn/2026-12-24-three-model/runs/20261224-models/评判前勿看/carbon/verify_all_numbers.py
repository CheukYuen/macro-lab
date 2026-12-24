import os, json
import pandas as pd
import numpy as np

REPO = "/Users/leon/Stock/macro-lab"
DP = os.path.join(REPO, "experiments/cn/2026-12-19-cn-macro-trial/runs/20261223-ledger/datapack")
REP = os.path.join(REPO, "experiments/cross/2026-12-15-source-check/reports")

# 1. Check sum of 41 sectors in Table 13
from explore_data import df_sec, tot_rev_26, tot_prof_26, tot_prof_25_imp
print("Sum of 41 sectors rev_26:", round(df_sec["rev_26"].sum(), 1), "vs Reported Total:", tot_rev_26)
print("Sum of 41 sectors prof_26:", round(df_sec["prof_26"].sum(), 1), "vs Reported Total:", tot_prof_26)
# Conservative check if fuel processing 2025 profit = 0 instead of -144.8
df_sec2 = df_sec.copy()
df_sec2.loc[df_sec2["sector"]=="石油、煤炭及其他燃料加工业", "prof_25_imp"] = 0.0
df_sec2["prof_delta2"] = df_sec2["prof_26"] - df_sec2["prof_25_imp"]
pil2 = df_sec2.groupby("is_pillar")["prof_delta2"].sum()
print("Conservative (fuel 2025=0) pillar delta:", round(pil2[True], 1), "share of 9292.9:", round(pil2[True]/9292.9*100, 1), "%")
print("Non-pillar 33 sectors delta:", round(pil2[False], 1), "yoy:", round((df_sec2[~df_sec2['is_pillar']]['prof_26'].sum() / df_sec2[~df_sec2['is_pillar']]['prof_25_imp'].sum() - 1)*100, 2), "%")

# Count how many of the 41 sectors have negative profit YoY
neg_prof_cnt = (df_sec["prof_yoy"] < 0).sum()
pos_prof_cnt = (df_sec["prof_yoy"] > 0).sum()
zero_cnt = (df_sec["prof_yoy"] == 0).sum()
print(f"Out of 41 sectors: {neg_prof_cnt} negative profit YoY, {pos_prof_cnt} positive, {zero_cnt} zero, 1 loss-to-profit")

# 2. Break-even to volatility ratios from Block 2 Table 3
be_vol = [
    ("10Y CGB vs Cash (with rolldown)", 11.3, 33.0),
    ("10Y CGB vs Cash (no rolldown)", 5.0, 33.0),
    ("30Y vs 10Y (parallel, with rolldown)", 2.9, 33.0),
    ("30Y vs 10Y (30Y only, with rolldown)", 1.8, 14.0),
    ("3Y AAA vs 3Y CGB (spread widening)", 26.9, 22.0),
    ("3Y AAA vs Cash (yield rise)", 27.3, 36.0),
]
print("\nBond Break-Even / 24M Annualized Volatility Ratios:")
for name, be, vol in be_vol:
    print(f"  {name}: BE={be}bp, Vol={vol}bp -> BE/Vol = {be/vol:.2f}x")

# 3. Check USD Export Price Index YoY in 2026-04 to 2026-10 (combining Customs RMB Export Price Index and monthly average USD/CNY)
piv_fx = pd.read_csv(os.path.join(DP, "series/09_fx_overseas.csv")).pivot_table(index="期标", columns="series_id", values="数值", aggfunc="last")
cny_m_avg = piv_fx["S194"].groupby(piv_fx.index.str.slice(0,7)).mean()
exp_idx = pd.read_csv(os.path.join(REP, "补充-gap2.出口指数.csv")).set_index("期标")
print("\n2026 Export Price & Volume Decomposition (RMB vs USD):")
for m in range(1, 11):
    m26, m25 = f"2026-{m:02d}", f"2025-{m:02d}"
    p_rmb = exp_idx.loc[m26, "出口价格总指数_上年同月=100"]
    q_idx = exp_idx.loc[m26, "出口数量总指数_上年同月=100"]
    fx_ratio = cny_m_avg.loc[m25] / cny_m_avg.loc[m26] # >1 means RMB appreciated vs USD
    p_usd = p_rmb * fx_ratio
    print(f"  {m26}: RMB_PriceIdx={p_rmb:.1f} ({p_rmb-100:+.1f}%), VolIdx={q_idx:.1f} ({q_idx-100:+.1f}%), AvgCNY {cny_m_avg.loc[m25]:.3f}->{cny_m_avg.loc[m26]:.3f} (RMB {fx_ratio*100-100:+.1f}%), Implied_USD_PriceIdx={p_usd:.1f} ({p_usd-100:+.1f}%)")

# Compare Apr-Oct average Export Volume Index in 2025 vs 2026
vol_25_apr_oct = exp_idx.loc["2025-04":"2025-10", "出口数量总指数_上年同月=100"].mean() - 100
vol_26_apr_oct = exp_idx.loc["2026-04":"2026-10", "出口数量总指数_上年同月=100"].mean() - 100
p_25_apr_oct = exp_idx.loc["2025-04":"2025-10", "出口价格总指数_上年同月=100"].mean() - 100
p_26_apr_oct = exp_idx.loc["2026-04":"2026-10", "出口价格总指数_上年同月=100"].mean() - 100
print(f"Apr-Oct Mean Export Volume YoY: 2025={vol_25_apr_oct:+.2f}% vs 2026={vol_26_apr_oct:+.2f}%")
print(f"Apr-Oct Mean RMB Export Price YoY: 2025={p_25_apr_oct:+.2f}% vs 2026={p_26_apr_oct:+.2f}%")
