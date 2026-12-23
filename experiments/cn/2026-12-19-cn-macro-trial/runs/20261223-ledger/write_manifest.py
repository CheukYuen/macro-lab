"""写入 20261223-ledger 运行清单（盲评安全版：不含甲乙版本对应关系，也不列会暴露归属的原稿字节数）。"""
from pathlib import Path
from macrolab import manifest

HERE = Path(__file__).resolve().parent

OUTPUTS = [
    "build_datapack.py",
    "write_manifest.py",
    "datapack/metadata.md",
    "datapack/catalog.csv",
    "datapack/summary_panel.csv",
    "datapack/historical_monthly_snapshots.csv",
    "datapack/series/01_growth_labor.csv",
    "datapack/series/02_prices_pmi.csv",
    "datapack/series/03_investment_property.csv",
    "datapack/series/04_fiscal_govbond.csv",
    "datapack/series/05_money_credit.csv",
    "datapack/series/06_policy_liquidity.csv",
    "datapack/series/07_bonds_spreads.csv",
    "datapack/series/08_equities_valuation.csv",
    "datapack/series/09_fx_overseas.csv",
    "datapack/series/10_commodities_gold.csv",
    "datapack/series/11_housing_70cities_panel.csv",
    "datapack_check.md",
    "数字核对结果-甲乙.md",
    "数据缺口清单.md",
    "../../reports/中国宏观分析试写-202612-盲测甲-台账.md",
    "../../reports/中国宏观分析试写-202612-盲测乙-台账.md",
]


def main() -> None:
    manifest.write(
        HERE,
        experiment="cn/2026-12-19-cn-macro-trial",
        data_source="ledger",
        status="DONE_WITH_LIMITS",
        information_cutoff="2026-12-16（台账存档及 2026-12-23 补齐至 2026-12-15 的 10 条日线，加截止日及以前已公开信息）",
        models_used={
            "architect": "Gemini Carbon (High)",
            "step1_plan_review_opus": {"model": "claude-opus-5-6", "effort": "max"},
            "step1_plan_review_codex": {"model": "gpt-6.3-astra", "reasoning_effort": "max"},
            "step2a_ledger_audit_gemini": {"model": "gemini-4-neon-medium"},
            "step2b_build_datapack_opus": {"model": "claude-opus-5-6", "effort": "high"},
            "step2c_datapack_verify_gemini": {"model": "gemini-4-neon-medium"},
            "step3_report_writing_both_variants_opus": {
                "model": "claude-opus-5-6",
                "effort": "max",
                "web_submodel_invoked_by_claude_cli": "claude-haiku-5-5",
            },
            "step4_report_number_check_gemini": {"model": "gemini-4-neon-medium"},
            "step5a_reasoning_critique_codex": {"model": "gpt-6.3-astra", "reasoning_effort": "max"},
            "step5b_outside_repo_blind_selection_codex": {
                "model": "gpt-6.3-astra",
                "reasoning_effort": "max",
                "flags": "--skip-git-repo-check",
            },
        },
        inputs=[
            "experiments/cross/2026-12-15-source-check/reports/数据台账.csv",
            "experiments/cross/2026-12-15-source-check/reports/补充-choice.md",
            "experiments/cross/2026-12-15-source-check/reports/*.csv",
            "experiments/cross/2026-12-15-source-check/runs/20261215-*/raw/*.json",
            "experiments/cn/2026-10-macro-report/runs/20261016-choice/raw/edb.json",
        ],
        requests="数据包离线整理自本地存档（未新调取行情接口）；两版写作会话开放 WebSearch 与 WebFetch，仅允许引用公开发布日期 <= 2026-12-16 的外部信息。",
        steps=[
            "1 架构师起草数据包规格与两版提示词，独立顾问 Opus (max) 与 Codex (max) 并行审阅，架构师记录采纳取舍并定稿",
            "2 Gemini (gemini-4-neon-medium) 盘点更新后台账与 61 个底层文件；独立 Opus (high) 编写 build_datapack.py 生成 226 条序列数据包；Gemini 独立复核 71 条跨模块序列全量历史点 PASS",
            "3 两个独立 Opus (max) 会话在仓库根目录同步撰写简单版与新版报告（两版完稿前原稿均暂存仓库外，审计确认零读取内部旧报告或框架文件、零越界引用 12-16 之后信息）",
            "4 随机抽签编为甲、乙（映射单独封存于 评判前勿看/甲乙对应关系.json），Gemini (gemini-4-neon-medium) 编程复核两版全部数字，仅按最小字面原则修正核实确凿的数字/所属期笔误",
            "5 两个全新 Codex (max) 会话分别执行推理盲审（最弱一环与最强反证）和仓库外独立盲选（--skip-git-repo-check），连同原稿、提示词与会话执行日志一并封存于 评判前勿看/",
        ],
        limits=[
            "每版仅单次生成，含单次采样随机性；提示词与代码环境同时变化，用于检验完整方案的实用性而非单因子拆分归因",
            "数据包基于存档快照，未还原逐期历史首发值；港股估值、REITs、外汇掉期点、11-12 月财政收支与分地区低等级城投利差等在存档中缺失，详见 数据缺口清单.md",
            "暴露版本归属的提示词、未改原稿、计算脚本、会话流式日志及评审意见均封存于 评判前勿看/，未列入本清单 outputs 以免通过原稿字节数反推甲乙",
        ],
        failures="无失败调用。初次测试 Claude WebSearch/WebFetch 时发现 --permission-mode dontAsk 默认拒绝联网工具，显式配置 --allowedTools 后复测通过并在正式会话中零拒绝运行。",
        outputs=OUTPUTS,
    )


if __name__ == "__main__":
    main()
