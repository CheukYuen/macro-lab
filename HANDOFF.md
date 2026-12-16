# macro-lab 接续

开始：2026-10-15。由 invest-lab 的 Claude Code 会话迁入建立。新会话先读本文件，再按需读 `docs/imports/README.md`。

## 用户已定（2026-10-15）

1. **迁入材料**：
   - landing-zone 萃取；
   - 两份设计稿：Claude 草稿，以及 Codex 详细设计及其运行记录；
   - 旧 macro 目录的多模型回答；
   - 数据 skill 副本。
2. **原件处理**：
   - invest-lab 中未提交的两份设计稿及运行记录已搬走，原件已从 invest-lab 删除；
   - 已提交的 landing-zone 萃取和数据 skill 只复制，invest-lab 原件保留；
   - 旧 macro 仓库原件保留。
3. **定位**：独立实验室，成熟后再接回 invest-lab。原始资料仍存 invest-sources，按资料 ID 引用。
4. **推进方式**：中国、美国、全球三条线分开，中国先；一步步讨论，逐项确认。

## 用户已定（2026-10-16）：实验与报告的组织

- 实验形态不固定，中国、美国、全球都有，所以按实验组织目录：`experiments/<区域>/<实验>/`，报告和运行记录都放在实验目录下。规则见 AGENTS.md 的「实验与报告」。
- 公共代码放 `src/macrolab/`，每次运行只写很薄的入口脚本；ID 只从 `docs/data-ids/*.csv` 取。
- Git 收录小体量的 raw 数据；渲染图和缓存不入库。
- 同一问题用不同数据源各跑的版本并存，不指定正式版。
- 原顶层的 `runs/`、`reports/` 已迁入 `experiments/cn/2026-10-macro-report/`。

## 迁移记录

- 1670 个文件的 SHA-256 与来源逐一核对一致。
- 已提交的来源从 Git HEAD 导出：invest-lab `6534672`，旧 macro 仓库 `6a83f61`。
- 未迁入：`.agents/skills/*/scripts/update-state.json`，这是 invest-lab 的忽略文件，内含本机路径。
- invest-lab 原件的删除时间为 2026-10-15。删除前已打包备份到当时会话的 scratchpad（临时目录，会被清理）；macro-lab 是这些文件现在唯一的长期副本。
- Git：2026-10-15 首次提交，包含全部迁入材料与骨架。

## 讨论方式（沿用用户在 invest-lab 的习惯）

- 逐项确认。每项先用一句话说明"在选什么"，再给建议和影响；选择题之前先讲整体框架和本项所处的位置。
- 概念先讲人话，配具体数字，再给行业标准英文术语，不自创叫法。
- 规则写给模型作判断依据，不做程序阈值决策树。经验关系未经本项目验证前，一律标为假设。
- 先跑出真实产出，再根据真实失败补规则，不预先扩张前置条件。
- 一个阶段交付后，追加工作开新会话，从本文件接续。

## 进展记录（2026-10-22）：宏观指标体系评估与重构初稿

- 已对 `docs/imports/landing-zone-macro/01-宏观指标体系.md` 做系统评估（实测停更/空值、名实不符、统计断点、中国宏观机制漏项、时点与变换缺陷），并面向「判断经济周期 + 大类资产配置」整理了六模块重构初稿，写入 **`docs/cn-macro-indicators.md`**。
- 下一步由用户结合 Codex + Claude 对 `docs/cn-macro-indicators.md`（见文末第 6 节，目前剩 5 个焦点问题）做交叉审阅与完善。

## 用户已定（2026-12-15）：中国线研究范围

- 核心指标体系及当前数据建设不纳入机构一致预期。取消预测序列检索、发布前预测快照和预期差计算，也无需构造替代预测。
- 保留实际公布值的首发时间、初值与修订记录，用于历史回测。市场估值、风险溢价和调查指标中的企业经营预期仍按各自口径处理。
- [数据源复测](experiments/cross/2026-12-15-source-check/README.md) 中的预测查询仅保留作历史记录。

## 下一步：中国线第一次讨论

候选议程，顺序由用户在第一次讨论时定：

1. **用途与边界**：中国线要回答哪些问题。例如未来 5–10 年人民币现金、国债、A 股大概能赚多少；中国现在处在什么阶段；给 invest-lab 估值链路提供哪些中国宏观输入。
2. **中国宏观的核心机制**：增长、价格（通缩或再通胀）、信用与地方财政、地产、外需与汇率、政策反应。
3. **指标取舍**：以 `docs/cn-macro-indicators.md` 初稿为底本，与三份候选材料逐项对照，再结合五个模型回答中的观点：
   - landing-zone 约 30 项（`docs/imports/landing-zone-macro/01-宏观指标体系.md`）；
   - Claude 草稿中国部分（`claude-macro-framework-20261014/indicators.csv` 中 region=CN 的行）；
   - Codex 01 号的中国部分。
