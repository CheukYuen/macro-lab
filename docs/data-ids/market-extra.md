# 2026-12-24 Choice 行情与货币网曲线

[15 个代码](market-extra.csv)于 2026-12-24 取数成功，记录见[数据更新报告](../../experiments/cross/2026-12-24-data-update/reports/数据更新报告.md)。Choice 用 `csd` 取，不是 EDB。

- B00Y.ICE 的收盘与 EDB 的 EMM01588169 相同，另有结算价和当日主力合约（MAINFORCE）。2026-12-18 起由 B27G 换为 B27H，跨换月不能直接算涨幅。
- NHII.NH、AU9999.SGE 与 Wind 的 S0105897、S0035819 在 2026-12 重叠日一致，NHII.NH 只有两位小数。
- CYCC41B 的 1 年期与 Wind M1004902 在 2026-12-01 至 12-15 一致，可续接。
- 货币网中短票、企业债曲线与中证曲线（M1002877、M1006011、M1002841）不是同一条，不能拼接。
- 货币网国债曲线与中债 3 年期每天都有小差异，国债仍用中债。
- 取不到：DR007.IB、DR001.IB、USDCNY.IB 返回空；USDCNY.FX、USDCNYSP.IB、NHII.NHF、NHII.SPI 报 10003008。
