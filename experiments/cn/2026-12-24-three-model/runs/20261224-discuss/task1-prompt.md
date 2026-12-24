You are a senior China macro / multi-asset reviewer. This is a read-only consultation; do not modify files. Work from the repo root (macro-lab).

Context: we are about to run Gemini Carbon, Claude Opus 5.6 and Codex Astra 6.3 on the same prompt, same inlined data, to write a China macro + asset allocation report (information cutoff 2026-12-16, market data to 2026-12-15, 12-month horizon). The user judged the previous round "no insight, unreadable". Design and lessons:
- docs/下轮实验准备-三模型对比.md (design, section 2 = required fixes)
- experiments/cn/2026-12-19-cn-macro-trial/reports/盲测问题记录-v0.5-台账.md (what went wrong)
- docs/中国宏观分析框架-v0.6.md, docs/五类资产的代表与比较基准.md (framework, asset scope; user-confirmed asset scope, not up for debate)
Do not open experiments/cn/2026-12-19-cn-macro-trial/runs/20261223-ledger/评判前勿看/.

Rules: distinguish what you verified in files from what you infer. Say so when unsure. Do not use anything published after 2026-12-16. Be concrete: name the row, column, number or file. Skip praise and restating the design. Answer in Chinese, under 900 Chinese characters, ordered by importance; for each point give: problem -> evidence -> exact change.

TASK: agree the design of the inlined macro panel before we build it.
Available series: experiments/cross/2026-12-15-source-check/reports/数据台账.csv (283 rows; 来源排序=1 is the preferred source). Definitions and traps: experiments/cn/2026-12-19-cn-macro-trial/runs/20261223-ledger/datapack/metadata.md. No new data fetching.

Our proposal:
- About 50-60 rows, grouped by theme, one CSV block per theme; columns = months 2025-01..2026-11 (quarterly data in quarter-end months), plus unit, source, one-line caveat. Series, not commentary.
- Themes: growth (GDP real/nominal/deflator, IP, services, retail, unemployment, income); prices (CPI, core CPI, PPI yoy/mom); PMI (headline, production, new orders, export orders, inventories, services, construction); trade (USD and CNY exports/imports yoy, customs price and volume indices, integrated circuits value/quantity/unit price for exports AND imports, computers); fiscal (general budget and government fund revenue/expenditure, land sales, new special bonds); credit (TSF total, TSF ex government bonds, government bonds, corporate bonds, household and corporate long-term loans, bills, M1, M2); property (new-home area, value, second-hand registered area, 70-city second-hand price median and number of falling cities, investment); investment and profits; policy rates and external (repo rate, DR, LPR, CNY, CFETS, US 10y real yield, fed funds, dollar index).
- Derived rows computed by code and labelled as derived: single-month values from cumulative data; yoy of rolling 12-month sums for TSF ex government bonds and for household long-term loans; both budgets combined, spending yoy; special-bond progress versus annual quota; PMI production minus new orders; IC contribution split into volume and price; current reading's percentile where history is long enough.

Questions:
1. Which rows would you drop or add, given what is really in the ledger? Name ledger rows.
2. Which derived rows are the most useful for finding something the common story cannot explain, and which are invalid or misleading with this data (Jan-Feb merging, cumulative yoy vs levels, base revisions, changed definitions, snapshot revisions)? Give the formula you would use.
3. Is 23 months enough for the yoy/seasonality questions, or should some rows get a longer annual or quarterly history?
4. Pre-derived rows can also plant a thesis. Which of ours do that, and how should we neutralise it?
