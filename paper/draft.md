> **Status: preliminary empirical draft, revision 2, 2026-12-23.**
> - Train-split analyses are complete. The test-split audit has not started, so every result that depends on it is marked `[DATA NEEDED]`.
> - Venue, length and date are not set yet `[AUTHOR DECISION: venue and format]`.
> - Numbers trace to the result files and commits in `evidence.md`.
> - The review findings and what was done about each are in `review.md`.
> - **Human review so far:** Nilay R. re-computed Table 1 (verification step 4). Tables 2, 4 and 5 and the swap result have not had human review.
> - Drafted with AI assistance; see the authorship note at the end.

# How Often Is RAGTruth's `implicit_true` Flag Right, and How Do Hallucination Checkers Treat Flagged Spans?

**Nilay R.** · Humanitarians AI

## Abstract

RAGTruth, a benchmark for hallucination in retrieval-augmented generation (RAG), labels content that is absent from the source as a hallucination even when annotators judged it correct, and marks such spans with an `implicit_true` flag. Other benchmarks treat that content as consistent, or give it a class of its own. We ask two questions: how often the flag is right, and how hallucination checkers treat the spans that carry it.

**Is the flag right?** AI-judged pilots on 180 training-split spans, sampled equally from three tasks and judged by two LLM raters each, gave this split:
- **Confirmed right:** 31% are true and absent from the source (about 27% when reweighted to the training split's task mix).
- **Confirmed wrong:** 33% are stated in the source, contradicted by it, or false.
- **Undetermined:** 36% are filler or couldn't be checked.

**How do checkers treat flagged spans?** On the training split we compare four open checkers:
- **Gap.** Two checkers not trained on RAGTruth flag these spans 10.0–19.0 percentage points less often than other unsupported content in question answering (QA) and summarisation.
- **Separation.** No checker separates flagged spans from other unsupported content well (AUROC 0.56–0.66).
- **Verdict cross-tab.** On the pilot spans, all four checkers flag spans judged *in the source* less often than spans judged true. Spans judged true are flagged at rates close to other unsupported content.
- **Scoring rule.** Treating flagged spans as supported, or leaving them out, moves sentence-level AUROC by at most 0.036.

So the checkers' lower flag rate on this group has at least three candidate explanations: the content is true, it is subtle, or it is actually supported. Within RAGTruth these can't yet be separated; the evidence so far points to the third more than the first.

A pre-registered, single-auditor hand audit of the 101 test-split spans will replace the AI pilot estimates `[DATA NEEDED: share confirmed right / wrong / undetermined, by task]`.

## 1. Introduction

Checking each claim in a model's answer against the passage it cites is the standard grounding test for RAG systems. A grounding benchmark has to decide what to do with a claim that is correct but that the source doesn't state:
- **RAGTruth** (niu2024) counts it as a hallucination ("Baseless Info") and adds an `implicit_true` flag to record that annotators judged it correct.
- **FaithBench** (bao2025) calls it "benign" ("clearly a hallucination, but supported by world knowledge") and groups it with consistent content in its evaluation.
- **VeriGray** (ding2025) gives it its own "Out-Dependent" class.

The choice changes which outputs count as errors. Under a lenient reading, for example, 49 of RAGTruth's 943 hallucinated test responses (5.2%) would count as clean.

Prior work shows that LLM judges in summarisation struggle with factual-but-unfaithful content (qi2025; peisakhovsky2026; ding2025). For RAGTruth, Gómez García (gomezgarcia2026) shows that `implicit_true` spans are 13.5% of gold spans, and that a detector which never flags them is capped at 90.5% character-overlap span recall. That analysis treats the flag as correct and studies one RAGTruth-trained detector. To our knowledge, no prior work checks whether the flag is right, or how checkers trained without RAGTruth treat flagged spans.

Research questions:
- **RQ1.** Do hallucination checkers flag `implicit_true` spans less often than other unsupported content?
- **RQ2.** Does that depend on whether the checker was trained on RAGTruth, and on the scoring rule?
- **RQ3.** How often is the flag right?

We treat RQ3 as the main question, because the answers to RQ1–2 depend on what the flag actually marks.

Contributions:
1. **Label check.** A codebook for auditing the flag, two AI-judged pilots (180 train spans), and a pre-registered hand audit of the 101 test spans `[DATA NEEDED]`.
2. **Checker gaps.** Per-checker, per-task flag-rate gaps and AUROCs on flagged spans, for two checkers trained on RAGTruth and two not. A cross-tab of checker flags against the pilot verdicts.
3. **Scoring rule.** A lenient-rule analysis of how far the scoring convention moves sentence-level AUROC.
4. **Swap feasibility.** Evidence that, under our pre-registered candidate rule, RAGTruth's training split yields too few true-vs-false swap pairs to test truth while holding subtlety fixed.
5. **Training facts.** Two that the checkers' model cards don't state: LettuceDetect trains on flagged spans as positives, and HHEM-2.1-Open was trained on RAGTruth's training split. The second is stated in tamber2025, §2.

## 2. Related work

**Faithfulness and factuality.** Maynez et al. (maynez2020) separate intrinsic hallucinations, which contradict the source, from extrinsic ones, which add information the source lacks. They also separate faithfulness from factuality: an extrinsic hallucination can be factual. Cao et al. (cao2022) quantify this for entities in XSum summaries. Of 862 extrinsic hallucinated entities in their annotated set, 441 are factual and 421 are not (Table 3).

**Judges miss true-but-unsupported content.** All three studies below are on summarisation, not RAG question answering or data-to-text.
- **Qi et al.** (qi2025) build FHSumBench. They find that LLM judges detect clearly non-factual content more easily than content that is factually accurate but unfaithful (§5, RQ3, Figure 4).
- **Peisakhovsky et al.** (peisakhovsky2026) analysed 150 undetected inconsistencies per model. "Extrinsic Correct" was the most common category of miss across all models tested (§6, Figure 5).
- **VeriGray** (ding2025) reports that zero-shot LLMs without external knowledge "struggle to detect Out-Dependent unfaithfulness" (Conclusion).

**RAGTruth's conflation.** Gómez García (gomezgarcia2026), a preprint not yet peer-reviewed, measures the `implicit_true` subclass (1,928 of 14,289 gold spans) and its effect on span-level scoring, and tests a RAGTruth-trained detector under loss re-weighting. It doesn't check whether the flagged content is true, and it doesn't test checkers trained without RAGTruth.

**The checkers.**
- **MiniCheck** (tang2024) is trained on synthetic claim–document data (C2D, D2C) plus a 21K subset of ANLI (§3–4).
- **FactCG** (lei2025) is trained on synthetic multi-hop data (CG2C) with ANLI, following MiniCheck. It uses RAGTruth's validation set only for analysis (§4.1).
- **LettuceDetect** (kovacs2025) is a token classifier trained on RAGTruth.
- **HHEM-2.1-Open** was trained on RAGTruth's training split (tamber2025, §2). Its model card doesn't say so.
- **Task type.** Dubanowska et al. (dubanowska2025) show that a classifier using only the task type (data-to-text → hallucinated) is a strong baseline on RAGTruth (Table 3). We therefore report every result by task.

**Controlled swaps.** Changing a true fact into a plausible false one while holding the sentence fixed isolates truth from style (peisakhovsky2026). WiCE (kamoi2023) supplies real claim–evidence pairs from which such contrasts can be built.

## 3. Data

RAGTruth (niu2024) holds responses from six LLMs to QA, summarisation and data-to-text prompts, with span-level labels of four types: Evident or Subtle, crossed with Baseless Info or Conflict. The official split is 15,090 training and 2,700 test responses (gomezgarcia2026, §2.1; reproduced from the released files).

- **Flagged spans.** 1,928 of the 14,289 labelled spans carry `implicit_true`: 1,827 in train and 101 in test.
  - In train, 1,821 of the 1,827 are Baseless. The analyses use only these; the 6 flagged non-Baseless spans are left out.
  - The 101 test spans are 44 Data2txt, 46 QA and 11 Summary. 99 are Subtle Baseless.
- **Train only.** All exploratory analysis uses the training split.
  - The loader asserts that no test row is read.
  - A leak scan checks every committed file for 20-character windows of test spans.
- **Subtlety overlap.** In QA and summarisation almost every Subtle Baseless span carries the flag. Only 84 subtle, unflagged spans exist across the two tasks, and only 47 of them sit in pure sentences (§4.1). So within RAGTruth, "flagged" and "subtle" are nearly the same group there.

## 4. Methods

### 4.1 Units
A unit is a sentence, found with one simple splitter applied to every group so that splitting errors are shared.
- **Implicit:** a sentence containing a flagged Baseless span.
- **Control:** a sentence containing another Baseless span.
- **Clean:** a sentence from a response with no labels and good quality.

Sentence checkers are scored only on *pure* sentences, where no other labelled span touches the sentence.

**Sample.** Fixed with seed 0:
- every implicit span;
- 500 control spans per task, plus every Data2txt Subtle control;
- 300 clean sentences per task.

**What this gives.**
- **Pure implicit units in train:** 535 / 141 / 657 for QA / Summary / Data2txt.
- **MiniCheck** was run on a 150-unit subsample per group. This was a CPU-time choice, not a powered design.
- **FactCG** was added after the other results were known, as a robustness check on QA and Summary implicit and control units.
- **LettuceDetect's span-hit rate** uses every Baseless span, not only pure ones (n = 800 / 161 / 860 implicit).

### 4.2 Checkers and scores
- **Sentence checkers.** HHEM-2.1-Open, MiniCheck-FT5 and FactCG-DeBERTa give a support score for the sentence, with the generator's full prompt as context. A sentence counts as flagged when support < 0.5.
- **LettuceDetect** predicts spans:
  - **Span hit:** a predicted span overlaps the gold span.
  - **Sentence flag:** a predicted span overlaps the pure sentence.
  - **AUROC score:** the highest confidence of any predicted span overlapping the sentence, and 0 if none does.

### 4.3 Statistics and what was pre-registered
The main contrast is the implicit flag rate minus the control flag rate, by task, with a 95% CI from a bootstrap that resamples sources. CIs are per comparison and unadjusted for the roughly 40 contrasts computed. The analysis is exploratory.

**Pre-registration.** Predictions were written by Claude Code (the AI system that built the pipeline) and committed before any checker ran:
- the main contrast (P-A, P-B);
- LettuceDetect's gap (P-C);
- span-length bins;
- the Data2txt Subtle-only contrast (P-D).

**Amendment 1** reclassified HHEM as in-sample and added P-E. It was written after a smoke test of at most 20 items had been seen.

**Added after the results:**
- the fragment check;
- AUROC;
- the QA/Summary Subtle-only contrast;
- the same-units paired test of P-E;
- FactCG.

The lenient-rule analysis (§4.4) and the verdict cross-tab (§4.6) each had their own plan and predictions committed before running (also written by Claude Code). Table 3 lists every prediction and its outcome.

### 4.4 Lenient rules
Three scoring conventions are compared:
- **Strict:** implicit and control sentences are positives; clean sentences are negatives.
- **L1:** implicit sentences become negatives.
- **L2:** implicit sentences are left out.

**Pairwise AUROCs.** Three are computed:
- A(c,k): control vs clean;
- A(i,k): implicit vs clean;
- A(c,i): control vs implicit.

They don't depend on the sampling ratios.

**The three rules as mixtures.** Each rule's AUROC is an exact weighted mix of the pairwise AUROCs, using the natural train counts of pure sentences:
- **Strict:** w·A(i,k) + (1−w)·A(c,k), where w is the implicit share of the positives.
- **L1:** v·A(c,i) + (1−v)·A(c,k), where v is the implicit share of the negatives.
- **L2:** A(c,k).

Only the pairwise AUROCs have bootstrap CIs (1,000 resamples). The mixed AUROCs don't.

### 4.5 Label pilots and the test audit
**AI pilots.** Two pilots judged train flagged spans against a codebook committed first.
- **v1:** 60 spans, 20 per task, seed 0.
- **v2:** 120 new spans, 40 per task, seed 1. It adds a CONTRADICTED_BY_SOURCE verdict, and judges truth as of the source's date for every task. v1 applied the date rule to Summary only.

**Raters.** Each span was judged by two LLM raters with web search, from the same model family as the system that built the pipeline. TRUE and FALSE required a reference URL.

**Resolution rule.** When the raters differ, the span counts as TRUE only if both said TRUE; otherwise the non-TRUE verdict wins, and rater 1's verdict wins when neither said TRUE. This is conservative about confirming the flag.

**Test audit.** The audit of the 101 test spans is by one human auditor, under a codebook fixed before any span is shown:
- six verdicts;
- truth judged as of the article's date;
- TRUE and FALSE need a reference the auditor opened, from a three-tier list;
- a mixed span is judged on its main claim.

**Audit procedure.**
- **What the auditor knows.** Every span carries the flag, so the audit is not blind to RAGTruth's label. The auditor had seen 6 of the spans before, and the tool records this per span.
- **Before judging.** Predictions for the audit, whose wording and numbers were generated with an AI assistant, are committed before a 10-span timed pilot, which sets the time limit per span.
- **Self-agreement.** 30 random spans are re-judged at least three days later, with the earlier answers hidden.
- **What gets published.** Only counts and agreement figures, never test text.

`[DATA NEEDED: pilot timing and final time limit]`

### 4.6 Checker flags by pilot verdict
**Join.** The 180 pilot spans were joined to the existing checker outputs:
- **LettuceDetect span hit:** available for all 180.
- **Sentence checkers:** only where the span's sentence is pure and was scored. That gives HHEM 144, MiniCheck 76, FactCG 62.

**Output.** Flag rates by resolved verdict, with Wilson 95% CIs. No test of differences was run.

### 4.7 Controlled swap
For a QA or Summary span confirmed true, a minimally edited false version would hold style and subtlety fixed. The pre-registered candidate rule:
- the edited fact is absent from the source (substring test);
- pure sentences only;
- swappable names, numbers or months.

A gate of 60 usable pairs was set before building any pairs.

## 5. Results

### 5.1 Is the flag right? (RQ3, AI pilots)

| Resolved verdict | QA (n = 60) | Summary (n = 60) | Data2txt (n = 60) | Pooled (n = 180) |
|---|---|---|---|---|
| TRUE: confirmed right | 21 | 25 | 10 | 56 (31%) |
| IN_SOURCE | 16 | 13 | 17 | 46 (26%) |
| FALSE or CONTRADICTED_BY_SOURCE | 1 | 11 | 1 | 13 (7%) |
| GENERIC (filler) | 21 | 7 | 20 | 48 (27%) |
| UNVERIFIABLE | 1 | 4 | 12 | 17 (9%) |

Table 4: v1 + v2 combined. v1 alone: 24/60 TRUE (40%). v2 alone: 32/120 (27%).

**Three-way split.** Of the 180 spans:
- **Confirmed right:** 56 (31%; Wilson 95% CI 25–38%).
- **Confirmed wrong:** 59 (33%). The source states it, contradicts it, or it is false.
- **Undetermined:** 65 (36%). Filler, or couldn't be checked.

**By task.** The pilots sampled the tasks equally, so the pooled shares aren't population shares.
- **Reweighting.** Weighted to the train mix of flagged Baseless spans (QA 800 / Summary 161 / Data2txt 860), the estimates are about 27% TRUE, 27% IN_SOURCE, 32% GENERIC and 3% FALSE or contradicted.
- **Where errors sit.** False content is almost all in Summary (11 of 13). Filler is mostly in QA and Data2txt.
- **Codebooks.** The pooled interval ignores the codebook change between v1 and v2.

**Bounds.**
- **Resolution rule.** It lowers TRUE. Counting a span as TRUE when either rater said so gives 66/180 (37%).
- **Agreement.** κ = 0.91 (v1) and 0.84 (v2). Both raters come from one model family, so these are upper bounds.
- **Human review.** No pilot verdict has been checked by a human.

### 5.2 Checkers flag flagged spans less often (RQ1, RQ2)

Table 1 gives the implicit-minus-control difference in flag rate, in percentage points, with 95% CIs.

| Checker | Trained on RAGTruth | QA | Summary | Data2txt |
|---|---|---|---|---|
| MiniCheck-FT5 | no | −16.7 [−27, −7] | −19.0 [−32, −7] | −4.7 [−10, +1] |
| FactCG-DeBERTa | no | −10.0 [−19, −2] | −17.4 [−29, −7] | not run |
| HHEM-2.1-Open | yes (in-sample) | −9.9 [−17, −2] | −8.0 [−19, +3] | −17.7 [−22, −13] |
| LettuceDetect, sentence flag | yes (in-sample) | −3.0 [−7, +2] | −3.9 [−9, +1] | −13.0 [−17, −9] |
| LettuceDetect, span hit* | yes (in-sample) | −4.6 [−8, −1] | −4.7 [−10, −0] | −13.3 [−17, −10] |

\*All Baseless spans, not only pure sentences.

**RQ1.** In QA and summarisation, both RAGTruth-free checkers flag flagged spans 10–19 points less often than other unsupported content, and every CI excludes zero.

**RQ2: does training on RAGTruth matter?** The comparison is not settled.
- **Point estimates.** MiniCheck's gaps are larger than the in-sample checkers' in QA and Summary, but FactCG in QA (−10.0) matches HHEM (−9.9).
- **Paired test.** A paired test on the same sentences (added after the results) finds MiniCheck's gap larger than LettuceDetect's in QA and Summary (−12.0 [−23, −1]; −13.8 [−27, −1]). Against HHEM the difference is not significant (−7.3 [−20, +4]; −12.2 [−26, +1]). In Data2txt the order reverses (+11.3 [+2, +21] vs LettuceDetect).
- **Confounds.** With two checkers per group, training data is confounded with:
  - architecture;
  - output type (span vs sentence);
  - sample size;
  - in-sample scoring.
- **Data2txt.** It is hard to read either way, because sentence checkers flag 48–60% of *clean* sentences there.

**Span length.** Flagged spans are shorter than control spans, and a short span inside a long sentence barely moves a sentence score. Gaps differ by length bin, and most bins have wide CIs.
- **MiniCheck** has its largest gaps for spans under 30 characters: −32.9 (QA), −24.1 (Summary). Several of its longer bins cross zero.
- **HHEM** in QA and Summary also shrinks to near zero for spans of 60+ characters (−1.6, +1.3).
- **LettuceDetect's** QA and Summary span-hit gaps fall within ±8 points in every bin, and every bin's CI includes zero.

So the gaps are consistent with a length or dilution effect, as well as with a truth or subtlety effect. A length-stratified estimate for every checker is future work.

**Subtlety.** On the 47 subtle, unflagged controls in pure sentences, the contrasts are uninformative:
- MiniCheck: −0.9 [−22, +29] (QA, n = 18) and −18.5 [−39, +3] (Summary, n = 29).
- HHEM Summary: +8.2 [−14, +28].

The pre-specified Data2txt Subtle-only contrast keeps HHEM's gap (−20.1 [−25, −15]) but not MiniCheck's (−4.2 [−11, +3]).

### 5.3 Which flagged spans do checkers go easy on? (verdict cross-tab)

| Checker | TRUE | IN_SOURCE | GENERIC | UNVERIFIABLE | FALSE / CONTRA |
|---|---|---|---|---|---|
| LettuceDetect (span hit) | 96% [88, 99] (54/56) | 83% [69, 91] (38/46) | 88% (42/48) | 88% (15/17) | 100% (13/13) |
| HHEM-2.1-Open | 68% [53, 80] (30/44) | 51% [36, 67] (19/37) | 67% (24/36) | 60% (9/15) | 58% (7/12) |
| MiniCheck-FT5 | 68% [50, 81] (21/31) | 44% [25, 66] (8/18) | 60% (6/10) | 57% (4/7) | 80% (8/10) |
| FactCG | 71% [53, 85] (20/28) | 67% [39, 86] (8/12) | 38% (3/8) | 50% (2/4) | 80% (8/10) |

Table 5: flag rate by AI pilot verdict, pooled over tasks.

**What the table shows.**
- **In-source spans.** All four checkers flag IN_SOURCE spans less often than TRUE spans, by about 5–23 points. For an IN_SOURCE span not flagging is correct, because the source states it.
- **True spans.** Spans confirmed true and absent are flagged at 68–96%. That is close to the checkers' rates on other unsupported content (HHEM control: QA 71%, Summary 61%, Data2txt 90%).
- **Reading.** On these samples, the lower flag rate on the flagged group looks more like correct behaviour on mislabelled spans than leniency toward true content.

**Why it's only suggestive.**
- In every checker the TRUE and IN_SOURCE CIs overlap.
- The cells are small.
- The verdicts are AI-judged.

### 5.4 Separation and the scoring rule (RQ2)

| Checker | Task | Strict | L1 | L2 | A(c,i) |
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

Table 2: sentence-level AUROC under three scoring rules. FactCG has no clean units.

**Weak separation.** All four checkers rank other unsupported sentences above flagged ones only weakly: A(c,i) = 0.56–0.66, against 0.80–0.98 for control vs clean. The A(c,i) CIs overlap across checkers, so no checker separates them better than the others. LettuceDetect, which was trained to flag these spans, was predicted to be closest to 0.5 and was not.

**The scoring rule.** It moves sentence-level AUROC by at most 0.036 (MiniCheck, QA: 0.794 strict to 0.830 L2).
- **Checker order.** The order is the same under all three rules in QA and Data2txt. In Summary, HHEM and MiniCheck are within 0.015 under every rule (0.006 under L1 and L2), with no CI and different samples, so their order there is not settled.
- **Why the metric barely moves.** It is insensitive by construction. At natural prevalence, flagged sentences are only 0.7–3.9% of the negatives under L1 (v), so relabelling them barely moves L1. Their share of the positives under strict is larger (w = 0.14–0.41).
- **What this does not show.** It says nothing about thresholded precision and recall, response-level labels or span recall. On those, the convention can matter: the 49 test responses that would flip to clean, and Gómez García's 90.5% recall cap.

### 5.5 Controlled swap (feasibility)
Under the pre-registered candidate rule (§4.7), 85 QA and Summary train candidates gave:
- 34 originals confirmed true (40%, 30–51%);
- 29 usable true/false pairs: 7 QA, 22 Summary.

That is below the gate of 60, so no checker was scored on the pairs. Relaxing the pure-sentence restriction would add candidates, but it wasn't tried, in order to keep the pre-registration. A set built for the purpose, for example from WiCE claim–evidence pairs (kamoi2023), is the next step.

### 5.6 Test-split audit (RQ3, human)
`[DATA NEEDED: verdict counts by task for the 101 test spans; confirmed right / wrong / undetermined with Wilson CIs; results with and without the 6 spans seen before; self-agreement κ on 30 re-judged spans; median seconds per span]`

### 5.7 Predictions and outcomes

| Prediction (written by Claude Code before the run) | Outcome |
|---|---|
| P-A: RAGTruth-free checkers flag flagged spans less often than controls | Held for MiniCheck in QA and Summary, not Data2txt (−4.7 [−10, +1]). FactCG replicated it in QA and Summary as a robustness check. |
| P-B: flagged sentences flagged more often than clean ones | Held |
| P-C: LettuceDetect's gap within 10 points | Held in QA and Summary; failed in Data2txt (−13.3) |
| P-D: Data2txt Subtle-only goes the same way | Same direction; MiniCheck's CI includes 0 |
| P-E: out-of-sample gap larger than in-sample | Mixed. Larger than LettuceDetect in QA and Summary, n.s. vs HHEM, reversed in Data2txt |
| Lenient P1: checker order unchanged | Held; Summary HHEM vs MiniCheck not settled |
| Lenient P2: \|L1 − strict\| < 0.02 everywhere | Failed for MiniCheck QA (0.032) |
| Lenient P3: L2 ≥ strict everywhere | Held |
| Lenient P4: LettuceDetect's A(c,i) closest to 0.5 | Failed in all three tasks |
| Cross-tab F1: HHEM flags IN_SOURCE ≥ 10 points less than TRUE | Held (−17; CIs overlap) |
| Cross-tab F2: LettuceDetect flags IN_SOURCE less than TRUE | Held |
| Cross-tab F3: HHEM flags GENERIC at least as often as TRUE | Failed narrowly (67% vs 68%) |

Table 3.

## 6. Discussion

The headline numbers in the literature and in Table 1 describe the `implicit_true` *flag*. The flag marks a mixed group:
- about a third is true and absent from the source;
- about a third is in the source, contradicted or false;
- the rest is filler or can't be checked.

A checker that flags this group less often than other unsupported content may be:
1. lenient toward true content;
2. missing subtle content;
3. right, because the content is supported.

Prior work on summarisation emphasises the first (qi2025; peisakhovsky2026). Our cross-tab on the pilot spans points more toward the third: in-source spans are flagged less, and spans confirmed true are flagged about as often as other unsupported content. Subtlety can't be ruled out, because in QA and Summary the flag and the Subtle label almost coincide, and a swap under our candidate rule didn't yield enough pairs.

The scoring-rule result is narrow: sentence-level ranking AUROC is nearly insensitive to the convention. Whether the convention matters for thresholded or response-level metrics is open.

The audit of the test spans decides how much of this holds. If its share of confirmed-true spans is low, RAGTruth's flag mainly measures annotation noise, and benchmark choices about "true but unsupported" content rest on a smaller phenomenon than the label suggests `[DATA NEEDED]`.

## 7. Limitations
- **Train split, in-sample.** HHEM-2.1-Open and LettuceDetect were trained on these labels, so their train numbers are in-sample.
- **Confounds for RQ1–2:**
  - truth vs subtlety (47 usable subtle controls);
  - span length and dilution within sentences;
  - the mixed content of the flagged group (§5.1);
  - for RQ2, architecture, output type and sample size alongside training data.
- **Sentence level.** One threshold (0.5) and a simple splitter. "Clean" negatives come only from clean responses. Response-level and thresholded metrics were not computed.
- **Smaller samples.** MiniCheck and FactCG ran on 150 units per group. FactCG has no Data2txt or clean units.
- **Statistics.**
  - The flag-rate CIs resample sources, not generator models.
  - The mixed AUROCs have no CIs.
  - The roughly 40 contrasts are unadjusted.
- **AI raters.** Two LLM raters from one model family, equal-per-task sampling, two codebooks, and a conservative TRUE rule. No human has checked a pilot verdict.
- **AI-written predictions.** The pre-registered predictions were written by an AI system, not the author.
- **One auditor.** The test audit has a single auditor, not blind to the label. Reliability is self-agreement only `[DATA NEEDED]`.

## 8. Conclusion
`[DATA NEEDED: conclusion after the test audit]`

## Reproducibility
- **Code, data products and logs.** Unit sets, checker outputs, pre-registrations and verification logs are in github.com/NilayRaut/humanitarians-fellowship, on the branches and commits listed in `evidence.md`.
- **Data licence.** RAGTruth is MIT-licensed.
- **Package versions.** Python packages are pinned in `requirements-claimcheck.txt`, except two:
  - MiniCheck is installed from its GitHub `main` branch `[TODO: pin a commit]`;
  - FactCG is run through a re-implementation of the authors' chunked inference, with a `torch.jit.script` shim.

## Funding and competing interests
None. The work was done as a volunteer fellowship at Humanitarians AI.

## Authorship and AI use
- **Nilay R.** set the research question, scope and rules, and ran verification steps 1–4 and 7 recorded in `VERIFICATION.md`.
- **Claude Code (Anthropic)** did the following:
  - built and ran the analysis pipeline;
  - wrote the pre-registered predictions;
  - ran verification steps 5 and 6 and the AI label pilots;
  - drafted this manuscript using the Research Paper Recipe workflow.
- **Review.** A separate AI review pass (CRITIQ) and the response to it are in `review.md`. This was AI review, not independent validation.
- **Before submission,** Nilay R. checks each claim against its source and is accountable for the final text.

## References
See `references.md`. Only those entries are cited.
