# RAGTruth: annotation format notes

What RAGTruth's labels look like, before mapping them to the verifier's verdicts (supported / contradicted / not in source). Counts below come from `scripts/inspect_ragtruth.py` run on 2026-12-03 (data downloaded 2026-12-02), not from the README.

## Source and license

- **Release:** https://github.com/ParticleMedia/RAGTruth (the ACL 2024 paper, footnote 1: "The RAGTruth dataset is available at …"; arXiv 2401.00396).
- **Pinned commit:** `c103204b9ce28d6bbad859304bf30de72b8ed8fe` (2024-12-02). Files downloaded from that commit into `data/raw/` (gitignored).
- **License:** MIT (`LICENSE`, "Copyright (c) 2023 Particle Media"). The README states no separate data license. The source texts come from CNN/DM, MS MARCO, Yelp and recent news, which have their own terms (see Open questions).
- **sha256:**
  - `response.jsonl` `e4c2e4ac24fff676d8984cc61c35d791612fadc58015335d97dd632375e18073`
  - `source_info.jsonl` `0dffc26ea9f3c1c3d7c7e8336b56ef1646e3cec876edffcca3c9c624d12d578b`
  - `LICENSE` `b7fd7d6bdfe0cbba63c63a310914beb4a4acb8bf08da73849219f45385f5b244`
  - `README.md` `3686178d505a38cb20a94827917369bcb9d0aa44cf5154d7ddbac740ee06628d`
- **Re-download:** `curl -fsSL -o data/raw/<file> https://raw.githubusercontent.com/ParticleMedia/RAGTruth/c103204b9ce28d6bbad859304bf30de72b8ed8fe/dataset/<file>`

## File layout

Two JSONL files (one JSON object per line), joined on `source_id` (a string in both files). Every response has a matching source.

**`dataset/source_info.jsonl`**: 2,965 sources.

| Field | Meaning |
|---|---|
| `source_id` | Join key |
| `task_type` | `QA`, `Summary` or `Data2txt` |
| `source` | Dataset of origin: MARCO (QA, 989), CNN/DM (Summary, 628), Recent News (Summary, 315), Yelp (Data2txt, 1,033) |
| `source_info` | The context. A string for Summary; a dict for QA (`question`, `passages`) and Data2txt (Yelp business JSON) |
| `prompt` | The full prompt the model received, with the source inside it |

**`dataset/response.jsonl`**: 17,790 responses. Each source has 6 responses, one per model (gpt-4-0613, gpt-3.5-turbo-0613, mistral-7B-instruct, llama-2-7b/13b/70b-chat; 2,965 each).

| Field | Meaning |
|---|---|
| `id`, `source_id` | Response id; join key |
| `model`, `temperature` | Generator settings |
| `response` | The generated text. **Span offsets index into this field.** |
| `labels` | List of spans: `text`, `start`, `end`, `label_type`, `implicit_true`, `due_to_null`, `meta` (annotator's free-text note) |
| `split` | `train` (15,090) or `test` (2,700, exactly 900 per task) |
| `quality` | `good` 17,617, `incorrect_refusal` 144, `truncated` 29 |

**Offsets:** `response[start:end] == text` for all 14,289 spans, and 0/14,289 when sliced from `prompt` instead. `end` is exclusive (Python slice convention). 125 adjacent span pairs overlap within a response.

## Label types and counts

| Label type | Spans | `implicit_true` | `due_to_null` |
|---|---|---|---|
| Evident Baseless Info | 6,237 | 60 | 1,614 |
| Evident Conflict | 5,324 | 6 | 20 |
| Subtle Baseless Info | 2,527 | 1,861 | 8 |
| Subtle Conflict | 201 | 1 | 0 |
| **Total** | **14,289** | **1,928** | **1,642** |

Definitions (ACL 2024 paper):
- **Conflict:** contradicts the source. Evident = easy to verify, e.g. wrong numbers or names. Subtle = shifts the meaning, e.g. a word with different implications.
- **Baseless Info:** not in the source. Evident vs Subtle follows the annotators' "HIGH" / "LOW INTRO OF NEW INFO" notes in `meta`.
- **`implicit_true`:** the span is correct, but the source doesn't support it.
- **`due_to_null`:** Data2txt only. The model turned a `null` field into a negative ("no").

By task:

| Task | Responses | Responses with ≥1 span | Spans |
|---|---|---|---|
| Data2txt | 6,198 | 4,254 | 9,290 |
| QA | 5,934 | 1,724 | 2,927 |
| Summary | 5,658 | 1,686 | 2,072 |

These match the README's table exactly.

## Label-to-verdict mapping (Nilay)

### Supported

### Contradicted

### Not in source

## Open questions

What the data does not settle:

1. **Does unlabeled text mean "supported", or just "not flagged"?** Annotators marked hallucinations. Nothing in the format marks text as positively verified. In example response 16556, "caused by overspending and debt accumulation" is unlabeled; was it checked?
2. **Where does `implicit_true` go?** 74% of Subtle Baseless Info spans (1,861 / 2,527) are true but not in the source. Is that "not in source" (strict grounding) or "supported" (factually right)?
3. **Is `implicit_true` applied consistently?** In response 16556, "use the euro as their common currency" is `implicit_true`, while "leading to a loss of confidence…" (also arguably world knowledge) is Evident Baseless with no flag.
4. **Should `due_to_null` spans count as hallucinations for a source-grounded verifier?** 1,642 spans, almost all Data2txt.
5. **Is Subtle Conflict really "contradicted"?** Response 79: "found it amusing" vs "couldn't stop laughing" is labeled a conflict, though many would call it a paraphrase. It's also tiny (201 spans, 1.4%), so per-class metrics will be noisy.
6. **Spans vs claims:** spans range from a few words to a full sentence. How should a claim be aligned to a span (any overlap? majority of characters?), and what happens when one claim covers several spans?
7. **Overlapping spans:** 125 adjacent pairs overlap. Does that text get two labels, or does one win?
8. **Refusals and truncation:** 144 `incorrect_refusal` and 29 `truncated` responses are flagged at the response level. Include them, drop them, or score them separately?
9. **Data2txt dominates:** 65% of spans (9,290 / 14,289). Report per task, or overall?
10. **Licensing of the underlying sources:** the repo is MIT, but CNN/DM, MS MARCO and the Yelp Open Dataset have their own terms. Can source text appear in a public paper or repo? For now the data stays local and gitignored.
