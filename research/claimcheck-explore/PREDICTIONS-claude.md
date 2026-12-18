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
