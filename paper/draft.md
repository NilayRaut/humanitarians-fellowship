> **Status: preliminary empirical draft, 2026-12-23.**
> - Train-split analyses are complete. The blind audit of the test split has not started, so every result that depends on it is marked `[DATA NEEDED]`.
> - Venue, length and date are not set yet `[AUTHOR DECISION: venue and format]`.
> - Numbers trace to the result files and commits listed in `evidence.md`. Review findings and how each was handled are in `review.md`.
> - Drafted with AI assistance; see the authorship note at the end.

# True but Unsupported: How Hallucination Checkers and RAGTruth's Labels Treat Correct Content That Is Not in the Source

**Nilay R.** · Humanitarians AI

## Abstract

Benchmarks for retrieval-augmented generation (RAG) disagree about content that is true but absent from the retrieved source. RAGTruth labels it a hallucination and flags it `implicit_true`; other benchmarks score it as consistent, or give it a class of its own. This paper asks two questions about RAGTruth's `implicit_true` spans: do open hallucination checkers treat them like other unsupported content, and are the flags themselves right?

On RAGTruth's training split we compare two checkers not trained on RAGTruth (MiniCheck-FT5, FactCG) with two that were (HHEM-2.1-Open, LettuceDetect).
- **Flag rates.** The RAGTruth-free checkers flag `implicit_true` sentences 10.0–19.0 percentage points less often than other unsupported sentences in question answering (QA) and summarisation.
- **Separation.** No checker separates the two kinds of unsupported content well (AUROC 0.56–0.66).
- **Rules.** Treating the flagged spans as supported, or leaving them out of scoring, moves sentence-level AUROC by at most 0.036 and doesn't change the order of the checkers.
- **The labels.** AI-judged checks of 180 train labels confirm "true and not in the source" for only 31% (95% CI 25–38%). Another 26% are stated in or derivable from the source, and 6% are false.
- **Test audit.** A blind hand audit of the 101 test-split spans `[DATA NEEDED: share TRUE_NOT_IN_SOURCE with Wilson CI, by task]`.

RAGTruth's own labels can't tell whether the checkers' leniency comes from the content being true or from it being subtle, because in QA and summarisation almost every subtle unsupported span carries the flag. `[DATA NEEDED: one-sentence implication once the test audit is done]`

## 1. Introduction

Checking each claim in a model's answer against the passage it cites is the standard grounding test for RAG systems. A grounding benchmark has to decide what to do with a claim that is correct but that the source doesn't state.
- **RAGTruth** (niu2024) counts it as a hallucination ("Baseless Info") and adds an `implicit_true` flag to say the annotators judged it correct.
- **FaithBench** (bao2025) calls such content "benign" and scores it as consistent.
- **VeriGray** (ding2025) gives it its own "Out-Dependent" class.

The choice matters because a checker's measured precision and recall depend on it, and because a checker that has learned one convention will be scored as wrong under another.

Prior work shows that LLM judges in summarisation find factual-but-unfaithful content harder to flag than plainly false content (qi2025; peisakhovsky2026). In RAGTruth specifically, Gómez García (gomezgarcia2026) shows that the `implicit_true` spans are 13.5% of gold spans, and that a detector which never flags them is capped at 90.5% character-overlap span recall. That analysis treats the flag as correct and studies one RAGTruth-trained detector. Two questions remain open: whether checkers *not* trained on RAGTruth also treat these spans differently, and whether the flag itself is right.

This paper addresses three questions:
- **RQ1.** Do hallucination checkers flag `implicit_true` content less often than other unsupported content?
- **RQ2.** Does the answer depend on whether the checker was trained on RAGTruth, and on which grounding rule is used to score it?
- **RQ3.** How often is the `implicit_true` flag right?

Contributions:
1. Per-checker, per-task flag-rate gaps and AUROCs on `implicit_true` spans, for two checkers trained on RAGTruth and two not, on the training split.
2. A lenient-rule analysis showing how far the scoring convention moves each checker's sentence-level AUROC.
3. Evidence that RAGTruth alone can't separate "true" from "subtle", and that a controlled true-vs-false swap can't be built from RAGTruth at a useful size.
4. A codebook for auditing the flag, refined over two AI-judged pilots (180 train spans), and a blind hand audit of the 101 test spans `[DATA NEEDED]`.
5. Two training facts the checkers' documentation doesn't state: LettuceDetect trains on these spans as positives, and HHEM-2.1-Open was trained on RAGTruth's training split (tamber2025, §2).

## 2. Related work

