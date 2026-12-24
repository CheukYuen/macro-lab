import os
import pandas as pd
import numpy as np

REPO = "/Users/leon/Stock/macro-lab"
DP = os.path.join(REPO, "experiments/cn/2026-12-19-cn-macro-trial/runs/20261223-ledger/datapack")

def load_piv(fname):
    df = pd.read_csv(os.path.join(DP, "series", fname))
    return df.pivot_table(index="期标", columns="series_id", values="数值", aggfunc="last")

piv_eq = load_piv("08_equities_valuation.csv")
piv_fx = load_piv("09_fx_overseas.csv")
piv_bnd = load_piv("07_bonds_spreads.csv")
piv_cm = load_piv("10_commodities_gold.csv")

df = pd.DataFrame({
    "HSI": piv_eq["S191"],
    "CSI300": piv_eq["S151"],
    "SPX": piv_eq["S192"],
    "CNY_on": piv_fx["S194"],
    "CNY_ny": piv_fx["S198"],
    "TIPS10": piv_fx["S200"],
    "US10": piv_fx["S201"],
    "CN10": piv_bnd["S131"],
}).sort_index().ffill()
df["CNY"] = df["CNY_on"].fillna(df["CNY_ny"])
df["HSI_CNY"] = df["HSI"] * df["CNY"] / 7.80

m = df.groupby(df.index.str.slice(0,7)).last().loc["2021-01":"2026-12"]
m["r_hsi_cny"] = m["HSI_CNY"].pct_change()*100
m["r_300"] = m["CSI300"].pct_change()*100
m["ex_hsi_300"] = m["r_hsi_cny"] - m["r_300"]
m["d_tips"] = m["TIPS10"].diff()*100
m["d_us10"] = m["US10"].diff()*100
m["d_cn10"] = m["CN10"].diff()*100
m["r_spx"] = m["SPX"].pct_change()*100
m["r_cny"] = m["CNY"].pct_change()*100

print("Monthly correlation with (HSI_CNY - CSI300_Price) monthly excess return (2021-2026):")
print(m[["ex_hsi_300", "d_tips", "d_us10", "d_cn10", "r_spx", "r_cny", "r_300"]].corr()["ex_hsi_300"].round(3).to_dict())

# Annual performance comparison 2021-2026
for yr in ["2021", "2022", "2023", "2024", "2025", "2026"]:
    sub = m.loc[f"{int(yr)-1}-12":f"{yr}-12"] if f"{int(yr)-1}-12" in m.index else m.loc[f"{yr}-01":f"{yr}-12"]
    r_h = (sub["HSI_CNY"].iloc[-1]/sub["HSI_CNY"].iloc[0] - 1)*100
    r_c = (sub["CSI300"].iloc[-1]/sub["CSI300"].iloc[0] - 1)*100
    r_fx = (sub["CNY"].iloc[-1]/sub["CNY"].iloc[0] - 1)*100
    print(f"{yr}: HSI_CNY={r_h:+.1f}%, CSI300_P={r_c:+.1f}%, Diff={r_h-r_c:+.1f}pp | USD/CNY={r_fx:+.1f}%, end TIPS10={sub['TIPS10'].iloc[-1]:.2f}%")
