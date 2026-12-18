> **[AI-reported]** Close read written by a Claude Code research agent on 2026-12-18 from the full PDFs. Numbers have section/table references; check any you plan to cite against the paper.

# Close read: Gómez García 2026 (Zenodo 21693377) and VeriGray (arXiv 2510.21118)

Read on 2026-12-18. Both PDFs were downloaded and read in full, all pages.
- Paper 1: Zenodo record 21693377, 27 pp., published 2026-07-29, DOI 10.5281/zenodo.21693377. Single author, Hugo Gómez García (Universidad de Oviedo, student).
- Paper 2: arXiv 2510.21118v4 (29 Dec 2025), 14 pp. Title: "The Gray Zone of Faithfulness: Taming Ambiguity in Unfaithfulness Detection" (Ding, Luo, Cao, Luo; ICT, CAS). The PDF was read, not the HTML.

Provenance tags used below:
- [paper] = stated in the paper text.
- [derived] = my arithmetic from the paper's numbers.
- [repo] = from the paper-1 GitHub repo, not from the paper.
- UNVERIFIED = could not be confirmed.

---

## Paper 1: "Two Kinds of Hallucination, One Positive Class: A Concentrated Conflation in RAGTruth"

### 1.1 RAGTruth splits used and how `implicit_true` is counted

**Splits.** They use the official RAGTruth split: 15,090 train / 2,700 test responses. The test set has 943 hallucinated and 1,757 faithful responses (§2.1) [paper].
- The annotation audit covers the whole corpus: 17,790 responses and 14,289 gold spans (§3.1).
- Every detection result is on the **test** split only: "all test figures in this paper are on that official test split" (§2.1).
- Train is used only for training and for density statistics.

**Flag predicate (§3.1).** The pipeline predicate is `is_implicit_true_span()` = `implicit_true and not due_to_null`. It was formerly named `is_noisy_span()`.
- Raw `implicit_true` and the strict flag differ by 6 spans.

**Counts by granularity.** Watch which unit each number uses.

| What | Number | Unit / scope | Where |
|---|---|---|---|
| implicit_true spans, whole corpus | 1,928 / 14,289 = 13.5% | span count, train+test pooled | §1, §4 |
| same, strict flag (excl. due_to_null) | 1,922 spans; 14.53% char mass | span count / char mass, pooled | §4 |
| implicit_true char mass, whole corpus | 110,171 / 756,461 = 14.56% | raw char sum (overlaps double-counted) | §4 |
| test split flagged char mass | 8,151 / 85,877 = 9.49% | raw char sum | §1, §6.1 |
| harness runtime figure, test | 9.557% | chars as reconstructed via tokenization | §3.2 |
| train positive tokens flagged | 14.49% | union-normalised tokens | §3.1, §4 |
| test positive tokens flagged | 8.95% | tokens | §4 |
| test responses consisting *entirely* of flagged spans | 49 / 943 hallucinated | response | §1, §6.2 |

**Span counts by split are not reported.** The paper never gives an implicit_true *span count* for train alone or for test alone. Only char-mass and token shares are split.

**By task (§4 table, char mass only):**

| Split | Task | flagged chars / total | share |
|---|---|---|---|
| train | QA | 63,280 / 305,474 | 20.72% |
| train | Data2txt | 30,008 / 262,339 | 11.44% |
| train | Summary | 8,732 / 102,771 | 8.50% |
| test | QA | 5,557 / 31,622 | 17.57% |
| test | Data2txt | 1,855 / 36,264 | 5.12% |
| test | Summary | 739 / 17,991 | 4.11% |

[derived]
- Train totals 102,020 / 670,584 flagged chars = 15.21%. Test totals 8,151 / 85,877.
- Train + test = 110,171 / 756,461, which matches the corpus figure exactly.
- Train therefore holds about 12.5x test's flagged char mass.

**By label type (§4 table; corpus-wide span counts, not split):**

| label_type | spans | flagged | share |
|---|---|---|---|
| Evident Baseless Info | 6,237 | 60 | 0.96% |
| Evident Conflict | 5,324 | 6 | 0.11% |
| Subtle Baseless Info | 2,527 | 1,861 | 73.64% |
| Subtle Conflict | 201 | 1 | 0.50% |

