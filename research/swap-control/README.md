# Swap control on RAGTruth train: stopped at the yield gate (29 usable pairs, gate 60)

Date: 2026-12-19/20. Status: **stopped before scoring, as pre-registered.** Built by Claude Code. **Not reviewed by Nilay.** RAGTruth **train** split only. The test split was never loaded (`load_train` asserts it).

## Plain English
- **The idea.** Take a sentence RAGTruth marks "true but not in the source", swap one fact for a false one, and see whether checkers notice. That would separate *true* from *subtle*, which RAGTruth's own labels can't.
- **The result.** RAGTruth doesn't have enough material for it:
  - 85 QA/Summary spans have a swappable fact (number, date or name) that the source doesn't state.
  - Only 34 (40%) are actually true and not derivable from the source.
  - After writing and independently checking a false swap, **29 usable pairs remain.** That is below the 60-pair gate fixed in advance, so no checker was run.
- **QA is the weak spot.** Only 7 of 41 QA candidates (17%) gave a usable pair. Most QA "facts" were in the source (13), uncheckable (12) or false (6).
- **What it means.** On RAGTruth's natural data, a true-vs-false swap can't be run at a useful size. A controlled test needs a dataset built for it, such as Nilay's E′ pilot on WiCE (estimated about 200 clean pairs, preliminary). The 29 pairs are kept (`pairs.jsonl`) in case they're pooled with other data later.

![yield](figures/yield.png)

## What was fixed before any judging (commit cf018a9)
`PLAN.md` holds the candidate rule, the codebook for the two agent passes, the usable-pair rule, the yield gate and Claude's predictions SC-P1/SC-P2 with their refutation rules. **SC-P1 and SC-P2 are untested**, because the gate stopped the run before scoring.

## Yield (`yield.tsv`, from `scripts/swap_yield.py`)
| Stage | QA | Summary | All (Wilson 95% CI) |
|---|---|---|---|
| Candidates (written rule) | 41 | 44 | 85 |
| Pass A: original TRUE (reference URL) | 10 | 24 | 34 (40%, 30–51%) |
| Pass A: IN_SOURCE | 13 | 9 | 22 (26%) |
| Pass A: NOT_CHECKABLE | 12 | 7 | 19 (22%) |
| Pass A: FALSE | 6 | 4 | 10 (12%) |
| Pass B: no clean swap possible | | | 4 |
| Pass C: swap not confirmed false | | | 1 (UNSURE) |
| **Usable pairs** | **7** | **22** | **29 (34%, 25–45%)** |

- **Usable pairs by fact type:** 21 names, 6 numbers, 2 months.
- **Pass C, swap stated in or contradicted by the source:** 0 of 30.

### Side finding: pass A as a second label check
Pass A is a second, larger AI check of `implicit_true` labels, on a different and fact-bearing subset. **Of 85 spans with a named fact absent from the source string, 40% were confirmed true and not derivable from the source, and 12% were false.** The 60-span label check found the same 40% (`research/claimcheck-explore/label-check/`). Both are AI judgements, and neither has been checked by Nilay.

## How the pairs were built
- **Pass A+B, the builder.** Four parallel Claude research agents with web search, about 21 candidates each.
  - Each candidate came with its source, sentence, span and marked fact token.
  - Judgements: `judgements/builder.jsonl`.
- **Pass C, the verifier.** One separate agent that never saw pass A/B's reasoning.
  - It saw only the swapped sentence and the source, not the original token.
  - Judgements: `judgements/verify.jsonl`.
- **Ordering note.** The verifier's input was built while one builder was still finishing. Candidate 32 was then revised from TRUE to IN_SOURCE (the source implies the label), so it is excluded even though pass C checked it. Every final swap was verified, and the swap strings match: checked by script.

## Limitations
- **AI-built and AI-checked.** The builder and verifier are the same model family, and web checks can be wrong. In two builder rows (candidates 29 and 41, both usable pairs) the agent said it wrote the pass-A URL from memory without opening it. Pass C opened its own references, but these two original-is-true URLs should be opened by hand.
- **Weakest evidence among the confirmed swaps.** Item 52: a "Submit" button that the official Outlook 2007 guide never lists.
- **The candidate rule is a heuristic.**
  - **Substring test.** "Absent from the source" means the token isn't a substring of the prompt, so paraphrased facts (e.g. acronym expansions) pass the rule and are caught only in pass A.
  - **One tightening.** The rule was tightened once, before any judging, after reading a sample of matches (115 → 85 candidates; PLAN.md).
- **Only pure sentences.** Sentences with no other labelled span were used, to match the claim-check analysis. Allowing other sentences would add candidates, but changing the rule after seeing the yield would undo the pre-registration.

## Files
| File | What |
|---|---|
| `PLAN.md` | Rule, codebook, gate, Claude's predictions (committed before judging) |
| `candidates.json` | The 85 candidates: ids and offsets only, no text |
| `judgements/builder.jsonl`, `judgements/verify.jsonl` | Agent verdicts, one-line reasons, URLs |
| `yield.tsv` | Per-candidate stage and usable flag |
| `pairs.jsonl` | The 29 usable pairs: ids, offsets, the original fact token, its false swap, URLs |
| `figures/yield.png` | The yield funnel |

Code: `scripts/swap_candidates.py`, `scripts/swap_yield.py`.
