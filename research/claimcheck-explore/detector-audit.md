> **[AI-reported]** Written by a Claude Code research agent on 2026-12-18 from model cards, papers and the LettuceDetect/MiniCheck repos (commit permalinks inline). Items marked UNVERIFIED were not confirmed from a primary source.

# Hallucination detector audit: LettuceDetect, HHEM-2.1-Open, MiniCheck (+ 2025-26 small alternatives)

Audit date: 2026-12-18. Primary sources only. Local clones used for line numbers:
- LettuceDetect @ `af01c274172b18125b788df22d925c570cb99777` (HEAD, 2026-12-07), full history fetched.
- MiniCheck @ `b58b9fa69acbd1015ec970fa65dd752413a053d2` (HEAD, 2025-08-27).

Permalink bases used below:
- `LD = https://github.com/KRLabsOrg/LettuceDetect/blob/<sha>/...`
- `MC = https://github.com/Liyan06/MiniCheck/blob/b58b9fa69acbd1015ec970fa65dd752413a053d2/...`

Anything not confirmed from a primary source is marked **UNVERIFIED**.

---

## 1. LettuceDetect

### 1a. RAGTruth preprocessing: what happens to `implicit_true`?

**Answer: the flag is ignored. Every annotated span is kept as a hallucination positive, whatever its `implicit_true` or `due_to_null` value.** Nothing is dropped or relabeled.

Source: `lettucedetect/preprocess/preprocess_ragtruth.py` L36-45 at HEAD.
https://github.com/KRLabsOrg/LettuceDetect/blob/af01c274172b18125b788df22d925c570cb99777/lettucedetect/preprocess/preprocess_ragtruth.py#L36-L45

```python
    for label in response["labels"]:
        start_char = label["start"]
        end_char = label["end"]
        labels.append(
            {
                "start": start_char,
                "end": end_char,
                "label": label["label_type"],
            }
        )
```

- Only `start`, `end`, and `label_type` are copied. The string `implicit` appears nowhere in the repo (`grep -rn implicit` at HEAD returns nothing).
- Then the token labeler marks any token that overlaps any span as 1, with no filter on label type. See `lettucedetect/datasets/hallucination_dataset.py` L214-218 at HEAD:
  https://github.com/KRLabsOrg/LettuceDetect/blob/af01c274172b18125b788df22d925c570cb99777/lettucedetect/datasets/hallucination_dataset.py#L212-L220
  ```python
            token_label = 0
            # If token overlaps any annotated hallucination span, mark it as hallucinated (1).
            for ann in sample.labels:
                if token_abs_end > ann["start"] and token_abs_start < ann["end"]:
                    token_label = 1
                    break
  ```
- The same logic was in place when the v1 weights were trained. See `git show e738f8e:lettucedetect/preprocess/preprocess_ragtruth.py` L80-87 and `54a5f43:lettucedetect/datasets/ragtruth.py` L103-106. The file's git history (`git log -- lettucedetect/preprocess/preprocess_ragtruth.py`) shows only cf5e1c5, f7e2ce9, e738f8e, 54a5f43, and b886040, all of which copy the same three fields.

