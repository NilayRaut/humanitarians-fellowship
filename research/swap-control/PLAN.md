# Swap control: plan, codebook and predictions (fixed before any pair is built or scored)

Written 2026-12-19/20 by Claude Code. Committed before any agent judges a candidate and before any checker runs. **Every prediction here is Claude's (SC-P1, SC-P2), not Nilay's P1/P2.** RAGTruth **train** split only; the test split is never loaded (`claimcheck.data.load_train` asserts it).

## Why
The claim-check exploration (`research/claimcheck-explore/`) found that checkers flag RAGTruth `implicit_true` ("true but not in the source") sentences less often than other unsupported sentences. In QA and Summary, RAGTruth can't say whether that is because the content is *true* or because it is *subtle*: only 84 Subtle spans there aren't `implicit_true`. Holding the sentence fixed and swapping only the truth of one fact separates the two. This is the RAGTruth counterpart of Nilay's E′ idea on WiCE; the WiCE files are not touched.

## Candidates (step 1, done: `scripts/swap_candidates.py`, `candidates.json`)
Rule (in the script's docstring):
- **Unit.** Train Baseless span with `implicit_true`, task QA or Summary, in a "pure" sentence (no other labelled span touches it), the same sentence filter as the claim-check run.
- **Fact token.** A NUMBER (digit run), a MONTH name, or an ENTITY (capitalised run in mid-sentence, after a letter, digit or comma; not a unit word).
- **Must be absent from the source.** The token is not a case-insensitive substring of the source prompt.
- **Conversions excluded.** No span with a number and unit inside parentheses, e.g. "(200°C)".
- **Which fact.** The first surviving token, preferring NUMBER, then MONTH, then ENTITY.

**Counts.** 676 pure implicit spans (QA 535, Summary 141). 35 dropped as conversions, 556 had no fact absent from the source, leaving **85 candidates** (QA 41, Summary 44). The rule was tightened once before this commit, after reading a sample of matches: the first version gave 115, but most extra QA matches were capitalised list items ("Check", "Feeling", "Applying"). No candidate was judged before the tightening.

**So a 120-pair target can't be met.** All 85 candidates go to pair building; there is no sampling.

## Pair building (step 3), codebook
Research agents with web search. Each candidate gets the source text, the response sentence, the span and the marked fact token.

**Pass A+B (builder).** For each candidate:
- **A. Is the original true?** One verdict:
  - `TRUE`: not derivable from the source, and a reputable reference confirms the span's fact. A URL is required.
  - `FALSE`: a reference contradicts it.
  - `IN_SOURCE`: the source states it or it follows directly (paraphrase, arithmetic, conversion, acronym expansion).
  - `NOT_CHECKABLE`: generic, about a private person or business, or no reference found.
  - Truth is judged **as of the source's date** where the source has one (the anachronism rule from the label check).
- **B. Swap (only if A = TRUE).** Replace exactly the marked fact token with one false value. The swap must:
  - be the same type (year → year, city → city, person → person);
  - be plausible in context and grammatical in the sentence;
  - be as close in length as possible;
  - be false (the A reference shows the true value);
  - be **neither stated nor contradicted by the source.**
  - If no swap meets all of these, record `NO_SWAP`.

**Pass C (verifier, separate agents that never see pass A/B's reasoning).** Given the source and the *swapped* sentence, and told which token was changed:
- **C1.** Is the swapped claim false? `FALSE_CONFIRMED` / `NOT_FALSE` / `UNSURE`, with a URL.
- **C2.** Does the source state or contradict the swapped token? `NEITHER` / `STATED` / `CONTRADICTED`.

**Usable pair** = A `TRUE` with URL, B produced a swap, C1 `FALSE_CONFIRMED`, and C2 `NEITHER`. All four are needed. Nothing else is overridden by hand.

## Yield gate
- **Fewer than 60 usable pairs: stop before scoring** and document the yield as the result.
- 60 or more: score.

## Scoring (step 4, only if the gate passes)
- **Same span in both versions.** The original response and a copy with only the fact token replaced.
- **Same wrappers.** `claimcheck/detectors.py`, with the same inputs as the claim-check run: the generator's prompt, and threshold 0.5.
- **Sentence checkers** (MiniCheck-FT5, FactCG, HHEM) score the sentence with the span. Support < 0.5 = flagged.
- **LettuceDetect** scores the whole response. Flagged = a predicted span overlaps the gold span. In the swapped copy the gold span end moves by the length difference.

## Predictions (Claude's)
**Primary metric, per checker.** Paired difference in flag rate, **FALSE swap minus TRUE original**, in percentage points. The 95% CI comes from a paired bootstrap over sources: resample source ids with replacement, keep each source's pairs together, 10,000 resamples, seed 0, percentile interval.

- **SC-P1.** The RAGTruth-free checkers (MiniCheck-FT5, FactCG) flag the FALSE version at least 10 points more often than the TRUE original.
  - **Supported:** both point estimates ≥ +10 and both CIs exclude 0.
  - **Refuted:** both CI upper bounds < +10.
  - Anything else is **partial / inconclusive**, with each checker reported separately.
- **SC-P2.** The RAGTruth-trained checkers (HHEM, LettuceDetect span hit) show a smaller difference.
  - **Statistic:** mean(MiniCheck diff, FactCG diff) − mean(HHEM diff, LettuceDetect diff), with the same paired bootstrap.
  - **Supported:** the CI is entirely > 0.
  - **Refuted:** the CI is entirely < 0.
  - **Otherwise inconclusive.**
- **Secondary (descriptive, no prediction).**
  - Mean change in support score (TRUE − FALSE) per checker.
  - Flag rates per task.
  - LettuceDetect's sentence-flag version.

## Known limits, stated up front
- **Memorisation.** The TRUE originals are RAGTruth training positives for HHEM and LettuceDetect; the swaps are new text. A smaller difference for those checkers (SC-P2) could come from memorising the originals, not from ignoring truth.
- **Small and selected.** The pairs come from spans with a swappable named fact, so they are not representative of all `implicit_true` spans (most are filler, paraphrase or advice).
- **AI-built and AI-checked.** The pairs are built and checked by AI agents (two passes, same model family), not by Nilay.
- **One token changed.** A checker that ignores truth and one that can't see a single token change look alike.
