You are a senior China macro / multi-asset reviewer. This is a read-only consultation; do not modify files. Work from the repo root (macro-lab).

Context: we are about to run Gemini Carbon, Claude Opus 5.6 and Codex Astra 6.3 on the same prompt, same inlined data, to write a China macro + asset allocation report (information cutoff 2026-12-16, market data to 2026-12-15, 12-month horizon). The user judged the previous round "no insight, unreadable". Design and lessons:
- docs/下轮实验准备-三模型对比.md (design, section 2 = required fixes)
- experiments/cn/2026-12-19-cn-macro-trial/reports/盲测问题记录-v0.5-台账.md (what went wrong)
- docs/中国宏观分析框架-v0.6.md, docs/五类资产的代表与比较基准.md (framework, asset scope; user-confirmed asset scope, not up for debate)
Do not open experiments/cn/2026-12-19-cn-macro-trial/runs/20261223-ledger/评判前勿看/.

Rules: distinguish what you verified in files from what you infer. Say so when unsure. Do not use anything published after 2026-12-16. Be concrete: name the row, column, number or file. Skip praise and restating the design. Answer in Chinese, under 900 Chinese characters, ordered by importance; for each point give: problem -> evidence -> exact change.


Question (tasks 7 and 8): how to run and then check the three reports. The prompt is experiments/cn/2026-12-24-three-model/runs/20261224-prompt/draft-v1.md.

Proposed run plan:
- Three models, one run each, in parallel, same prompt, from the repo root. Carbon: agy --model gemini-4-carbon-high --mode auto --sandbox. Opus: claude -p --model claude-opus-5-6 --effort max with Read/Grep/Glob/Bash/Write/WebSearch/WebFetch. Astra: codex exec -m gpt-6.3-astra, effort max, workspace-write sandbox, web search live. Each writes scripts and its report only in its own directory outside the repo, so nobody can read another's draft; I copy results into the repo after all three finish.
- Two stages in the same run: first save candidates.md (ten or so candidate propositions, how each was tested, which were dropped and why), then report.md. No human calibration between them, because the user asked for everything to be finished in one go. The alternative is a separate stage 1, cross-model critique of candidates, then stage 2.
- No model is told it is being compared with others.

Proposed check plan (task 8):
- I extract every number and dated fact from each report, recompute or trace it to the data blocks, the datapack, or the cited source. Only clear factual errors are corrected (wrong number, wrong date, wrong unit, source published after the cutoff). Judgements, reasoning and style are never touched. Originals and a change log are kept.
- Then random labels 甲/乙/丙, with the mapping stored in a sealed folder. Strip model names and tool traces from the text. The user is the judge; an AI logic review is attached as a separate file, not a verdict.

1. What in the run plan is unfair, fragile or likely to spoil the comparison (tool parity, effort levels, sandbox and network, cutoff enforcement, contamination from repo files such as last round's reports or the user's critique)? Which of those must be fixed before running, and how exactly?
2. One-shot with candidates.md, or separate stages with cross-model critique? Give one recommendation and the reason.
3. How should cutoff violations found after the run be handled: delete the sentence, flag it, or rerun?
4. What will number-checking miss that matters to this user, and what is the smallest extra check that catches it?
5. Which identifying traces must be removed so the blind labels really are blind, without changing the writing?