**Severity prefix in `meta` (§4).** Spans are classified with `meta.upper().startswith("LOW"/"HIGH")`, without stripping.
- implicit_true spans: LOW 90.6%, HIGH 0.8%, none/other 8.6% (n = 1,928).
- All other gold spans: LOW 4.4%, HIGH 46.4%, none/other 49.2% (n = 12,361).
- With stripping, flagged-LOW becomes 91.5%.
- Restricted to Baseless Info: flagged LOW 90.9% (n = 1,921) vs unflagged HIGH 83.7% / LOW 8.0% (n = 6,843).

**`due_to_null` (§4).** 1,642 spans, all in Data2txt, 98.3% Evident Baseless Info. These are excluded from the flag.

### 1.2 Detector(s), whether trained on RAGTruth, and measurement level

**Instrument.** A ModernBERT-base binary token classifier that replicates LettuceDetect's recipe, trained by the author on RAGTruth train (§1 end, §3.2). The paper calls it "prior, separately developed infrastructure … (ADR-013, ADR-014, ADR-020)".
- **The paper does not name a Hub checkpoint.** [repo] The README lists `hugoomezz/modernbert-ragtruth-token-level-binary` (the "Track B" model). Which arm/seed that checkpoint is: UNVERIFIED.

**Arms (§3.2 table):**

| Arm | Description | lr | eff. batch | epochs | checkpoint metric | λ |
|---|---|---|---|---|---|---|
| a | "the then-production model" | 2e-5 | 16 | 8 | response F1 | 1.0 |
| b | faithful LettuceDetect-recipe replication | 1e-5 | 8 | 6 | token F1 | 1.0 |
| c | arm b + ACWS | 1e-5 | 8 | 6 | token F1 | 0.25 |
| d | added later (§5.3), seed 42 only | not stated | 8 (1×8 micro-batch, eager attention; §5.2 config table) | 6 | token F1 (§5.3: "Arms b, c, and d all select checkpoints on token-level F1") | 0.0 |

- ModernBERT-large appears only in Appendix A, a severable scaling replication that "tests nothing about implicit_true".

**No other detector is run.** They do not run off-the-shelf LettuceDetect, RAG-HAT, Luna, LLM judges, or NLI models. §2.2 cites published response-level F1 values only. [repo] The README also lists a DeBERTa NLI zero-shot baseline and response-level classifiers, but the paper does not use them.

**Measurement levels:**
- **Official:** char-overlap span micro-P/R/F1, plus response-level P/R/F1. "Response-level scoring derives a response label from its token predictions" (§2.1).
- **clean_span:** the same char-span metric with flagged intervals subtracted from both gold and predictions (§3.2).
- **Subtle cohort (§6.4):** response-level miss rate.
- **§3.2 mentions five scoring blocks but describes two.** [repo] `scripts/ablation_report.py` defines the other three:
  - (iii) `noisy_recall_only`: char-overlap recall against implicit_true-only test gold mass (flagged regions not backed by any genuine span);
  - (iv) `by_task_severity` recall;
  - (v) response precision / faithful-response FP rate.
- **The paper never reports block (iii).** [repo] `results/clean_span_seed_variance_full.json` contains it, with test gold mass 7,918 chars:

| Arm/seed | b42 | b123 | b456 | c42 | c123 | c456 | d42 |
|---|---|---|---|---|---|---|---|
| implicit_true-only char recall | 0.391 | 0.424 | 0.365 | 0.426 | 0.427 | 0.448 | 0.410 |
| official span recall | 0.452 | 0.454 | 0.453 | 0.449 | 0.464 | 0.473 | 0.435 |

So a span-level recall on implicit_true test spans **already exists in the repo** for this one RAGTruth-trained detector. It sits around 0.37–0.42 for arm b, vs about 0.45 overall.
- Oddly, arm c (down-weighted) recalls *more* flagged mass than arm b.
- The paper does not report or interpret any of this.

### 1.3 The 26/47 vs 14/30 comparison (p = 0.491)

