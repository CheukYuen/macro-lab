# 宏观数据源复测与缺口补充

## 2026-12-16 并行补充

| 结果与数据下载 | 范围 |
|---|---|
| [国家统计局](reports/补充-nbs.md) | GDP、PMI、利润、居民收入、产能、设备投资及 70 城房价 |
| [人民银行](reports/补充-pboc.md) | 社融、政府债净融资及信贷余额 83 个月 |
| [财政部](reports/补充-fiscal.md) | 预算与基金收支、土地收入、地方债发行 |
| [Wind、中债、中证和 FRED](reports/补充-market.md) | 新增贷款、利率、汇率、海外、商品、股债回报与估值 |
| [政策利率切换与 DR001](reports/政策利率-overnight.md) | 2026-11-02 起隔夜利率配对，保留此前 7 天期数据 |
| [央行逐日公告](reports/追补-omo.md) | 核对 34 个日期的固定利率，12 月 16 日单列 |
| [70 城二手住宅](reports/追补-housing.md) | 71 期城市明细和涨平跌分布 |
| [中央国债](reports/追补-central.md) | 2026 年实际招标与特别债进度、2024–2025 年度发行和还本 |
| [黄金主连、债券及投资发布](reports/追补-gap.md) | [AU0 日线](reports/追补-gap.黄金主连.csv)、[2 年国债](reports/追补-gap.国债.csv)、[中证信用](reports/追补-gap.中证信用.csv)、[投资口径](reports/追补-gap.投资发布.csv)及指数估值 |
| [同花顺金融数据 API](reports/补充-hithink.md) | 沪铜、沪金主连及四个指数，含沪深京全 A 成交额 |

尚缺全市场精确换手率、指数前瞻 PE、2026 年中央国债全口径净融资、2021 年 12 月中旬以前的 DR001 及跨指标历史版次。2026 年基建新口径独立保留，不推算旧口径。中证信用序列与中债分开使用。

## 2026-12-15 首轮复测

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
