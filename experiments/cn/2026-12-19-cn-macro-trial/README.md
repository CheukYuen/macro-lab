# 中国宏观分析试写 · 第 1 期

- v0.3 问题｜按 [v0.3 框架](../../../docs/中国宏观指标体系与大类资产建模.md)，只用台账已有数据，能否写出一期完整的中国经济周期判断？哪些模块因数据缺口写不实？
- 信息截止：2026-12-16，数据为[台账](../../cross/2026-12-15-source-check/reports/数据台账.csv)提交 `092b9d6` 的存档版本，未新取数。
- v0.4-astra 问题｜使用第一期完全相同的 82 条序列，能否把宏观分歧转为投资选择、价格条件与到期可验证的预测？
- 两版均为 DONE_WITH_LIMITS，数据限制与产物哈希见[原版清单](runs/20261219-ledger/run_manifest.json)与[新版清单](runs/20261220-ledger-astra/run_manifest.json)。

## 复写结论 · 2026-12-20

[同口径比较](reports/第1期版本对比-v0.3与v0.4-astra-台账.md) · [v0.4-astra 框架](../../../docs/中国宏观指标体系与大类资产建模-v0.4-astra.md)

9–10 月地方新增专项债与再融资债的同比发行变化，方向都与前十个月累计变化相反。新版优先检验项目落地能否领先于居民支出，分别测算长短国债、滚动现金和信用利差的持平条件。缺真实工具、股票估值和匹配的总回报，本期只给条件偏好，不能验证投资绩效。

## v0.4-opus 独立试写 · 2026-12-22

问题｜不看任何旧框架和旧结论，只凭同一份存档，能否找到一个不显然、可计算、会改变资产选择的判断？

[报告](reports/中国宏观分析试写-202612-v0.4-opus-台账.md)的判断：沪深300 从 6 月底到 12 月 15 日跌 19.8%，市盈率只降 8.7%。原因可能是指数点位与市盈率对应的篮子不同。剔除失真后，利润大致持平，估值约降两成。沪深300 相对综合债超配，把握偏低；中证红利相对沪深300 低配，把握不高。

- 作者是全新上下文的子代理，没有拿到 v0.4-opus 框架稿，所以本期不能用来验证那份框架。
- 使用的序列比前两版多，加入了股票估值、全收益和红利，不是同一面板的比较。
- 初稿结论相反，因度量失真退回重做。过程与限制见[运行清单](runs/20261222-ledger-opus/run_manifest.json)，落选题目见[候选清单](runs/20261222-ledger-opus/candidates.md)。

复现：`uv run --with pandas --with numpy python experiments/cn/2026-12-19-cn-macro-trial/runs/20261222-ledger-opus/run.py`

## v0.5 盲测评判 · 2026-12-23

用户评判：甲、乙两份质量都很低，没有洞察。甲是 v0.5，乙是简单版。主要原因是任务只要求写全，没有要求先找出常见说法解释不了的现象，也没有挑选论点这一步。详见[问题记录](reports/盲测问题记录-v0.5-台账.md)。下一轮用 [v0.6](../../../docs/中国宏观分析框架-v0.6.md)，这些问题还没有改进去。

## 原版结论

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
| v0.4-astra | [md](reports/中国宏观分析试写-202612-v0.4-astra-台账.md) · [离线阅读与试算](reports/中国宏观分析试写-202612-v0.4-astra-台账.html) · [版本对比](reports/第1期版本对比-v0.3与v0.4-astra-台账.md) | [runs/20261220-ledger-astra](runs/20261220-ledger-astra/run_manifest.json) | 原 82 条序列，无新增行情 | DONE_WITH_LIMITS，含主观概率与压力测试 |
| v0.4-opus | [md](reports/中国宏观分析试写-202612-v0.4-opus-台账.md) | [runs/20261222-ledger-opus](runs/20261222-ledger-opus/run_manifest.json) | 同一存档，另用估值与全收益序列 | DONE_WITH_LIMITS，独立选题，含相对评级与可结算预测 |
| 20261223-blind | [盲测甲](reports/中国宏观分析试写-202612-盲测甲-台账.md) · [盲测乙](reports/中国宏观分析试写-202612-盲测乙-台账.md) | [runs/20261223-ledger](runs/20261223-ledger/run_manifest.json) | 226 条台账标准化数据包（含 12-23 补采行情）+ 截止日前公开信息 | DONE_WITH_LIMITS，同模型同强度双版隐名评判（[数字核对](runs/20261223-ledger/数字核对结果-甲乙.md) · [缺口清单](runs/20261223-ledger/数据缺口清单.md)；原稿、提示词与评审封存于 `评判前勿看/`） |

## v0.4-astra 复核与复现

在仓库根目录运行下方命令。使用 Python 3.12 和 Pandoc（本次 3.12.1）。入口会核验原版清单及登记文件哈希，只读三张已有面板，重算[衍生量与假设](runs/20261220-ledger-astra/evidence.csv)及[条件评分](runs/20261220-ledger-astra/scenarios.csv)，从人工撰写的两份 Markdown 重建 HTML，最后写入运行清单。原版文件不重跑、不改写。主观判断不由脚本生成。

```sh
uv run python experiments/cn/2026-12-19-cn-macro-trial/runs/20261220-ledger-astra/run.py
```

## 原版分工与复现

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