Scale, computed by me from RAGTruth `dataset/response.jsonl` (https://github.com/ParticleMedia/RAGTruth/tree/main/dataset; script at `tmp/scripts/rt_stats.py`):

| split | explicit spans | implicit_true spans | due_to_null spans | responses positive only via implicit_true |
|---|---|---|---|---|
| train (15,090 responses) | 10,929 | 1,827 | 1,441 | 605 |
| test (2,700 responses) | 1,432 | 101 | 201 | 49 |

So under LettuceDetect's preprocessing, 49 test responses count as hallucinated solely because of implicit_true spans.

**Evaluation gold uses the same labels.**
- `scripts/evaluate.py` at ad78c3e (L47-48) loads test samples from the same `ragtruth_data.json`.
- `evaluate_model_example_level` derives the gold example label from those token labels: `true_example_label = 1 if (sample_labels == 1).any()`. This is `lettucedetect/models/evaluator.py` L146 at ad78c3e (https://github.com/KRLabsOrg/LettuceDetect/blob/ad78c3ea15b5e3070386ca02f125b2a8bd161f79/lettucedetect/models/evaluator.py#L131-L149).
- So the published test numbers count implicit_true and due_to_null spans as positives, in both training and evaluation.
- Whether that matches RAGTruth's own evaluation convention: **UNVERIFIED** (not checked against Niu et al.).

Upload-time check: commit 6e745f5 (2025-02-10 12:58, "Upload script") has the identical three-field copy at L77-86 of `preprocess_ragtruth.py`.

### 1b. Validation split

**Current code (HEAD): yes.** The split takes 10% of RAGTruth train, by response, using `random.seed(42)` and `random.shuffle`.

`scripts/train.py` L74-89 and L99-100:
https://github.com/KRLabsOrg/LettuceDetect/blob/af01c274172b18125b788df22d925c570cb99777/scripts/train.py#L74-L100
```python
def split_train_dev(
    samples: list[HallucinationSample], dev_ratio: float = 0.1, seed: int = 42
) -> tuple[list[HallucinationSample], list[HallucinationSample]]:
    random.seed(seed)
    random.shuffle(samples)
    dev_size = int(len(samples) * dev_ratio)
    train_samples = samples[:-dev_size]
    dev_samples = samples[-dev_size:]
    return train_samples, dev_samples
...
    ragtruth_train_samples = [sample for sample in ragtruth_data.samples if sample.split == "train"]
    ragtruth_train_samples, ragtruth_dev_samples = split_train_dev(ragtruth_train_samples)
```

- `set_seed(123)` at L94 runs first, but `split_train_dev` reseeds with 42, so 123 has no effect on the split.
- The split is by response, not by source. Replicating it (see below), all 1,188 dev `source_id`s also appear in the train portion, because the same source is shared by responses from 6 models. That leaks sources between train and dev.
- If `--ragbench-path` is passed, RAGBench is appended after the RAGTruth split (L105-116), so the RAGTruth dev split doesn't change.
- **Reproducible: yes, given an unchanged `response.jsonl` row order.** The upstream `dataset/response.jsonl` was last changed on 2024-02-04 (commit 1d52a81c, "update data"; before that 87081c53, 2024-01-15, "release dataset"). Source: `gh api repos/ParticleMedia/RAGTruth/commits?path=dataset/response.jsonl`. So its order has been stable for all LettuceDetect training. Sample order equals `response.jsonl` order (preprocess L64-66), filtered to `split=="train"`. I re-implemented the split, without importing repo code, under Python 3.11.14 and 3.12.12. Both gave an identical result: 15,090 train responses, `dev_size=1509`, 13,581 remaining. The first sorted dev ids are `[6, 9, 18, 33, 41, 60, 61, 77, 82, 114]`, and the sha1 of the sorted id list is `095fde18201b`. This is my own replication, not an author-published list.
- History: `split_train_dev` first appears in commit b886040 (2025-03-21, "Feature/translation ragbench (#9)"). Found with `git log -S split_train_dev`.

**The published v1 base/large checkpoints did NOT use this split.** This is the important caveat. It is inferred from the commit timeline. **UNVERIFIED by the authors**, who don't state it.
- HF commit history for both repos shows `model.safetensors` uploaded on **2025-02-10**. The only non-README commit after that is "Remove 'reference_compile' from config.json" on 2025-04-01. Sources: https://huggingface.co/api/models/KRLabsOrg/lettucedect-base-modernbert-en-v1/commits/main and https://huggingface.co/api/models/KRLabsOrg/lettucedect-large-modernbert-en-v1/commits/main
- The training code at that time (`ad78c3e`, 2025-02-09, the last commit before upload) used the **RAGTruth test set** as the evaluation loader. There was no dev split. See `scripts/train.py` L19-24 and L37-39, L45-53:
  https://github.com/KRLabsOrg/LettuceDetect/blob/ad78c3ea15b5e3070386ca02f125b2a8bd161f79/scripts/train.py#L19-L24
  ```python
    train_samples = [
        sample for sample in rag_truth_data.samples if sample.split == "train"
    ]
    test_samples = [
        sample for sample in rag_truth_data.samples if sample.split == "test"
    ]
  ```
- The trainer then saved the epoch with the best hallucinated-class token F1 on that test loader. See `lettucedetect/models/trainer.py` L104-111 at ad78c3e:
  https://github.com/KRLabsOrg/LettuceDetect/blob/ad78c3ea15b5e3070386ca02f125b2a8bd161f79/lettucedetect/models/trainer.py#L104-L111
  ```python
            metrics = evaluate_model(self.model, self.test_loader, self.device)
            ...
            if metrics["hallucinated"]["f1"] > best_f1:
                best_f1 = metrics["hallucinated"]["f1"]
                self.model.save_pretrained(self.save_path)
  ```
- The code stayed that way through 54a5f43 (2025-02-27, `scripts/train.py` L52-53 and L80).
- The paper (§4) only says "We evaluated models using token-level F1 score, saving the best-performing checkpoint." It never mentions a validation set. https://arxiv.org/pdf/2502.17125
- **Consequences for v1 base/large:**
  - All 15,090 RAGTruth train responses were in training, so no RAGTruth-train slice is held out.
  - Checkpoint selection (best of 6 epochs) probably used test-set F1, so the reported test numbers are mildly optimistic.
  - Replicating the dev split above gives you nothing "clean" for v1.
- Other discrepancies:
  - `ad78c3e` hard-codes `answerdotai/ModernBERT-base` (L26, L41-42), so the exact script used for the large model isn't in the repo.
  - The paper says batch size 8. The code says 4 (ad78c3e L35; HEAD default L65).
  - So the released weights were not necessarily produced by the committed script verbatim. **UNVERIFIED.**
- Whether later models (EuroBERT May 2025, TinyLettuce Aug 2025) used `split_train_dev`: **UNVERIFIED**. The code existed by then, but their cards don't say.

### 1c. Checkpoints, context length, API, package

**English RAGTruth (v1) checkpoints.** Both have MIT license and were created 2025-02-10.
- `KRLabsOrg/lettucedect-base-modernbert-en-v1`: ModernBERT-base, 22 layers, hidden 768, safetensors 598 MB.
- `KRLabsOrg/lettucedect-large-modernbert-en-v1`: ModernBERT-large, 28 layers, hidden 1024, safetensors 1.58 GB.
- Sources: https://huggingface.co/api/models?author=KRLabsOrg ; config.json files at https://huggingface.co/KRLabsOrg/lettucedect-base-modernbert-en-v1/raw/main/config.json and https://huggingface.co/KRLabsOrg/lettucedect-large-modernbert-en-v1/raw/main/config.json
- The paper gives sizes of "150M for the base model and 396M for the large model". https://arxiv.org/pdf/2502.17125

**Full KRLabsOrg detector list, as of 2026-12-18** (https://huggingface.co/api/models?author=KRLabsOrg):
- EuroBERT v1, 210m/610m × {de, fr, es, it, pl, cn}, e.g. `lettucedect-610m-eurobert-de-v1`
- TinyLettuce: `tinylettuce-ettin-{17m,32m,68m}-en` and `-bioasq` variants
- `lettucedect-mmbert-{small,base}-hu-v1`
- `lettucedect-v2-mmbert-base` and `lettucedect-v2-qwen-2b`, plus `lettucedect-v2-taxonomy-head`
- `LFM2.5-Encoder-350M-hallucination-detector`
- `lettucedect-ultrabert-380m`
- `audit-small/large/9b`

**Max context length**
- Training and inference truncate at 4,096 tokens. The paper (§4) says: "tokenized to a maximum length of 4,096 tokens (in the current version we haven't utilized ModernBERT's full 8,192 context length)."
- The README says "4K for ModernBERT, 8K for EuroBERT" (README L64 at HEAD).
- Both configs have `max_position_embeddings: 8192`.
- The base card says "up to 8192 tokens". That is the architecture limit, not the training length.
- Inference default is `max_length: int = 4096` in `lettucedetect/detectors/transformer.py` L50 at HEAD:
  https://github.com/KRLabsOrg/LettuceDetect/blob/af01c274172b18125b788df22d925c570cb99777/lettucedetect/detectors/transformer.py#L47-L50
- Since 0.2.0, `predict()` auto-chunks context that exceeds `max_length` and takes the `max()` over chunks (L37-40, L130-139). `predict_prompt()` does not chunk (L151-154).

**Install**
- `pip install lettucedetect`. PyPI's current version is **0.2.3**, uploaded 2026-08-13 (https://pypi.org/pypi/lettucedetect/json).
- Repo HEAD `pyproject.toml` L7 says `version = "0.3.0"`, which is unreleased on PyPI. HEAD README "Latest Updates" only goes up to 0.2.2.
- README L93 note: the EuroBERT models need `transformers>=4.48.3,<5`. ModernBERT models are unaffected.

**Minimal snippet**, from README L105-130 at HEAD (https://github.com/KRLabsOrg/LettuceDetect/blob/af01c274172b18125b788df22d925c570cb99777/README.md) and the HF base card:
```python
from lettucedetect.models.inference import HallucinationDetector

detector = HallucinationDetector(
    method="transformer",
    model_path="KRLabsOrg/lettucedect-base-modernbert-en-v1",
)
contexts = ["France is a country in Europe. The capital of France is Paris. The population of France is 67 million.",]
question = "What is the capital of France? What is the population of France?"
answer = "The capital of France is Paris. The population of France is 69 million."
predictions = detector.predict(context=contexts, question=question, answer=answer, output_format="spans")
# [{'start': 31, 'end': 71, 'confidence': 0.99..., 'text': ' The population of France is 69 million.'}]
```
- `output_format` is `"tokens"` (default) or `"spans"` (transformer.py L108, L121).
- `HallucinationDetector` is a facade over `make_detector(method, **kwargs)` (`lettucedetect/models/inference.py` L19-25).
- README L187: the `TransformerDetector`/`make_detector` names are deprecated since 0.3.0, but `HallucinationDetector` and `predict*` keep working.

### 1d. Published RAGTruth test results (paper, Tables 2-3)

Source: https://arxiv.org/pdf/2502.17125 (v1, 2025-02-24; the only arXiv version).

| model | example-level P / R / **F1** | span-level P / R / **F1** |
|---|---|---|
| lettucedetect-base-v1 | 76.64 / 75.50 / **76.07** | 59.36 / 52.01 / **55.44** |
| lettucedetect-large-v1 | 80.44 / 78.05 / **79.22** | 64.92 / 53.96 / **58.93** |

Per-task example-level F1:

| model | QA | data2text | summarization |
|---|---|---|---|
| base | 65.52 | 87.89 | 50.52 |
| large | 70.18 | 88.54 | 59.69 |

Per-task span-level F1:

| model | QA | data2text | summarization |
|---|---|---|---|
| base | 61.50 | 57.39 | 36.71 |
| large | 64.41 | 60.04 | 44.63 |

- Span-level is character-overlap P/R/F1 (paper §5).
- Some secondary web summaries quote base as "76.8". The paper says **76.07**.
- The HF base card has a copy-paste error: it says "This is our Large model based on ModernBERT-large" (card L28 and L32). https://huggingface.co/KRLabsOrg/lettucedect-base-modernbert-en-v1

---

## 2. Vectara HHEM-2.1-Open (`vectara/hallucination_evaluation_model`)

**Training data**
- The model card lists no training data. RAGTruth appears only in evaluation tables (card "HHEM-2.1-Open vs. HHEM-1.0", Tables 2-3, RAGTruth-Summ and RAGTruth-QA). https://huggingface.co/vectara/hallucination_evaluation_model
- The Vectara blog "HHEM 2.1: A Better Hallucination Detection Model" (Aug 5, 2024) also gives no training data. It uses RAGTruth only as a benchmark. https://www.vectara.com/blog/hhem-2-1-a-better-hallucination-detection-model (read via fetch summarizer)
- **A Vectara-coauthored paper confirms RAGTruth train was used.** Tamber et al., "Benchmarking LLM Faithfulness in RAG with Evolving Leaderboards" (Waterloo + Vectara), arXiv 2505.04847v2, §2: "While specific training details remain confidential, we note that HHEM-2.1-open was trained using the RAGTruth training set among other datasets." https://arxiv.org/pdf/2505.04847v2
- Implication: HHEM's RAGTruth-test numbers are in-distribution, and RAGTruth-train responses are not clean for HHEM. Which other datasets were used is **UNVERIFIED** (confidential).

**Usage**, from the card's "Using with AutoModel" section:
```python
from transformers import AutoModelForSequenceClassification
model = AutoModelForSequenceClassification.from_pretrained(
    'vectara/hallucination_evaluation_model', trust_remote_code=True)
scores = model.predict([("The capital of France is Berlin.", "The capital of France is Paris.")])
# tensor([0.0111]); 1 = consistent / supported, 0 = hallucinated
```
- Pairs are `(premise, hypothesis)`. The card warns: "Do not do model(pairs)."
- `config.json` has `id2label {"0":"hallucinated","1":"consistent"}`, and `predict` returns softmax prob of class 1.
- Remote code `modeling_hhem_v2.py` L59-71:
  - Wraps each pair in the prompt `"<pad> Determine if the hypothesis is true given the premise?\n\nPremise: {text1}\n\nHypothesis: {text2}"` (the prompt string is shown in the card's pipeline example).
  - Tokenizes with `padding=True` and **no truncation** (L62-63).
  - Uses the first-token logits of a `T5ForTokenClassification`.
  - Source: https://huggingface.co/vectara/hallucination_evaluation_model/blob/main/modeling_hhem_v2.py
- `__init__` (L32) calls `AutoTokenizer.from_pretrained(config.foundation)`, i.e. `google/flan-t5-base`. So the first load also needs that repo (network or HF cache).
- The base model is `google/flan-t5-base` (card YAML).
- `predict()` runs the whole batch in one forward pass with padding. Batch long inputs yourself.

**Input length**
- Card: "HHEM-2.1-Open has an unlimited context length, while HHEM-1.0 is capped at 512 tokens." T5 relative position embeddings, plus no truncation in `predict`, means the real limit is memory/latency.
- Card efficiency figure: "less than 600MB RAM space at 32-bit precision and elapsing around 1.5 second for a 2k-token input on a modern x86 CPU."
- The blog reportedly says the leaderboard evaluates "up to 4096 tokens". That came via the fetch summarizer, so it is **UNVERIFIED verbatim**.

**Other facts**
- License: **Apache-2.0** (card YAML `license: apache-2.0`).
- The card YAML has `extra_gated_fields` (Company, Country), but the HF API reports `gated: False` (https://huggingface.co/api/models/vectara/hallucination_evaluation_model), and unauthenticated downloads of the weights and code files worked.
- **transformers versions:** the card says "Both transformers 4.x and 5.x are supported." That matches HF commit de9a5e6b (2026-10-06), "Support transformers 5 and refresh model card". The modeling file L33 adds `self.post_init()  # required by transformers>=5`. `config.json` was saved with `transformers_version: 4.39.3`. Commit log: https://huggingface.co/api/models/vectara/hallucination_evaluation_model/commits/main
- Output granularity: one score per (premise, hypothesis) pair. It gives no spans. To get sentence-level output, split the hypothesis yourself.

---

## 3. MiniCheck (Tang, Laban, Durrett; EMNLP 2024; arXiv 2404.10774)

**Install gotcha:** `pip install minicheck` from PyPI installs an **unrelated package**: version 0.4.0, "An explicit-state model checker in ~2900 lines" (https://pypi.org/pypi/minicheck/json). Install from git as the README says (L69):
`pip install "minicheck @ git+https://github.com/Liyan06/MiniCheck.git@main"`.
The repo's pyproject says `version = "0.1.0"` and Apache-2.0; the HF model cards say MIT.

**Training data** (HF cards and paper §4):

| checkpoint | backbone | size (card) | training data |
|---|---|---|---|
| `lytang/MiniCheck-Flan-T5-Large` | flan-t5-large | 0.8B (770M in paper Table 3) | 21K ANLI + 14K synthetic (7,076 C2D + 7,319 D2C) = 35K |
| `lytang/MiniCheck-DeBERTa-v3-Large` | deberta-v3-large | 0.4B (paper: 355M) | same 35K |
| `lytang/MiniCheck-RoBERTa-Large` | AlignScore RoBERTa-L (355M) | 0.4B | 14K synthetic only, fine-tuned from AlignScore's trained RoBERTa-Large |

- Sources: https://huggingface.co/lytang/MiniCheck-Flan-T5-Large (card L22-24), https://huggingface.co/lytang/MiniCheck-RoBERTa-Large (card L20-21), https://huggingface.co/lytang/MiniCheck-DeBERTa-v3-Large (card L22-23), and https://arxiv.org/pdf/2404.10774 (Table 1, Table 3, §4 "We take a subset (21K) of the ANLI training data... we have 35K training datapoints in total. We map the labels contradiction and neutral from ANLI to unsupported.").
- Synthetic data: https://huggingface.co/datasets/lytang/C2D-and-D2C-MiniCheck (README L155).

**RAGTruth: evaluation only, not training.**
- The paper doesn't mention RAGTruth anywhere. `grep -i ragtruth` on the arXiv text returns no hits.
- RAGTruth was added to the LLM-AggreFact *benchmark* in 2024/08 (README L22: "We includ one additional dataset RAGTruth to our benchmark... removed those non-checkworthy claims").
- The three small checkpoints were created on HF on 2024-04-14, before that (HF API `createdAt`).
- The cards say the LLM-AggreFact benchmark was "unseen by our models during training".
- Caveat: RoBERTa variant inherits AlignScore's pretraining. AlignScore (2023) predates RAGTruth (Jan 2024), so it can't contain it. That's a date inference; AlignScore's dataset list wasn't re-checked here (**UNVERIFIED** in detail).

**Usage**, README L91-108 at `b58b9fa6` (https://github.com/Liyan06/MiniCheck/blob/b58b9fa69acbd1015ec970fa65dd752413a053d2/README.md):
```python
from minicheck.minicheck import MiniCheck
scorer = MiniCheck(model_name='flan-t5-large', cache_dir='./ckpts')   # or 'roberta-large', 'deberta-v3-large'
pred_label, raw_prob, _, _ = scorer.score(docs=[doc, doc], claims=[claim_1, claim_2])
# pred_label [1, 0]; raw_prob [0.98..., 0.007...]   (1 = supported)
```
- README L84: "MiniCheck(document, sentence) -> [0, 1] is a sentence-level fact-checking model... the claim should first be broken up into sentences." The library does **not** split claims for you.

**Chunking behaviour** (the document is chunked; the claim is not):
- Default `max_model_len` (`minicheck/inference.py` L38-53):
  - flan-t5-large: 2048
  - roberta-large: 512
  - deberta-v3-large: 2048
  - https://github.com/Liyan06/MiniCheck/blob/b58b9fa69acbd1015ec970fa65dd752413a053d2/minicheck/inference.py#L38-L53
- Default `chunk_size` is **500 for flan-t5-large, 400 for roberta/deberta** (`minicheck/minicheck.py` L145-148). You can override it with `score(..., chunk_size=N)`.
  https://github.com/Liyan06/MiniCheck/blob/b58b9fa69acbd1015ec970fa65dd752413a053d2/minicheck/minicheck.py#L143-L153
- The document is sentence-split with NLTK `sent_tokenize`, keeping newlines (`inference.py` L17-26). Sentences are greedily packed into chunks (L102-137):
  - flan-t5 counts whitespace words.
  - roberta/deberta count tokenizer tokens.
- Each chunk is paired with the full claim. The final score is the **max** support probability over chunks (L159, L217-218). Label = `prob > 0.5` (minicheck.py L151).
- `score()` returns `pred_label, max_support_prob, used_chunks, support_prob_per_chunk` (minicheck.py L126-131).

**Install / CPU gotchas** (from code; nothing was run):
- All three checkpoints ship only `pytorch_model.bin`, with no safetensors (HF tree API).
  - Recent transformers refuses to `torch.load` `.bin` files unless torch>=2.6 (CVE-2025-32434).
  - I confirmed this in transformers 4.57.6, `utils/import_utils.py` `check_torch_load_is_safe` L1645-1652. The exact first transformers version with this check is **UNVERIFIED**.
- `inference.py` L40 and L62-63 pass `device_map="auto"`. In transformers, any `device_map` requires `accelerate` (modeling_utils.py L4807-4808 in 4.57.6), and `accelerate` is not in MiniCheck's pyproject dependencies.
- Sentence splitting uses NLTK `sent_tokenize`, so the punkt data must be available. Whether the package auto-downloads it is not checked (**UNVERIFIED**).
- `vllm` is imported lazily only for the 7B LLM path (`inference.py` L275), so the small models don't need it.

**Smallest / fastest on CPU**
- fp32 `.bin` sizes from the HF tree API give a parameter proxy:
  - RoBERTa-L: 1.42 GB, about 355M params
  - DeBERTa-v3-L: 1.74 GB, about 435M params (the paper's 355M figure excludes DeBERTa-v3's large embedding matrix; this is my inference from file size)
  - Flan-T5-L: 3.13 GB, about 783M params
- **RoBERTa-L is the smallest.**
- RoBERTa-L also has the shortest default context (512 tokens, chunk 400), so each forward pass is cheapest.
- The paper only reports **GPU** inference cost on the 13K LLM-AggreFact test set (Table 3): RoBERTa $0.20, DeBERTa $0.20, Flan-T5 $0.24.
- **No CPU benchmark is published. "RoBERTa-L is fastest on CPU" is UNVERIFIED** (plausible from size and sequence length, not measured).
- Accuracy without threshold tuning (paper Table 2, avg BAcc): FT5 74.7 > RoBERTa 72.7 ≈ DeBERTa 72.6.

---

## 4. Other small (<1B), open, span/sentence-level grounding detectors from 2025-2026

| model | released | size | granularity | license | training data | RAGTruth in training? |
|---|---|---|---|---|---|---|
| `KRLabsOrg/tinylettuce-ettin-17m-en` | 2025-08-31 | 16.9M | token/span | MIT | "RAGTruth + our synthetic data generated with LettuceDetect", ~20k samples | **Yes** |
| `KRLabsOrg/tinylettuce-ettin-32m-en` / `-68m-en` | 2025-08-31 | 32M / 68M | token/span | MIT | Contradictory card: body says "trained only on our synthetic data and RAGTruth"; Training Data section says "RAGTruth (English)... no synthetic data mixed" | **Yes** |
| `KRLabsOrg/lettucedect-{210m,610m}-eurobert-{de,fr,es,it,pl,cn}-v1` | 2025-05-18 | 210M / 610M | token/span | MIT | machine-translated RAGTruth (e.g. `KRLabsOrg/ragtruth-de-translated`) | **Yes (translated)** |
| `KRLabsOrg/lettucedect-mmbert-{small,base}-hu-v1` | 2025-10-03 | 141M / 308M | token/span | MIT | `KRLabsOrg/ragtruth-hu-translated` (Hungarian; card YAML) | **Yes (translated)** |
| `KRLabsOrg/lettucedect-v2-mmbert-base` | 2026-06-22 | 308M | token/span (+ optional taxonomy head) | Apache-2.0 | unified code + tool + prose benchmark (`KRLabsOrg/lettucedetect-code-hallucination`, `-prose-hallucination`) incl. RAGTruth and 14-lang PsiloQA | **Yes** |
| `KRLabsOrg/LFM2.5-Encoder-350M-hallucination-detector` | 2026-08-16 | 350M | token/span | `lfm1.0` (custom; not OSI) | same unified benchmark incl. RAGTruth; 66,368 train samples, max len 8,192 | **Yes** |
| `KRLabsOrg/lettucedect-ultrabert-380m` | 2026-10-17 | 380M | token/span | Apache-2.0 | same data as v2-mmbert-base; long context (fine-tuned at 8K, inference up to 32K) | **Yes** |
| `KRLabsOrg/audit-small` | 2026-10-26 | 380M | spans + verdicts (multi-task) | Apache-2.0 | multi-task; hallucination spans distilled from ultrabert-380m | **Yes (indirectly)** |
| `yaxili96/FactCG-DeBERTa-v3-Large` (NAACL 2025) | 2025-02-10 | 435M | sentence-level (doc, claim) | MIT | MiniCheck training data + CG2C synthetic multi-hop data | **Not in training per paper**; RAGTruth *validation* (from LLM-AggreFact) used for analysis (§4.1) |

Param counts are `safetensors.total` from `https://huggingface.co/api/models/<id>`. For reference: LettuceDetect v1 base is 149.6M and large is 395.8M.

Sources and notes for each row:
- **TinyLettuce:**
  - Cards: https://huggingface.co/KRLabsOrg/tinylettuce-ettin-17m-en (L39, L50-51), https://huggingface.co/KRLabsOrg/tinylettuce-ettin-68m-en (L38, L49), https://huggingface.co/KRLabsOrg/tinylettuce-ettin-32m-en (L38, L49). Docs: `docs/TINYLETTUCE.md` L198-211.
  - Reported RAGTruth example F1: 17M 68.52, 68M 74.97, 32M ≈72 (card text "72% vs 76%").
  - The 17M card says "up to 4096 tokens" (L45) but "Max length: 8k" (L55).
- **EuroBERT:** https://huggingface.co/KRLabsOrg/lettucedect-610m-eurobert-de-v1 (L13-14, L40). It needs `transformers<5` (README L93).
- **v2 mmBERT:** https://huggingface.co/KRLabsOrg/lettucedect-v2-mmbert-base (YAML L17-21, L36-38, L118-127). RAGTruth example-F1 74.3, span-F1 0.528. Paper: arXiv 2607.00895, https://aclanthology.org/2026.groundlm-1.44/
- **LFM2.5:** https://huggingface.co/KRLabsOrg/LFM2.5-Encoder-350M-hallucination-detector (L2-5, L32, L105-109). RAGTruth span-F1 0.463, example-F1 0.744.
- **UltraBERT:** https://huggingface.co/KRLabsOrg/lettucedect-ultrabert-380m (L2, L26, L53, L84, L97, L106). RAGTruth example-F1 82.3, span-F1 0.617.
- **audit-small:** https://huggingface.co/KRLabsOrg/audit-small (L2-3, L33-47).
- **FactCG:**
  - Card: https://huggingface.co/yaxili96/FactCG-DeBERTa-v3-Large (it has no training-data details).
  - Paper: https://arxiv.org/pdf/2501.17144 (abstract; §4.1 "we select the RAGTruth validation dataset from the LLM-AGGREFACT benchmark... for analysis"; §5 "We follow MiniCheck training data and the two-stage training process").
  - Whether RAGTruth validation was also used for threshold tuning: **UNVERIFIED**.
- **Not vetted, listed only for completeness:** community re-trains such as `hugoomezz/modernbert-ragtruth-token-level-binary` and `Pranshurs/groundcheck-modernbert` (RAGTruth + VitaminC). They surfaced in search; their cards weren't read.

Bottom line for contamination: every LettuceDetect-family model and HHEM-2.1-Open has seen RAGTruth train. MiniCheck (2024 small models) and FactCG did not train on RAGTruth.
