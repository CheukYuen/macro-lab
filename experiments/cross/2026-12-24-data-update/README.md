# 数据更新：2026-12-16 存档 → 2026-12-24

**问题**：把宏观数据、行情和重大事件从 12-16 存档更新到 12-24，供正式报告使用。

**结论**：226 条序列中 106 条已更新，107 条没有新发布，11 条因 Wind 积分用尽未更新，2 条已停更。1362 个重叠期中没有发现影响使用的差异。美股、原油等海外行情最新为 12-23，美债为 12-22。

| 文件 | 内容 |
|---|---|
| [数据更新报告](reports/数据更新报告.md) | 对照、核对、缺口、待确认的登记 |
| [重大事件表](reports/重大事件表-20261217至1224.md) | 12-17 至 12-24，以及旧表中状态已变的行 |
| [盘点](reports/盘点.csv) | 226 条逐条状态 |
| [新增观测](reports/新增观测.csv) | 可并入 datapack 的增量 |
| [对照表](reports/对照表.csv) | 日、周频 12-15 与最新值 |
| [重叠核对](reports/重叠核对.csv)、[交叉核对](reports/交叉核对.csv) | 新旧比对、两来源比对 |
| [补充序列](reports/补充序列.csv) | datapack 之外的序列，如布伦特结算价和分合约价 |

| run | 来源 | 状态 |
|---|---|---|
| 20261224-choice | Choice | DONE_WITH_LIMITS |
| 20261224-public | 中债、财政部、央行、中证、交易所、货币网、FRED、统计局、新浪等 | DONE_WITH_LIMITS |
| 20261224-hithink | 同花顺 | DONE |
| 20261224-wind | Wind | BLOCKED（积分不足） |
| 20261224-datapack | 旧数据包并入新增观测，`uv run python merge.py` 可重跑 | DONE_WITH_LIMITS |
| 20261224-build | 合并与核对，`uv run python build.py` 可重跑 | DONE_WITH_LIMITS |

**新版数据包**：[runs/20261224-datapack/datapack](runs/20261224-datapack/datapack/metadata.md)，截至 2026-12-24，结构与 `20261223-ledger` 的旧包相同。旧包供三模型实验复现，保留不改。

已在 `INDEX.md` 登记；代码登记在 [market-extra](../../../docs/data-ids/market-extra.md)。台账未改。
