# Predictions for the train-split detector exploration

Written by Claude Code (an AI assistant) on 2026-12-18, before any detector was run on RAGTruth. Committed before the first run, so `git log` shows the order.

These are **Claude's predictions**, made to keep the exploration honest. They are **not** Nilay's pre-registered P1/P2 for the 101-span test audit. Those stay his to write.

## Scope
- **Data.** RAGTruth train split only (`claimcheck/data.py` drops the test split on read and asserts that none got through). Nothing here touches the 101 test `implicit_true` spans.
- **Units.**
  - Every train span labelled Subtle or Evident Baseless Info: 1,821 flagged `implicit_true` ("implicit") and 6,045 not flagged ("control"). Of the controls, 1,500 are sampled for the main run (500 per task, seed 0), plus every Data2txt Subtle Baseless control.
  - Sentence-level checks use only "pure" sentences: the sentence holding the span, where no other labelled span touches it.
  - 300 sentences per task from clean responses (labels == [], quality == good, seed 0) give the false-alarm baseline.
- **Context.** The checker sees RAGTruth's `prompt` field, which is exactly what the generator saw, source included.

## Primary metrics, fixed now
- **Span-level detector (LettuceDetect).** A gold span is a *hit* if any predicted hallucination span overlaps it by at least 1 character. Hit rate = hits / spans. Secondary: the fraction of the gold span's characters that predicted spans cover.
- **Sentence-level checkers (HHEM-2.1-Open, MiniCheck).** A sentence is *flagged* if its support score is below 0.5. The threshold is fixed and not tuned.
- **Contrast.** Implicit minus control, within each task (QA, Summary, Data2txt). 95% CIs come from a bootstrap that resamples sources, since 6 responses share each source.
- **Secondary contrasts.**
  - Data2txt Subtle Baseless only: implicit vs not, the same label type on both sides.
  - Span-length bins, to check whether span length explains any gap.

## Predictions
- **P-A (checkers not trained on RAGTruth).** For HHEM and MiniCheck, implicit sentences are flagged **at least 10 points less often** than control sentences in at least 2 of the 3 tasks.
  - Why: both models carry world knowledge from pre-training, so true but unstated content tends to look "entailed". VeriGray reports a related low-recall result for out-dependent sentences.
  - **Refuted if:** the gap is under 5 points, or reversed, in 2 or more tasks.
- **P-B.** Implicit sentences are still flagged **more often** than clean sentences in all 3 tasks. The checkers notice *something* missing from the source, even when it's true.
  - **Refuted if:** implicit and clean flag rates overlap within 5 points in 2 or more tasks.
- **P-C (LettuceDetect, trained on RAGTruth train).** The implicit hit rate is **within 10 points** of the control hit rate, because those spans were training positives.
  - This is in-sample, so it only shows what the model learned. It says nothing about how well it generalises.
  - If LettuceDetect's held-out validation slice can be recovered from its code, the same contrast is reported on that slice separately.
- **P-D.** The Data2txt Subtle-only contrast goes the same way as P-A for the sentence-level checkers.

## What would change the plan
- If P-A is refuted (the checkers flag true-but-unsupported content as often as other unsupported content), the "checkers leak world knowledge" story is weak on RAGTruth. The audit then matters mainly for label quality, not detector behaviour.

## Amendment 1 (2026-12-18, ~01:15, before any MiniCheck run; the LettuceDetect and HHEM runs are in progress, and no results had been analysed)
A detector-training audit (`detector-audit.md`) changed which checkers count as out-of-sample:
- **HHEM-2.1-Open was trained on RAGTruth train.** Its card doesn't say so, but a Vectara-coauthored paper does: arXiv 2505.04847v2 §2, "trained using the RAGTruth training set among other datasets". So HHEM is **in-sample** here, like LettuceDetect. P-A no longer applies to HHEM, and HHEM results are reported as in-sample.
- **LettuceDetect v1 has no held-out train slice.** The weights were uploaded on 2025-02-10, before the 10% dev split was added to the code (2025-03-21), so the conditional part of P-C is dropped.
- **P-A and P-B now apply to MiniCheck-Flan-T5-Large.** Its training data is ANLI plus synthetic C2D/D2C, with no RAGTruth. If time allows, also FactCG-DeBERTa-v3-L (RAGTruth-free per its paper).
  - MiniCheck runs on the same pure-sentence units. If CPU time is short, it runs on a stratified subsample: up to 150 sentences per (task, group) cell, seed 0, fixed before scoring. The table will say which was used.
- **New prediction P-E.** In-sample checkers (LettuceDetect, HHEM) show a **smaller** implicit-vs-control gap than MiniCheck. Training on RAGTruth teaches them to flag implicit spans.
  - **Refuted if:** MiniCheck's gap is no larger than both in-sample gaps in 2 or more tasks.

## Note added 2026-12-18 ~03:20 (after review; the text above is unchanged)
- **Amendment 1 says "no results had been analysed". That's not quite accurate.** Before it was written, a smoke-test table had been printed, covering at most 20 items per checker, from one task (Summary): LettuceDetect hit 7 of 7 spans in both groups, and HHEM flagged 9 of 20 implicit sentences. That's far too little to inform the amendment, but it was seen.
- **Added after the results** (exploratory, not predicted):
  - the fragment sensitivity check
  - AUROC
  - the Subtle-only contrast (`*-subtle-extra.jsonl`)
  - the same-units test of P-E (`results/pe_same_units.json`)

## Amendment 2 (2026-12-18 ~03:15, before the FactCG run; the results for the other three checkers are known)
- **Second RAGTruth-free checker:** FactCG-DeBERTa-v3-L. Because the other results are already known, this is a **robustness check, not a fresh prediction test**.
- **Scope, fixed now.** CPU time is about 7.5 s per item, so FactCG scores only the implicit and control cells in QA and Summary (591 sentences). These are exactly the sentences MiniCheck scored, from the same seed-0, 150-per-cell sample. Same 0.5 threshold.
- **What counts as replicating P-A:** FactCG's implicit-minus-control gap is at least 10 points in both QA and Summary.