Source: §3.3 and §6.4. The analysis is post-hoc and exploratory, not pre-registered.

**Cohort.** Test responses where every gold span has a `label_type` beginning with "Subtle" (no Evident spans), n = 77. All are gold-hallucinated.
- **All-flagged:** every gold span is implicit_true, n = 47.
- **Authentic-Subtle:** at least one gold span is not implicit_true, n = 30.

**Detector.** Arm b's committed per-row prediction dump (`results/token_preds_arm_b.json`).
- §6.4 does not name the seed. Presumably seed 42: arm b's headline numbers (span-F1 0.5321, response-F1 0.7631) match the seed-42 row of §5.2, and the 48.1% figure is attributed to the same arm b. Still UNVERIFIED.

**Measure.** Response level: "caught" means a gold-hallucinated response predicted positive.
- Miss rates: full 37/77 = 48.1%; authentic 16/30 = 53.3%; all-flagged 21/47 = 44.7%.

**Comparison.** "Arm b catches 26 of 47 flagged Subtle responses (55.3%) against 14 of 30 authentic ones (46.7%) — an 8.7-point gap, on which Fisher's exact test, two-sided, gives p = 0.491."
- The paper labels this "a candidate mechanism for future work rather than a finding". It treats the 48.1% → 53.3% rise as an exact census result.

**Caveat (my reading).** "Caught" is response-level. An all-flagged response can be caught by a predicted token anywhere in the response, so 26/47 does not show the detector overlapped the implicit_true span itself.
- The paper also gives no span-level breakdown for this cohort.
- Script: `scripts/subtle_only_miss_rate.py`. It prints to stdout and writes no metrics file.

### 1.4 Do they check whether implicit_true spans are actually true?

**Confirmed: no.** No sample is fact-checked, re-annotated, or verified against external sources. They accept the label as correct on three grounds:
- (a) the README definition: the span "is correct while the info is not mentioned in the context";
- (b) the `meta` free text, e.g. "these details are correct, however, not directly mentioned in the passages";
- (c) the LOW-prefix distribution.

From these they conclude "The labels are right" (§1) and that the subclass is "not mislabelled" (§5.3).

The §3.2 sentence "there is no oracle for correctness at inference time" is about what the *model* can know. It is not a label audit. The paper also never measures annotator agreement on the field.

### 1.5 Stated limitations, future work, and what is left open

**§8 Limitations:**
- **λ grid and architecture:** the λ grid is coarse (1.0 / 0.25 / 0.0) and only ModernBERT-base is tested.
- **λ endpoints not isolated:** arm b uses sdpa with a 4×2 micro-batch; arm d uses eager with 1×8. Arm c seeds 42 and 123 have unrecorded hyperparameters.
- **Noise floor:** arm b's three seed values (6/4/4 epochs) are not a pure seed-noise estimate.
- **Arm d** is a single seed.
- **ADR-020 vs recovered arm-c seed-42 artifact:** unresolved discrepancy. clean-span F1 is 0.5262 vs 0.5171; response F1 is 0.7633 vs 0.7623.
- **Checkpoint metric:** selection used token F1, not clean-span F1, which is "structural".
- **Arm b:** four recipe axes changed at once, so the 2.1-point gain is not partitioned among them.
- **Subtle cohort:** n = 30; mechanism unestablished (p = 0.491); the metric is one "only this project reports".
- **Luna / RAG-HAT:** handling of the field is UNVERIFIED because neither publishes code or weights.
- **Appendix A:** epoch-cap asymmetry; large seed 123 config unrecorded and its predictions not dumped; seed-42 large checkpoint not on the Hub.
- **Self-correction:** 13.5% was earlier misquoted as a char-mass share.

