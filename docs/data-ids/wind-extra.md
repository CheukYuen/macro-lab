# 2026-12-16 Wind 取数口径

[18 个 EDB ID](wind-extra.csv) 对应[实测记录](../../experiments/cross/2026-12-15-source-check/reports/补充-market.md)。query 列指向 wind.py 中的检索问句。按返回 ID、名称和数据来源选择序列。

- M1002877 是中证 3 年 AA+ 中短票。M1004902 是中国货币网 1 年 AAA 同业存单。中债口径 S0059724、M1000561、S0059763、M1000422、M1010885 本次无权限。
- M0041371 截止 2026-10-30，11 月 2 日起按[隔夜口径](wind-overnight.csv)配对，参见[核验记录](../../experiments/cross/2026-12-15-source-check/reports/政策利率-overnight.md)。M1006337 是 DR007，不能替换为定盘利率。
- M0067855 未返回单位。G0004042 是韩国商品出口同比。A7503425 来源为新闻整理。M6093053 只覆盖上证 A 股。
- [出口商品量价与二手房 ID 表](wind-trade-housing.csv)于 2026-12-24 取数成功。二手房网签面积从 2026-08 起才有值；计算机进口在 Wind 未查到（积分用尽），改用海关英文站。
- [中证日线 ID 表](market-csi.csv)独立使用中证官方代码，不能套用 Wind 的后缀。Wind 估值和股债月线使用名称检索。
