import os
import pandas as pd
import numpy as np

REPO = "/Users/leon/Stock/macro-lab"
DP = os.path.join(REPO, "experiments/cn/2026-12-19-cn-macro-trial/runs/20261223-ledger/datapack")
REP = os.path.join(REPO, "experiments/cross/2026-15-source-check/reports")
REP = os.path.join(REPO, "experiments/cross/2026-12-15-source-check/reports")

def load_piv(fname):
    df = pd.read_csv(os.path.join(DP, "series", fname))
    return df.pivot_table(index="期标", columns="series_id", values="数值", aggfunc="last")

piv_inv = load_piv("03_investment_property.csv")
piv_bnd = load_piv("07_bonds_spreads.csv")
piv_eq = load_piv("08_equities_valuation.csv")
piv_fx = load_piv("09_fx_overseas.csv")
piv_cm = load_piv("10_commodities_gold.csv")
piv_gr = load_piv("01_growth_labor.csv")

print("=== 1. EQUIPMENT FAI vs MANUFACTURING FAI & RETAIL SPLIT ===")
inv_cmp = pd.DataFrame({
    "Mfg_FAI": piv_inv["S044"],
    "Equip_FAI": piv_inv["S046"],
    "Prop_FAI": piv_inv["S048"],
    "Retail_YoY": piv_gr["S003"],
}).dropna(how="all")
inv_cmp["Equip_minus_Mfg"] = inv_cmp["Equip_FAI"] - inv_cmp["Mfg_FAI"]
print(inv_cmp.loc["2023-02":].iloc[::2].round(2).to_string())
print("Latest 2026-11:", inv_cmp.loc["2026-11"].round(2).to_dict())

print("\n=== 2. TOTAL RETURN INDICES: CSI DIVIDEND (H00922), STAR 50 (000688CNY01), CSI 300 (H00300) ===")
df_tr = pd.read_csv(os.path.join(REP, "补充-gap2.全收益.csv"))
piv_tr2 = df_tr.pivot_table(index="日期", columns="代码", values="收盘", aggfunc="last")
tr_all = pd.DataFrame({
    "300_TR": piv_eq["S149"],
    "300_P": piv_eq["S151"],
    "Div_TR": piv_tr2["H00922"],
    "Div_P": piv_eq["S155"],
    "STAR_TR": piv_tr2["000688CNY01"],
    "STAR_P": piv_eq["S157"],
}).dropna(subset=["300_TR", "Div_TR"])
# Exclude 2018-06-18 holiday row if needed
tr_all = tr_all[tr_all.index != "2018-06-18"]

# Realized 12M dividend yield contribution = (TR_t/TR_{t-1y}) / (P_t/P_{t-1y}) - 1
for dt0, dt1 in [("2025-12-15", "2026-12-15"), ("2026-06-15", "2026-12-15"), ("2026-09-15", "2026-12-15")]:
    r0 = tr_all.loc[:dt0].iloc[-1]
    r1 = tr_all.loc[:dt1].iloc[-1]
    print(f"Window {r0.name} -> {r1.name}:")
    for name, tr_c, p_c in [("CSI300", "300_TR", "300_P"), ("CSIDiv", "Div_TR", "Div_P"), ("STAR50", "STAR_TR", "STAR_P")]:
        tr_ret = (r1[tr_c]/r0[tr_c] - 1)*100
        p_ret = (r1[p_c]/r0[p_c] - 1)*100
        div_contrib = tr_ret - p_ret
        print(f"  {name}: TR={tr_ret:+.2f}%, Price={p_ret:+.2f}%, DivContrib={div_contrib:+.2f}pp")

# Monthly resampling to test forward 12M excess return of Div_TR - 300_TR after 6M excess > +15pp
tr_m = tr_all.groupby(tr_all.index.str.slice(0,7)).last()
tr_m["div_ex_6m"] = (tr_m["Div_TR"]/tr_m["Div_TR"].shift(6) - 1)*100 - (tr_m["300_TR"]/tr_m["300_TR"].shift(6) - 1)*100
tr_m["div_ex_fwd6m"] = (tr_m["Div_TR"].shift(-6)/tr_m["Div_TR"] - 1)*100 - (tr_m["300_TR"].shift(-6)/tr_m["300_TR"] - 1)*100
tr_m["div_ex_fwd12m"] = (tr_m["Div_TR"].shift(-12)/tr_m["Div_TR"] - 1)*100 - (tr_m["300_TR"].shift(-12)/tr_m["300_TR"] - 1)*100
extreme_div = tr_m[tr_m["div_ex_6m"] >= 15.0]
print("\nMonths since 2016 where CSI Dividend TR beat CSI 300 TR by >= +15pp over 6M:")
print(extreme_div[["div_ex_6m", "div_ex_fwd6m", "div_ex_fwd12m"]].round(2).to_string())

