import os
import pandas as pd
import numpy as np

REPO = "/Users/leon/Stock/macro-lab"
DP = os.path.join(REPO, "experiments/cn/2026-12-19-cn-macro-trial/runs/20261223-ledger/datapack")
REP = os.path.join(REPO, "experiments/cross/2026-12-15-source-check/reports")

def load_piv(fname):
    df = pd.read_csv(os.path.join(DP, "series", fname))
    return df.pivot_table(index="期标", columns="series_id", values="数值", aggfunc="last")

print("================ 5. YIELD CURVE & FRONT-END INVERSION ================")
piv_liq = load_piv("06_policy_liquidity.csv")
piv_bnd = load_piv("07_bonds_spreads.csv")

# Merge key daily rates
rates = pd.DataFrame({
    "CGB_3M": piv_bnd["S125"],
    "CGB_6M": piv_bnd["S126"],
    "CGB_1Y": piv_bnd["S127"],
    "CGB_2Y": piv_bnd["S136"],
    "CGB_3Y": piv_bnd["S128"],
    "CGB_5Y": piv_bnd["S129"],
    "CGB_7Y": piv_bnd["S130"],
    "CGB_10Y": piv_bnd["S131"],
    "CGB_30Y": piv_bnd["S132"],
    "CB_AAA_3Y": piv_bnd["S133"],
    "CB_AAA_sprd": piv_bnd["S135"],
    "CSI_AAA_sprd": piv_bnd["S142"],
    "CSI_AAp_sprd": piv_bnd["S143"],
    "CSI_AA_sprd": piv_bnd["S141"],
    "NCD_1Y": piv_liq["S116"],
    "DR001": piv_liq["S120"],
    "DR007": piv_liq["S118"],
    "OMO_7D": piv_liq["S117"],
    "OMO_ON": piv_liq["S119"],
}).sort_index()

for dt in ["2024-12-31", "2025-06-30", "2025-12-31", "2026-03-31", "2026-06-30", "2026-09-30", "2026-10-30", "2026-11-13", "2026-11-30", "2026-12-15"]:
    sub = rates.loc[:dt].iloc[-1]
    print(f"{dt} (obs {sub.name}): 1Y={sub['CGB_1Y']:.2f}, 3Y={sub['CGB_3Y']:.2f}, 5Y={sub['CGB_5Y']:.2f}, 10Y={sub['CGB_10Y']:.2f}, 30Y={sub['CGB_30Y']:.2f} | DR001={sub['DR001']:.2f}, DR007={sub['DR007']:.2f}, NCD1Y={sub['NCD_1Y']:.2f} | CB_AAA_sprd={sub['CB_AAA_sprd']:.0f}bp, CSI_AAA={sub['CSI_AAA_sprd']:.0f}bp, CSI_AA+={sub['CSI_AAp_sprd']:.0f}bp, CSI_AA={sub['CSI_AA_sprd']:.0f}bp")

# Historical test: When 1Y CGB < DR001 by >= 15bp (20-day avg DR001 to smooth daily noise), what happened next?
rates["DR001_20d"] = rates["DR001"].rolling(20, min_periods=10).mean()
rates["CGB1Y_minus_DR001_20d"] = (rates["CGB_1Y"] - rates["DR001_20d"]) * 100
inv_days = rates[rates["CGB1Y_minus_DR001_20d"] <= -15.0]
print(f"\nDays since Dec 2021 where 1Y CGB <= 20d-avg DR001 - 15bp: {len(inv_days)} days")
if len(inv_days) > 0:
    # group by year-month
    print(inv_days.groupby(inv_days.index.str.slice(0,7))[["CGB_1Y", "DR001_20d", "CGB1Y_minus_DR001_20d", "CGB_10Y", "CGB_30Y"]].mean().round(2).to_string())

# Check forward 6M and 12M change in 1Y, 10Y, 30Y after Dec 2024 front-end inversion!
for start_dt, end_dt in [("2024-12-31", "2025-03-31"), ("2024-12-31", "2025-06-30"), ("2024-12-31", "2025-12-31")]:
    r0 = rates.loc[:start_dt].iloc[-1]
    r1 = rates.loc[:end_dt].iloc[-1]
    print(f"Post-Dec2024 inversion ({start_dt} -> {end_dt}): d1Y={(r1['CGB_1Y']-r0['CGB_1Y'])*100:+.0f}bp, d10Y={(r1['CGB_10Y']-r0['CGB_10Y'])*100:+.0f}bp, d30Y={(r1['CGB_30Y']-r0['CGB_30Y'])*100:+.0f}bp")