4. **资产与基准**：人民币现金、利率债、信用债、A 股（宽基与风格）、港股、黄金、商品。
5. **数据时点与断点**：首发值怎么保存；1–2 月合并发布；M1 口径扩容；CPI 与 PPI 换基期等。
6. **第一个实验**，候选如下：
   - 检验中国国债的起始收益率对未来 5 年回报的解释力；
   - 回测沪深300 的分块收益假设；
   - 对照中国活动综合指数与官方 GDP。

## 待定

- invest-sources 的写入规则：沿用 invest-lab 的资料清单与单一写入规则（D-抄录写入、D-判断裁定），还是 macro-lab 另设。
- 宿主与角色：是否沿用 invest-lab 的 `.codex` 结构（Codex 子会话）；本仓库暂无 `.codex/`。
- 给 invest-lab 的交接口径：等结论成熟后再定。
- 两份设计稿：不作为基线，讨论时逐条对照引用。

## 2026-12-15 公共数据接口与 GitHub 同步

- 用户确认将 [a-stock-data](https://github.com/simonlin1212/a-stock-data) 作为接口技术参考，逐步接入实测通过的功能。上游以 Git 子模块保存在 `references/a-stock-data`，跟踪 main。新克隆后执行 `git submodule update --init references/a-stock-data`。
- GitHub Dependabot 配置为每周一北京时间 09:00 检查子模块更新。更新通过 PR 审阅。接收上游版本后，按变更复测对应接口，再调整本地模块。上游代码不自动执行。既有实验保留原始版本记录。
- 首批接入[统计局月度接口](docs/data-ids/a-stock-data.md)，用 `uv run python -m unittest discover -s tests` 回放 8 组请求。其余接口见[补充实验](experiments/cross/2026-12-15-source-check/reports/能力验证-a-stock-data.md)。

## 2026-12-16 中国线数据补充

- 已并行取得[统计局、央行、财政部及市场数据](experiments/cross/2026-12-15-source-check/README.md)，各报告链接到 CSV、原始回执和核验限制。判断数据可用性时先查本次实测，10 月初稿中的待补项仅反映当时状态。
- 区分央行信贷余额与 Wind 新增贷款流量、政府债净融资与财政部发行额、中证 AA+ 与中债 AAA。未确定信用或财政脉冲公式，未建立全历史首发库。

## 2026-12-16 用户确认政策利率分段

截至 2026-10-30 使用 DR007 减 7 天逆回购利率。自 11-02 起使用 DR001 减隔夜逆回购利率，保留 DR007 观察跨期资金。切换不记为降息，不续填原序列。[日度核验](experiments/cross/2026-12-15-source-check/reports/政策利率-overnight.md)包含 32 个切换后配对日。

## 2026-12-16 国内黄金与第二轮追补

用户指定国内黄金改用上期所黄金主力连续。采用新浪 AU0 未复权收盘价，保留 Au99.99 旧样本作现货对照。换月价格跳变不能当作持仓收益。[本轮结果](experiments/cross/2026-12-15-source-check/README.md)另含财政部 2 年曲线、中证同源信用利差、中央债、70 城房价与 43 期投资发布。央行 34 个操作日与 Wind 对应固定利率一致。

## 2026-12-16 同花顺市场数据接入

本机已安装 CLI 0.2.9、Codex 用户级 Skill 和独立 Python 3.12 SDK。项目 `.env` 的 `HITHINK_FINANCE_API_KEY` 已通过标的检索，CLI 和 SDK 均已查到 600519.SH 行情。[同花顺补测](experiments/cross/2026-12-15-source-check/reports/补充-hithink.md)已取沪铜主连 2898 日、沪金及四个指数各 715 日。沪铜缺 2026-12-11，黄金与新浪有 97 日不同。全 A 成交额不能填换手率，宏观历史接口未找到。后续 Agent 参见 [AGENTS.md 中的调用示例](AGENTS.md#同花顺-financial-api)。

同花顺官方提供[接口索引](https://fuyao.aicubes.cn/llms.txt)和[完整文档](https://fuyao.aicubes.cn/llms-full.txt)，可按需查阅。

## 2026-12-16 项目数据目录

先读[本轮收获与引用、更新方法](experiments/cross/2026-12-15-source-check/reports/阶段记录-20261216.md)。长期指标与主备来源尚未确定，暂缓统一接口和自动更新。当前目录记录已取得的样本。

查看数据家底先打开[数据总览](experiments/cross/2026-12-15-source-check/reports/数据总览.html)。页面由[详细台账](experiments/cross/2026-12-15-source-check/reports/数据台账.csv)离线生成。默认全部指标按分类折叠，优先显示实取跨度最长的来源，区分仅 Wind、部分日期仅 Wind 和其他来源可覆盖。新增数据按[目录生成说明](experiments/cross/2026-12-15-source-check/README.md)更新并核验，保留历史运行。
