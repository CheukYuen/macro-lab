import os
import pandas as pd
import numpy as np

REPO = "/Users/leon/Stock/macro-lab"
DP = os.path.join(REPO, "experiments/cn/2026-12-19-cn-macro-trial/runs/20261223-ledger/datapack")
REP = os.path.join(REPO, "experiments/cross/2026-12-15-source-check/reports")

def load_piv(fname):
    df = pd.read_csv(os.path.join(DP, "series", fname))
    return df.pivot_table(index="期标", columns="series_id", values="数值", aggfunc="last")

piv_eq = load_piv("08_equities_valuation.csv")
piv_fx = load_piv("09_fx_overseas.csv")
piv_cm = load_piv("10_commodities_gold.csv")
piv_bnd = load_piv("07_bonds_spreads.csv")
piv_mc = load_piv("05_money_credit.csv")
piv_inv = load_piv("03_investment_property.csv")

print("=== 1. DAILY PE & PRICE AROUND Q3 2026 EARNINGS (2026-10-23 to 2026-11-10) ===")
sub_eq = pd.DataFrame({
    "300_P": piv_eq["S151"], "300_PE": piv_eq["S163"], "300_DY": piv_eq["S164"],
    "800_P": piv_eq["S153"], "800_PE": piv_eq["S166"],
    "All_P": piv_eq["S159"], "All_PE": piv_eq["S160"], "All_DY": piv_eq["S161"],
}).loc["2026-10-23":"2026-11-10"].dropna(how="all")
sub_eq["300_Imp_E"] = sub_eq["300_P"] / sub_eq["300_PE"]
sub_eq["All_Imp_E"] = sub_eq["All_P"] / sub_eq["All_PE"]
print(sub_eq.round(2).to_string())

print("\n=== 2. CSI300, CSI800, CSI_ALL IMPLIED P/PE RATIO MONTHLY (2025-01 to 2026-12) ===")
m_eq = pd.DataFrame({
    "300_P": piv_eq["S151"], "300_PE": piv_eq["S163"],
    "All_P": piv_eq["S159"], "All_PE": piv_eq["S160"],
}).dropna()
m_eq["300_P_div_PE"] = m_eq["300_P"] / m_eq["300_PE"]
m_eq["All_P_div_PE"] = m_eq["All_P"] / m_eq["All_PE"]
print(m_eq.groupby(m_eq.index.str.slice(0,7)).last().loc["2025-01":].round(2).to_string())

print("\n=== 3. GOLD, OIL, COPPER, TIPS, DXY, CNY MONTHLY PATH (2024-01 to 2026-12) ===")
m_cm = pd.DataFrame({
    "COMEX_Au": piv_cm["S209"],
    "SHFE_Au": piv_cm["S218"],
    "Brent_Fut": piv_cm["S207"],
    "Brent_Spot": piv_cm["S214"],
    "SHFE_Cu": piv_cm["S211"],
    "USD_Cu_IMF": piv_cm["S215"],
    "TIPS10Y": piv_fx["S200"],
    "US10Y": piv_fx["S201"],
    "EFFR": piv_fx["S199"],
    "DXY": piv_fx["S206"],
    "CNY": piv_fx["S194"],
}).sort_index()
m_cm_mon = m_cm.groupby(m_cm.index.str.slice(0,7)).last()
print(m_cm_mon.loc["2024-06":].round(2).to_string())

print("\n=== 4. BOND CURVE: 10Y vs CASH & 30Y vs 10Y HISTORICAL ROLLING 12M & 30Y-10Y SPREAD ===")
bnd_d = pd.DataFrame({
    "1Y": piv_bnd["S127"], "3Y": piv_bnd["S128"], "5Y": piv_bnd["S129"],
    "7Y": piv_bnd["S130"], "10Y": piv_bnd["S131"], "30Y": piv_bnd["S132"],
}).dropna()
bnd_d["10m1"] = (bnd_d["10Y"] - bnd_d["1Y"]) * 100
bnd_d["30m10"] = (bnd_d["30Y"] - bnd_d["10Y"]) * 100
bnd_d["3m1"] = (bnd_d["3Y"] - bnd_d["1Y"]) * 100
bnd_d["10m7"] = (bnd_d["10Y"] - bnd_d["7Y"]) * 100
print("Latest CGB curve (2026-12-15):", bnd_d.iloc[-1].round(3).to_dict())
print("30Y-10Y spread quantiles (2016-2026):", bnd_d["30m10"].quantile([0, 0.1, 0.25, 0.38, 0.5, 0.75, 0.9, 1.0]).round(1).to_dict())
print("30Y-10Y spread quantiles (last 5Y 2021-12 to 2026-12):", bnd_d.loc["2021-12-15":, "30m10"].quantile([0, 0.1, 0.25, 0.5, 0.69, 0.75, 0.9, 1.0]).round(1).to_dict())

# Check central CGB issuance in 2026 (S078 actual face value, S081 ultra-long special, S083 ultra-long cum)
piv_f = load_piv("04_fiscal_govbond.csv")
print("\n2026 Central CGB monthly issuance (S078 actual face, S081 ultra-long, S082 bank-recap):")
print(piv_f.loc["2026-01":"2026-12", ["S078", "S079", "S080", "S081", "S082", "S083", "S084"]].to_string())

print("\n=== 5. CORPORATE CREDIT & FAI DIVERGENCE (2025-2026) ===")
cr_df = pd.DataFrame({
    "TSF": piv_mc["S096"],
    "TSF_Loan": piv_mc["S097"],
    "GovBond": piv_mc["S103"],
    "CorpBond": piv_mc["S102"],
    "WriteOff": piv_mc["S106"],
    "HH_MLT_Flow": piv_mc["S110"],
    "Corp_MLT_Flow": piv_mc["S111"],
    "Bill_Flow": piv_mc["S112"],
    "Mfg_FAI_CumYoY": piv_inv["S044"],
    "Equip_FAI_CumYoY": piv_inv["S046"],
    "Infra_26_CumYoY": piv_inv["S047"],
}).loc["2025-01":"2026-11"]
print(cr_df.to_string())