print("\n================ 6. CREDIT SPREAD SPIKE HISTORY (ChinaBond 3Y AAA Spread, 2016-2026) ================")
cb_sp = rates[["CGB_3Y", "CB_AAA_3Y", "CB_AAA_sprd"]].dropna()
cb_sp["sprd_chg_30d"] = cb_sp["CB_AAA_sprd"] - cb_sp["CB_AAA_sprd"].shift(22)
cb_sp["fwd_12m_sprd_chg"] = cb_sp["CB_AAA_sprd"].shift(-250) - cb_sp["CB_AAA_sprd"]
cb_sp["fwd_3m_sprd_chg"] = cb_sp["CB_AAA_sprd"].shift(-63) - cb_sp["CB_AAA_sprd"]
print("ChinaBond 3Y AAA spread summary (2016-2026):", cb_sp["CB_AAA_sprd"].describe().round(1).to_dict())
print("Oct-Dec 2026 ChinaBond vs CSI spreads:")
print(rates.loc["2026-10-20":"2026-12-15", ["CGB_3Y", "CB_AAA_3Y", "CB_AAA_sprd", "CSI_AAA_sprd", "CSI_AAp_sprd", "CSI_AA_sprd"]].iloc[::4].to_string())

# Find historical episodes where 22-trading-day spread widening >= 18bp
spikes = cb_sp[cb_sp["sprd_chg_30d"] >= 18.0]
print(f"\nHistorical episodes (by YM) with >=18bp 1-month widening in ChinaBond 3Y AAA spread:")
print(spikes.groupby(spikes.index.str.slice(0,7))[["CB_AAA_sprd", "sprd_chg_30d", "fwd_3m_sprd_chg", "fwd_12m_sprd_chg"]].mean().round(1).to_string())
# How often in ALL 2016-2025 history did 3Y AAA spread widen by > 26.9bp over ANY 250-trading-day window from a starting spread >= 50bp?
valid_12m = cb_sp.dropna(subset=["fwd_12m_sprd_chg"])
from_50 = valid_12m[valid_12m["CB_AAA_sprd"] >= 50.0]
widen_gt_be = from_50[from_50["fwd_12m_sprd_chg"] > 26.9]
print(f"From starting CB_AAA_sprd >= 50bp ({len(from_50)} trading days in 2016-2025): share of days where 12M spread widened > 26.9bp = {len(widen_gt_be)}/{len(from_50)} ({len(widen_gt_be)/len(from_50)*100:.1f}%), median 12M spread change = {from_50['fwd_12m_sprd_chg'].median():.1f}bp")

print("\n================ 7. EQUITIES, TOTAL RETURN, VALUATION, MARGIN & TURNOVER ================")
piv_eq = load_piv("08_equities_valuation.csv")
df_tr = pd.read_csv(os.path.join(REP, "补充-gap2.全收益.csv"))
print("补充-gap2.全收益.csv cols & codes:", df_tr.columns.tolist(), df_tr.iloc[:,0].unique() if len(df_tr)>0 else "")
piv_tr_extra = df_tr.pivot_table(index=df_tr.columns[1], columns=df_tr.columns[0], values=df_tr.columns[2], aggfunc="last") if len(df_tr.columns)>=3 else pd.DataFrame()
print(df_tr.head(3).to_string())

eq_d = pd.DataFrame({
    "CSI300_TR": piv_eq["S149"],
    "CSI300": piv_eq["S151"],
    "CSI800": piv_eq["S153"],
    "CSIDiv": piv_eq["S155"],
    "STAR50": piv_eq["S157"],
    "CSIAll": piv_eq["S159"],
    "THS_AllA": piv_eq["S186"],
    "ChiNext": piv_eq["S190"],
    "HSI": piv_eq["S191"],
    "SPX": piv_eq["S192"],
    "CSI300_PE": piv_eq["S163"],
    "CSI300_DY": piv_eq["S164"],
    "CSIAll_PE": piv_eq["S160"],
    "CSIAll_DY": piv_eq["S161"],
    "Margin_Pct": piv_eq["S145"],
    "AllA_Turn_Amt": piv_eq["S188"] / 1e8, # 亿元
}).sort_index()

for dt in ["2025-12-31", "2026-03-31", "2026-06-15", "2026-06-30", "2026-09-15", "2026-09-30", "2026-10-30", "2026-11-15", "2026-11-27", "2026-11-30", "2026-12-15"]:
    s = eq_d.loc[:dt].dropna(subset=["CSI300"]).iloc[-1]
    m_pct = eq_d.loc[:dt, "Margin_Pct"].dropna().iloc[-1] if len(eq_d.loc[:dt, "Margin_Pct"].dropna()) else np.nan
    print(f"{dt} ({s.name}): CSI300={s['CSI300']:.0f} (PE={s['CSI300_PE']:.2f}, DY={s['CSI300_DY']:.2f}%), CSIAll={s['CSIAll']:.0f} (PE={s['CSIAll_PE']:.2f}), Div={s['CSIDiv']:.0f}, STAR50={s['STAR50']:.0f}, HSI={s['HSI']:.0f}, SPX={s['SPX']:.0f} | Margin%={m_pct:.2f}%, AllA_Amt={s['AllA_Turn_Amt']:.0f}亿")

