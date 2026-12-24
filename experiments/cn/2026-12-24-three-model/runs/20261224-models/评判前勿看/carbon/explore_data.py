import os
import pandas as pd
import numpy as np

REPO = "/Users/leon/Stock/macro-lab"
DP = os.path.join(REPO, "experiments/cn/2026-12-19-cn-macro-trial/runs/20261223-ledger/datapack")
REP = os.path.join(REPO, "experiments/cross/2026-12-15-source-check/reports")

print("=== 1. INDUSTRIAL PROFITS SECTOR DECOMPOSITION (2026 Jan-Oct) ===")
# From Data Block 1 Table 13
sectors = [
    ("煤炭开采和洗选业", "上游采掘", 23959.2, 13.4, 4171.4, 61.4),
    ("石油和天然气开采业", "上游采掘", 11208.8, 17.6, 3422.8, 22.8),
    ("黑色金属矿采选业", "上游采掘", 3473.8, -8.9, 383.1, -7.6),
    ("有色金属矿采选业", "上游采掘", 4289.2, 24.7, 1692.1, 60.2),
    ("非金属矿采选业", "上游采掘", 2284.2, -16.3, 218.8, -24.2),
    ("开采专业及辅助性活动", "上游采掘", 1741.3, -6.8, 47.6, 81.7),
    ("其他采矿业", "上游采掘", 2.2, -8.3, 0.2, 0.0),
    ("农副食品加工业", "下游消费制造", 42710.7, 1.9, 762.4, -19.5),
    ("食品制造业", "下游消费制造", 18221.4, 4.1, 1321.7, -3.3),
    ("酒、饮料和精制茶制造业", "下游消费制造", 10994.6, -7.3, 2121.8, -16.4),
    ("烟草制品业", "下游消费制造", 12879.1, 1.4, 1690.0, 1.7),
    ("纺织业", "下游消费制造", 17793.1, 2.4, 481.4, 5.4),
    ("纺织服装、服饰业", "下游消费制造", 7972.8, -3.6, 250.4, -13.2),
    ("皮革、毛皮、羽毛及其制品和制鞋业", "下游消费制造", 5026.3, -6.3, 221.7, -11.3),
    ("木材加工和木、竹、藤、棕、草制品业", "下游消费制造", 5114.7, -14.9, 74.8, -44.3),
    ("家具制造业", "下游消费制造", 4272.2, -9.9, 95.5, -52.4),
    ("造纸和纸制品业", "下游消费制造", 11578.1, 3.7, 303.8, 8.6),
    ("印刷和记录媒介复制业", "下游消费制造", 5015.0, 0.8, 202.7, -13.3),
    ("文教、工美、体育和娱乐用品制造业", "下游消费制造", 9676.1, -12.5, 280.3, -24.5),
    ("石油、煤炭及其他燃料加工业", "上游原材料加工", 46274.3, 8.3, 1066.7, np.nan), # loss last year
    ("化学原料和化学制品制造业", "上游原材料加工", 79008.8, 10.1, 4414.1, 50.3),
    ("医药制造业", "下游消费制造", 19139.3, -0.4, 2697.5, 3.3),
    ("化学纤维制造业", "上游原材料加工", 8859.0, 4.4, 378.0, 87.0),
    ("橡胶和塑料制品业", "中游制造与装备", 25621.7, 3.0, 1129.4, -9.2),
    ("非金属矿物制品业", "上游原材料加工", 31920.9, -10.4, 595.2, -46.7),
    ("黑色金属冶炼和压延加工业", "上游原材料加工", 61764.6, -1.6, 846.1, -14.2),
    ("有色金属冶炼和压延加工业", "上游原材料加工", 90883.1, 16.7, 4859.5, 71.7),
    ("金属制品业", "中游制造与装备", 39299.5, 4.5, 1125.3, -8.6),
    ("通用设备制造业", "中游制造与装备", 43365.5, 5.8, 2880.1, 2.9),
    ("专用设备制造业", "中游制造与装备", 32348.7, 6.8, 2132.1, -2.9),
    ("汽车制造业", "中游制造与装备", 90588.7, 1.9, 2866.7, -26.0),
    ("铁路、船舶、航空航天和其他运输设备制造业", "中游制造与装备", 15591.3, 11.7, 1221.0, 9.1),
    ("电气机械和器材制造业", "中游制造与装备", 103239.6, 11.4, 4543.7, -8.0),
    ("计算机、通信和其他电子设备制造业", "电子通信硬件", 168467.3, 21.4, 11253.0, 100.9),
    ("仪器仪表制造业", "中游制造与装备", 9357.1, 7.5, 832.0, -1.3),
    ("其他制造业", "下游消费制造", 1706.3, 3.2, 89.7, -1.5),
    ("废弃资源综合利用业", "其他", 9834.8, 1.3, 226.3, 39.0),
    ("金属制品、机械和设备修理业", "其他", 2446.2, 10.9, 174.7, 4.7),
    ("电力、热力生产和供应业", "公用事业", 83363.3, 0.1, 5170.0, -18.4),
    ("燃气生产和供应业", "公用事业", 18995.9, 5.1, 762.9, 16.8),
    ("水的生产和供应业", "公用事业", 3856.1, -0.9, 367.1, -8.3),
]
df_sec = pd.DataFrame(sectors, columns=["sector", "group", "rev_26", "rev_yoy", "prof_26", "prof_yoy"])
df_sec["rev_25_imp"] = df_sec["rev_26"] / (1 + df_sec["rev_yoy"] / 100.0)
df_sec["prof_25_imp"] = np.where(df_sec["prof_yoy"].notna(), df_sec["prof_26"] / (1 + df_sec["prof_yoy"] / 100.0), np.nan)

