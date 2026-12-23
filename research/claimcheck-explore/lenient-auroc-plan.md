# Lenient-rule AUROC: plan and predictions (written before running)

Written 2026-12-23 by Claude Code, before `scripts/lenient_auroc.py` was run. Train split only, existing checker scores only (no checker re-run). **AI-run, not yet reviewed by Nilay.** These predictions are Claude's, not Nilay's.

## Question
Does treating RAGTruth's `implicit_true` spans as supported (lenient rule L1) or leaving them out (L2), instead of as hallucinations (strict), change how well each checker separates hallucinated from clean sentences, or the order of the checkers?

## Units and scores (same as the claim-check exploration, commit 4da7fa7)
- Pure sentences from `select_units` (seed 0): `implicit` (all), `control` (500 per task), `clean` (300 per task). MiniCheck and FactCG scored a 150-unit subsample per group.
- Hallucination score: `1 − support` for HHEM, MiniCheck, FactCG. LettuceDetect: highest confidence of any predicted span that overlaps the sentence, 0 if none.

## Metrics
Three pairwise AUROCs per checker and task. They don't depend on how many units of each group were sampled.
- **A(c,k):** control above clean.
- **A(i,k):** implicit above clean.
- **A(c,i):** control above implicit.

The three rules are then exact weighted mixes of these, using the natural train counts of pure sentences (before sampling):
- **strict:** positives = implicit + control, negatives = clean → w·A(i,k) + (1−w)·A(c,k), where w = implicit / (implicit + control).
- **L1:** positives = control, negatives = clean + implicit → v·A(c,i) + (1−v)·A(c,k), where v = implicit / (implicit + clean).
- **L2:** positives = control, negatives = clean → A(c,k).

95% CIs come from a bootstrap over units (1,000 resamples, seed 0) on the pairwise AUROCs. FactCG has no clean units, so only A(c,i) is reported for it.

## Predictions (Claude's)
- **P1.** Within each task, the order of the checkers by AUROC is the same under strict, L1 and L2.
- **P2.** |L1 − strict| < 0.02 for every checker and task, because implicit sentences are a small share of all clean-response sentences, so v is small.
- **P3.** L2 ≥ strict for every checker and task, because implicit sentences are flagged less than control sentences.
- **P4.** LettuceDetect's A(c,i) is the closest to 0.5 of the checkers, because it was trained to flag implicit spans as hallucinations.

## Limits known in advance
- HHEM-2.1-Open and LettuceDetect were trained on RAGTruth train, so their train numbers are in-sample.
- Sentence-level only. Response-level precision and recall need every response scored (`lenient-rule-plan.md`).
- The `implicit_true` label is itself only 27–40% confirmed true in the AI label checks, so "L1" relabels some false and in-source content too.
