> **Claude draft, for Nilay to rewrite.** Skeleton written 2026-12-19/20 by Claude Code. Not Nilay's text, and not reviewed by him. Every number traces to a results file or commit (given in brackets). `[PLACEHOLDER]` marks numbers that don't exist yet. Cite only entries in `references.md`.
>
> **Venue and format:** TBD (open question with PM). **Length and date:** TBD.
>
> **Waiting on the test audit (added 2026-12-21, Claude Code).** These parts can't be written until Nilay's blind audit of the 101 test spans is done:
> - **Abstract:** the "Test audit" and "Implication" bullets.
> - **§1:** contribution 3.
> - **§4:** the test-audit protocol line. The protocol is drafted on `feat/test-audit-prep` (`research/test-audit/codebook-draft.md`, `README.md`) and is waiting on his codebook decisions.
> - **§5.4:** all of it.
> - **§6:** a limitation for the audit itself (one rater, self-agreement only).
> - **§7:** the whole conclusion.
>
> §2, §3, §5.1–5.3 and the other limitations don't depend on it. No numbers were added or changed in this note.

# Title options
1. True but Unsupported: How Hallucination Checkers Treat RAGTruth's `implicit_true` Spans
2. When the Hallucination Is Correct: Checker Behaviour and Label Quality for True-but-Unsupported Content in RAGTruth
3. Checking the Checkers' Labels: An Audit of RAGTruth's "Correct but Not in the Source" Spans

# Abstract (placeholder numbers marked)
- **The flag.** RAG hallucination benchmarks such as RAGTruth (niu2024) label content that isn't in the source as a hallucination even when it's true. RAGTruth marks such spans with an `implicit_true` flag.
- **Two questions:**
  - do open hallucination checkers flag these spans like other unsupported content?
  - are the flags themselves right?
- **The checkers.** On RAGTruth's training split we compare two checkers not trained on RAGTruth (MiniCheck-FT5, FactCG) with two trained on it (HHEM-2.1-Open, LettuceDetect).
- **Result.** The RAGTruth-free checkers flag `implicit_true` sentences 10.0–19.0 points less often than other unsupported sentences in QA and summarisation. RAGTruth's labels can't separate truth from subtlety, because only 84 label-matched controls exist.
- **Label pilot.** An AI-judged pilot of 60 labels confirms "true and not in the source" for 40% (95% CI 29–53%).
- **Test audit.** A blind hand audit of the 101 test-split spans finds `[PLACEHOLDER: audit result]`.
- **Implication.** We argue that `[PLACEHOLDER: conclusion after audit]`.

# 1. Introduction and research question
- **Motivation.** Checking each claim in an LLM answer against its source passage is the standard grounding check in RAG systems. Benchmarks for it must decide what to do with content that is true but absent from the source:
  - RAGTruth calls it a hallucination and adds a flag (niu2024);
  - FaithBench calls it "Benign" and scores it as consistent (bao2025);
  - VeriGray gives it its own "Out-Dependent" class (ding2025).
- **Research question** (from `research/question.md`, narrowed 2026-12-06): are RAGTruth's `implicit_true` spans actually correct, and does whether a detector flags them depend on its grounding rule (and its training data) rather than its skill?
- **Sub-questions.**
  - (RQ1) Do checkers flag `implicit_true` content less often than other unsupported content?
  - (RQ2) Does that depend on whether the checker was trained on RAGTruth?
  - (RQ3) How often are the flags right?
- **Contributions** (draft):
  1. Per-checker, span- and sentence-level rates on `implicit_true` spans, for checkers not trained on RAGTruth, across QA, summaries and data-to-text.
  2. Evidence that RAGTruth alone can't separate truth from subtlety.
  3. A codebook and pilot for auditing the flags, with a blind test-split audit `[PLACEHOLDER]`.
  4. Two undocumented training facts: LettuceDetect trains on these spans as positives, and HHEM-2.1-Open was trained on RAGTruth train.

