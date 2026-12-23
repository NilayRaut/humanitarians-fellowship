# Lenient-rule AUROC: results (train)

Run 2026-12-23 by Claude Code: `scripts/lenient_auroc.py` → `results/lenient_auroc.{json,md}`. The plan and predictions were committed first, in `lenient-auroc-plan.md` (commit d5a6f78). **AI-run, not yet reviewed by Nilay.** Train split, existing scores, sentence level. HHEM and LettuceDetect are in-sample here.

**Sanity check.** A(c,i) reproduces the earlier `results/auroc.json` values for HHEM and MiniCheck exactly (0.556 / 0.562 / 0.656; 0.620 / 0.625 / 0.571).

## Result

| Checker | Task | strict | L1 | L2 | A(c,i): control vs implicit [95% CI] |
|---|---|---|---|---|---|
| LettuceDetect | QA | 0.957 | 0.956 | 0.963 | 0.583 [0.54, 0.62] |
| LettuceDetect | Summary | 0.974 | 0.974 | 0.977 | 0.569 [0.51, 0.62] |
| LettuceDetect | Data2txt | 0.948 | 0.949 | 0.962 | 0.621 [0.59, 0.65] |
| HHEM-2.1-Open | QA | 0.894 | 0.894 | 0.901 | 0.556 [0.52, 0.60] |
| HHEM-2.1-Open | Summary | 0.889 | 0.887 | 0.889 | 0.562 [0.51, 0.62] |
| HHEM-2.1-Open | Data2txt | 0.773 | 0.792 | 0.798 | 0.656 [0.63, 0.69] |
| MiniCheck-FT5 | QA | 0.794 | 0.826 | 0.830 | 0.620 [0.56, 0.68] |
| MiniCheck-FT5 | Summary | 0.874 | 0.881 | 0.883 | 0.625 [0.56, 0.69] |
| MiniCheck-FT5 | Data2txt | 0.819 | 0.822 | 0.832 | 0.571 [0.50, 0.63] |
| FactCG | QA | – | – | – | 0.599 [0.54, 0.66] |
| FactCG | Summary | – | – | – | 0.645 [0.58, 0.71] |

The full table, with the pairwise AUROCs, CIs, unit counts and weights, is in `results/lenient_auroc.md`. Natural train counts of pure sentences (implicit / control / clean sentences of good clean responses): QA 535 / 761 / 27,139; Summary 141 / 850 / 18,787; Data2txt 657 / 2,549 / 16,020.

## What it shows
1. **The rule doesn't change the checker order.** Within each task, the order is the same under strict, L1 and L2: LettuceDetect, then HHEM, then MiniCheck in QA and Summary; LettuceDetect, then MiniCheck, then HHEM in Data2txt. In Summary, HHEM and MiniCheck are within 0.015 under every rule, and no CI was computed for the mixed AUROCs, so their order there is not settled.
2. **The rule moves sentence-level AUROC by at most 0.036.** The largest moves are MiniCheck in QA (strict 0.794 → L2 0.830) and HHEM in Data2txt (0.773 → 0.798). Both happen where `implicit_true` sentences are a large share of the hallucinated ones (QA w = 0.41) and the checker separates them from clean text poorly (MiniCheck QA: A(i,k) = 0.744 vs A(c,k) = 0.830).
3. **No checker separates `implicit_true` sentences well from other unsupported ones.** All four rank other unsupported sentences above `implicit_true` ones only weakly: A(c,i) runs 0.56–0.66, against 0.80–0.98 for control vs clean. The A(c,i) CIs overlap across checkers. LettuceDetect, which was trained to flag these spans, is not the closest to 0.5 (prediction P4 failed), but it isn't the furthest either: it is closer than MiniCheck and FactCG in QA, and closer than HHEM in Data2txt.

   *Correction 2026-12-23 (after review):* an earlier version said LettuceDetect's A(c,i) was "no closer to 0.5 than the others'", which the table contradicts. It also read the result as behaviour toward true content. The `implicit_true` group is only about a third confirmed true in the AI label pilots.

## Prediction check (Claude's predictions in `lenient-auroc-plan.md`)
- **P1** (same order under all three rules): **held** in all three tasks. Summary's HHEM vs MiniCheck gap is small (see 1).
- **P2** (|L1 − strict| < 0.02 everywhere): **failed** for MiniCheck in QA (0.032). Held for the other eight cells.
- **P3** (L2 ≥ strict everywhere): **held** in all 9 cells.
- **P4** (LettuceDetect's A(c,i) closest to 0.5): **failed** in all three tasks. HHEM is closer in QA and Summary, MiniCheck in Data2txt.

## Limits
- Train only. HHEM and LettuceDetect saw these labels in training.
- Sentence level, on pure sentences only. Response-level precision and recall are not computed (`lenient-rule-plan.md`).
- MiniCheck ran on 150 units per group, and FactCG has no clean units, so it has no strict/L1/L2 figures.
- "Clean" means sentences of good-quality responses with no labels. Unlabelled sentences inside hallucinated responses are left out.
- L1 relabels every `implicit_true` span as supported. The AI label checks confirm only 27–40% of them as true and absent from the source, so an **audited** rule (relabel only spans confirmed TRUE) could differ. It needs the test audit.
- The mixed AUROCs (strict, L1) have no CI of their own. Only the pairwise AUROCs were bootstrapped.
