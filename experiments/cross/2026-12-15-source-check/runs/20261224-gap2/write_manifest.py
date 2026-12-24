"""写本次补数的运行清单。"""
from pathlib import Path

from macrolab import manifest

here = Path(__file__).resolve().parent
manifest.write(
    here, experiment="cross/2026-12-15-source-check", data_source="wind+customs+nbs+csi", status="DONE_WITH_LIMITS",
    information_cutoff="2026-12-16", retrieved_at="2026-12-24",
    requests=["中证官网 index-perf：H00922、000688CNY01，至 2026-12-15",
              "Wind EDB：docs/data-ids/wind-trade-housing.csv 的 8 个 ID，2021-01-01 至 2026-12-15",
              "海关总署英文站快讯表（美元）：主要进口商品 2024-02 至 2026-11，网址见 raw/customs/urls.csv；主要出口商品 2026-11，"
              "http://english.customs.gov.cn/Statics/98edefdd-71d1-439b-a706-bcbd581c80d3.html",
              "统计局：https://www.stats.gov.cn/sj/zxfb/202502/t20250228_1958817.html",
              "统计局：https://www.stats.gov.cn/sj/zxfbhjd/202602/t20260228_1962662.html",
              "统计局：https://www.stats.gov.cn/sj/zxfb/202609/t20260915_1965310.html",
              "统计局：https://www.stats.gov.cn/sj/zxfbhjd/202610/t20261019_1965615.html",
              "统计局：https://www.stats.gov.cn/sj/zxfb/202611/t20261116_1965840.html",
              "统计局：https://www.stats.gov.cn/sj/zxfbhjd/202612/t20261215_1966081.html",
              "人民网：http://finance.people.com.cn/n1/2026/0819/c1004-40782063.html"],
    history=["Wind 检索计算机进口时返回账户积分余额不足，改用海关英文站。",
             "海关中文站网页对脚本访问返回 412，未绕过，改用英文站公开页面。",
             "Gemini 联网搜索仅用于找来源，未打开原页面，其数字均未采用。",
             "整理时曾把 2024、2025 年 2 月表的 1-2 月合计误作 2 月单月，交叉核对发现后已修正。"],
    limits=["二手房网签面积无官方月度历史，仅 2024、2025 全年及 2026 年 7-11 月累计值",
            "计算机进出口无总数量，不能拆量价；集成电路单价为自算，受产品结构影响",
            "Wind 商品序列更新于 2026-12-18，晚于信息截止日；11 月金额已与 12-08 快讯核对",
            "未补出口分国别与最终用途拆分、第 85 章价格和数量指数",
            "尚未并入数据台账"],
    outputs=[f"../../reports/补充-gap2.{n}" for n in ("md", "商品量价.csv", "出口指数.csv", "二手房网签.csv", "全收益.csv")])
