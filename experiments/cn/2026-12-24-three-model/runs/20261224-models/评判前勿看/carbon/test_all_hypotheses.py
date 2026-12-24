import os, json
import pandas as pd
import numpy as np

REPO = "/Users/leon/Stock/macro-lab"
DP = os.path.join(REPO, "experiments/cn/2026-12-19-cn-macro-trial/runs/20261223-ledger/datapack")
REP = os.path.join(REPO, "experiments/cross/2026-12-15-source-check/reports")
RAW_UPD = os.path.join(REPO, "experiments/cross/2026-12-15-source-check/runs/20261216-update/raw")

def load_piv(fname):
    df = pd.read_csv(os.path.join(DP, "series", fname))
    return df.pivot_table(index="期标", columns="series_id", values="数值", aggfunc="last")

print("================ 1. NON-TECH VS TECH TRADE DECOMPOSITION (USD, 亿美元) ================")
with open(os.path.join(RAW_UPD, "customs.json")) as f:
    cdata = json.load(f)
df_c = pd.DataFrame(cdata["result"]["data"])
df_c["ym"] = df_c["REPORT_DATE"].str.slice(0, 7)
df_c["tot_exp"] = df_c["EXIT_BASE"] / 1e5  # 千美元 -> 亿美元
df_c["tot_imp"] = df_c["IMPORT_BASE"] / 1e5
df_c = df_c.set_index("ym").sort_index()

df_tech = pd.read_csv(os.path.join(REP, "补充-gap2.商品量价.csv"))
ic_exp = df_tech[df_tech["商品"]=="集成电路出口"].set_index("期标")["金额_亿美元"]
ic_imp = df_tech[df_tech["商品"]=="集成电路进口"].set_index("期标")["金额_亿美元"]
pc_exp = df_tech[df_tech["商品"]=="自动数据处理设备及其零部件出口"].set_index("期标")["金额_亿美元"]
pc_imp = df_tech[df_tech["商品"]=="自动数据处理设备及其零部件进口"].set_index("期标")["金额_亿美元"]

months_25_26 = [f"{y}-{m:02d}" for y in [2025, 2026] for m in range(1, 13) if not (y==2026 and m==12)]
tr = pd.DataFrame(index=months_25_26)
tr["tot_exp"] = df_c["tot_exp"]
tr["tot_imp"] = df_c["tot_imp"]
tr["ic_exp"] = ic_exp
tr["pc_exp"] = pc_exp
tr["ic_imp"] = ic_imp
tr["pc_imp"] = pc_imp
tr["tech_exp"] = tr["ic_exp"] + tr["pc_exp"]
tr["tech_imp"] = tr["ic_imp"] + tr["pc_imp"]
tr["nontech_exp"] = tr["tot_exp"] - tr["tech_exp"]
tr["nontech_imp"] = tr["tot_imp"] - tr["tech_imp"]
tr["tot_bal"] = tr["tot_exp"] - tr["tot_imp"]
tr["tech_bal"] = tr["tech_exp"] - tr["tech_imp"]

# Monthly YoY for 2026-03 to 2026-11 (where pc_imp single month exists)
rows_out = []
for m in range(1, 12):
    m26, m25 = f"2026-{m:02d}", f"2025-{m:02d}"
    tot_e_yoy = (tr.loc[m26, "tot_exp"]/tr.loc[m25, "tot_exp"] - 1)*100
    tech_e_yoy = (tr.loc[m26, "tech_exp"]/tr.loc[m25, "tech_exp"] - 1)*100
    nontech_e_yoy = (tr.loc[m26, "nontech_exp"]/tr.loc[m25, "nontech_exp"] - 1)*100
    tech_share_of_exp_inc = (tr.loc[m26, "tech_exp"] - tr.loc[m25, "tech_exp"]) / (tr.loc[m26, "tot_exp"] - tr.loc[m25, "tot_exp"]) * 100
    tot_i_yoy = (tr.loc[m26, "tot_imp"]/tr.loc[m25, "tot_imp"] - 1)*100
    nontech_i_yoy = (tr.loc[m26, "nontech_imp"]/tr.loc[m25, "nontech_imp"] - 1)*100 if pd.notna(tr.loc[m25, "nontech_imp"]) else np.nan
    rows_out.append({
        "ym": m26,
        "tot_exp": tr.loc[m26, "tot_exp"], "tot_exp_yoy%": tot_e_yoy,
        "tech_exp": tr.loc[m26, "tech_exp"], "tech_exp_yoy%": tech_e_yoy,
        "nontech_exp_yoy%": nontech_e_yoy, "tech_contrib_to_exp_inc%": tech_share_of_exp_inc,
        "tot_imp_yoy%": tot_i_yoy, "nontech_imp_yoy%": nontech_i_yoy,
        "tot_surplus": tr.loc[m26, "tot_bal"], "surplus_25": tr.loc[m25, "tot_bal"]
    })
