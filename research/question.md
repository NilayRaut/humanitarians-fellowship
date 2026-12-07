# Research Question

**When do LLM hallucination checks actually work?**

## Prior finding (Aegis project)
Paraphrase-consistency checks caught fabricated-premise prompts but did not generalize to ordinary factual errors.

## This work
This work tests source-grounded verification in a RAG system. Each claim in an LLM answer is checked against the passage it cites.

## Required output
A research paper (see `../paper/`).

## Update 2026-12-07: question narrowed on 2026-12-06

Written on 2026-12-07. The sections above are the original question and are left as they were.

- **Narrowed question:** are RAGTruth's `implicit_true` spans actually correct, and does whether a detector flags them depend on its grounding rule rather than its skill?
- **Why:** 74% of RAGTruth's "Subtle Baseless Info" spans (1,861 of 2,527) are flagged `implicit_true` (see `ragtruth-notes.md`), so how a checker treats correct-but-unsupported content decides how most subtle hallucinations get scored.
- **Decision:** the strict grounding rule is the primary label mapping. Content not in the source counts as unsupported, even when it's true. The lenient rule is a planned follow-up.
- **Dropped:** comparing paraphrase-consistency with claim-level verification on RAGTruth. RAGTruth has no fabricated-premise cases, the paraphrase check would need fresh answers from generator models that are partly retired, and paraphrasing only applies to the QA task.
- **Evidence:** [2026-12-05 prior-work reading report](https://github.com/NilayRaut/humanitarians-youtube/blob/a8cc7111f4c3eb90e5983a5d74c98bc11481dabd/fellows/nilay-r/2026-12-05-prior-work-reading/README.md).
