> **[AI-reported]** Literature and tooling search by a Claude Code research agent, 2026-12-18. Items marked UNVERIFIED or "snippet only" were not confirmed on the primary page.

# Prior work: true-but-unsupported content, RAGTruth `implicit_true`, and claim-level grounding checkers

Search date: 2026-12-18. Sources: arXiv, ACL Anthology, Zenodo, Hugging Face model cards, GitHub READMEs, and vendor docs. Every row below was read from the primary page unless it is marked **UNVERIFIED** (I couldn't confirm it on the primary source) or **snippet only** (I saw only a search-result snippet and never opened the page).

**The metrics differ across sources and cannot be compared directly.** You will see response-level F1, character-overlap span F1, balanced accuracy (BA), AUC, and HaluBench accuracy. Each number below names its metric.

---

## What's already done (plain English)

- **The faithfulness vs. factuality split is old and settled.** Maynez et al. 2020 introduced intrinsic vs. extrinsic hallucination and measured how often extrinsic content is still factual. In their data that was a small share of summaries: 2.2-6.6% of 500 summaries per model (Table 10). Cao et al. 2022 found that about half of the hallucinated *entities* in BART/XSum summaries were factual (441 of 862 extrinsic). Benchmarks then split on how to label such content:
  - RAGTruth labels it a hallucination and adds the `implicit_true` flag.
  - FaithBench gives it a separate "Benign" label and scores Benign as *consistent*.
  - VeriGray gives it an "Out-Dependent" label and drops it from binary scoring.
- **(a) has a strong answer for LLM judges, but only on summarization.** LLM judges largely treat true-but-unsupported content as faithful:
  - **Qi et al. 2025 (Findings of ACL).** GPT-4o caught only 40.5% of factual hallucinations, against 94.9% of non-factual ones. Llama3-8B caught 12.0%.
  - **Peisakhovsky et al. 2025.** "Extrinsic Correct" was the most common false negative for all four frontier LLMs tested. They also give causal-style evidence: P(True) for these facts clusters near 1, and when the true fact is swapped for a plausible false one, detection jumps to 88.1%. In other words, parametric knowledge suppresses detection.
  - **VeriGray 2025.** Out-Dependent sentences were "mainly misclassified as faithful" by LLM judges.
- **The same problem is known from the other side.** Some papers argue that true-but-unsupported content *shouldn't* be flagged and build detectors or labels to match: FRANQ (2025), HalluciNot/HDM-2 (2025), and the NeurIPS 2026 labeling-problem paper (Valjakka et al.). The last one reports that faithfulness-style prompts make judges flag many answers that humans call correct.
- **(b) has one RAGTruth-specific study, and it is not peer-reviewed.** Gómez García (Zenodo, July 2026, single author) quantified the `implicit_true` subclass in RAGTruth:
  - It is 13.5% of gold spans and 14.56% of gold characters.
  - It caps span recall at 90.5% for any detector that excludes it.
  - Down-weighting it during training *lowered* clean-span and response F1 in a dose-dependent way. The author reads this as the RAGTruth-trained model having learned the distinction.
  - No detector-by-detector comparison is reported.
- **Trained small detectors almost all learn from either RAGTruth or NLI/synthetic data, and the card usually says which:**
  - RAGTruth in training: LettuceDetect, Lynx, the RAGTruth Llama-2-13B baseline.
  - Not RAGTruth: MiniCheck and Bespoke-MiniCheck (ANLI + synthetic), AlignScore (4.7M examples from 7 tasks), Luna (GPT-4-labeled QA), SummaC (VitaminC NLI), FactCC (synthetic CNN/DM).
  - Not stated on the card: HHEM-2.1-Open, Granite Guardian.
  - This split is the natural axis for (b).
- **(c): RAGTruth label quality has been questioned in general, but `implicit_true` itself has never been audited.**
  - RT4CHART (Yu et al. 2026) re-annotated RAGTruth as "RAGTruth-Enhance" and found 1.68x more hallucinated responses.
  - Krouska et al. (Dec 2026) point out that unflagged baseless spans can also be true, so the flag is not exhaustive.
  - RAGTruth reports 78.8% span-level agreement overall and gives no separate number for `implicit_true`.
- **Commercial and API checkers are document-strict by design.** Google's check-grounding docs show a true claim absent from the facts ("Kate Winslet starred...") getting no citation. Azure groundedness flags anything not supported by the source, and it retires on 2027-04-30. HDM-2 is the one tool that explicitly treats "ungrounded but common knowledge" as its own class.

## What looks still open

1. **No published per-detector recall on RAGTruth `implicit_true` spans.** I found no paper or repo reporting how often LettuceDetect, HHEM, MiniCheck, AlignScore, Lynx, Granite Guardian, or LLM judges flag `implicit_true` spans versus other gold spans. The LLM-judge evidence above is on summarization (XSum/DeFacto, VeriGray), not RAGTruth QA or data-to-text.
2. **No controlled test of "trained on RAGTruth vs. general NLI skill".** No study compares RAGTruth-trained detectors (LettuceDetect, Lynx, the RAGTruth Llama-2-13B) with untrained ones (Bespoke-MiniCheck, AlignScore, SummaC) on exactly these spans. Gómez García comes closest but tests one in-house model under loss reweighting.
3. **No audit of the `implicit_true` labels themselves.** Nobody has checked whether flagged spans are actually true, or whether unflagged Baseless spans are true and should have been flagged. Whether the flag (added in the Feb 2024 data update) was double-annotated like the main labels is **UNVERIFIED**.
4. **Two confounds that any analysis has to control for:**
   - **Subtlety.** Gómez García reports the low-intensity ("Subtle") prefix on 90.6% of `implicit_true` spans, against 4.4% of other gold spans. It also reports that 73.64% of Subtle Baseless Info spans are in that subclass. A detector that misses `implicit_true` spans may be missing *subtle* spans, not *true* ones. Compare `implicit_true` with non-`implicit_true` spans *within* Subtle Baseless Info.
   - **Task type.** RAGTruth Table 10 shows `implicit_true` is about 25-37% of QA hallucination spans, but about 5-15% of data-to-text and 6-23% of summarization spans, depending on the generating model. Dubanowska et al. 2025 showed that task type alone drives much of the RAGTruth AUC. Stratify by task.
5. **How LLM-AggreFact converted RAGTruth, including `implicit_true`, is undocumented** on the dataset card and the leaderboard blog. That matters because the leaderboard's "RAGTruth" column is the most-cited RAGTruth number for MiniCheck-family and Granite models.

---

## Papers

| Citation | Year | Link | What they did | Closeness | Key number(s) |
|---|---|---|---|---|---|
| Niu et al., RAGTruth (ACL 2024) | 2024 | https://arxiv.org/abs/2401.00396 · repo https://github.com/ParticleMedia/RAGTruth | 18k RAG responses (QA, data-to-text, summarization; 6 LLMs) with word-level spans in 4 types. Unsupported but possibly true information is labeled a hallucination, with an extra `implicit_true` span flag (added in the 2024/02 update). | Direct (defines the flag) | 1,928 of 14,289 spans are `implicit_true` (13.5%), concentrated in QA (Table 10). Annotator agreement 91.8% response-level, 78.8% span-level. Test set 450 source instances (2,700 responses). |
| Gómez García, "Two Kinds of Hallucination, One Positive Class: A Concentrated Conflation in RAGTruth" (Zenodo preprint, DOI 10.5281/zenodo.21693377) | 2026 | https://zenodo.org/records/21693377 · code https://github.com/hugoomez/rag-hallucination-detector | Shows the `implicit_true` / low-intensity subclass is a structured conflation inside RAGTruth's single positive class. Quantifies its effect on official scoring and runs a pre-registered loss down-weighting experiment on a ModernBERT token classifier. Single author, not peer-reviewed. | **Direct** for (b) and (c) | 13.5% of spans / 14.56% of characters. Low-intensity prefix on 90.6% of these spans vs 4.4% of others. Record page, verbatim: "73.64% of spans typed 'Subtle Baseless Info' are themselves the low-intensity, ungrounded-but-true subclass". Excluding the subclass caps span recall at 90.5%. Down-weighting lowered F1 monotonically (negative result). |
| Qi, Cao, He, Yuan, "Evaluating LLMs' Assessment of Mixed-Context Hallucination Through the Lens of Summarization" (Findings of ACL 2025) | 2025 | https://arxiv.org/abs/2503.01670 · https://aclanthology.org/2025.findings-acl.847 | This is the "Qi et al. 2025" anchor. Builds FHSumBench (XSum-based) with factual vs. non-factual hallucinations and tests LLM judges across prompting, retrieval, and model size. | **Direct** for (a), LLM judges, summarization | FHSumBench has 1,336 summaries (501 factual hallucination / 410 non-factual / 425 clean). Factual-hallucination detection accuracy: GPT-4o 40.5% vs 94.9% non-factual; Llama3-8B 12.0%. 63.3% of sampled GPT-4o CoT errors called the summary "no hallucination". Retrieval raised Llama3-8B to 61.3%. |
| Peisakhovsky, Gekhman, Mass, Ein-Dor, Reichart, "Fine-Grained Detection of Context-Grounded Hallucinations Using LLMs" (Technion / IBM) | 2025 | https://arxiv.org/abs/2509.22582 | Over 1,000 human-annotated localization examples built on DeFacto (XSum). Evaluates GPT-4o, Claude-3.5-Sonnet, Gemini-1.5-pro, and Llama-3.1-405B. Error analysis of 150 false negatives per model. | **Direct** for (a), with a causal mechanism | Best F1 0.67. "Extrinsic Correct" is the most common false-negative category for all models. P(True) for those facts is concentrated near 1. Counterfactual (false) replacements were detected 88.1% of the time. |
| Ding, Luo, Cao, Luo, "The Gray Zone of Faithfulness: Taming Ambiguity in Unfaithfulness Detection" (VeriGray) | 2025 (v4 Dec 2025) | https://arxiv.org/abs/2510.21118 · data https://huggingface.co/datasets/Ding-Qiang/veri-gray | 2,044 sentence-level summarization labels with an **Out-Dependent** class (entailed only with world knowledge) and an Ambiguous class. Tests MiniCheck-7B, Lynx 8B/70B, ANAH-v2, ReDeEP, and LLM judges (GPT-5, DeepSeek, Qwen3). | **Direct** for (a) | About 8-9% of sentences are Out-Dependent. Out-Dependent recall is "consistently low" and these sentences are "mainly misclassified as faithful". GPT-5+RAG: BA 83.6%. Only names RAGTruth in a comparison table and does not discuss `implicit_true`. |
| Maynez, Narayan, Bohnet, McDonald, "On Faithfulness and Factuality in Abstractive Summarization" (ACL 2020) | 2020 | https://arxiv.org/abs/2005.00661 | Defines intrinsic vs. extrinsic hallucination and factual vs. faithful. Human study on XSum. Shows textual entailment tracks faithfulness better than ROUGE. | Background (origin of the distinction) | Over 70% of summaries hallucinate. "Over 90% of extrinsic hallucinations were erroneous." Extrinsic-and-factual = 2.2-6.6% *of 500 summaries* per model (Table 10; this is a share of summaries, not of hallucinations). Entailment's Spearman correlation with faithfulness is 0.431. |
| Cao, Dong, Cheung, "Hallucinated but Factual! Inspecting the Factuality of Hallucinations in Abstractive Summarization" (ACL 2022) | 2022 | https://aclanthology.org/2022.acl-long.236 · https://arxiv.org/abs/2109.09784 | XEnt dataset (800 BART/XSum summaries, 2,838 entities). EntFA classifies hallucinated entities as factual or non-factual from prior and posterior probabilities. | Partial (entity-level, summarization) | 441 factual vs 421 non-factual extrinsic hallucinated entities, so about 51% factual. EntFA factuality accuracy 90.95%. |
| Bao et al., FaithBench (NAACL 2025) | 2024/25 | https://arxiv.org/abs/2410.13210 | Human-annotated summaries from about 10 LLMs with Unwanted / Questionable / **Benign** labels (Benign = hallucination supported by world knowledge). | Partial: Benign ≈ `implicit_true`, but no per-label detector analysis | In detector scoring, Benign counts as consistent and Questionable as hallucinated. Detectors near chance (BA): HHEM-2.1-Open 51.37, MiniCheck-DeBERTa-L 54.95, GPT-4-Turbo 57.65. Agreement on the gray labels is described as low. |
| Tamber et al., FaithJudge, "Benchmarking LLM Faithfulness in RAG with Evolving Leaderboards" (EMNLP 2025 Industry) | 2025 | https://arxiv.org/abs/2505.04847 | Few-shot LLM judge that uses FaithBench human annotations. Vectara leaderboard. | Background | Per-detector numbers differ across v1, v2, and the poster depending on protocol (**snippet only**, not cited here). |
| Tang, Laban, Durrett, MiniCheck + LLM-AggreFact (EMNLP 2024) | 2024 | https://arxiv.org/abs/2404.10774 · leaderboard https://llm-aggrefact.github.io/ | Sentence-level grounded fact-checking. Synthetic C2D/D2C data plus ANLI. Benchmark aggregating 10, later 11, datasets; RAGTruth was added 2024-09. | Background / tooling | MiniCheck-FT5 (770M) 74.7% BA in the paper. How RAGTruth was converted and how `implicit_true` was treated is undocumented (dataset card, blog). |
| Fadeeva et al., FRANQ, "Faithfulness-Aware Uncertainty Quantification for Fact-Checking the Output of RAG" | 2025 (v5 Apr 2026) | https://arxiv.org/abs/2505.21072 | Argues detectors wrongly flag true-but-unsupported claims. Estimates factuality *conditioned on* faithfulness. New long-form QA dataset labeled for both factuality and faithfulness. | Partial (opposite stance; dataset has both axes) | No numbers on the abstract page. The κ = .586 for faithfulness labels is **snippet only**. |
| Paudel et al., "HalluciNot: Hallucination Detection Through Context and Common Knowledge Verification" (AIMon, HDM-2) | 2025 | https://arxiv.org/abs/2504.07069 · model https://huggingface.co/AimonLabs/hallucination-detection-model | A detector that first flags context-ungrounded text, then *clears* common-knowledge statements. HDMBench. | Partial (a tool built around exactly this distinction) | Model card: RAGTruth P 0.85 / R 0.81 / F1 0.83 (granularity not stated). |
| Valjakka, Kivimäki, Mylläri, Nurminen, "The Labeling Problem in Hallucination Detection Benchmarks: An Empirical Evaluation" (NeurIPS 2026 E&D) | 2026 | https://arxiv.org/abs/2610.08026 | 900 human-labeled QA answers. Compares lexical, NLI, and 7 LLM-judge labelers under faithfulness vs. factual-correctness prompts. | Partial (open-domain QA, reference answers, not RAGTruth) | Faithfulness prompts are false-positive-dominant. A factual-correctness prompt improved agreement with humans for most judge/generator pairs. The abstract gives no numbers. |
| Yu, Zhang, Lin, Briand, Muñoz, RT4CHART, "Retromorphic Testing with Hierarchical Verification for Hallucination Detection in RAG" | 2026 | https://arxiv.org/abs/2603.27752 | Claim-level entailed / contradicted / baseless verification. **Re-annotates RAGTruth** as RAGTruth-Enhance (2,675 samples) and RAGTruth++ (408). | Direct for (c) in general, not for `implicit_true` | 1.68x more hallucinated responses (3.1x more spans, **snippet only**) than the original labels. RT4CHART span F1 47.5% on RAGTruth-Enhance. Authors' own re-annotation, so there is a conflict of interest. |
| Krouska, Troussas, Mylonas, Sgouropoulou, "Do LLMs Hallucinate Alike? ..." (Electronics 15(24):5839) | 2026 | https://www.mdpi.com/2079-9292/15/24/5839 | Cross-model "collective hallucination" lexical detector on RAGTruth. Breaks out `implicit_true`. | Partial (c) | Confirms 1,928 `implicit_true` spans. They are "collective" more often (24.6% vs 18.9%). Notes unflagged baseless spans can also be true. |
| Dubanowska et al., "Representation-based Broad Hallucination Detectors Fail to Generalize Out of Distribution" (Samsung AI) | 2025 | https://arxiv.org/abs/2509.19372 | Shows RAGTruth AUC for ReDeEP and similar methods is largely driven by task type (data-to-text has a far higher hallucination rate). Out-of-distribution performance is near random. | Background (confound) | A naive "data-to-text = hallucinated" classifier gets AUC 0.7119 vs ReDeEP 0.7325. OOD (SQuAD) AUC about 0.48-0.55. |
| Bouke, "Sentence-Level Context Sensitivity as a Training-Free Detector of Unsupported Content, Evaluated Against Trained Verifiers" | 2026 | https://arxiv.org/abs/2607.04223 | Compares a training-free signal with AlignScore, MiniCheck, chunk-NLI, ContextCite, and a 14B judge on 600 RAGTruth responses. Excluded LettuceDetect because it was trained on RAGTruth. | Partial (same detector family; no `implicit_true` breakdown) | RAGTruth span AUC: MiniCheck full-context 0.831, AlignScore per-chunk 0.765, LLM judge 0.853. |
| Kovács, Recski, LettuceDetect | 2025 | https://arxiv.org/abs/2502.17125 | ModernBERT token classifier trained on RAGTruth. Contains the most-reused RAGTruth results table. | Tooling / leaderboard | See the leaderboard section. Does not mention `implicit_true`. |
| Belyi et al., Luna (COLING 2025 Industry) | 2024 | https://arxiv.org/abs/2406.00975 | DeBERTa-large token-level detector trained on GPT-4-labeled RAG QA (not RAGTruth). Evaluated on RAGTruth. | Tooling | RAGTruth response F1 65.4 overall. |
| Ravi et al., Lynx (Patronus) | 2024 | https://arxiv.org/abs/2407.08488 | Llama-3 judge fine-tuned on perturbed RAGTruth, DROP, CovidQA, and PubMedQA samples. HaluBench (includes the RAGTruth test split). | Tooling | HaluBench accuracy: Lynx-70B 87.4, GPT-4o 86.5, Lynx-8B 82.9 (RAGTruth subset 80.0). RAGTruth is in **both** training and HaluBench, so contamination is possible. |
| Dziri, Rashkin, Linzen, Reitter, BEGIN (TACL 2022) | 2022 | https://aclanthology.org/2022.tacl-1.62 | Attribution benchmark for knowledge-grounded dialogue. 8 metrics rely on spurious lexical-overlap cues. | Background | 12k turns. |
| Laban et al., SummaC (TACL 2022) | 2022 | https://aclanthology.org/2022.tacl-1.10 | Sentence-level NLI matrix for summary consistency. States that accurate-but-unsupported content counts as *inconsistent* (search snippet; I did not re-read the passage). | Background | — |
| Peripheral, never opened (**snippet only**) | 2025-26 | VERITYGATE https://arxiv.org/abs/2610.00833 · Semantic Illusion https://arxiv.org/abs/2512.15068 · LUMINA https://arxiv.org/abs/2509.21875 · NLLP 2026 https://aclanthology.org/2026.nllp-1.6.pdf · blog (body unread) http://musingsaboutlibrarianship.blogspot.com/2025/02/when-is-hallucination-not-hallucination.html | Related judge-bias and context-vs-parametric work. | Unknown | Not used. |

---

## Tools

| Tool | Output granularity | Training data (RAGTruth in it?) | License | CPU? | Source |
|---|---|---|---|---|---|
| **LettuceDetect** (KRLabs; v1 ModernBERT base/large; v2 adds mmBERT and Qwen-2B) | Token and span (char offsets + confidence). v2 adds a category and optional reason per span. | **Yes, RAGTruth.** v2 adds PsiloQA (14 languages) and a code/tool-output set. | MIT | Not stated (encoders are small; likely CPU-feasible, **UNVERIFIED**) | https://github.com/KRLabsOrg/LettuceDetect · paper https://arxiv.org/abs/2502.17125 · HF Space https://huggingface.co/spaces/KRLabsOrg/lettucedetect |
| **MiniCheck** (RoBERTa-L, DeBERTa-v3-L, Flan-T5-L) | Sentence-level: (doc, sentence) → probability and label | **No.** 14K synthetic C2D/D2C; DeBERTa and FT5 add 21K ANLI. | Repo Apache-2.0; individual checkpoint licenses **UNVERIFIED** | Not stated | https://github.com/Liyan06/MiniCheck · https://arxiv.org/abs/2404.10774 |
| **Bespoke-MiniCheck-7B** (InternLM2.5-7B) | Sentence-level label + probability. Docs up to 32K tokens. | **No.** 21K ANLI + 14K synthetic (Llama-3.1-405B). Card says LLM-AggreFact was unseen. | CC BY-NC 4.0 | Impractical (8B BF16; GPU/vLLM) | https://huggingface.co/bespokelabs/Bespoke-MiniCheck-7B |
| **Vectara HHEM-2.1-Open** (flan-t5-base) | One 0-1 score per premise-hypothesis pair (apply per sentence yourself) | **Not stated on card (UNVERIFIED).** RAGTruth is listed only as an eval set. | Apache-2.0 | **Yes.** Under 600 MB RAM; about 1.5 s per 2k tokens on CPU (card) | https://huggingface.co/vectara/hallucination_evaluation_model · Space https://huggingface.co/spaces/vectara/hhem-2.1-open-demo |
| **AlignScore** (RoBERTa base/large) | Score per context-claim. `nli_sp` mode splits the claim into sentences and averages. | **No.** About 4.7M examples from 7 tasks (NLI, QA, paraphrase, fact verification, IR, STS, summarization). | MIT | Not stated (examples use CUDA) | https://github.com/yuh-zha/AlignScore |
| **SummaC** (ZS / Conv) | Sentence-granularity NLI → document score | **No** (VitaminC NLI in the examples) | Apache-2.0 | **Yes** (examples use `device="cpu"`) | https://github.com/tingofurro/summac |
| **FactCC / FactCCX** | Document-claim binary. FactCCX also gives supporting and conflicting spans. | **No.** Rule-based transformations of CNN/DM. | BSD-3-Clause; **archived 2025-05-01** | Not stated | https://github.com/salesforce/factCC |
| **RAGAS Faithfulness** | Response score = supported claims / total claims (LLM claim decomposition + verification). An HHEM variant exists. | N/A (prompted LLM; the HHEM variant inherits HHEM's training) | Apache-2.0 (repo; not stated on the docs page, **UNVERIFIED**) | HHEM variant defaults to CPU | https://docs.ragas.io/en/stable/concepts/metrics/available_metrics/faithfulness/ |
| **RAGChecker** (Amazon) | Claim-level entailment metrics (faithfulness, hallucination, context utilization, noise sensitivity, etc.) | N/A (LLM extractor + checker; RefChecker) | Apache-2.0 | Needs an LLM (Bedrock in the examples) | https://github.com/amazon-science/RAGChecker |
| **TruLens groundedness** | LLM-with-CoT groundedness score 0-1. An NLI variant exists via the HF provider. Whether it splits per sentence is **UNVERIFIED**. | N/A | **UNVERIFIED** | Depends on provider | https://trulens.org/trulens_eval/evaluation/feedback_evaluations/groundedness_benchmark/ |
| **Patronus Lynx** (8B, 70B; Llama-3) | Response-level PASS/FAIL + bullet reasoning (JSON) | **Yes.** RAGTruth, DROP, CovidQA, PubMedQA (perturbed with GPT-4o; 2,400 training samples). | CC BY-NC 4.0 (8B card) | Impractical (8B) | https://huggingface.co/PatronusAI/Llama-3-Patronus-Lynx-8B-Instruct · https://arxiv.org/abs/2407.08488 |
| **IBM Granite Guardian 3.3-8B** (groundedness risk) | Yes/no in `<score>` tags. Thinking mode adds a trace with "Claim_error_span". | "Human annotations + synthetic data"; whether RAGTruth is included is **UNVERIFIED** | Apache-2.0 | Impractical (8B) | https://huggingface.co/ibm-granite/granite-guardian-3.3-8b |
| **Galileo Luna** (DeBERTa-v3-large, 440M) | Token-level support probability → span / example | **No.** GPT-4-turbo-labeled RAG QA across 5 verticals. RAGTruth eval only. | Weights released? **UNVERIFIED** (paper doesn't say; product-hosted) | Paper says local-GPU-hostable | https://arxiv.org/abs/2406.00975 |
| **AIMon HDM-2** | Word-level and sentence-level probabilities, plus a common-knowledge filter that *clears* ungrounded-but-known facts | Card lists HDM-Bench; RAGTruth eval only | CC BY-NC-SA 4.0 | Yes but slow (about 262 s average on CPU vs 0.2 s on an L4) | https://huggingface.co/AimonLabs/hallucination-detection-model · https://arxiv.org/abs/2504.07069 |
| **Azure AI Content Safety groundedness detection** | `ungroundedDetected`, `ungroundedPercentage`, `ungroundedDetails[]` (text + offset/length, optional reason). Optional correction. | Proprietary | Paid API; **retires 2027-04-30** | Cloud | https://learn.microsoft.com/en-us/azure/ai-services/content-safety/concepts/groundedness · quickstart https://learn.microsoft.com/en-us/azure/ai-services/content-safety/quickstart-groundedness |
| **Google Vertex AI check grounding API** | Support score (about the fraction of grounded claims). Per-claim byte offsets + citations. Optional claim-level scores. Each sentence is one claim. | Proprietary | Paid API | Cloud | https://docs.cloud.google.com/generative-ai-app-builder/docs/check-grounding (docs example: a true claim absent from the facts gets no citation) |

---

## RAGTruth leaderboard numbers (with source and metric)

**Response-level (example-level) F1 on the RAGTruth test set.** Source: LettuceDetect paper Table (https://arxiv.org/html/2502.17125). Overall F1, with QA / D2T / Summ F1 where given:

| Method | Overall F1 | QA | D2T | Summ |
|---|---|---|---|---|
| Prompt gpt-4-turbo | 63.4 | 45.6 | 78.3 | 47.6 |
| Prompt gpt-3.5-turbo | 52.9 | — | — | — |
| SelfCheckGPT (gpt-3.5) | 58.8 | — | — | — |
| RAGAS Faithfulness | 52.0 | — | — | — |
| TruLens Groundedness | 60.4 | — | — | — |
| ChainPoll | 46.7 | — | — | — |
| Luna | 65.4 | — | — | — |
| Fine-tuned Llama-2-13B (RAGTruth paper) | 78.7 | 68.2 | 88.1 | 59.1 |
| LettuceDetect-base-v1 | 76.07 | — | — | — |
| LettuceDetect-large-v1 | 79.22 | 70.18 | 88.54 | 59.69 |
| RAG-HAT | 83.9 | — | — | — |

Other response-level figures:

- Kovács et al. 2026 Qwen3.5-2B: 81.8 example-F1 (https://arxiv.org/abs/2607.00895).
- HDM-2 card: F1 0.83 (granularity not stated).
- Gómez García ModernBERT token model: response F1 0.7631 (repo).

**Span-level (character-overlap) F1.** Same LettuceDetect source:

| Method | Overall span F1 |
|---|---|
| Prompt gpt-4-turbo | 28.3 |
| Fine-tuned Llama-2-13B | 52.7 |
| LettuceDetect-base | 55.44 |
| LettuceDetect-large | 58.93 |

Other span-level figures:

- LettuceDetect v2 README: Qwen-2B 0.574, mmBERT-base 0.528 on a "RAGTruth slice".
- Gómez García model: 51.13 (repo).
- RT4CHART: 47.5 on RAGTruth-Enhance (relabeled, so not comparable).

**Balanced accuracy, RAGTruth subsets:**

- **HHEM-2.1-Open card:** RAGTruth-Summ 64.42, RAGTruth-QA 74.28.
- **Granite Guardian 3.3-8B card (LLM-AggreFact RAGTruth):** 0.831 no-think / 0.821 think.
- **LLM-AggreFact leaderboard "RAG Truth" column** (https://llm-aggrefact.github.io/, no date shown):

| Model | RAG Truth |
|---|---|
| nimble-v4-max | 90.5 |
| Claude-3.5 Sonnet | 86.1 |
| gpt-4o-2024-05-13 | 84.3 |
| Bespoke-MiniCheck-7B | 84.0 |
| Granite Guardian 3.3 | 82.2 |
| MiniCheck-Flan-T5-L | 78.0 |

  HHEM, AlignScore, and Lynx are not on the leaderboard page. Note that these subsets are LLM-AggreFact's RAGTruth conversion, and its handling of `implicit_true` is undocumented.

**AUC:** Bouke 2026, span-level on a 600-response RAGTruth sample: MiniCheck (full context) 0.831, AlignScore 0.765, chunk-NLI 0.721, 14B LLM judge 0.853.

**HaluBench accuracy (RAGTruth subset):** Lynx-8B 80.0 (model card).

**No source I found reports detector performance restricted to, or excluding, `implicit_true` spans.**
