"""生成本次运行的 run_manifest.json。从仓库根目录运行：uv run python experiments/cn/2026-12-19-cn-macro-trial/runs/20261219-ledger/write_manifest.py"""
from pathlib import Path
from macrolab import manifest

RUN = Path(__file__).resolve().parent
manifest.write(
    RUN,
    experiment="cn/2026-12-19-cn-macro-trial",
    data_source="ledger",
    status="DONE_WITH_LIMITS",
    information_cutoff="2026-12-16（台账存档版本，提交 092b9d6）",
    inputs=["experiments/cross/2026-12-15-source-check/reports/数据台账.csv 及其“证据路径”列所指文件"],
    requests="未联网、未新取数。extract_macro.py（Codex Astra 编写）抽取国内 56 行，extract_market.py（Gemini agy 编写）抽取市场与海外 26 行，均离线读取台账证据文件。",
    steps=[
        "1 抽数：Astra 与 agy 并行编写并运行抽取脚本，逐行比对台账样例值，check_macro.txt / check_market.txt 全部 OK",
        "2 架构师抽查：国内 17 个、市场 16 个引用值与面板一致",
        "3 起草：Astra 写第 2、3.1、3.2 节；agy 写第 3.3–5 节；Claude 写第 1、6、7、8 节（drafts/）",
        "4 交叉复核：Astra 数据审计（4 处汇率口径与趋势表述错误），agy 方法审稿（证据状态过度、内部不一致、硬阈值、模板缺项）（drafts/review-*.md）",
        "5 合稿：assemble_report.py 按复核意见逐条替换后写出报告",
        "6 展示页：build_html.py 读面板 CSV 与 page_template.html 生成离线单文件 HTML",
    ],
    limits=[
        "面板为 2026-12-16 存档版本，未还原各发布日初值与修订链",
        "缺进口单价与购进价格、实际存货、GDP 支出贡献、FOMC 目标区间、海外信用利差、跨境资金流量",
        "韩国出口同比 2026-11 为 100.3%，待核原始口径；离岸人民币止于 2026-10-15；VIX 缺 2026-11；布伦特止于 2026-12-08；美国 CPI 缺 2025-10",
        "未抽取中国 2 年国债（台账 153）、股票估值、黄金与全收益指数",
        "不含资产评级、仓位与收益预测",
    ],
    failures="会话曾被用户中断一次，agy 写作任务随后正常完成；无数据失败。",
    outputs=[
        "extract_macro.py", "panel_macro.csv", "derived_macro.csv", "check_macro.txt",
        "extract_market.py", "panel_market_monthly.csv", "panel_market_latest.csv", "derived_market.csv", "check_market.txt",
        "assemble_report.py", "../../reports/中国宏观分析试写-202612-台账.md",
        "build_html.py", "page_template.html", "../../reports/中国宏观分析试写-202612-台账.html",
    ],
)
