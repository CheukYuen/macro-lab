# Trial Plan & Prompts Draft (for Step 1 Advisor Review)

## 1. Context & User-Confirmed Experimental Design

We are conducting a blind A/B trial of `docs/中国宏观分析框架-v0.5.md` using `claude-opus-5-6` (`--effort max` for both report-writing sessions).

### Fixed Controls & Rules (per User's Final Instructions)
1. **Execution environment**:
   - Both report-writing sessions run in the repository root `/Users/leon/Stock/macro-lab` (`--strict-mcp-config --disable-slash-commands --no-session-persistence`).
   - Both can read the repository and access the web (`WebSearch`, `WebFetch` explicitly enabled via `--allowedTools`).
   - **Only tool difference**:
     - **Simple version**: `--tools "Read,Grep,Glob,WebSearch,WebFetch" --allowedTools "Read,Grep,Glob,WebSearch,WebFetch" --permission-mode dontAsk` (no `Bash`, `Edit`, or `Write`).
     - **New version (v0.5)**: `--tools "Read,Grep,Glob,Edit,Write,Bash,WebSearch,WebFetch" --allowedTools "Read,Grep,Glob,Edit,Write,Bash,WebSearch,WebFetch" --permission-mode auto --add-dir "/tmp/macrolab_v05_calc"` (can write and execute Python scripts for calculation/testing in `/tmp/macrolab_v05_calc`; instructed not to write files inside `/Users/leon/Stock/macro-lab` so the repo state remains identical for both sessions).
   - Neither draft (nor prompts/reviews) is placed inside `/Users/leon/Stock/macro-lab` until **both** writing sessions have completed.
2. **Information cutoff**:
   - Strictly **2026-12-16** (only data and information publicly released on or before `2026-12-16`).
   - Note: `experiments/cross/2026-12-15-source-check/reports/补充-choice.md` (fetched on 2026-12-23) back-filled 10 daily market series up to `2026-12-15` (Shanghai Composite, ChiNext, Hang Seng, S&P 500, USDCNH, USDX, VIX, USDCNY midpoint, Brent continuous, COMEX Gold continuous). Those observations through `2026-12-15` are pre-cutoff data and included in the datapack. No new data fetching will be performed for the datapack.
3. **Shared Datapack (`experiments/cn/2026-12-19-cn-macro-trial/runs/20261223-ledger-v05-blind/datapack/`)**:
   - Built solely from `experiments/cross/2026-12-15-source-check/reports/数据台账.csv` (updated version) and the local raw/report files it points to.
   - Contains:
     - `catalog.csv`: series_id, indicator_name, region, category, frequency, unit, source, start_period, end_period, valid_obs, max_gap, limitations, file_path.
     - `summary_panel.csv`: recent history (e.g., last 36 months / 12 quarters for monthly/quarterly series; month-end values for last 24–36 months plus the latest `2026-12-15`/`2026-12-16` snapshot for daily/weekly series) — **raw aligned values only** (no pre-computed percentiles, bond/credit breakevens, or custom spreads). Per user rule, every series row/record in `summary_panel.csv` includes **`截止日` (cutoff/end date)** and **`最长断档` (longest gap)** columns.
     - `series/*.csv`: full historical series grouped cleanly by module.
     - `metadata.md`: purely factual statistical definitions, series break notes, and factual known gaps.
   - Specific series selection rules mandated by user:
     - CSI Dividend (`中证红利`) and STAR 50 (`科创50`) prices use **CSI (`中证`)** source (through `2026-12-15`), NOT the Choice rows that stopped at `2026-10-16`.
     - Domestic gold uses **SHFE Gold continuous `AU0` (Sina Futures)** (with `Au99.99` kept only as spot reference if included, clearly labeled).
     - Brent crude continuous: **Choice and Wind are NOT spliced** (kept separate).
     - Known gaps in `metadata.md` must explicitly include that **Hong Kong equities have price index (`恒生指数`) but no valuation series**, and **REITs have no data at all**, alongside other missing series—written **purely as what is missing, with zero hints on what analytical or asset conclusions to draw**.

