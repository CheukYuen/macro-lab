You are a senior China macro / multi-asset reviewer. This is a read-only consultation; do not modify files. Work from the repo root (macro-lab).

Context: we are about to run Gemini Carbon, Claude Opus 5.6 and Codex Astra 6.3 on the same prompt, same inlined data, to write a China macro + asset allocation report (information cutoff 2026-12-16, market data to 2026-12-15, 12-month horizon). The user judged the previous round "no insight, unreadable". Design and lessons:
- docs/下轮实验准备-三模型对比.md (design, section 2 = required fixes)
- experiments/cn/2026-12-19-cn-macro-trial/reports/盲测问题记录-v0.5-台账.md (what went wrong)
- docs/中国宏观分析框架-v0.6.md, docs/五类资产的代表与比较基准.md (framework, asset scope; user-confirmed asset scope, not up for debate)
Do not open experiments/cn/2026-12-19-cn-macro-trial/runs/20261223-ledger/评判前勿看/.

Rules: distinguish what you verified in files from what you infer. Say so when unsure. Do not use anything published after 2026-12-16. Be concrete: name the row, column, number or file. Skip praise and restating the design. Answer in Chinese, under 900 Chinese characters, ordered by importance; for each point give: problem -> evidence -> exact change.

TASK: review the draft long-run risk/return table that will be inlined in the prompt.
Files: experiments/cn/2026-12-24-three-model/reports/长期风险收益表-台账.md (draft), its generator runs/20261224-ledger-2/build.py, and the sibling 资产定价表-台账.md.

Questions:
1. Any calculation or definition that is wrong or would mislead a report writer (Sharpe, arithmetic vs compound gap, constant-maturity bond return, spot Brent as proxy, FX series, window end 2026-11 while pricing table ends 2026-12-15)?
2. What should be cut before inlining, because it adds tokens or false precision without changing a decision? What is missing that would change one?
3. The table reports 5-year volatility of relative returns. The scoring band (0.2 x 24-month relative vol) must stay out of the prompt. Is anything here a leak of it, or likely to steer conclusions?
