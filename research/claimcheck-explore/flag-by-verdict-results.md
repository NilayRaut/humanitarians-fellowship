# Checker flags by label-pilot verdict: results (train)

Run 2026-12-23 by Claude Code: `scripts/flag_by_verdict.py` → `results/flag_by_verdict.{json,md}`. The plan and predictions were committed first (`flag-by-verdict-plan.md`, commit 6e9b7b2). **AI-run, not yet reviewed by Nilay. The verdicts are AI-judged** (two raters per span, same model family, not re-checked by a human). Train split; HHEM and LettuceDetect are in-sample.

All 180 pilot spans matched a train unit. LettuceDetect covers all 180. The sentence checkers cover only spans whose sentence is pure and was scored: HHEM 144, MiniCheck 76, FactCG 62.

## Result (all tasks pooled; flag rate, Wilson 95% CI)

| Checker | TRUE (label right) | IN_SOURCE (source states it) | GENERIC | UNVERIFIABLE | FALSE / CONTRADICTED |
|---|---|---|---|---|---|
| LettuceDetect (span hit) | 96% [88, 99] (54/56) | 83% [69, 91] (38/46) | 88% (42/48) | 88% (15/17) | 100% (13/13) |
| HHEM-2.1-Open | 68% [53, 80] (30/44) | 51% [36, 67] (19/37) | 67% (24/36) | 60% (9/15) | 58% (7/12) |
| MiniCheck-FT5 | 68% [50, 81] (21/31) | 44% [25, 66] (8/18) | 60% (6/10) | 57% (4/7) | 80% (8/10) |
| FactCG | 71% [53, 85] (20/28) | 67% [39, 86] (8/12) | 38% (3/8) | 50% (2/4) | 80% (8/10) |

The per-task table is in `results/flag_by_verdict.md`. The biggest per-task contrast is HHEM in QA: TRUE 87% (13/15) vs IN_SOURCE 18% (2/11).

## What it shows
- **All four checkers flag IN_SOURCE spans less often than TRUE spans** (by about 5–23 points). For an IN_SOURCE span, not flagging is the right call, because the source does state it. So part of the checkers' "leniency" toward the `implicit_true` group may simply be correct behaviour on mislabelled spans.
- **Spans confirmed true and absent from the source are flagged at high rates** (68–96%). These are close to the rates for other unsupported content (HHEM control: QA 71%, Summary 61%, Data2txt 90%; `tables.md`). So on these samples there's no sign that the checkers are lenient *because* the content is true.
- **This is suggestive, not established.** In every checker, the TRUE and IN_SOURCE CIs overlap. n is small, the verdicts are AI-judged, and the pilots sampled tasks equally, so these pooled rates are not population rates.

## Prediction check (Claude's)
- **F1** (HHEM: IN_SOURCE at least 10 points below TRUE): **held** (51% vs 68%, −17 points; CIs overlap).
- **F2** (LettuceDetect: IN_SOURCE below TRUE): **held** (83% vs 96%).
- **F3** (HHEM: GENERIC at least as high as TRUE): **failed** narrowly (67% vs 68%).

## Limits
- Small cells. The sentence checkers see only pure, scored sentences: HHEM 144 of 180, MiniCheck 76, FactCG 62.
- AI verdicts only. The test audit's human verdicts are needed before this can be a result.
- No test of the difference was run, so overlapping Wilson CIs are the only uncertainty shown.
