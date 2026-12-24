You are a senior commodities / multi-asset reviewer. This is a read-only consultation: do not modify or create files, and do not fetch new data. Work from the repo root (macro-lab).

Context: a China macro lab concludes on five asset classes with a 12-month horizon, in RMB. Crude oil is judged against cash (1-year China government bond yield at the start, now 1.08%). The confirmed proxy is Brent futures converted to RMB. The user asked whether to replace it, after seeing a row of blanks in the long-run risk/return table. Gold and copper use SHFE continuous contracts. A three-model comparison is currently running on the Brent definition.

Read:
- docs/五类资产的代表与比较基准.md (current definitions and scoring rules)
- experiments/cross/2026-12-24-crude-proxy/reports/原油代表比较-choice.md (the draft under review)
- experiments/cross/2026-12-24-crude-proxy/runs/20261224-compare/{build.py,check.py} and out/{result.json,check.json}
- the CSV files in experiments/cross/2026-12-24-crude-proxy/reports/

Rules: separate what you verified in files from what you infer. Say so when unsure. Name the file, number or line. Skip praise and do not restate the draft. Answer in plain Chinese, under 900 Chinese characters, ordered by importance.

TASK: the decisions. The draft's recommendation is one view, not a given; argue against it if the evidence supports that.
1. Brent in RMB, or SHFE/INE crude (SC)? Give one choice, the strongest argument against it, and what evidence would change your mind. Weigh the consistency argument: gold is analysed with COMEX but concluded on SHFE.
2. For scoring: continuous price, or return including rolls? If including rolls, state one exact rule fixed in advance (which contract, which day, which price, what to do on missing days). Should gold and copper use the same rule?
3. How should a futures return including rolls be compared with cash? State the exact formula, including how RMB conversion applies to a USD futures position, and what "flat" means there.
4. The user reads forecasts as "will oil go up". Does scoring on returns including rolls break that reading, and how should the report word it?
