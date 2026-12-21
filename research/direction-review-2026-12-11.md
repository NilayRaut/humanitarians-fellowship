# Direction review (2026-12-10 to 2026-12-11)

**Question:** is the current direction worth the remaining fellowship time, or is there a better one?

**Method:** Nilay ran the review with Claude Code. AI reviewers in three roles (academic, industry, adversarial) critiqued the current plan and the alternatives they proposed, and scored each one against a written rubric. The most promising candidates were then attacked by the adversarial reviewer. Key citations were opened and checked in full text. The decisions afterwards were Nilay's (see [decisions.md](decisions.md)).

The review scored directions with an earlier 6-criterion rubric. On 2026-12-11 that rubric was revised into the version in the appendix. Scores aren't reported here because they came from AI reviewers and the two scales can't be compared.

## Candidates and outcomes
| Candidate | What it asks | Outcome | Why |
|---|---|---|---|
| Current plan: audit + detector test | Are the 101 `implicit_true` spans true, and do detectors flag them? | Revise | No dated prediction yet. Detectors trained on RAGTruth learned these spans as hallucinations, so the detector half answers itself |
| Mapping sensitivity | Do detector scores change under the strict vs the lenient mapping? | Dropped | Only 49 of 2,700 responses change, so scores move at most 2.7 points |
| Flag-rate contrast | Do checkers flag true-but-unsupported spans less than false ones? | Dropped | It compares Subtle with Evident spans, which mixes up truth with how subtle a span is |
| Truth-swap pairs on RAGTruth | Same claim, true vs made false: does the checker care? | Too small | Only about 13 of the 57 QA and Summary spans have a fact you can swap. Kept as a descriptive add-on |
| Larger models, subtler errors | Do checkers miss more of large models' hallucinations? | Dropped | Labels exist only where annotators saw the error |
| Annotator blind spots | Do RAGTruth-trained detectors learn the annotators' misses? | Dropped | The re-annotated data has no licence |
| **E′: support deletion + true/false pairs (WiCE)** | Delete a claim's supporting sentences, then compare the true claim with a copy that has one fact changed | **Shortlisted** | Tests the `implicit_true` question as a controlled experiment; runs on CPU. Pair count unknown (piloted 2026-12-12) |
| D′: distractor passages | Does adding extra retrieved passages hurt checkers, and how? | Fallback | The direction of the effect follows from how the checker works; only its size would be a finding |
| B: label budgets | How many labels are needed to trust a checker's precision on a new domain? | Alive but thin | Mostly arithmetic; close prior work exists |

## Earlier idea, dropped 2026-12-05
**Paraphrase consistency vs claim-level verification on RAGTruth.** It was dropped for four reasons:
- RAGTruth has no fabricated-premise label.
- Regenerating answers needs generator models that are retired or too large.
- Paraphrasing only applies to QA.
- Most of the comparison is already published (the RAGTruth paper; SAC3).

## Prior work that shaped the outcome
Tags: **[Nilay]** read by Nilay; **[AI-assisted]** checked in full text with Claude Code; **[AI-reported]** read by an AI agent, not yet verified; **[AI-reported, checked by Nilay]** read by an AI agent, then checked by Nilay (2026-12-12).

| Paper | What it shows | Why it matters here | Tag |
|---|---|---|---|
| RAGTruth (Niu et al. 2024, arXiv 2401.00396) | Span-level hallucination labels from vendor annotators | The dataset; the source of `implicit_true` | Data: [Nilay]. Paper: [AI-assisted] |
| VeriGray (arXiv 2510.21118) | Out-dependent sentences are mostly labelled faithful (zero-shot LLMs, summaries) | Motivated the detector contrast; its result doesn't cover trained detectors | [Nilay] + [AI-assisted] |
| Gómez García 2026 (Zenodo 21693377, preprint) | `implicit_true` counts and a null detector result (p = 0.491); assumes the labels are correct | Covers the detector half; the truth audit is still open | [AI-assisted] |
| SAC3 (Zhang et al. 2023, arXiv 2311.01740) | Question rephrasing catches hallucinations; QA only, closed-book | One reason the earlier idea was dropped | [AI-reported, checked by Nilay] |
| Ramprasad & Wallace (NeurIPS 2025) | Parametric knowledge sways a GPT-based factuality checker | Closest prior work to E′; small checkers untested | [AI-assisted] |
| McKenna et al. 2023 | LLMs accept hypotheses seen in training, whatever the premise says | E′ extends this to small trained checkers | [AI-reported] |
| MiniCheck (Tang et al. 2024) | Training data built by removing supporting sentences | Its E′ result is predictable, so it's reported separately | [AI-assisted] |
| AlignScore (2023) | Grounding checker | E′'s main checker | [AI-assisted] |
| Cao et al. 2022 | Separates factual from non-factual hallucinations | Earlier "true but unsupported" work | [AI-assisted] |
| Deng et al. 2026 (arXiv 2609.08943) | LLM verifiers keep their verdicts after evidence removal | Neighbouring result; LLMs only | [AI-reported, checked by Nilay] |

## Appendix: rubric for research directions (revised 2026-12-11)
Each criterion gets 0, 1 or 2 points, for a total out of 14. The plan is scored as written today.

| # | Criterion | 0 points | 1 point | 2 points |
|---|---|---|---|---|
| 1 | **Testable** | No result could count against it | A counter-result exists but is vague, or unlikely with this data | A named result that would count against it, which this data could produce |
| 2 | **Novel** | Already done | Close papers exist; adds a smaller piece | Closest papers named and read in full; the addition fits in one sentence |
| 3 | **Measurable** | No named measure | Missing one of: metric, baseline, dataset | All three named |
| 4 | **Valid data** | Labels don't measure what's needed | Usable, with stated holes | Public, licensed, labels fit |
| 5 | **Feasible** | No realistic way to run it in time | A way exists but isn't costed, has no backup, or is too big | Costed, with a backup, and fits the time |
| 6 | **Relevant** | No one would act on it | One dataset or a narrow audience | RAG teams would act on it, and it holds on more than one dataset |
| 7 | **Informative either way** | The result is decided in advance (by the method, the training data or base rates) | Only one outcome would be interesting | Either outcome is worth reporting |

**Ready to work on** only if: no criterion scores 0, Novel scores at least 1, Feasible scores 2, Informative either way scores at least 1, and the total is at least 11 of 14.

**Pre-registration gate:** no experiment runs until the predictions are written and dated in this repo.

## Update 2026-12-21: McKenna et al. 2023 citation checked (Claude Code, not Nilay)

The table row above is left as written. Checked against the arXiv abstract page on 2026-12-21 by a Claude Code fetch agent:

- **Title:** "Sources of Hallucination by Large Language Models on Inference Tasks"
- **Authors:** Nick McKenna, Tianyi Li, Liang Cheng, Mohammad Javad Hosseini, Mark Johnson, Mark Steedman
- **Year / venue:** 2023, Findings of EMNLP 2023 (arXiv v1 23 May 2023, v2 22 Oct 2023)
- **URL:** https://arxiv.org/abs/2305.14552
- **Does the abstract support the row's summary?** Yes, in substance. The abstract says that when a hypothesis is attested in training data, "regardless of the premise, models falsely label NLI test samples as entailing".

Only the abstract was read, not the full paper, so the tag becomes **[AI-reported, citation checked]**. It is not [Nilay] or [AI-assisted]. Nilay should read the paper before citing its details.