print(pd.DataFrame(rows_out).round(1).to_string(index=False))

# Cumulative Jan-Nov 2026 vs Jan-Nov 2025 (using pc_imp 01至02 combined!)
e26_11 = tr.loc["2026-01":"2026-11", "tot_exp"].sum()
e25_11 = tr.loc["2025-01":"2025-11", "tot_exp"].sum()
te26_11 = tr.loc["2026-01":"2026-11", "tech_exp"].sum()
te25_11 = tr.loc["2025-01":"2025-11", "tech_exp"].sum()
i26_11 = tr.loc["2026-01":"2026-11", "tot_imp"].sum()
i25_11 = tr.loc["2025-01":"2025-11", "tot_imp"].sum()
ti26_11 = tr.loc["2026-01":"2026-11", "ic_imp"].sum() + pc_imp.loc["2026-01至02"] + tr.loc["2026-03":"2026-11", "pc_imp"].sum()
ti25_11 = tr.loc["2025-01":"2025-11", "ic_imp"].sum() + pc_imp.loc["2025-01至02"] + tr.loc["2025-03":"2025-11", "pc_imp"].sum()
print(f"\nJan-Nov Cumulative (亿美元):")
print(f"Total Exp: 25={e25_11:.1f}, 26={e26_11:.1f}, delta={e26_11-e25_11:.1f} (+{(e26_11/e25_11-1)*100:.1f}%)")
print(f"Tech(IC+PC) Exp: 25={te25_11:.1f}, 26={te26_11:.1f}, delta={te26_11-te25_11:.1f} (+{(te26_11/te25_11-1)*100:.1f}%), share of Total Exp delta={(te26_11-te25_11)/(e26_11-e25_11)*100:.1f}%")
print(f"Non-Tech Exp: 25={e25_11-te25_11:.1f}, 26={e26_11-te26_11:.1f}, delta={(e26_11-te26_11)-(e25_11-te25_11):.1f} (+{((e26_11-te26_11)/(e25_11-te25_11)-1)*100:.1f}%)")
print(f"Total Imp: 25={i25_11:.1f}, 26={i26_11:.1f}, delta={i26_11-i25_11:.1f} (+{(i26_11/i25_11-1)*100:.1f}%)")
print(f"Tech(IC+PC) Imp: 25={ti25_11:.1f}, 26={ti26_11:.1f}, delta={ti26_11-ti25_11:.1f} (+{(ti26_11/ti25_11-1)*100:.1f}%), share of Total Imp delta={(ti26_11-ti25_11)/(i26_11-i25_11)*100:.1f}%")
print(f"Non-Tech Imp: 25={i25_11-ti25_11:.1f}, 26={i26_11-ti26_11:.1f}, delta={(i26_11-ti26_11)-(i25_11-ti25_11):.1f} (+{((i26_11-ti26_11)/(i25_11-ti25_11)-1)*100:.1f}%)")
print(f"Goods Surplus: 25={e25_11-i25_11:.1f}, 26={e26_11-i26_11:.1f} | Tech Balance: 25={te25_11-ti25_11:.1f}, 26={te26_11-ti26_11:.1f} | Non-Tech Surplus: 25={(e25_11-te25_11)-(i25_11-ti25_11):.1f}, 26={(e26_11-te26_11)-(i26_11-ti26_11):.1f}")