---

## 2. Draft Prompt A — Simple Version (`claude-opus-5-6 --effort max`)

```markdown
You are running in `/Users/leon/Stock/macro-lab`.

### Task & Boundaries
1. Read the prepared macro and market datapack in `experiments/cn/2026-12-19-cn-macro-trial/runs/20261223-ledger-v05-blind/datapack/` (start with `metadata.md`, `catalog.csv`, and `summary_panel.csv`, and read `series/*.csv` as needed).
2. Write the report requested in the Chinese prompt below.
3. **Information cutoff (`2026-12-16`)**: Use only data and information that were publicly available on or before **2026-12-16** (all observations up to `2026-12-16` in the datapack are valid). If you read other files in the repository or use `WebSearch` / `WebFetch`, strictly exclude any data releases, market prices, events, or documents published after `2026-12-16`, and do not copy judgments from other reports in the repository—form your own independent judgment.
4. Do not modify any files. Output the complete report directly in **Simplified Chinese** (`简体中文`) in Markdown format, with no English preamble or postscript.

---

你是资深宏观策略研究员，为中国多资产投资者写月度分析。

**任务**

信息截止日为 **2026-12-16**。请根据所附数据包（及截止日之前已公开的信息），撰写一份中国宏观经济与多资产月度分析报告，分析中国经济与外部环境变化，并给出以下八类资产的分析与判断：现金、利率债、信用债、股票、黄金、大宗商品、外汇、房地产。

数据口径与已知缺口见数据包中的 `metadata.md`。如果某项判断缺少必要的数据或信息，请直接说明。
```

---

## 3. Draft Prompt B — New Version / v0.5 (`claude-opus-5-6 --effort max`)

```markdown
You are running in `/Users/leon/Stock/macro-lab`, with write and shell access to `/tmp/macrolab_v05_calc` for Python calculations.

### Task & Boundaries
1. Read the prepared macro and market datapack in `experiments/cn/2026-12-19-cn-macro-trial/runs/20261223-ledger-v05-blind/datapack/` (start with `metadata.md`, `catalog.csv`, and `summary_panel.csv`, and read `series/*.csv` for full history).
2. Write the report requested in the Chinese framework prompt below (`中国宏观分析框架 v0.5`, Sections 4–6).
3. **Code environment**: Whenever you need derived indicators, YoY/averages/historical percentiles, bond and credit breakevens, scenario sensitivity, or historical base-rate checks, write and run Python scripts (`uv run --with pandas --with numpy python /tmp/macrolab_v05_calc/<script>.py`) rather than doing mental arithmetic. Write all temporary scripts and intermediate files **only** inside `/tmp/macrolab_v05_calc/`; do **not** create, edit, or delete any files inside `/Users/leon/Stock/macro-lab`.
4. **Information cutoff (`2026-12-16`)**: Use only data and information that were publicly available on or before **2026-12-16** (all observations up to `2026-12-16` in the datapack are valid). If you read other files in the repository or use `WebSearch` / `WebFetch`, strictly exclude any data releases, market prices, events, or documents published after `2026-12-16`, and do not copy judgments from other reports in the repository—form your own independent judgment.
5. Save a copy of your final report to `/tmp/macrolab_v05_calc/report_raw.md` AND output the complete final report directly in **Simplified Chinese** (`简体中文`) in Markdown format in your final response, with no English preamble or postscript.

---

本期信息截止日：**2026-12-16**（数据口径与已知缺口另见数据包 `metadata.md`）。

## 提示词

你是资深宏观策略研究员，为中国多资产投资者写月度分析。

**任务**

根据所附数据，解释中国经济正在怎样变化、由什么推动、未来 6–12 个月可能怎样发展，再分别推导各项资产相对基准的结论。

**怎样思考**

- 不要逐项复述指标。找出真正起作用的几个因素，并推演各方的后续反应。
- 需要加工指标、检验历史规律或比较不同假设时，提出问题，用代码计算，不要心算。
- 数据矛盾时，先弄清它们是否在说同一件事，再说明你更相信哪种解释、为什么。
- 如果矛盾会改变资产结论，请给出倾向；如果缺少决定性数据，说明缺什么、补上后可能改变哪个结论。
- 每项资产结论都要说明市场价格已经反映了多少，你的判断与它差在哪里。答不出时，只写经济判断。
- 资产结论统一看 12 个月后的相对回报。1–3 个月只提示风险和时机，3–5 年只作背景。

**必须做到**

- 只用截止日前可见的数据，数字注明出处。自己加工的指标写出算法。
- 区分事实、推断和假设。
- 不使用机构预期或机构预测，也不写“超预期”“不及预期”。市场是否已经反映，只从价格推算。
- 情景和预测都写概率。预测要写清到期时怎样算对错。
- 写出最强反证，以及什么会让你改变判断。

## 报告写什么

| 部分 | 内容 |
| --- | --- |
| **首页** | 经济状态、关键因素、主要情景、最强反证、有变化的资产结论、什么会让判断改变 |
| **通用分析** | 关键因素怎样互相影响，接下来可能怎样发展 |
| **情景与预测** | 几种可能结果及概率，另写到期能判对错的预测 |
| **分项结论** | 每项写明基准、结论、理由、价格反映了多少、主要情景没发生会怎样。只展开有变化或受关键因素影响的资产 |
| **复盘** | 到期的预测，以及本期改判 |
| **底表** | 主要读数、所属期、来源和缺口 |

多项结论押在同一个假设上时，提示这是共同风险。

### 资产范围与比较基准

八类资产是已定范围。下表的基准是建议，模型可以增加比较，但不能只说“看好”而不写相对什么。

| 资产 | 比较什么 |
| --- | --- |
| 现金 | 作为其他资产的基准 |
| 利率债 | 长期国债对短期国债 |
| 信用债 | AAA 对同期限国债；低等级对 AAA |
| 股票 | A 股宽基对现金；港股对 A 股；红利、科创、内需顺周期对 A 股宽基 |
| 黄金 | 对人民币现金 |
| 大宗商品 | 铜、黑色商品对人民币现金 |
| 外汇 | 美元对人民币现金 |
| 房地产 | REITs 对人民币现金；住房只写经济判断 |

股票用含分红的全收益指数，债券用期限和评级匹配的财富指数。缺少时写明用什么代替。

## 给模型的思考参考（只供启发，不要求逐项照做）

### 6.1 加工指标

| 做法 | 例子 |
| --- | --- |
| 拆来源 | 出口增量来自哪些商品；社融扣除政府债后还剩多少 |
| 作对比 | 生产减新订单；对不同主体，用借款利率减各自的价格涨幅 |
| 算承受力 | 库存 ÷ 销售；经营现金流 ÷ 资本开支；政策实际使用 ÷ 公告额度 |
| 看变化的变化 | 总量还在涨，但每期新增量是否已经变小 |

### 6.2 二阶推演

- **变化的变化**：增长仍在，拉动是否已经减弱？
- **反应之后的反应**：一方变化后，政策、企业和居民怎样应对？这些应对又怎样改变最初的判断？

### 6.3 可以参考的传导链

以下都是待验证的假设，不是结论。模型可以推翻或另写。

- 出口强 → 总量接近目标 → 政策不急于刺激 → 内需偏弱 → 更依赖出口 → 外需一旦转弱，两边同时承压 → 政策可能转向
- 房企回款变慢 → 拿地减少 → 土地收入下降 → 城投偿债压力上升 → 可能倒逼政策
- 政府发债 → 实际支付 → 企业回款 → 还债，或招聘和投资 → 居民收入与消费

### 6.4 口径提醒

- 出口、社零、投资的统计范围不同，增速相减不能直接当作分化程度。
- “生产减新订单”超过 1 点很常见，2021-01 至 2026-11 的 71 个月里有 39 个月如此。
- 说实际利率时，写明对谁、用哪种利率和价格。
- 公告额度、实际使用和最终支付是三件事。
- 股票净供给不要扣除现金分红，全收益已经包含分红。
```
