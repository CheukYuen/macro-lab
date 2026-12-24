# 三模型对比 · 中国宏观分析

问题｜Carbon、Opus 5.6、Astra 6.3 拿到同样的数据和提示词，哪家写得有洞察、推得深、读得顺？设计见[下轮实验准备](../../../docs/下轮实验准备-三模型对比.md)。信息截止 2026-12-16。

**状态：三篇已写完、核数、隐名，等用户评判。先读[总报告](reports/总报告-台账.md)。**

## 产出

| 内容 | 文件 |
| --- | --- |
| 总报告 | [总报告](reports/总报告-台账.md) |
| 三篇隐名稿 | [甲](reports/中国宏观分析-202612-甲-台账.md) · [乙](reports/中国宏观分析-202612-乙-台账.md) · [丙](reports/中国宏观分析-202612-丙-台账.md) |
| 提示词全文 | [prompt-final](runs/20261224-prompt/prompt-final.md) |
| 宏观面板 | [面板](reports/宏观面板-台账.md) · [明细](reports/宏观面板-台账.csv) |
| 资产定价表 | [定价表](reports/资产定价表-台账.md) · [明细](reports/资产定价表-台账.csv) |
| 长期风险收益表 | [风险收益表](reports/长期风险收益表-台账.md) · [明细](reports/长期风险收益表-台账.csv) |
| 重大事件表 | [事件表](reports/重大事件表-公开来源.md) |
| 到期评分用 | [评分界线](reports/评分界线-台账.csv)，不放进提示词，模型看到会影响下结论 |

`runs/20261224-models/评判前勿看/` 放对应关系、原稿、日志、核数与修改对照。**初评之前不要打开，也不要在别处写出哪篇是谁写的。**

## 版本

| 运行 | 内容 | 状态 |
| --- | --- | --- |
| [20261224-ledger](runs/20261224-ledger/run_manifest.json) | 资产定价表、评分界线 | DONE_WITH_LIMITS |
| [20261224-ledger-2](runs/20261224-ledger-2/run_manifest.json) | 长期风险收益表 | DONE_WITH_LIMITS |
| [20261224-ledger-3](runs/20261224-ledger-3/run_manifest.json) | 宏观面板 | DONE_WITH_LIMITS |
| [20261224-discuss](runs/20261224-discuss/run_manifest.json) | 各任务与 Codex、Gemini 的讨论 | DONE |
| [20261224-prompt](runs/20261224-prompt/run_manifest.json) | 提示词与开跑脚本 | DONE |
| [20261224-models](runs/20261224-models/run_manifest.json) | 三家运行、核数、隐名 | DONE_WITH_LIMITS |

## 复现

三个数据运行各有 `build.py` 和 `check.py`。`check.py` 直接读来源 CSV 另算一遍，对不上就报错。以宏观面板为例：

```sh
uv run python experiments/cn/2026-12-24-three-model/runs/20261224-ledger-3/build.py
```

```sh
uv run python experiments/cn/2026-12-24-three-model/runs/20261224-ledger-3/check.py
```