# 2. Related work
`[Check: the numbers quoted from other papers in §2 and §3 (e.g. 40.5/94.9, 441/862, 15,090/2,700, 1,928/14,289) come from AI-reported notes; references.md confirmed titles, authors and years only. Check each number against the paper before citing.]`

**Faithfulness vs factuality.**
- Maynez et al. (maynez2020) separate intrinsic from extrinsic hallucination, and faithful from factual.
- Cao et al. (cao2022) find that about half of hallucinated entities in BART/XSum summaries are factual (441 of 862).

**LLM judges miss true-but-unsupported content.**
- Qi et al. (qi2025): GPT-4o detects 40.5% of factual hallucinations vs 94.9% of non-factual ones on FHSumBench.
- Peisakhovsky et al. (peisakhovsky2026) find "extrinsic correct" content is the most common false negative for four frontier LLMs.
- VeriGray (ding2025) reports that Out-Dependent sentences are mainly misclassified as faithful.
- All three are on summarisation, not RAG QA or data-to-text.

**RAGTruth-specific.**
- Gómez García (gomezgarcia2026, a preprint, not peer-reviewed) quantifies the `implicit_true` subclass: 13.5% of spans, with a span-recall cap of 90.5% if it is excluded.
- It tests one RAGTruth-trained detector under loss re-weighting.
- It doesn't check whether the labels are true, and doesn't test a detector that wasn't trained on RAGTruth.

**Checkers.**
- MiniCheck (tang2024) and FactCG (lei2025) are trained on NLI and synthetic data.
- LettuceDetect (kovacs2025) is trained on RAGTruth.
- HHEM-2.1-Open's RAGTruth training is stated in tamber2025 §2, not on its model card.
- Dubanowska et al. (dubanowska2025) show that task type alone drives much of RAGTruth's AUC, so we stratify by task.