print("\n================ 2. FISCAL ACCOUNTING IDENTITY (亿元) ================")
piv_f = load_piv("04_fiscal_govbond.csv")
piv_m = load_piv("05_money_credit.csv")
for dt in ["2024-10", "2024-12", "2025-10", "2025-12", "2026-10"]:
    if dt in piv_f.index:
        r1, e1 = piv_f.loc[dt, "S067"], piv_f.loc[dt, "S069"]
        r2, e2 = piv_f.loc[dt, "S070"], piv_f.loc[dt, "S072"]
        land = piv_f.loc[dt, "S074"]
        sp_new = piv_f.loc[dt, "S062"]
        loc_new = piv_f.loc[dt, "S064"]
        loc_refi = piv_f.loc[dt, "S066"]
        deficit_spent = (e1 + e2) - (r1 + r2)
        yr, mo = dt.split("-")
        m_range = [f"{yr}-{m:02d}" for m in range(1, int(mo)+1)]
        gov_net_tsf = piv_m.loc[piv_m.index.isin(m_range), "S103"].sum()
        gap = gov_net_tsf - deficit_spent
        print(f"{dt}: GenRev={r1:.0f}, GenExp={e1:.0f} (def={e1-r1:.0f}) | FundRev={r2:.0f} (Land={land:.0f}), FundExp={e2:.0f} (def={e2-r2:.0f}) | TwoBudgExp={e1+e2:.0f} | DeficitSpent={deficit_spent:.0f} | TSF_GovBondNet={gov_net_tsf:.0f} | Unspent/DebtSwap_GAP={gap:.0f} | LocNew={loc_new:.0f}, LocRefi={loc_refi:.0f}")

print("\n================ 3. PPI CARRYOVER INTO 2027 ================")
piv_p = load_piv("02_prices_pmi.csv")
moms_26 = piv_p.loc[[f"2026-{m:02d}" for m in range(1, 12)], "S039"]
print("2026 Jan-Nov chained PPI MoM (%):", round(((1 + moms_26/100).prod() - 1)*100, 2))
for dec_mom in [-0.3, 0.0]:
    m_all = moms_26.to_dict()
    m_all["2026-12"] = dec_mom
    carry = {}
    for m in range(1, 13):
        rem = [m_all[f"2026-{k:02d}"] for k in range(m+1, 13)]
        c = ((np.prod([1 + x/100 for x in rem])) - 1) * 100 if rem else 0.0
        carry[f"27-{m:02d}"] = round(c, 2)
    print(f"2027 PPI Carryover (26-12 MoM={dec_mom}%):", carry)

print("\n================ 4. HOUSING: 70-CITY TIERS & SINGLE-MONTH RESALE VS NEW ================")
h70 = pd.read_csv(os.path.join(DP, "series/11_housing_70cities_panel.csv"))
print("h70 sample:", h70.columns.tolist(), h70.iloc[0].to_dict())
tier1 = ["北京", "上海", "广州", "深圳"]
tier2 = ["天津","石家庄","太原","呼和浩特","沈阳","大连","长春","哈尔滨","南京","杭州","宁波","合肥","福州","厦门","南昌","济南","青岛","郑州","武汉","长沙","南宁","海口","重庆","成都","贵阳","昆明","西安","兰州","西宁","银川","乌鲁木齐"]
city_col = [c for c in h70.columns if "城" in c or "city" in c.lower()][0]
h70["tier"] = np.where(h70[city_col].isin(tier1), "Tier1(4)", np.where(h70[city_col].isin(tier2), "Tier2(31)", "Tier3(35)"))
mom_h = h70[h70["series_id"]=="S050"].pivot_table(index="期标", columns="tier", values="数值", aggfunc="mean")
yoy_h = h70[h70["series_id"]=="S051"].pivot_table(index="期标", columns="tier", values="数值", aggfunc="mean")
print("70-city Resale MoM mean by tier (2026):")
print(mom_h.loc["2026-01":"2026-11"].round(3).to_string())
print("70-city Resale YoY mean by tier (2026-06 to 11):")
print(yoy_h.loc["2026-06":"2026-11"].round(2).to_string())