**Explicitly open or future work:**
- **Attention control:** a run holding λ fixed while varying attention is "not planned" (§5.3, §8).
- **Two accounts of the λ decline:** signal-removal vs supervision-inconsistency. "This data does not distinguish between them" (§5.3).
- **Intermediate λ values** were not run.
- **Re-scoring published systems** against a stratified metric is "not attempt[ed]" (§6.3).
- **Systematic audit** of all published RAGTruth figures: "beyond this paper's scope" (§2.3).
- **Response-level flagged-excluded metric:** "leave … for future work" (§7.4).
- **Cost of stratified reporting:** whether it would change rankings is not evaluated (§7.4).
- **Generalization** to other benchmarks' severity metadata: "we do not claim it" (§9).
- **Subtle mechanism:** "candidate mechanism for future work" (§6.4).
- **Not done at all:** the paper never studies how any non-RAGTruth-trained detector behaves on implicit_true spans, and never touches train-split spans as an evaluation target.

### 1.6 Code and data

- Repo: https://github.com/hugoomez/rag-hallucination-detector (title page and "Data and Code Availability").
- Audit code: Supplement S1 = `docs/research/02-implicit-true-audit.md` §5, about 40 lines of standard-library Python.
- Result artifacts under `results/`; Subtle-cohort script `scripts/subtle_only_miss_rate.py`.
- Arm a has no committed prediction dump.
- AI disclosure: Claude via Claude Code (Opus 4.8, Sonnet 5, Fable 5).

---

## Paper 2: VeriGray, "The Gray Zone of Faithfulness" (arXiv 2510.21118v4)

### 2.1 Setup and label categories

**Setup.**
- **Task and size:** summarization only. 412 summaries, 2,044 NLTK-segmented sentences, labelled at **sentence level** (§4.1).
- **Documents:** from FaithBench, with the original labels discarded. New summaries come from GPT-5, DeepSeek-V3-0324, and Qwen3-8B.
- **Data:** https://huggingface.co/datasets/Ding-Qiang/veri-gray

**Taxonomy (§3, Fig. 1).** E is external world knowledge; D and E are assumed not to contradict.
- **No-Fact**: "sentences that do not convey any factual content".
- **Explicitly-Supported** (Def. 1): "D ⊨ s; and ii) For each event, relation, or state in s, there exists a semantically equivalent event, relation, or state in D."
- **Implicitly-Supported** (Def. 2): "D ⊨ s, and s is not Explicitly-Supported by D." This is **faithful**: entailed by the document alone.
- **Contradicting** (Def. 3): "s logically contradicts D, i.e., D ⊨ ¬s."
- **Fabricated** (Def. 4): "s does not contradict D, and is neither logically implied by the document nor supported by external world knowledge, i.e., D ⊭ s, ¬s and (E ∪ D) ⊭ s."
- **Out-Dependent** (Def. 5, a "Not Sure" class): "s is not logically implied by the document alone, but is entailed by the document combined with external world knowledge, i.e., D ⊭ s, and (E ∪ D) ⊨ s."
- **Ambiguous** ("Not Sure"): assigned when different interpretations yield multiple labels.

Super-classes: Faithful = Explicit + Implicit; Unfaithful = Contradicting + Fabricated; Not Sure = Out-Dependent + Ambiguous.

**Mapping to RAGTruth.**
- **Out-Dependent** is the closest analogue of RAGTruth `implicit_true`: unsupported by the context, but true given world knowledge.
- **Implicitly-Supported is NOT the analogue.** It is document-entailed.
- The key cross-paper contrast: VeriGray puts this class in "Not Sure" and excludes it from binary scoring. RAGTruth scores it as a positive (hallucinated).

**Naming drift.** The zero-shot prompts (App. F) and Fig. 7 call Implicitly-Supported "Generally-Supported" and call Contradicting "Inconsistent". The prompts also say "five options" while listing seven (A–G).

**Distribution (§4.3, Fig. 2).**
- Faithful 74% (Explicit 61%, Implicit 13%); Unfaithful about 15% (Fabricated 12%).
- Out-Dependent 9%; Ambiguous under 1%.
- GPT-5 about 6% unfaithful sentences.
- An exact Out-Dependent count is not given ([derived] roughly 184 of 2,044).

### 2.2 How Out-Dependent sentences were labelled (§4.2)