**Controlled swaps.**
- Peisakhovsky et al. replace true facts with plausible false ones and see detection rise (peisakhovsky2026).
- WiCE (kamoi2023) supplies claim–evidence pairs for a sentence-deletion variant (Nilay's E′ pilot).

`[Nilay: rewrite in your words; add anything from your own reading of Gómez García.]`

# 3. Data
- **RAGTruth** (niu2024): 17,790 responses from six LLMs over QA, summarisation and data-to-text, with span labels in four types.
  - The official split is 15,090 train / 2,700 test responses (gomezgarcia2026 §2.1).
  - 1,928 of 14,289 spans are `implicit_true` (niu2024 Table 10).
- **Our counts (train only)** [`results/tables.md`, `claimcheck/data.py`, commit 4da7fa7]:
  - 1,821 Baseless spans flagged `implicit_true` across the three tasks;
  - 1,564 / 1,482 / 3,675 hallucinated train responses in QA / Summary / Data2txt [`results/lenient_existing.json`, branch `docs/lenient-rule-plan`, commit ff8d645].
- **Test split held out.** The 101 test `implicit_true` spans are kept back for the blind audit. All exploratory work uses train only, enforced by an assert in the loader and checked by a leak scan (`scripts/check_test_leak.py`).
- **Subtlety overlap.** In QA and Summary nearly every Subtle Baseless span is `implicit_true`; only 84 aren't [README, "Checks added after seeing the results"].

# 4. Methods
- **Units.**
  - Implicit: every train `implicit_true` Baseless span.
  - Control: a seed-0 sample of 500 other Baseless spans per task, plus every Data2txt Subtle control.
  - Clean: 300 sentences per task from clean responses.
- **Checkers and scoring.**
  - LettuceDetect predicts spans; "span hit" means a predicted span overlaps the gold span.
  - HHEM, MiniCheck-FT5 and FactCG score the sentence holding the span, using only sentences with no other labelled span. Support < 0.5 = flagged.
  - Every checker sees the generator's prompt.
- **Statistics.** Implicit minus control flag rate, with a 95% CI from a bootstrap over sources. Length bins and AUROC are sensitivity checks.
- **Pre-registration.** Predictions were committed before any checker ran (`PREDICTIONS-claude.md`; timing verified, VERIFICATION step 2).
- **Label pilot.** 60 train spans, two AI raters, a codebook committed first (TRUE / FALSE / IN_SOURCE / GENERIC / UNVERIFIABLE).
- **Controlled swap.** See 5.3.
- `[PLACEHOLDER: test audit protocol, codebook v2, self-agreement re-check]`.

# 5. Results
## 5.1 Checkers on `implicit_true` spans (train) [`results/tables.md`, commit 4da7fa7; numbers re-computed by Nilay, VERIFICATION step 4]

| Checker | Trained on RAGTruth? | QA | Summary | Data2txt |
|---|---|---|---|---|
| MiniCheck-FT5 | no | −16.7 [−27, −7] | −19.0 [−32, −7] | −4.7 [−10, +1] |
| FactCG-DeBERTa | no | −10.0 [−19, −2] | −17.4 [−29, −7] | not run |
| HHEM-2.1-Open | yes | −9.9 [−17, −2] | −8.0 [−19, +3] | −17.7 [−22, −13] |
| LettuceDetect (span hit) | yes | −4.6 [−8, −1] | −4.7 [−10, −0] | −13.3 [−17, −10] |

- **LettuceDetect.** Its QA/Summary gap disappears within span-length bins.
- **Data2txt.** Contrasts there are hard to read, because sentence checkers flag 48–60% of clean sentences.

## 5.2 Label pilot (60 train spans, AI raters) [`label-check/`, commit 4da7fa7]
- **Verdicts.** 24 TRUE (40%, 29–53%), 15 GENERIC, 9 IN_SOURCE, 5 FALSE, 7 UNVERIFIABLE.
- **Agreement.** κ = 0.91 between two raters running on the same model, so this is an upper bound.
- **Spot check.** Six verdicts were re-checked by Claude, and all six agree (VERIFICATION step 5).

## 5.3 Controlled true-vs-false swap (train)
[`research/swap-control/`, branch `feat/swap-control`: plan cf018a9, result 2f0e134; AI-built, not reviewed by Nilay]
- **Design.** Hold the sentence fixed and swap one fact from true to false. Pre-registered rule, codebook, gate (60 usable pairs) and predictions.
- **Yield.** 85 QA/Summary train candidates gave 34 confirmed-true originals (40%, 30–51%) and **29 usable pairs** (QA 7, Summary 22).
- **Outcome.** Under the gate, so no checker was scored and the predictions stay untested. On RAGTruth's natural data the controlled comparison can't be run at a useful size; a purpose-built set (e.g. the WiCE E′ pilot) is needed.
- `[Nilay: decide whether this is a result section or a footnote motivating E′.]`

## 5.4 Test-split audit
`[PLACEHOLDER: Nilay's blind hand audit of the 101 test implicit_true spans has not happened. No numbers. Planned: codebook with IN_SOURCE, GENERIC and contradicted-by-source verdicts, truth judged as of the source's date, a self-agreement re-check on a 30-span subset.]`

# 6. Limitations
- **Train only.** HHEM and LettuceDetect are in-sample there.
- **Subtlety confound.** It is unresolved in QA and Summary (84 controls).
- **Sentence-level dilution.** Sentence checkers judge whole sentences. Results rest on one fixed threshold (0.5) and a simple sentence splitter.
- **Smaller samples for two checkers.** MiniCheck ran on 150 units per cell. FactCG was added after the other results, on QA and Summary only.
- **Bootstrap.** It resamples sources, not generator models.
- **Label pilot.** It is AI-judged, small (60), and both raters are the same model. Only the Summary raters had the as-of-date rule.
- **Verification.** Five of seven verification steps were run by Nilay; the rest are Claude-checked or unverified.

# 7. Conclusion
`[PLACEHOLDER: after the test audit.]`
