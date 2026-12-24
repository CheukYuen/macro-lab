# Task: China macro and multi-asset report, as of 2026-12-16

Write one complete report in Chinese for professional investors who will use it to allocate across Chinese and related assets over the next 12 months. They read the news and know the data releases, so they need no summary of either. They want to understand something they had not seen, and to know what it changes in a portfolio.

Information cutoff: 2026-12-16 (Beijing time). Market data runs to 2026-12-15.

## What makes this report good

It contains real insight, argued deeply enough to be believed, and it is readable from start to finish. An insight here meets three tests at once:

1. The common account does not mention it, or cannot explain it.
2. The mechanism is clear and the data support it: who pays, who receives, what they do next, and how long it takes.
3. It changes what an investor should hold, or when.

Summarising public data fails the first test. Covering everything evenly fails too. Disagreeing for its own sake is not insight either: where the common account is right, say so and move on. A well-tested argument that could be wrong, and says how we would know, is worth more than a safe one.

## How to work

1. Read the four data blocks below. Write down how the market usually explains the present situation.
2. List candidate propositions the common account cannot explain, usually around ten. Form them from the data yourself before looking at any earlier report in the repository. Test each one: take the numbers apart, check history, look for the case where it fails, and test the rival explanation at the point where the two predict different things. Drop most of them. Keep the 2 to 4 that survive and matter most for assets over the next 6 to 12 months.
3. Save this work as `candidates.md`: each candidate, how you tested it, what you found, and why you kept or dropped it.
4. Write the report. Then reread it as a sceptical investor. Cut what is well known, repair gaps in reasoning, check that the asset conclusions follow from the arguments and that nothing on the first page contradicts the body, and rewrite.

## What the report contains

- **Opening**: the central judgement and what it means for allocation, in under a page.
- **The common account**: what most people believe now, in a paragraph or two, and where it stops working. Do not cite institutional forecasts.
- **Two to four core questions**, each argued in full paragraphs. Take the data apart and show why the headline reading misleads. Follow only the actors whose constraints decide the outcome, how they respond to one another, and with what delay this reaches earnings, cash flows, discount rates or risk premia. Give the strongest counter-evidence and what we would see if you are wrong.
- **Assets**: one summary table with the ten conclusions below, then paragraphs on the assets your arguments bear on most. For these, say what the current price already assumes, which side of break-even is more likely and why, and what would make the position lose. Say what single development would hurt several of your positions at once.
- **Appendix**: formulas for figures you computed; a short list of dated predictions, each with the series and threshold that will settle it; sources with publication dates.

The ten conclusions, each against its fixed benchmark over 12 months. Give direction (better / about equal / worse / no view), confidence (high / medium / low), and the main reason. If the first 1 to 3 months look different from the 12 months, say so.

| Class | Conclusion | Compared with |
| --- | --- | --- |
| Rates | 10-year government bond | cash |
| Rates (within class) | 30-year government bond | 10-year government bond |
| Credit | 3-year AAA medium-term notes | 3-year government bond |
| Equities | CSI 300 total return | cash |
| Equities (within class) | CSI Dividend total return | CSI 300 total return |
| Equities (within class) | STAR 50 total return | CSI 300 total return |
| Equities (within class) | Hang Seng Index in CNY | CSI 300 price index |
| Gold | SHFE gold, continuous main contract | cash |
| Commodities | Brent futures in CNY | cash |
| Commodities | SHFE copper, continuous main contract | cash |

- Cash is the 1-year government bond yield today, 1.08%. If nothing beats it, say that cash is best.
- "No view" is allowed; name the missing fact that would settle it.
- For credit, say whether the spread widens or narrows and whether the carry pays for it, and add one sentence on AAA against cash.
- Hang Seng valuation and roll costs for Brent and copper are missing, so confidence there is low at best.
- Do not rank the five classes against each other.

## Writing

- Connected, reasoned prose. No telegraphic fragments, no strings of one-line assertions, no pile of small tables. Use a table only where it carries a comparison better than a sentence.
- Body of roughly 6,000 to 10,000 Chinese characters, excluding the appendix. This is a guide. Stop when the argument is complete; do not pad.
- Plain, precise Chinese. Explain a technical term when it first matters.
- Let the wording show what is fact, what is inference and what is assumption. Do not present an inference as fact.

## Data and tools

- The four blocks below have been checked against their sources. Start from them; there is no need to rebuild them. Read the notes under each table before using a row.
- Full daily and long-history series (226) are in `experiments/cn/2026-12-19-cn-macro-trial/runs/20261223-ledger/datapack/`; read `metadata.md` there first. Additional trade, resale-housing and total-return series are in `experiments/cross/2026-12-15-source-check/reports/`. Use them to take a question apart or test it.
- The whole repository is open to you. The framework notes in `docs/` are background, not a template; where they differ from this prompt, follow this prompt. Some files were written after the cutoff and mention later events. Treat anything after 2026-12-16 as unknown.
- Run Python with `.venv/bin/python` (pandas and numpy are installed). You may search the web. Use only information published on or before 2026-12-16; do not use a page that is undated or later, even for background. Some official sites, such as federalreserve.gov and eia.gov, may not respond from this machine; if a page hangs, use another source.
- If a pricing input is missing, say so and limit yourself to an economic judgement. Do not fill in scenario returns by feel and then compute weighted averages or break-even probabilities from them. Where you use scenarios, separate volume from price, name where the credit comes from, and say what causes each.
- Give the source and date for every fact that is not in the blocks. Mark what you computed yourself.

## Output

Write two files in `{{DIR}}`: `candidates.md` and `report.md`. Keep your scripts there too. Do not modify anything in the repository and skip its experiment-registration steps. Do not name yourself or your tools in `report.md`, and do not link to local files or scripts there. Finish both files in this session without asking questions. Your final message only needs to say that they are done.


---

# Data block 1: macro panel

{{PANEL}}

---

# Data block 2: asset pricing

{{PRICING}}

---

# Data block 3: long-run risk and return

{{RISK}}

---

# Data block 4: major events

{{EVENTS}}