# Check CSI 300 Dividend Yield - 10Y CGB >= 1.20pp (2021-2026) forward 12M CSI300_TR return vs 1Y CGB!
cgb10_m = piv_bnd["S131"].groupby(piv_bnd.index.str.slice(0,7)).last()
cgb1_m = piv_bnd["S127"].groupby(piv_bnd.index.str.slice(0,7)).last()
dy300_m = piv_eq["S164"].groupby(piv_eq.index.str.slice(0,7)).last()
eq_val_bt = pd.DataFrame({
    "300_TR": tr_m["300_TR"],
    "DY300": dy300_m,
    "CGB10": cgb10_m,
    "CGB1": cgb1_m,
    "Div_PE_W": piv_eq["S171"],
    "Div_DY_W": piv_eq["S172"],
}).dropna(subset=["300_TR", "DY300", "CGB10"])
eq_val_bt["DY_minus_10Y"] = eq_val_bt["DY300"] - eq_val_bt["CGB10"]
eq_val_bt["DivDY_minus_10Y"] = eq_val_bt["Div_DY_W"] - eq_val_bt["CGB10"]
eq_val_bt["fwd12m_300_ex_cash"] = (eq_val_bt["300_TR"].shift(-12)/eq_val_bt["300_TR"] - 1)*100 - eq_val_bt["CGB1"]
eq_val_bt["fwd12m_div_ex_300"] = tr_m["div_ex_fwd12m"]
print("\nCSI300 DY - 10Y CGB >= 1.15pp months (2021-2026):")
print(eq_val_bt[eq_val_bt["DY_minus_10Y"] >= 1.15][["DY300", "CGB10", "DY_minus_10Y", "Div_PE_W", "DivDY_minus_10Y", "fwd12m_300_ex_cash", "fwd12m_div_ex_300"]].round(2).to_string())

print("\n=== 3. GOLD DECOMPOSITION (2025-12-15 -> 2026-12-15 & 2026-01-29 -> 2026-12-15) ===")
au_df = pd.DataFrame({
    "SHFE_Au": piv_cm["S218"],
    "Au9999": piv_cm["S213"],
    "COMEX_Au": piv_cm["S209"],
    "CNY": piv_fx["S194"],
    "TIPS10Y": piv_fx["S200"],
    "DXY": piv_fx["S206"],
}).sort_index().ffill()
for d0, d1 in [("2025-12-15", "2026-12-15"), ("2026-01-29", "2026-12-15"), ("2026-09-15", "2026-12-15")]:
    a0, a1 = au_df.loc[:d0].iloc[-1], au_df.loc[:d1].iloc[-1]
    shfe_ret = (a1["SHFE_Au"]/a0["SHFE_Au"] - 1)*100
    comex_ret = (a1["COMEX_Au"]/a0["COMEX_Au"] - 1)*100
    fx_ret = (a1["CNY"]/a0["CNY"] - 1)*100
    imp_rmb_ret = ((1 + comex_ret/100)*(1 + fx_ret/100) - 1)*100
    basis_diff = shfe_ret - imp_rmb_ret
    print(f"{d0} -> {d1}: SHFE={shfe_ret:+.2f}% | COMEX_USD={comex_ret:+.2f}%, USD/CNY={fx_ret:+.2f}%, Implied_RMB={imp_rmb_ret:+.2f}%, Basis/Roll={basis_diff:+.2f}pp | dTIPS={(a1['TIPS10Y']-a0['TIPS10Y'])*100:+.0f}bp ({a0['TIPS10Y']:.2f}->{a1['TIPS10Y']:.2f}), dDXY={a1['DXY']-a0['DXY']:+.1f}")