**Faithfulness and factuality.** Maynez et al. (maynez2020) separate intrinsic hallucinations (which contradict the source) from extrinsic ones (which add information the source lacks), and faithfulness from factuality. An extrinsic hallucination can be factual. Cao et al. (cao2022) quantify this for entities in XSum summaries: of 862 extrinsic hallucinated entities in their annotated set, 441 are factual and 421 are not (Table 3).

**Judges miss true-but-unsupported content.** Qi et al. (qi2025) build FHSumBench to separate factual from non-factual hallucinations in summaries. They find that LLM judges detect clearly non-factual content more easily than content that is factually accurate but unfaithful to the source (§5, RQ3, Figure 4). Peisakhovsky et al. (peisakhovsky2026) report a similar pattern for context-grounded hallucination detection with LLMs `[CITATION NEEDED: exact finding and location in peisakhovsky2026; the page could not be opened]`. VeriGray (ding2025) reports that its Out-Dependent sentences are mostly misclassified as faithful `[CITATION NEEDED: section or table in ding2025]`. All three studies use summarisation. None uses RAG question answering or data-to-text.

**RAGTruth's conflation.** Gómez García (gomezgarcia2026), a preprint not yet peer-reviewed, measures the `implicit_true` subclass (1,928 of 14,289 gold spans) and its effect on span-level scoring, and tests a RAGTruth-trained detector under loss re-weighting. It doesn't check whether the flagged content is actually true, and it doesn't test checkers trained without RAGTruth. Our work does both.

**The checkers.**
- MiniCheck (tang2024) and FactCG (lei2025) are trained on natural-language-inference and synthetic data, not on RAGTruth.
- LettuceDetect (kovacs2025) is a token classifier trained on RAGTruth.
- HHEM-2.1-Open's training on RAGTruth's training split is stated in tamber2025 (§2), not on its model card.
- Dubanowska et al. (dubanowska2025) show that task type alone explains much of a detector's apparent skill on RAGTruth. We therefore report every result by task.

**Controlled swaps.** Changing a true fact into a plausible false one while holding the sentence fixed isolates truth from style (peisakhovsky2026). WiCE (kamoi2023) supplies real claim–evidence pairs from which such contrasts can be built.

## 3. Data

RAGTruth (niu2024) holds responses from six LLMs to QA, summarisation and data-to-text prompts, with span-level hallucination labels of four types: Evident or Subtle, crossed with Baseless Info or Conflict. The official split has 15,090 training and 2,700 test responses (gomezgarcia2026, §2.1; reproduced from the released files).
- **The flag.** 1,928 of the 14,289 labelled spans carry `implicit_true`: 1,827 in train and 101 in test.
- **Test split.** The 101 test spans are 44 Data2txt, 46 QA and 11 Summary. 99 are Subtle Baseless, 1 Evident Baseless and 1 Evident Conflict. For 49 of the 943 hallucinated test responses (5.2%), every label carries the flag, so the response would count as clean if the flag were accepted.
- **Train only.** All exploratory analysis uses the training split. The loader asserts that no test row is read, and a leak scan checks every committed file for 20-character windows of test spans. The test spans are kept for the blind audit (§4.5).
- **Subtlety overlap.** In QA and summarisation almost every Subtle Baseless span carries `implicit_true`, leaving 84 subtle, unflagged controls across the two tasks. So within RAGTruth, "flagged true" and "subtle" can't be told apart there.

## 4. Methods

### 4.1 Units
A unit is a sentence, found with one simple splitter applied to every group so that splitting errors are shared.
- **Implicit:** a sentence containing an `implicit_true` Baseless span.
- **Control:** a sentence containing another Baseless span.
- **Clean:** a sentence from a response with no labels and good quality.

Only *pure* sentences are used: no other labelled span touches them, so a sentence score can be read as a verdict on that one span. The unit set is fixed with seed 0: every implicit span, 500 control spans per task (plus every Data2txt Subtle control) and 300 clean sentences per task. In train this gives 535 / 141 / 657 implicit units for QA / Summary / Data2txt. MiniCheck and FactCG were run on a 150-unit subsample per group. FactCG was added later, as a robustness check, on QA and Summary implicit and control units only.

### 4.2 Checkers and scores
- HHEM-2.1-Open, MiniCheck-FT5 and FactCG-DeBERTa each give a support score for the sentence, with the generator's full prompt as context. A sentence counts as flagged when support < 0.5.
- LettuceDetect predicts spans. A unit is a "span hit" when a predicted span overlaps the gold span. For AUROC, its sentence score is the highest confidence of any predicted span that overlaps the sentence, and 0 if none does.

### 4.3 Statistics
The main contrast is the implicit flag rate minus the control flag rate, by task. Its 95% CI comes from a bootstrap that resamples sources. Sensitivity checks are span-length bins, a Subtle-only contrast in Data2txt, the removal of sentence fragments, and AUROC. Predictions for these analyses were committed before any checker was run.

