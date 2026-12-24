You are a senior commodities / multi-asset reviewer. This is a read-only consultation: do not modify or create files, and do not fetch new data. Work from the repo root (macro-lab).

Context: a China macro lab concludes on five asset classes with a 12-month horizon, in RMB. Crude oil is judged against cash (1-year China government bond yield at the start, now 1.08%). The confirmed proxy is Brent futures converted to RMB. The user asked whether to replace it, after seeing a row of blanks in the long-run risk/return table. Gold and copper use SHFE continuous contracts. A three-model comparison is currently running on the Brent definition.

Read:
- docs/五类资产的代表与比较基准.md (current definitions and scoring rules)
- experiments/cross/2026-12-24-crude-proxy/reports/原油代表比较-choice.md (the draft under review)
- experiments/cross/2026-12-24-crude-proxy/runs/20261224-compare/{build.py,check.py} and out/{result.json,check.json}
- the CSV files in experiments/cross/2026-12-24-crude-proxy/reports/

Rules: separate what you verified in files from what you infer. Say so when unsure. Name the file, number or line. Skip praise and do not restate the draft. Answer in plain Chinese, under 900 Chinese characters, ordered by importance.

TASK: the numbers and method. Try to break them.
1. Recompute from the raw files, with your own code run in memory only: Brent 2026 year-to-date in RMB, continuous (+30.7%) and including rolls (+86.0%); the same for SC (+26.2%, +41.2%). Report your figures. If your sandbox cannot run code, say so.
2. Is the roll chain in build.py free of look-ahead and correct on roll days? Is replacing missing Brent contract prices with the continuous price safe?
3. Is multiplying the whole futures price by USDCNY right for a position that only posts margin? Quantify the effect for 2026 if you can.
4. Why does SC including rolls lag Brent by 45 points in 2026 while the continuous prices differ by 4.5? Is the draft's explanation sufficient, or is something wrong?
5. Any sentence in the draft that overstates its evidence. Quote it and give the exact replacement.