print("\n=== 4. BOND CURVE HISTORICAL 12M WIN RATES BY STARTING SPREAD (2016-2025, Monthly) ===")
bnd_m = pd.DataFrame({
    "1Y": piv_bnd["S127"], "3Y": piv_bnd["S128"], "7Y": piv_bnd["S130"],
    "10Y": piv_bnd["S131"], "30Y": piv_bnd["S132"],
}).groupby(piv_bnd.index.str.slice(0,7)).last().dropna()
# Approximate 12M total return holding 10Y (->9Y interpolated between 7Y and 10Y) and 30Y (->29Y interpolated between 10Y and 30Y)
# Using standard modified duration approximation at t+12m to inspect historical distribution
def bond_price(y_pct, n_yr, freq=2, c_pct=None):
    y = y_pct / 100.0
    c = (c_pct / 100.0) if c_pct is not None else y
    periods = int(round(n_yr * freq))
    r = y / freq
    cf = c / freq
    if abs(r) < 1e-9:
        return 1.0 + cf * periods
    pv_coupons = cf * (1 - (1 + r)**(-periods)) / r
    pv_par = (1 + r)**(-periods)
    return pv_coupons + pv_par

rets_12m = []
idx_m = bnd_m.index.tolist()
for i in range(len(idx_m) - 12):
    m0, m1 = idx_m[i], idx_m[i+12]
    r0, r1 = bnd_m.loc[m0], bnd_m.loc[m1]
    # 9Y yield at t+12 interpolated linearly between 7Y and 10Y
    y9_1 = r1["7Y"] + (2.0/3.0)*(r1["10Y"] - r1["7Y"])
    # 29Y yield at t+12 interpolated linearly between 10Y and 30Y
    y29_1 = r1["10Y"] + (19.0/20.0)*(r1["30Y"] - r1["10Y"])
    ret10 = (bond_price(y9_1, 9, 2, r0["10Y"]) + r0["10Y"]/100.0 - 1.0) * 100
    ret30 = (bond_price(y29_1, 29, 2, r0["30Y"]) + r0["30Y"]/100.0 - 1.0) * 100
    cash = r0["1Y"]
    rets_12m.append({
        "m0": m0, "1Y": cash, "10Y": r0["10Y"], "30Y": r0["30Y"],
        "10m1_bp": (r0["10Y"] - r0["1Y"])*100,
        "30m10_bp": (r0["30Y"] - r0["10Y"])*100,
        "ret10_ex_cash": ret10 - cash,
        "ret30_ex_10": ret30 - ret10,
        "d10_bp": (r1["10Y"] - r0["10Y"])*100,
        "d30m10_bp": ((r1["30Y"] - r1["10Y"]) - (r0["30Y"] - r0["10Y"]))*100,
    })
df_br = pd.DataFrame(rets_12m)
print(f"All 12M windows ({len(df_br)}): 10Y>Cash win={(df_br['ret10_ex_cash']>0).mean()*100:.1f}%, med={df_br['ret10_ex_cash'].median():+.2f}% | 30Y>10Y win={(df_br['ret30_ex_10']>0).mean()*100:.1f}%, med={df_br['ret30_ex_10'].median():+.2f}%")
flat_10m1 = df_br[df_br["10m1_bp"] <= 45]
print(f"When 10Y-1Y <= 45bp ({len(flat_10m1)} windows): 10Y>Cash win={(flat_10m1['ret10_ex_cash']>0).mean()*100:.1f}%, med={flat_10m1['ret10_ex_cash'].median():+.2f}%")
flat_30m10 = df_br[df_br["30m10_bp"] <= 45]
print(f"When 30Y-10Y <= 45bp ({len(flat_30m10)} windows): 30Y>10Y win={(flat_30m10['ret30_ex_10']>0).mean()*100:.1f}%, med={flat_30m10['ret30_ex_10'].median():+.2f}%")
recent_24_25 = df_br[df_br["m0"] >= "2024-01"]
print("Recent 2024-01 to 2025-11 12M windows:")
print(recent_24_25[["m0", "1Y", "10Y", "30Y", "10m1_bp", "30m10_bp", "d10_bp", "d30m10_bp", "ret10_ex_cash", "ret30_ex_10"]].round(2).to_string(index=False))
