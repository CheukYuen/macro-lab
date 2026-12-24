按重要性排序。`[核]`为文件核实，`[推]`为逻辑/惯例推断。

**一、计换月评分，并弃用 Choice 主力标志（任务2）**
`[核]`布伦特连续价与含换月12个月滚动收益均差17.2pp、9/78窗口胜负反转（[check.json](file:///Users/leon/Stock/macro-lab/experiments/cross/2026-12-24-crude-proxy/runs/20261224-compare/out/check.json#L422-L427)），评分必计换月。但反对按 Choice `MAINFORCE` 换月：SC有99/508天主力非最大成交量（[check.json](file:///Users/leon/Stock/macro-lab/experiments/cross/2026-12-24-crude-proxy/runs/20261224-compare/out/check.json#L109-L110)），Wind与Choice有25/97天分歧（[原油代表比较-choice.md](file:///Users/leon/Stock/macro-lab/experiments/cross/2026-12-24-crude-proxy/reports/原油代表比较-choice.md#L55)），且同日收盘切换含前视偏差。
- **固定规则**：布伦特持`M+2`合约，每月第10个交易日结算后展期至`M+3`（当日仍按旧合约计收益）；统一用结算价`CLEAR`（[check.py](file:///Users/leon/Stock/macro-lab/experiments/cross/2026-12-24-crude-proxy/runs/20261224-compare/check.py#L56-L63)实测2020年起0缺失）。缺价日沿用前值（上限5日）；超5日或换月日任一合约缺价，顺延至首个双合约均有结算价日展期，不以连续价覆盖。
- **金铜**：`[推]`同用“结算价+固定日历展期”，但合约月不同。沪铜月度活跃可设固定月度展期（仓库未核查铜合约，流动性细节待验）；沪金流动性集中双月/主季月，不可月度展期，应按固定活跃月展期（`[核]`沪金主连与现货年均仅差0.4pp，[五类资产的代表与比较基准.md](file:///Users/leon/Stock/macro-lab/docs/五类资产的代表与比较基准.md#L47)）。

**二、含换月与现金的比较公式（任务3）**
`[核]`[build.py](file:///Users/leon/Stock/macro-lab/experiments/cross/2026-12-24-crude-proxy/runs/20261224-compare/build.py#L46)（及L77）与[check.py](file:///Users/leon/Stock/macro-lab/experiments/cross/2026-12-24-crude-proxy/runs/20261224-compare/check.py#L67)用`(1+R_ER)*(S_T/S_0)-1`且未计美元利率（前者算夏普还再减现金）。`[推]`这让100%本金承担汇率波动却漏算美元利息，美中利差为正时系统性低估收益。
- **精确公式**：令美元期货展期超额 $R_{\text{ER}}^{\text{USD}}=\prod_t(F_{t,c_{t-1}}/F_{t-1,c_{t-1}})-1$。
  - **美元担保不锁汇**（匹配“折人民币”）：全收益 $R_{\text{TR}}^{\text{RMB}}=(1+y_{\text{USD}}+R_{\text{ER}}^{\text{USD}})(S_T/S_0)-1$（$y_{\text{USD}}$为期初1年期美债收益率），超额 $=R_{\text{TR}}^{\text{RMB}}-y_{\text{CNY}}$（$y_{\text{CNY}}=1.08\%$）。
  - **人民币担保**（SC/沪金/沪铜；或锁汇布伦特）：全收益 $=y_{\text{CNY}}+R_{\text{ER}}$，超额即 $R_{\text{ER}}$，直接比0，不再减 $y_{\text{CNY}}$（锁汇布伦特仅每日损益折汇，本金不乘 $S_T/S_0$）。
- **看平**：$|\text{超额}|\le 0.2\sigma_{24m}$（中心为0%超额，对应全收益≈1.08%）；$\sigma_{24m}$须改用含换月超额重算（[check.json](file:///Users/leon/Stock/macro-lab/experiments/cross/2026-12-24-crude-proxy/runs/20261224-compare/out/check.json#L418-L421)原±9.67%系连续价）。

**三、选布伦特（折人民币），但否决草稿论据（任务1）**
`[核]`草稿“换SC大多不变（7/93）”仅对连续价成立；计换月后两者12个月窗口12/78反转、均差17.7pp，2026年差44.8pp（+86.0% vs +41.2%，[check.json](file:///Users/leon/Stock/macro-lab/experiments/cross/2026-12-24-crude-proxy/runs/20261224-compare/out/check.json#L436-L441)、[result.json](file:///Users/leon/Stock/macro-lab/experiments/cross/2026-12-24-crude-proxy/runs/20261224-compare/out/result.json#L243-L246)）。
- **结论与一致性权衡**：仍选**布伦特（折人民币）**。黄金“COMEX分析、沪金下结论”成立源于几乎无仓储运费基差（`[核]`2026年COMEX折人民币-18.2% vs 沪金-18.3%，[五类资产的代表与比较基准.md](file:///Users/leon/Stock/macro-lab/docs/五类资产的代表与比较基准.md#L47)）；原油SC较布伦特价差曾波动+65.7%至-15.8%（[result.json](file:///Users/leon/Stock/macro-lab/experiments/cross/2026-12-24-crude-proxy/runs/20261224-compare/out/result.json#L318-L329)）。`[推]`宏观模型难判国内保税仓与运费基差，换SC会污染判断，且三模型对比已按布伦特运行。
- **最强反对理由**：`[核]`计换月后布伦特历史反短于SC（2019-06 vs 2018-03，[build.py](file:///Users/leon/Stock/macro-lab/experiments/cross/2026-12-24-crude-proxy/runs/20261224-compare/build.py#L44-L45)）、缺22日且无官网核验；SC有6189合约日官网0差错（[check.json](file:///Users/leon/Stock/macro-lab/experiments/cross/2026-12-24-crude-proxy/runs/20261224-compare/out/check.json#L97-L111)）、境内直投、与金铜一致且免补 $y_{\text{USD}}$。
- **改判证据**：若定位转为“仅考境内RMB可实盘执行”，或布伦特合约缺失扩大/不补 $y_{\text{USD}}$，下轮换SC。

**四、对“油价涨跌”读法的影响与措辞（任务4）**
`[核]`会打破该读法：2024年布伦特连续跌0.2%，含换月却涨10.2%；2026年连续+30.7% vs 含换月+86.0%（[result.json](file:///Users/leon/Stock/macro-lab/experiments/cross/2026-12-24-crude-proxy/runs/20261224-compare/out/result.json#L233-L246)）。
- **措辞**：`[推]`改写**“看多持有原油期货（含展期）跑赢现金”**，并固定拆三行：**现货/近月方向**＋**期限结构展期**（标明当前贴水/升水年化）＋**汇率与利差**；价格与展期反向时，明示“油价横盘亦可因高贴水获正超额（或高升水吞噬涨幅）”。