### 4.4 Lenient rules
Three scoring conventions are compared:
- **Strict:** implicit and control sentences are positives, clean sentences negatives.
- **L1:** implicit sentences become negatives.
- **L2:** implicit sentences are left out.

For each we report sentence-level AUROC. The three pairwise AUROCs (control vs clean, implicit vs clean, control vs implicit) don't depend on the sampling ratios. Each rule's AUROC is an exact weighted mix of them, using the natural train counts of pure sentences as weights. The predictions for this analysis were committed before it ran.

### 4.5 Label checks and the test audit
**AI pilots.** Two pilots judged train `implicit_true` spans against a codebook committed beforehand.
- **v1:** 60 spans, 20 per task, seed 0. Verdicts TRUE / FALSE / IN_SOURCE / GENERIC / UNVERIFIABLE.
- **v2:** 120 new spans, 40 per task, seed 1. Adds CONTRADICTED_BY_SOURCE, and judges truth as of the source's date for every task.

Each span was judged by two independent LLM raters with web search, from the same model family. TRUE and FALSE required a reference URL. A span counts as TRUE only if both raters said TRUE.

**Test audit.** The audit of the 101 test spans uses a codebook fixed before any span is shown, with six verdicts and these rules:
- truth is judged as of the article's date;
- TRUE and FALSE need a reference the auditor opened, from a three-tier list;
- a mixed span is judged on its main claim;
- a time limit per span is set from a 10-span timed pilot.

The auditor's predictions are committed before the pilot. Self-agreement is measured by re-judging 30 random spans at least three days later, with the earlier answers hidden. Only counts and agreement figures are published, never test text. `[DATA NEEDED: pilot timing and the final time limit]`

### 4.6 Controlled swap
For a QA or Summary span confirmed true, a minimally edited false version would hold style and subtlety fixed, so checker scores on the true and false versions could be compared directly. A gate of 60 usable pairs was set before building any pairs.

## 5. Results

### 5.1 Checkers flag `implicit_true` content less often (RQ1, RQ2)

Table 1 gives the implicit-minus-control difference in flag rate, in percentage points, with bootstrap 95% CIs.

| Checker | Trained on RAGTruth | QA | Summary | Data2txt |
|---|---|---|---|---|
| MiniCheck-FT5 | no | −16.7 [−27, −7] | −19.0 [−32, −7] | −4.7 [−10, +1] |
| FactCG-DeBERTa | no | −10.0 [−19, −2] | −17.4 [−29, −7] | not run |
| HHEM-2.1-Open | yes | −9.9 [−17, −2] | −8.0 [−19, +3] | −17.7 [−22, −13] |
| LettuceDetect (span hit) | yes | −4.6 [−8, −1] | −4.7 [−10, 0] | −13.3 [−17, −10] |

In QA and summarisation, both checkers trained without RAGTruth flag `implicit_true` sentences 10–19 points less often than other unsupported sentences, and every CI excludes zero. The RAGTruth-trained checkers show smaller gaps there. LettuceDetect's QA and Summary gap disappears within span-length bins, so for it span length explains the gap. Data2txt is hard to read, because the sentence checkers flag 48–60% of *clean* sentences there.

### 5.2 Separation and the scoring rule (RQ2)

Table 2 gives sentence-level AUROC under the three rules, with the control-vs-implicit AUROC A(c,i) and its 95% CI.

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

FactCG has no clean units, so only A(c,i) is reported for it.

Three observations:
- **Weak separation.** All four checkers rank other unsupported sentences above `implicit_true` ones only weakly (A(c,i) 0.56–0.66), against 0.80–0.98 for control vs clean. That includes LettuceDetect, which was trained to flag these spans; its A(c,i) is no closer to 0.5 than the others'. So no checker treats true-but-unsupported content as a separate category, whatever its training. The gaps in §5.1 are a shift in degree.
- **The rule barely moves the score.** It changes sentence-level AUROC by at most 0.036 (MiniCheck, QA: 0.794 strict to 0.830 L2), and the order of the checkers within each task is the same under all three rules.
- **Why.** At natural prevalence, implicit sentences are a small share of clean-response sentences (0.7–3.9%), so relabelling them barely changes L1. Their weight among the positives under the strict rule is larger (w = 0.14–0.41). The biggest move is where that weight is high and the checker separates implicit content from clean text poorly (MiniCheck in QA: implicit vs clean 0.744, control vs clean 0.830).

### 5.3 How often the flag is right (RQ3, AI pilots)

