You are a senior China macro / multi-asset reviewer. This is a read-only consultation; do not modify files. Work from the repo root (macro-lab).

Context: we are about to run Gemini Carbon, Claude Opus 5.6 and Codex Astra 6.3 on the same prompt, same inlined data, to write a China macro + asset allocation report (information cutoff 2026-12-16, market data to 2026-12-15, 12-month horizon). The user judged the previous round "no insight, unreadable". Design and lessons:
- docs/下轮实验准备-三模型对比.md (design, section 2 = required fixes)
- experiments/cn/2026-12-19-cn-macro-trial/reports/盲测问题记录-v0.5-台账.md (what went wrong)
- docs/中国宏观分析框架-v0.6.md, docs/五类资产的代表与比较基准.md (framework, asset scope; user-confirmed asset scope, not up for debate)
Do not open experiments/cn/2026-12-19-cn-macro-trial/runs/20261223-ledger/评判前勿看/.

Rules: distinguish what you verified in files from what you infer. Say so when unsure. Do not use anything published after 2026-12-16. Be concrete: name the row, column, number or file. Skip praise and restating the design. Answer in Chinese, under 900 Chinese characters, ordered by importance; for each point give: problem -> evidence -> exact change.

TASK: agree the design and contents of the inlined table of major events and policy facts, all public on or before 2026-12-16. We will verify every row against sources before use; from you we need selection, structure and traps. You may search the web if you can; give the URL and publication date for anything you bring, and mark anything from memory as unverified.

Candidate rows (status known to us so far):
China policy: 12-07 Politburo meeting; 12-10 Central Economic Work Conference (more proactive fiscal, moderately loose money, LGFV exit on time); PBoC 10-30 switch to overnight reverse repo at 1.25% (not a cut); FX reserve requirement 4%->6% from 11-15; interbank demand deposit rate cap ~1.4%->1.25% from 12-01; 800bn policy financial instruments fully deployed 10-28; new special bonds 4.33trn by 11-25; part of the 2027 local quota to be issued early, from January; LGFV exit deadline June 2027.
External: FOMC 12-09 hiked 25bp to 4.00-4.25%, vote 12-0; US-China truce extended to 2027-01-10; USTR 11-25 proposed overcapacity Section 301 tariffs on 14 economies, China rate up to 20% with sources disagreeing whether that is a combined ceiling including the forced-labour tariff; comments due 01-05, hearing 01-25; Mexico determination 12-11; 12-08 text of the FY2027 NDAA containing chip export-control provisions.
Market/credit: Huafa downgraded to AA+ negative 12-11; oil shock and reversal in 2026 (monthly moves visible in the pricing table).

Proposed columns: publication date | event | verified fact (numbers, status as of 12-16) | next scheduled date | source URL. Facts only: no forecast, no "implication" column.

Questions:
1. What is missing that a serious 6-12 month China allocation report could not do without (for example the cause of the 2026 oil spike, gold's fall, Iran/Hormuz, chips, property policy, consumption subsidies, equity market policy, insurance or fund flow rules)? What should go?
2. Which rows are most likely to be wrong, stale or misread, and what primary source settles each?
3. How should we word disputed facts so all three models start from the same place, without steering them?
