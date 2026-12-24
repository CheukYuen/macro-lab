按重要性排序（区分已核实与推断）：

**1. [Q1·必改] 活仓库直跑造成三重污染**
- 问题：全库开放同时击穿 12-16 截止日、剧透上轮答案与评分界线，并暴露对比。
- 依据（已核实）：[draft-v1.md](file:///Users/leon/Stock/macro-lab/experiments/cn/2026-12-24-three-model/runs/20261224-prompt/draft-v1.md#L60) 放开全库；库含超期文件（[v0.6 §8.1](file:///Users/leon/Stock/macro-lab/docs/中国宏观分析框架-v0.6.md#L189-L197) 12-17/20/21 事件、[邢自强 12-21](file:///Users/leon/Stock/macro-lab/docs/imports/bilibili-xingziqiang-20261221/IMPORT.md) 大摩预测、[刘元春 12-19](file:///Users/leon/Stock/macro-lab/docs/imports/wechat-liuyuanchun-20261219/IMPORT.md)）、上轮 5 稿、[问题台账](file:///Users/leon/Stock/macro-lab/experiments/cn/2026-12-19-cn-macro-trial/reports/盲测问题记录-v0.5-台账.md)、[candidates.md](file:///Users/leon/Stock/macro-lab/experiments/cn/2026-12-19-cn-macro-trial/runs/20261222-ledger-opus/candidates.md)、[下轮准备](file:///Users/leon/Stock/macro-lab/docs/下轮实验准备-三模型对比.md) 及 [README.md](file:///Users/leon/Stock/macro-lab/experiments/cn/2026-12-24-three-model/README.md#L13) 禁模型见的 [评分界线](file:///Users/leon/Stock/macro-lab/experiments/cn/2026-12-24-three-model/reports/评分界线-台账.csv)。推断：谁翻旧稿谁占便宜。
- 改法：向用户明示后用同一只读干净快照跑三者：只留 `datapack/`、`2026-12-15-source-check/reports/` 及删 §8.1、准备稿、12-19/21 导入的 `docs/`；移除 `.env`、`.agents/skills`、`.claude`、`AGENTS.md`、旧报告与 `2026-12-24-three-model/`。

**2. [Q1·必改] 联网/沙箱/权限失衡且写仓外报错**
- 问题：三家出网与写仓外权限不对等，12-24 联网带入不可查的后视偏见。
- 依据（已核实）：`agy --help`、[agy-exec.md](file:///Users/leon/Stock/macro-lab/docs/agy-exec.md#L20-L21) 与 `codex exec --help` 均需 `--add-dir` 写仓外；[run_manifest.json](file:///Users/leon/Stock/macro-lab/experiments/cn/2026-12-19-cn-macro-trial/runs/20261223-ledger/run_manifest.json#L65) 与 [opus-exec.md](file:///Users/leon/Stock/macro-lab/docs/opus-exec.md) 证实 `claude -p` 缺显式权限与 `--strict-mcp-config --disable-slash-commands --no-session-persistence` 会拒工具或载 MCP；Opus 持 `WebFetch` 且 `Bash` 无沙箱，Carbon 沙箱断网且不开原页（[补充-gap2.md](file:///Users/leon/Stock/macro-lab/experiments/cross/2026-12-15-source-check/reports/补充-gap2.md#L42)）；[agy-exec.md](file:///Users/leon/Stock/macro-lab/docs/agy-exec.md#L16) 仅列 `carbon-high`（`--effort max` 能否生效不确定）。推断：Astra 沙箱终端无网，`AGENTS.md` 不被 `claude` 读。
- 改法：**三者全关网离线**（Block 4 含 28 条核验事件）；补 `--add-dir <独立outdir>`、禁 MCP/斜杠命令与 Opus 权限；补填 [draft-v1.md](file:///Users/leon/Stock/macro-lab/experiments/cn/2026-12-24-three-model/runs/20261224-prompt/draft-v1.md#L66-L68) `Output: TBD`；记明 Carbon 上限 `high`。

**3. [Q2] 选单次含 `candidates.md`，不做跨模型互评**
- 问题：互评会把三家洞察混成合著，失去横评意义，也违背一次完成要求。
- 依据（已核实）：[下轮准备](file:///Users/leon/Stock/macro-lab/docs/下轮实验准备-三模型对比.md) 旨在独立横评；[candidates.md](file:///Users/leon/Stock/macro-lab/experiments/cn/2026-12-19-cn-macro-trial/runs/20261222-ledger-opus/candidates.md) 已证单模型自检有效。
- 改法：同次先存 `candidates.md` 再写 `report.md`，仅交 `report.md` 盲评；互评留待胜者定型后再用。

**4. [Q4] 核数漏“数对理断”，补 3 项最小硬检**
- 问题：数字零错仍可自相矛盾、违规用数或假精确。
- 依据（已核实）：[数字核对](file:///Users/leon/Stock/macro-lab/experiments/cn/2026-12-19-cn-macro-trial/runs/20261223-ledger/数字核对结果-甲乙.md) 甲 118 项仅 2 错、乙 138 项 0 错，但 [问题台账](file:///Users/leon/Stock/macro-lab/experiments/cn/2026-12-19-cn-macro-trial/reports/盲测问题记录-v0.5-台账.md) §2–3 查出首尾矛盾（乙被动利差）、忽视高估值、偷改铜回报、漏看 [draft-v1.md](file:///Users/leon/Stock/macro-lab/experiments/cn/2026-12-24-three-model/runs/20261224-prompt/draft-v1.md#L427-L428) 沪深300 PE 偏差与红利/科创待核警示。
- 改法：增 3 项附表检查（不改正文）：①10 项基准及禁令（机构预测、手填加权、待核估值断贵贱）；②首页—正文—反证—结论自洽；③单关键假设微调是否翻结论。

**5. [Q3] 超期违规分级处理，禁静默删句**
- 问题：删句会掩盖结论已受未来信息污染。
- 依据（推断）：12-17 后关税/芯片法案可暗定方向，删字面无法复原无污染推演。
- 改法：快照+离线应归零；若仍查出，边角佐证留原句标 `[超期违规]` 供扣分；支撑核心论点或资产方向者直接判废、堵漏重跑。

**6. [Q5] 去敏清“外壳指纹”，不动文风**
- 问题：只删模型名仍会借路径、脚手架与页眉泄密。
- 依据（已核实+推断）：已核实首轮四稿在标题（[数字核对](file:///Users/leon/Stock/macro-lab/experiments/cn/2026-12-19-cn-macro-trial/runs/20261223-ledger/数字核对结果-甲乙.md)）、台账行号、`〔C1〕` 编号与脚本链接上特征显著；推断还留绝对路径、12-24 时间戳、URL 参数与 CLI 引用语法差异。
- 改法：统一首行与截止日，删 YAML 头、时间戳、免责尾注、本地路径、脚本名与 URL 参数，来源统一“机构+日期”，`candidates.md` 封存；不改句式用词。