# Check monthly Wind valuations for CSI300, CSIDiv, STAR50 (S171-S176)
val_m = piv_eq[["S171", "S172", "S173", "S174", "S175", "S176"]].dropna(how="all")
val_m.columns = ["Div_PE_W", "Div_DY_W", "300_PE_W", "300_DY_W", "STAR_PE_W", "STAR_DY_W"]
print("\nMonthly Wind Valuations (2025-12 to 2026-11):")
print(val_m.loc["2025-12":"2026-11"].round(2).to_string())

print("\n================ 8. FX, GOLD, OIL, COPPER & US MACRO ================")
piv_fx = load_piv("09_fx_overseas.csv")
piv_cm = load_piv("10_commodities_gold.csv")

# US Nonfarm payroll monthly change
payems = piv_fx["S204"].dropna()
nfp_chg = payems.diff()
print("US Nonfarm Payroll monthly change (千人, 2025-06 to 2026-11):")
print(nfp_chg.loc["2025-06":"2026-11"].to_dict())
print("US NFP 3M avg:", round(nfp_chg.loc["2026-09":"2026-11"].mean(), 1), "6M avg:", round(nfp_chg.loc["2026-06":"2026-11"].mean(), 1))

# FX: Fixing vs Spot vs CNH
fx_d = pd.DataFrame({
    "Fix": piv_fx["S193"],
    "CNY": piv_fx["S194"],
    "CNH": piv_fx["S205"],
    "DXY": piv_fx["S206"],
    "CFETS": piv_fx["S195"],
    "US2Y": piv_fx["S202"],
    "US10Y": piv_fx["S201"],
    "USTIPS10Y": piv_fx["S200"],
    "EFFR": piv_fx["S199"],
}).sort_index()
fx_d["CNY_minus_Fix_pips"] = (fx_d["CNY"] - fx_d["Fix"]) * 10000
fx_d["CNH_minus_CNY_pips"] = (fx_d["CNH"] - fx_d["CNY"]) * 10000
for dt in ["2025-12-31", "2026-03-31", "2026-06-30", "2026-09-30", "2026-10-30", "2026-11-03", "2026-11-15", "2026-11-30", "2026-12-15"]:
    sub = fx_d.loc[:dt].ffill().iloc[-1]
    print(f"{dt}: CNY={sub['CNY']:.4f}, Fix={sub['Fix']:.4f} (CNY-Fix={sub['CNY_minus_Fix_pips']:+.0f}pips), CNH={sub['CNH']:.4f} (CNH-CNY={sub['CNH_minus_CNY_pips']:+.0f}pips) | DXY={sub['DXY']:.1f}, CFETS={sub['CFETS']:.1f} | US2Y={sub['US2Y']:.2f}, US10Y={sub['US10Y']:.2f}, TIPS10Y={sub['USTIPS10Y']:.2f}")

# Commodities & Gold peaks, troughs, spot-futures spread
cm_d = pd.DataFrame({
    "Brent_Fut": piv_cm["S207"],
    "Brent_Spot": piv_cm["S214"],
    "COMEX_Au": piv_cm["S209"],
    "SHFE_Au": piv_cm["S218"],
    "Au9999": piv_cm["S213"],
    "SHFE_Cu": piv_cm["S211"],
    "Nanhua_Ind": piv_cm["S212"],
    "CNY": piv_fx["S194"],
}).sort_index()
cm_d["Brent_Backw"] = cm_d["Brent_Spot"] - cm_d["Brent_Fut"]
# Implied RMB/g from COMEX USD/oz: COMEX * CNY / 31.1034768
cm_d["COMEX_RMBg"] = cm_d["COMEX_Au"] * cm_d["CNY"] / 31.1034768
cm_d["SHFE_Au_Prem"] = cm_d["SHFE_Au"] - cm_d["COMEX_RMBg"]

print("\n2026 Peaks and Dec 15 levels for Gold, Oil, Copper:")
cm_26 = cm_d.loc["2026-01-01":"2026-12-15"]
for col in ["COMEX_Au", "SHFE_Au", "Brent_Fut", "Brent_Spot", "SHFE_Cu", "Nanhua_Ind"]:
    s = cm_26[col].dropna()
    pk_dt, pk_val = s.idxmax(), s.max()
    tr_dt, tr_val = s.idxmin(), s.min()
    cur_dt, cur_val = s.index[-1], s.iloc[-1]
    print(f"{col}: 2026 Min={tr_val:.2f} ({tr_dt}) | Max={pk_val:.2f} ({pk_dt}) | Latest={cur_val:.2f} ({cur_dt}, {(cur_val/pk_val-1)*100:+.1f}% from peak)")

print("\nBrent Spot vs Futures (Backwardation) monthly averages in 2026:")
b_both = cm_26[["Brent_Spot", "Brent_Fut", "Brent_Backw"]].dropna()
print(b_both.groupby(b_both.index.str.slice(0,7)).mean().round(2).to_string())
print("Latest Brent Spot vs Futures observations (Dec 2026):")
print(cm_26.loc["2026-12-01":"2026-12-15", ["Brent_Spot", "Brent_Fut", "Brent_Backw", "COMEX_Au", "SHFE_Au", "SHFE_Au_Prem", "SHFE_Cu"]].to_string())
