# 2026-12-15 宏观数据源复测

复测 [10 月报告](../../cn/2026-10-macro-report/README.md) 的取数缺口，另测 Choice 已登记的全部序列。状态为 DONE_WITH_LIMITS。验证当前查询可用性，未做持续可用性、全历史或首发版本验收。

| 来源与结果 | 运行记录 | 用途及边界 |
|---|---|---|
| [Choice](reports/能力验证-choice.md) | [38 项](runs/20261215-choice/run_manifest.json) | 28 项有更新，8 项无数据，2 项停更 |
| [Wind](reports/能力验证-wind.md) | [6 次](runs/20261215-wind/run_manifest.json) | DR007、制造业投资、布油可取 |
| [中债和财政部](reports/能力验证-chinabond.md) | [2 页](runs/20261215-chinabond/run_manifest.json) | 国债曲线可补，2 年期仅验证当日 |
| [FRED](reports/能力验证-fred.md) | [6 条](runs/20261215-fred/run_manifest.json) | 美国数据可取，布油为现货 |
| [a-stock-data 补充](reports/能力验证-a-stock-data.md) | [31 份响应](runs/20261215-a-stock-data/run_manifest.json) | 月度 14 条序列、日度 11 个交易日，含 3 年 AAA 中短票利差 |

当前仍需解决不含电力基建序列、AA 企业债 3 年期及实际公布值的历史首发版本。Choice 美国指标 ID 未新增，本次用 FRED 验证替代渠道。

按 2026-12-15 确认的研究范围，历史运行中的机构预测查询仅供追溯。后续复测跳过 Wind 的 forecast、pmi 两项，无需补采预测快照。

原始响应在各 run 的 raw 下。复测请另建日期目录，避免覆盖快照。使用 uv run python 执行对应 run.py，中债另执行 mof.py。Wind 使用自然语言查询，结果可能因检索排序变化，须复核名称、频率与单位。历史清单由本目录的 archive.py 离线生成。
