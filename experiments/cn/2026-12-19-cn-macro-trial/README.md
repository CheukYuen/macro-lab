# 中国宏观分析试写 · 第 1 期

- 问题：按 [v0.3 框架](../../../docs/中国宏观指标体系与大类资产建模.md)，只用台账已有数据，能否写出一期完整的中国经济周期判断？哪些模块因数据缺口写不实？
- 信息截止：2026-12-16，数据为[台账](../../cross/2026-12-15-source-check/reports/数据台账.csv)提交 `092b9d6` 的存档版本，未新取数。
- 状态：DONE_WITH_LIMITS。局限见 [run_manifest.json](runs/20261219-ledger/run_manifest.json)。

## 结论

增长仍为正但动能放缓，覆盖面偏窄。工业品同比涨幅仍高，但近期价格动能转弱，归因于成本推动尚待核实。本期保留四项分歧：资金平稳而信用偏弱，地产弱而财政融资先行，生产先于订单、利润与投资背离，出口同比高而出口订单收缩。详见[报告](reports/中国宏观分析试写-202612-台账.md)第 1 节。

## 试写暴露的缺口（供下期补数参考）

| 影响的判断 | 缺口 |
| --- | --- |
| 价格归因与内外成本传导 | 进口单价与数量、工业购进价格、行业价格广度 |
| 库存阶段、盈利质量 | 实际存货、营业收入、利润率、周转天数 |
| 外需 | 美欧终端销售与进口、出口量价拆分；韩国出口 100.3% 的口径 |
| 全球金融 | FOMC 目标区间记录、海外高收益与中资美元债利差 |
| 汇率与跨境资金 | 结售汇、涉外收付；离岸人民币 2026-10-15 之后数据 |
| 财政对冲 | 2026-11 财政收支、项目实物量 |
| 事件 | 尚无事件登记 |

## 版本

| 版本 | 报告 | 运行 | 数据源 | 说明 |
| --- | --- | --- | --- | --- |
| ledger | [md](reports/中国宏观分析试写-202612-台账.md) · [html 展示页](reports/中国宏观分析试写-202612-台账.html) | [runs/20261219-ledger](runs/20261219-ledger/run_manifest.json) | 台账证据文件离线抽取 | 多模型分工，见下 |

## 分工与复现

| 步骤 | 执行 | 文件 |
| --- | --- | --- |
| 国内 56 行抽取 | Codex Astra | `extract_macro.py` → `panel_macro.csv`、`derived_macro.csv`、`check_macro.txt` |
| 市场与海外 26 行抽取 | Gemini agy | `extract_market.py` → `panel_market_*.csv`、`derived_market.csv`、`check_market.txt` |
| 起草 | Astra：第 2、3.1、3.2 节；agy：第 3.3–5 节；Claude：第 1、6–8 节 | `drafts/` |
| 交叉复核 | Astra 审数据，agy 审方法 | `drafts/review-*.md` |
| 合稿 | Claude | `assemble_report.py` 按复核意见逐条替换 |

在仓库根目录依次运行：

```sh
uv run python experiments/cn/2026-12-19-cn-macro-trial/runs/20261219-ledger/extract_macro.py
uv run python experiments/cn/2026-12-19-cn-macro-trial/runs/20261219-ledger/extract_market.py
uv run python experiments/cn/2026-12-19-cn-macro-trial/runs/20261219-ledger/assemble_report.py
uv run python experiments/cn/2026-12-19-cn-macro-trial/runs/20261219-ledger/build_html.py
uv run python experiments/cn/2026-12-19-cn-macro-trial/runs/20261219-ledger/write_manifest.py
```

两个抽取脚本已复跑一次，输出逐字节一致。
