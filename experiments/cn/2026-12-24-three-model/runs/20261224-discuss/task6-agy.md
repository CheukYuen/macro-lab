按重要性排序（标明**文件核验**/**检索核验**/**推断**，未改文件）：

**1. 指令引向旧稿与预置链+单边喂题，致三模型撞题并涉截止日污染（问2）**
- **证据（文件核验）**：[draft-v1.md](file:///Users/leon/Stock/macro-lab/experiments/cn/2026-12-24-three-model/runs/20261224-prompt/draft-v1.md#L60) 引向 `docs/`；而 [中国宏观分析框架-v0.6.md](file:///Users/leon/Stock/macro-lab/docs/中国宏观分析框架-v0.6.md#L139-L197) §6.3预置6条传导链、§8.1含12-17及12-20–21截止日后进展；[盲测问题记录-v0.5-台账.md](file:///Users/leon/Stock/macro-lab/experiments/cn/2026-12-19-cn-macro-trial/reports/盲测问题记录-v0.5-台账.md#L27-L33) 列4条苗头；[评分界线-台账.csv](file:///Users/leon/Stock/macro-lab/experiments/cn/2026-12-24-three-model/reports/评分界线-台账.csv) 在库内。块1表10/12与块4亦聚光“芯片量价+Nscale+DDR5现货”“特殊专项债1.23万亿”“华发独占信用事件”。**推断**：三模型易收敛同题。
- **改法**：保留开放库，改L60 `"The whole repository is open to you, including the framework notes in docs/. They are reference, not a template."` → `"The repository is open for raw data verification; do not borrow theses from prior reports or docs/ chains, do not read 评分界线-台账.csv, and ignore any post-2026-12-16 material in docs/ (v0.6 §8.1, docs/imports/)."`

**2. 指令仍促填空/对冲/自相矛盾，且漏已定规则（问1）**
- **证据（文件核验）**：L28穷举6类主体逼逐项打卡；L29 `"and how much it would lose"` 冲突L62禁拍脑袋填情景回报；L47 `"no view"` 过宽且缺置信度刻度；L64重复L54、L68仍 `TBD`；漏 [五类资产的代表与比较基准.md](file:///Users/leon/Stock/macro-lab/docs/五类资产的代表与比较基准.md) 与 [下轮实验准备-三模型对比.md](file:///Users/leon/Stock/macro-lab/docs/下轮实验准备-三模型对比.md) §2：信用债写利差方向与对现金一句、全输现金写“现金最好”、油铜缺换月与恒生缺估值标低把握、科创50单一赛道局限、跨资产共同风险、1–3月时机与12月结论分离、情景分信用来源。
- **改法**：
  - L28 `"what each actor (...) can and cannot do..."` → `"trace only the binding actors and pricing channels that drive your thesis, with lag and strongest falsifier."`（L27并入开篇或各题首段）。
  - L29 `"and how much it would lose"` → `"and the break-even threshold or loss mechanism (no invented scenario returns)."`
  - L47 `""No view" is acceptable when the evidence is thin."` → `"Use \"no view\" only for missing pricing inputs or event-driven shocks (e.g. Brent); otherwise state direction and high/medium/low confidence."`
  - 补上述资产规则及L62 `"or credit source"`；删L64；补 `Output`；注淘汰候选不进正文。

**3. 数据块缺12月半月剧震、表12单边摘录，及口径/事件失准（问3）**
- **证据**：
  - **12月断档（文件核验）**：块1表8/11止26-11，漏包内12-14/15变动：EFFR `3.89%→4.14%`、美元指数 `104.4→105.8`、VIX `21.9→25.4`、标普500 `7344.7→6893.5`（-6.1%，块1/2全缺）、DR007 `1.37%→1.28%`；块2漏 `AA+/AA` 利差（10-23至12-15扩35/47bp至66.9/82.3bp）。
  - **块1漏错（文件核验）**：核自 [统计局-20261127-工业利润.txt](file:///Users/leon/Stock/macro-lab/experiments/cn/2026-12-24-three-model/runs/20261224-ledger-3/raw/统计局-20261127-工业利润.txt) 与 [统计局-20261215-国民经济.txt](file:///Users/leon/Stock/macro-lab/experiments/cn/2026-12-24-three-model/runs/20261224-ledger-3/raw/统计局-20261215-国民经济.txt)，表12仅摘暴涨4行业（电子表3实100.9%），漏汽车-26.0%/非金属-46.7%/电力-18.4%、PPI生活资料-0.4%（生产资料+6.8%）、民间投资-12.1%、11月限上社零-4.4%、新房66377对二手74689万平（[补充-gap2.二手房网签.csv](file:///Users/leon/Stock/macro-lab/experiments/cross/2026-12-15-source-check/reports/补充-gap2.二手房网签.csv) 占比52.9%）。表5 L164计算机进口 `26-01` 留空未注，致月和1913与表10(2012)差99亿（[补充-gap2.商品量价.csv](file:///Users/leon/Stock/macro-lab/experiments/cross/2026-12-15-source-check/reports/补充-gap2.商品量价.csv) `2026-01至02=203.1`）；表9 L240–242标“信贷收支口径”实取Wind新增贷款，冲突 [metadata.md](file:///Users/leon/Stock/macro-lab/experiments/cn/2026-12-19-cn-macro-trial/runs/20261223-ledger/datapack/metadata.md#L62) 与表8；表1并列全国名义与城镇实际收入易误减。
  - **块4（文件+检索核验）**：未见12-16后泄露；但L554将 **`11-22`** 保证金降80%误并 `11-27` 国常会且漏“类平准基金”；L578含集邦9-30过期预测违“不写预测”；L556“43272亿超限额98%”未注分母4.4万亿未含10-23结存2500亿（含之93.1%）。
- **改法**：补12-15快照与AA+利差；表12补下游利润/PPI生活资料/民间投资/限上社零/新二手面积；修表5注释、表9标签、表1口径；块4拆11-22/27、删9-30预测、注4.4万亿分母。

**4. 正文 7,000–10,000 字下限偏高，易逼注水（问4）**
- **证据（推断，参照 [盲测问题记录-v0.5-台账.md](file:///Users/leon/Stock/macro-lab/experiments/cn/2026-12-19-cn-macro-trial/reports/盲测问题记录-v0.5-台账.md#L56-L61)）**：2强题+重点资产约6000字即够，7000字下限倒逼凑题或摊平10资产。
- **改法**：L52 `"Body of roughly 7,000 to 10,000 Chinese characters"` → `"Body of roughly 5,000 to 9,000 Chinese characters (cap 10,000); stop once the arguments are complete—do not pad."`