# Check how many cities had <= 1.5M qualifying boost in Oct/Nov: count cities where Oct or Nov MoM improved vs Sep!
piv_city_mom = h70[h70["series_id"]=="S050"].pivot_table(index=city_col, columns="期标", values="数值")
piv_city_mom["tier"] = np.where(piv_city_mom.index.isin(tier1), "T1", np.where(piv_city_mom.index.isin(tier2), "T2", "T3"))
piv_city_mom["nov_minus_sep"] = piv_city_mom["2026-11"] - piv_city_mom["2026-09"]
print("\nNov vs Sep 2026 MoM change by tier (did Oct 1 mortgage subsidy improve Nov MoM vs Sep?):")
print(piv_city_mom.groupby("tier")[["2026-09", "2026-10", "2026-11", "nov_minus_sep"]].mean().round(3).to_string())

# Single-month New Home vs Resale Home area in Aug, Sep, Oct, Nov 2026
piv_inv = load_piv("03_investment_property.csv")
# S058 is 全国新建商品住宅累计销售面积; Block 1 Table 6 has 新建商品房销售面积累计同比, gap2 has 新建商品房销售面积_万平方米
df_res = pd.read_csv(os.path.join(REP, "补充-gap2.二手房网签.csv")).set_index("期标_年内累计")
print("\nSingle-month Resale vs New Commodity Building Area (万平方米) in 2026-08 to 11:")
for prev_m, cur_m in [("2026-07","2026-08"), ("2026-08","2026-09"), ("2026-09","2026-10"), ("2026-10","2026-11")]:
    res_m = df_res.loc[cur_m, "二手房网签面积_万平方米"] - df_res.loc[prev_m, "二手房网签面积_万平方米"]
    new_res_m = piv_inv.loc[cur_m, "S058"] - piv_inv.loc[prev_m, "S058"] # residential new
    new_all_m = df_res.loc[cur_m, "新建商品房销售面积_万平方米"] - df_res.loc[prev_m, "新建商品房销售面积_万平方米"] if pd.notna(df_res.loc[prev_m, "新建商品房销售面积_万平方米"]) else np.nan
    # Compare new_res_m with 2025 same month
    prev_m25, cur_m25 = prev_m.replace("2026","2025"), cur_m.replace("2026","2025")
    new_res_m25 = piv_inv.loc[cur_m25, "S058"] - piv_inv.loc[prev_m25, "S058"]
    print(f"{cur_m}: Resale(all)={res_m:.0f} | New(all)={new_all_m:.0f} | New(resid)={new_res_m:.0f} vs 2025={new_res_m25:.0f} ({(new_res_m/new_res_m25-1)*100:.1f}%)")

# Household MLT loan monthly flow (S110) and stock YoY (S107) in Oct-Nov 2021..2026
print("\nHousehold MLT Loan flow (S110, 亿元) in Sep, Oct, Nov across 2021-2026:")
for yr in range(2021, 2027):
    s9 = piv_m.loc[f"{yr}-09", "S110"]
    s10 = piv_m.loc[f"{yr}-10", "S110"]
    s11 = piv_m.loc[f"{yr}-11", "S110"]
    bal11 = piv_m.loc[f"{yr}-11", "S107"]
    bal11_prev = piv_m.loc[f"{yr-1}-11", "S107"]
    print(f"{yr}: Sep={s9:.0f}, Oct={s10:.0f}, Nov={s11:.0f}, Oct+Nov={s10+s11:.0f} | Nov Stock={bal11:.0f} ({(bal11/bal11_prev-1)*100:.2f}% YoY)")
