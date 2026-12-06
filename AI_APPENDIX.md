# AI appendix (policy Level 1: allowed, with disclosure)

Tool: Claude Code (Claude Sonnet 5.5), used through the Claude desktop app, working in this folder.

## How AI was used

The AI explained the handout, scaffolded the repository, **wrote the first draft of
`PREDICTION.md`**, ran the load tests on my machine, and drafted `REPORT.md` and this appendix.
I decided the target change (`WORK_SECONDS` = 0.1) and asked it to do the rest.
The `locustfile.py` and the original `target.py` are the handout's, with the edits described below.

## Prompts I used (from the chat)

1. `read @"Week12_Performance_Practice_and_SIS4 (1).md" how to do predictions`
2. `what is knee explain`
5. `(screenshot of the Locust statistics tab at 20 users) Explain`
7. `what if I change worker number to 10`
8. `do predictions for current setup`

## Raw output

The raw tool output is in `results/`: `users_*_stats.csv`, `users_*_stats_history.csv`,
`users_*_failures.csv`, `conditions.json`. `results/results_table.md` is generated from them by `summarize.py`.


## How the numbers were checked

- `summarize.py` reads Locust's own percentile columns; nothing is averaged across runs.
- One CSV (`users_075_stats.csv`) was opened and compared by hand with the generated table; they match.
- The AI cross-checked the means with Little's Law (R = N / X - Z) at all five levels.
- Not independently verified: the explanations in REPORT.md section 6 for the overhead gap and the
  tail-latency gap are reasoned inferences, not tested hypotheses, and are labelled that way.
  I should re-read the report and the table against the CSVs myself before submitting, because
  models read percentile data badly.