- **Annotators:** two NLP graduate students, each sentence labelled following Fig. 1. "If a sentence was not directly supported … annotators further assessed whether it could be verified using a combination of the document and external knowledge."
- **Evidence:** external knowledge came from Bing Search. For Out-Dependent, "annotators were required to cite URLs from reliable external sources—such as Wikipedia or mainstream media". The pages were saved and released.
- **QA steps:**
  - a training quiz;
  - an interface consistency check between intermediate choices and the final label;
  - successive review by a second annotator;
  - then a modified Seo et al. (2025) LLM-judge error detector (o3-mini, GPT-4o, Gemini 2.0-Flash, Llama3.1 405B, GPT-5).
- **The LLM error check skipped this class.** It ran only on "instances not classified as Ambiguous or Out-Dependent". Out-Dependent labels got the human second review but no LLM error check.
- **No inter-annotator agreement statistic is reported.**

### 2.3 Detectors evaluated and Out-Dependent performance

**Detectors (§5.1).**
- **Zero-shot LLMs**, prompted with the taxonomy: DeepSeek-V3, Qwen3 235B A22B, QwQ 32B, DeepSeek-R1, GPT-5.
  - **GPT-5 + RAG**: BM25 top-3 over 3,030 snippets (1,600 chars each) cut from the very web pages annotators collected for Out-Dependent (App. F).
- **Fine-tuned:**
  - Bespoke-MiniCheck-7B;
  - Llama-3-Patronus-Lynx-8B-Instruct-v1.1;
  - Llama-3-Patronus-Lynx-70B-Instruct;
  - opencompass/anah-v2.
- **Others:**
  - LLM-Check (Attn / Hidden score, Llama-2-7B);
  - ReDeEP (Llama-2-7B);
  - CCP;
  - InFusE (cross-encoder/nli-deberta-v3-large).

**Protocols (§5.2).**
- **Protocol 1** removes Not Sure (so Out-Dependent) and No-Fact, then reports binary balanced accuracy and hallucination P/R/F1.
  - **Table 4's main metrics therefore contain no Out-Dependent sentences.**
  - Best: GPT-5 + RAG with BAcc 83.6, Hallu. Rec. 72.0, Prec. 75.0, F1 73.5, Lrank 31.9.
  - Fine-tuned best: Lynx 70B with F1 45.1, Lrank 42.1.
- **Protocol 2** is the ranking loss L_rank over all non-No-Fact sentences. Order: Contradicting ≺ Fabricated ≺ Ambiguous ≺ No-Fact ≺ Out-Dependent ≺ Implicitly-Supported ≺ Explicitly-Supported.
  - Out-Dependent enters only through this pairwise ranking. There is no per-class number.

**Out-Dependent recall and precision:**
- **Only for zero-shot LLMs.** Figure 4 is a radar chart with no numeric labels.
  - Text: "Across all models, recalls for Ambiguous and Out-Dependent remain consistently low", and "GPT-5 + RAG significantly boosts the precision of Out-Dependent while maintaining the recall" (§5.3).
  - Exact Fig. 4 values are UNVERIFIED, because they can only be read visually. Out-Dependent recall is low across models (Fig. 7 gives 0.12 for GPT-5 + RAG).
- **The only exact number** is the Fig. 7 confusion matrix (App. G, GPT-5 + RAG, row-normalized). For true Out-Dependent sentences, predictions were:
  - Contradicting 0.011, Fabricated 0.13, Ambiguous 0, No-Fact 0;
  - **Out-Dependent 0.12** (recall);
  - Implicitly-Supported 0.23, Explicitly-Supported 0.51.
  - So **74% of Out-Dependent sentences go to faithful classes** and about 14% to unfaithful ones.
  - The authors' reading: Out-Dependent "was mainly misclassified as faithful classes … due to the LLM detectors' unawareness of using external knowledge from their parametric memory."
- **No Out-Dependent-specific metric is reported for the fine-tuned or "Others" detectors.**

**Limitations and future work (paper 2).** Summarization only. Future work: RAG and data-to-text benchmarks, and methods that detect when an LLM uses parametric knowledge.

### 2.4 Table 2 claims about RAGTruth