| Resolved verdict | v1 (n = 60) | v2 (n = 120) |
|---|---|---|
| TRUE, label right | 24 (40%) | 32 (27%) |
| IN_SOURCE | 9 | 37 |
| GENERIC | 15 | 33 |
| UNVERIFIABLE | 7 | 10 |
| FALSE | 5 | 6 |
| CONTRADICTED_BY_SOURCE | (no such verdict) | 2 |

Pooled, 56 of 180 train labels (31%, Wilson 95% CI 25–38%) are confirmed true and absent from the source.
- **In the source.** 46 (26%) are stated in or derivable from the source, so "Baseless" is the wrong label for them: paraphrase, arithmetic, unit conversion.
- **Filler.** 48 (27%) are advice, opinion or filler with no checkable fact, mostly in Data2txt.
- **False.** 11 (6%) are false, 9 of them in Summary. Two of the v1 cases are anachronisms: true now, but not at the article's date.

Rater agreement was κ = 0.91 (v1) and 0.84 (v2). Both raters are the same model family, so these are upper bounds on reliability. The two codebooks differ, so v2 is not a clean replication of v1.

### 5.4 A controlled swap is not feasible within RAGTruth

From 85 QA and Summary train candidates, 34 originals were confirmed true (40%, 30–51%) and 29 usable true/false pairs were built: 7 QA and 22 Summary. That is below the pre-set gate of 60, so no checker was scored on the pairs and the swap predictions stay untested. Isolating truth from subtlety needs a set built for that purpose, for example from WiCE claim–evidence pairs (kamoi2023).

### 5.5 Test-split audit (RQ3, human)
`[DATA NEEDED: verdict counts by task for the 101 test spans; share TRUE_NOT_IN_SOURCE with Wilson CI; share "label wrong"; results with and without the spans seen before; self-agreement κ on 30 re-judged spans; median seconds per span]`

## 6. Discussion

On RAGTruth's training split, checkers do treat `implicit_true` content more leniently than other unsupported content, and the effect is largest for checkers trained without RAGTruth in QA and summarisation. Two things limit what this means:
- **Truth or subtlety.** The labels don't say whether the leniency follows truth or subtlety. In QA and Summary the flag and the Subtle label almost coincide, and the swap control that would separate them can't be built at a useful size from RAGTruth.
- **The flag is often wrong.** In the AI pilots it was right less than a third of the time. A checker that "misses" an `implicit_true` span is often looking at content the source does state, or at filler with nothing to check, rather than at a true outside fact.

The scoring convention matters less than the benchmark debate suggests, at least at sentence level: switching between strict and lenient rules changes AUROC by hundredths and leaves the order of the checkers unchanged. The label quality may matter more. An "audited" rule that relabels only confirmed-true spans `[DATA NEEDED: test audit]` would show whether the benchmark's ranking of checkers depends on the flag at all. `[AUTHOR DECISION: whether the paper's main claim is the label audit (RQ3) or the checker behaviour (RQ1–2)]`

## 7. Limitations
- **Train split, in-sample.** HHEM-2.1-Open and LettuceDetect were trained on these labels, so their train numbers are in-sample.
- **Subtlety confound.** It is unresolved in QA and Summary (84 subtle controls).
- **Sentence level.** Sentence checkers judge whole sentences. Results use one threshold (0.5) and a simple sentence splitter. Response-level precision and recall were not computed.
- **Smaller samples.** MiniCheck and FactCG ran on 150 units per group, and FactCG has no Data2txt or clean units.
- **Bootstrap.** The flag-rate CIs resample sources, not generator models, and the mixed AUROCs in Table 2 have no CIs of their own.
- **AI raters.** The label pilots are AI-judged by raters from one model family. Web lookups can be wrong, and a human has spot-checked only a few verdicts.
- **One auditor.** The test audit has a single auditor, so reliability is measured by self-agreement only `[DATA NEEDED]`.

## 8. Conclusion
`[DATA NEEDED: conclusion after the test audit]`

## Reproducibility
Code, unit sets, checker outputs, pre-registrations and verification logs are in the project repository (github.com/NilayRaut/humanitarians-fellowship). `evidence.md` maps each number to its file and commit. RAGTruth is MIT-licensed. Checker versions are pinned in `requirements-claimcheck.txt`.

## Authorship and AI use
Nilay R. set the research question, scope and rules, and ran the verification steps recorded in `VERIFICATION.md`. Claude Code (Anthropic) built and ran the analysis pipeline, ran the AI label pilots, and drafted this manuscript using the Research Paper Recipe workflow. An AI review pass (CRITIQ) is recorded in `review.md`. Before submission, Nilay R. checks each claim against its source and is accountable for the final text.

## References
See `references.md`. Only those entries are cited.
