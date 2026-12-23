# Checker flags by label-pilot verdict: plan and predictions (written before running)

Written 2026-12-23 by Claude Code, before `scripts/flag_by_verdict.py` was run. Train split only, existing checker scores and existing pilot verdicts only. **AI-run, not yet reviewed by Nilay. The predictions are Claude's.**

## Why
The claim-check exploration measured checkers on spans carrying RAGTruth's `implicit_true` flag. The two AI label pilots (v1, 60 spans; v2, 120 spans) found that only about a third of flagged spans are confirmed true and absent from the source. The rest are in the source, filler, false or uncheckable. So a lower flag rate on the flag group could come from truth, from subtlety, or from the span actually being supported. This cross-tab asks which pilot verdicts the checkers go easy on.

## Method
- Join the 180 pilot spans (`label-check/sample.json` + `resolved.tsv`, `label-check-v2/sample.json` + `resolved.tsv`) to the existing checker outputs by response id and span offsets.
- **LettuceDetect span hit:** available for every span whose response was scored.
- **HHEM, MiniCheck, FactCG sentence flag** (support < 0.5): only for spans whose sentence is pure and was scored. n is reported per cell.
- Groups: TRUE, IN_SOURCE, GENERIC, UNVERIFIABLE, and FALSE + CONTRADICTED_BY_SOURCE together. Pooled over tasks, plus by task where n ≥ 10.
- Flag rate with Wilson 95% CI. Main contrast: IN_SOURCE minus TRUE.

## Predictions (Claude's)
- **F1.** HHEM flags IN_SOURCE spans less often than TRUE spans, by at least 10 points.
- **F2.** LettuceDetect's span-hit rate is lower for IN_SOURCE than for TRUE.
- **F3.** HHEM flags GENERIC spans at least as often as TRUE spans.

## Limits known in advance
- Small n per cell. The pilots sampled equal numbers per task, so pooled rates are not population rates.
- The verdicts are AI-judged and not re-checked by a human.
- HHEM and LettuceDetect are in-sample on train.