tot_rev_26, tot_rev_yoy = 1184144.8, 6.7
tot_prof_26, tot_prof_yoy = 67373.6, 16.0
tot_rev_25_imp = tot_rev_26 / (1 + tot_rev_yoy / 100.0)
tot_prof_25_imp = tot_prof_26 / (1 + tot_prof_yoy / 100.0)
# Implied 2025 profit of fuel processing from residual:
sum_known_prof_25 = df_sec["prof_25_imp"].sum()
fuel_prof_25_resid = tot_prof_25_imp - sum_known_prof_25
print(f"Total 2026 Prof: {tot_prof_26:.1f}, Implied Comparable 2025 Total Prof: {tot_prof_25_imp:.1f}, Total Delta: {tot_prof_26 - tot_prof_25_imp:.1f}")
print(f"Sum known 2025 prof: {sum_known_prof_25:.1f}, Implied Fuel Processing 2025 (loss): {fuel_prof_25_resid:.1f}")
df_sec.loc[df_sec["sector"] == "石油、煤炭及其他燃料加工业", "prof_25_imp"] = fuel_prof_25_resid
df_sec["rev_delta"] = df_sec["rev_26"] - df_sec["rev_25_imp"]
df_sec["prof_delta"] = df_sec["prof_26"] - df_sec["prof_25_imp"]

grp = df_sec.groupby("group")[["rev_25_imp", "rev_26", "rev_delta", "prof_25_imp", "prof_26", "prof_delta"]].sum()
grp["rev_yoy_%"] = (grp["rev_26"] / grp["rev_25_imp"] - 1) * 100
grp["prof_yoy_%"] = (grp["prof_26"] / grp["prof_25_imp"] - 1) * 100
grp["margin_25_%"] = grp["prof_25_imp"] / grp["rev_25_imp"] * 100
grp["margin_26_%"] = grp["prof_26"] / grp["rev_26"] * 100
grp["prof_delta_share_%"] = grp["prof_delta"] / (tot_prof_26 - tot_prof_25_imp) * 100
grp["rev_delta_share_%"] = grp["rev_delta"] / (tot_rev_26 - tot_rev_25_imp) * 100
print(grp.round(2).to_string())

# Also check Energy/Non-ferrous/Chemicals + Electronics vs Everything Else
two_pillars = ["煤炭开采和洗选业", "石油和天然气开采业", "有色金属矿采选业",
               "石油、煤炭及其他燃料加工业", "化学原料和化学制品制造业", "化学纤维制造业",
               "有色金属冶炼和压延加工业", "计算机、通信和其他电子设备制造业"]
df_sec["is_pillar"] = df_sec["sector"].isin(two_pillars)
pil = df_sec.groupby("is_pillar")[["rev_25_imp", "rev_26", "rev_delta", "prof_25_imp", "prof_26", "prof_delta"]].sum()
pil["rev_yoy_%"] = (pil["rev_26"] / pil["rev_25_imp"] - 1) * 100
pil["prof_yoy_%"] = (pil["prof_26"] / pil["prof_25_imp"] - 1) * 100
pil["margin_25_%"] = pil["prof_25_imp"] / pil["rev_25_imp"] * 100
pil["margin_26_%"] = pil["prof_26"] / pil["rev_26"] * 100
pil["prof_delta_share_%"] = pil["prof_delta"] / (tot_prof_26 - tot_prof_25_imp) * 100
print("\n8 Shock-Beneficiary Sectors (Energy/Chem/NonFerrous + Electronics) vs Remaining 33 Sectors:")
print(pil.round(2).to_string())

print("\n=== 2. FOREIGN TRADE DECOMPOSITION ===")
df_usd_trade = pd.read_csv(os.path.join(REP, "补充-update.美元进出口.csv"))
print("补充-update.美元进出口.csv columns:", df_usd_trade.columns.tolist())
print(df_usd_trade.tail(15).to_string())

df_exp_idx = pd.read_csv(os.path.join(REP, "补充-gap2.出口指数.csv"))
print("\n补充-gap2.出口指数.csv tail:")
print(df_exp_idx.tail(15).to_string())

df_resale = pd.read_csv(os.path.join(REP, "补充-gap2.二手房网签.csv"))
print("\n补充-gap2.二手房网签.csv:")
print(df_resale.to_string())