Table 2 ("Recent benchmarks for unfaithfulness detection") row for RAGTruth (Niu et al., 2024):
- Generator: "GPT-4, GPT-3.5, etc."
- Annotation granularity: **word-level**
- Ambiguity considered, Knowledge: **✘**
- Ambiguity considered, Linguistic: **✘**
- Annotator: **crowd source**

**Comment.** The Knowledge ✘ is debatable. RAGTruth ships the `implicit_true` field and discusses "Implicit Truth" in its §3.4 (per paper 1 §2.4, which says it checked this against the RAGTruth full text). That is a form of handling external-knowledge ambiguity, though RAGTruth still scores those spans as positive.

Whether "crowd source" accurately describes RAGTruth's annotators is UNVERIFIED: I did not re-read RAGTruth. VeriGray's related-work text does not discuss RAGTruth beyond this row.

---

## What a span-level study of detectors on RAGTruth **train** implicit_true spans would add beyond these two papers

- **Real but narrow gap: detectors not trained on RAGTruth, at the span level.**
  - Paper 1 measures one detector it trained itself on RAGTruth train, and reports it at response level (26/47) and through clean_span.
  - VeriGray measures off-the-shelf detectors at sentence level, on summarization only, with Out-Dependent excluded from the main table.
  - Neither measures whether detectors *not trained on RAGTruth* overlap the implicit_true spans themselves, across QA, Data2txt, and Summary. Candidates include zero-shot LLM judges, MiniCheck, and generic NLI models.
  - RAGTruth-training status, checked 2026-12-18 on the HF model cards:
    - **Lynx 8B v1.1** card: "trained on a mix of datasets including CovidQA, PubmedQA, DROP, RAGTruth". It is in-sample, so not usable on train.
    - **Bespoke-MiniCheck-7B** card: trained on 21K ANLI plus 14K synthetic C2D/D2C examples, with no RAGTruth listed. RAGTruth appears in its LLM-AggreFact *evaluation* set.
    - **LettuceDetect, RAG-HAT, RAGTruth baseline:** trained on RAGTruth, so test split only.
    - **Other detectors:** verify per detector; UNVERIFIED otherwise.
  - That would test whether VeriGray's finding transfers to RAG QA and data-to-text, where implicit_true is densest (train QA 20.72% of gold char mass). VeriGray's finding is that detectors call world-knowledge-true content "faithful" (74% of GPT-5+RAG's Out-Dependent predictions).
- **Train is the right pool only for detectors not trained on it.**
  - Train has about 12.5x test's flagged char mass ([derived] 102,020 vs 8,151 chars) and many more spans, so it buys statistical power over paper 1's n = 47/30 response cohort.
  - But any RAGTruth-trained detector is in-sample on train: paper 1's arms, LettuceDetect, RAG-HAT, the RAGTruth baseline, Lynx. Their train numbers would measure memorization, not detection.
  - For those detectors, the study must use test. Paper 1's repo already has a test-split span-level answer for its own detector (`noisy_recall_only` ≈ 0.37–0.42 for arm b vs ≈ 0.45 official recall). Re-deriving that adds little beyond surfacing it.
- **It adds little on the metric-cost question.**
  - The 90.5% span-recall bound (§6.1) and the 0.5321 vs 0.5307 clean_span comparison (§7.4) already settle what the conflation costs under official scoring.
  - A train-split study does not change that arithmetic, which is about test.
- **Truth verification would be a genuine addition, if included.**
  - Neither paper checks that implicit_true spans are actually true. Paper 1 relies on the README and annotator meta text.
  - VeriGray verified its own Out-Dependent labels with URLs but did not touch RAGTruth.
  - Even a small audited sample of train implicit_true spans would be new evidence. This is the one piece that changes what the label means rather than how it is scored.
- **Honest bottom line.** The incremental value is moderate, and only if the study meets three conditions:
  - (a) it uses non-RAGTruth-trained detectors;
  - (b) it reports span-overlap per task and per label type (most flagged spans are Subtle Baseless Info: 1,861 of 1,928);
  - (c) it is framed as a cross-domain check of VeriGray's Out-Dependent result.

  Run with a RAGTruth-trained detector, or framed as "the conflation costs recall", it largely restates paper 1.
