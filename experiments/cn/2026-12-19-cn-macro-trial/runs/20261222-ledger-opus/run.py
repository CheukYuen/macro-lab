"""离线重建：从已有存档准备数据到 out/data，重算 numbers.csv，写 run_manifest.json。不取新数。

    uv run --with pandas --with numpy python experiments/cn/2026-12-19-cn-macro-trial/runs/20261222-ledger-opus/run.py
"""
import shutil
import subprocess
import sys
from pathlib import Path

from macrolab import manifest

RUN = Path(__file__).resolve().parent
ROOT = RUN.parents[4]
REPORTS = ROOT / "experiments/cross/2026-12-15-source-check/reports"
data = RUN / "out/data"
data.mkdir(parents=True, exist_ok=True)
for f in REPORTS.glob("*.csv"):
    shutil.copy(f, data / f.name)
for f in ("panel_macro.csv", "panel_market_monthly.csv", "panel_market_latest.csv"):
    shutil.copy(RUN.parent / "20261219-ledger" / f, data / f)

subprocess.run([sys.executable, str(RUN / "calc.py")], check=True)

manifest.write(
    RUN,
    experiment="cn/2026-12-19-cn-macro-trial",
    data_source="ledger",
    status="DONE_WITH_LIMITS",
    information_cutoff="2026-12-16（台账存档版本）",
    inputs=["experiments/cross/2026-12-15-source-check/reports/*.csv", "../20261219-ledger/panel_*.csv"],
    requests="未联网、未新取数。",
    steps=[
        "1 准备隔离输入包：原始数据、台账、不含结论的口径说明",
        "2 全新上下文的子代理独立选题、计算、写稿。未提供 HANDOFF、各版框架、前两份试写和讲座，也未提供 v0.4-opus 框架稿",
        "3 主会话核验初稿：隐含盈利（点位/市盈率）在非财报日随股价变动，2026 年斜率约 0.4，初稿标题结论不成立，退回",
        "4 子代理用四种办法剔除失真，主线与评级改向",
        "5 主会话独立重算实收分红，结果吻合；把沪深300评级把握由中等改为偏低，删去“互相印证”，补上实收分红较一年前少 4.0%",
    ],
    limits=[
        "隔离靠任务要求，不是技术隔离。子代理环境自动带入 AGENTS.md、几条提交标题和用户与主会话的部分对话，自报未见旧稿结论",
        "指数点位与市盈率加权口径不同属推断，没有核对编制方法原文",
        "修正后的利润属于市盈率那一篮子股票，按指数权重计算的利润没有数据",
        "实收分红滞后，三季报下修要到 2027 年夏天才体现",
        "便宜能带来超额收益的历史证据只有两三段独立样本",
        "三季报利润下修的原因未查明；Wind 月度估值算法未确认；中证红利没有全收益序列",
        "存档版本数据，未还原历史首发值；历史检验为探索性质，未事先登记",
    ],
    failures="初稿“沪深300四季度跌了8%，却没有变便宜”因度量失真撤回。另有候选“指数利润跟着股价走”因样本外不成立淘汰，见 candidates.md。",
    outputs=["calc.py", "numbers.csv", "candidates.md", "口径说明.md", "check_distortion.py", "check_dividend.py",
             "../../reports/中国宏观分析试写-202612-v0.4-opus-台账.md"],
)
