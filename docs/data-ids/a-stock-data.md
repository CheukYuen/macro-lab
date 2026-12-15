# 公共接口登记

[a-stock-data 参考版本](https://github.com/simonlin1212/a-stock-data/tree/71360bf6f0eacd61c6d00ad833999c3a62f299f4) 提供接口线索。实际请求发往原数据源。初次验证见[实验报告](../../experiments/cross/2026-12-15-source-check/reports/能力验证-a-stock-data.md)。

[登记表](a-stock-data.csv) 中的 key 前缀为组名，id、catalog、root 分别是指标、目录和根目录 ID。只有国家统计局组进入 [nbs.py](../../src/macrolab/sources/nbs.py)。hs300 和 lpr 仍由原实验读取。

| 组名 | 指标 |
|---|---|
| service0 | 服务业生产指数当月及累计同比 |
| invest2 | 制造业投资累计同比 |
| estate0、estate6 | 房地产开发投资、新建商品房销售面积累计同比 |
| trade0 | 美元口径出口及进口同比 |
| cpi0、mom0 | 整体与核心 CPI 同比、环比指数，2026 年起 |
| ppi6 | PPI 环比指数 |

在新实验入口中调用 `macrolab.sources.nbs.monthly("cpi0", "202601", "202611")`，将返回的原始字节保存至该次运行的 raw 目录。价格指数减 100 得涨跌百分数。某月空值保留为缺失，整个区间某项全空会报错。期标不表示首发时间。
