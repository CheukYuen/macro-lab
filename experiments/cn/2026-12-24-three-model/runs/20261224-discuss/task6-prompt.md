You are a senior China macro / multi-asset reviewer. This is a read-only consultation; do not modify files. Work from the repo root (macro-lab).

Context: we are about to run Gemini Carbon, Claude Opus 5.6 and Codex Astra 6.3 on the same prompt, same inlined data, to write a China macro + asset allocation report (information cutoff 2026-12-16, market data to 2026-12-15, 12-month horizon). The user judged the previous round "no insight, unreadable". Design and lessons:
- docs/下轮实验准备-三模型对比.md (design, section 2 = required fixes)
- experiments/cn/2026-12-19-cn-macro-trial/reports/盲测问题记录-v0.5-台账.md (what went wrong)
- docs/中国宏观分析框架-v0.6.md, docs/五类资产的代表与比较基准.md (framework, asset scope; user-confirmed asset scope, not up for debate)
Do not open experiments/cn/2026-12-19-cn-macro-trial/runs/20261223-ledger/评判前勿看/.

Rules: distinguish what you verified in files from what you infer. Say so when unsure. Do not use anything published after 2026-12-16. Be concrete: name the row, column, number or file. Skip praise and restating the design. Answer in Chinese, under 900 Chinese characters, ordered by importance; for each point give: problem -> evidence -> exact change.


Question (task 6): review the draft unified prompt, experiments/cn/2026-12-24-three-model/runs/20261224-prompt/draft-v1.md (instructions first, then four inlined data blocks). All three models get exactly this text. The one thing that matters: does it make a strong model produce real insight and deep, readable prose, instead of an even-handed data recap?

1. Instructions: what would still push models towards coverage, hedging or form-filling? What is missing that the user asked for in design section 2? What should be cut? Quote the sentence and give replacement wording in English.
2. Is there anything in the instructions or data blocks that hands the models a thesis, or would make all three converge on the same questions? (We want differences between models to show.)
3. Data blocks: any row that is wrong, mislabelled, misleading or missing something decisive? Check numbers against the CSVs in experiments/cn/2026-12-24-three-model/reports/ and the datapack where you doubt them. Check the events table (data block 4) for errors of fact, stale status, or anything not public by 2026-12-16.
4. Length: is 7,000-10,000 Chinese characters for the body right, given the user wants 2-4 questions argued fully plus ten asset conclusions?
