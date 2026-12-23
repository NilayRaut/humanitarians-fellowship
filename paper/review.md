# Review record for `draft.md`

## What was reviewed
- **Draft reviewed:** revision 1 (commit b6859e9).
- **Review:** CRITIQ, `/review silent`, run 2026-12-23 in a separate AI session that saw only the draft and its supporting files, not the drafting conversation. Its full text is in `../critiq-output/true-but-unsupported-review.md`.
- **Verdict:** Major Revision, for a preliminary draft.
- **Revision 2** (this branch) answers it.

This was AI review of AI-drafted text. It is not independent scientific validation, and the author still has to check the result.

## Findings and what was done

| ID | Severity | Finding (short) | Status in revision 2 |
|---|---|---|---|
| C1 | Critical | Title and RQ1–2 read checker results as behaviour toward *true* content; the measured object is the flag, which is mostly not true-and-absent | **Repaired.** Retitled around the flag. "Flagged" wording throughout. In-source explanation added to abstract and §6. Right / wrong / undetermined reported as three numbers. **The suggested cross-tab was run** (§5.3, Table 5; plan committed first). RQ3 is now the main question. |
| M1 | Major | "A human has spot-checked" was false; authorship over-credited verification | **Repaired.** §5.1 and §7 say no pilot verdict has had human review. Authorship gives steps 1–4 and 7 to Nilay and 5–6 to Claude Code. The status banner lists which tables had human review. |
| M2 | Major | RQ2 overclaim; paired P-E test omitted | **Repaired.** Paired P-E results reported. RQ2 called "not settled". Confounds listed in §5.2 and §7. LettuceDetect's sentence-flag row added as the like-for-like comparator. |
| M3 | Major | Pre-registration misstated; failed predictions hidden; LettuceDetect A(c,i) sentence wrong; predictions' author not named | **Repaired.** §4.3 splits pre-specified from post-hoc analyses and names the AI author. Table 3 lists every prediction and its outcome. The A(c,i) sentence is rewritten. |
| M4 | Major | Pooled stratified, two-codebook sample treated as one sample; conservative TRUE rule unstated | **Repaired.** Per-task table. Task-reweighted estimates (27 / 27 / 32 / 3%). Either-rater bound (66/180). Resolution rule stated in §4.5. Codebook change noted. |
| M5 | Major | Length confound applied to LettuceDetect only | **Partly repaired.** Length bins reported for all three checkers, and "explains" changed to "consistent with". A single length-stratified estimate per checker is **deferred**: it needs new analysis code (noted as future work in §5.2). |
| M6 | Major | Scoring-rule claims outrun sentence-level AUROC | **Repaired.** Summary order marked not settled. Claim scoped to sentence-level ranking AUROC. Response-level, thresholded and span-recall metrics named as not computed. The "matters less than the debate suggests" sentence was removed. |
| M7 | Major | Unopened citations carry claims | **Repaired.** peisakhovsky2026, ding2025, bao2025, tang2024, lei2025 and dubanowska2025 were opened (PDF text) and locators added. The VeriGray wording now quotes the paper. See `evidence.md`. kovacs2025 is still from metadata plus code reading. |
| M8 | Major | Swap infeasibility overgeneralised | **Repaired.** Scoped to "our pre-registered candidate rule", and the untried relaxation is named. |
| m1 | Minor | "Filler mostly in Data2txt" wrong | **Repaired** ("mostly in QA and Data2txt"). The test codebook's matching sentence was fixed on `feat/test-audit-prep`. |
| m2 | Minor | Table 1 mixes unit sets; "−0" printed as "0" | **Repaired** (footnote, sentence-flag row, "−0"). |
| m3 | Minor | 84 vs 47 subtle controls; Subtle-only and Data2txt Subtle-only results unreported | **Repaired** in §3 and §5.2. Fragment check result not added (it moves no contrast; see the claimcheck README). |
| m4 | Minor | `review.md` missing | **Repaired** (this file). |
| m5 | Minor | 1,827 vs 1,821 | **Repaired** (§3). |
| m6 | Minor | No figures; existing figures don't match | **Deferred.** `flag-rates.png` plots LettuceDetect sentence flags and `label-check.png` shows v1 only. Regenerating them for v1 + v2 with a non-colour cue is a to-do. |
| m7 | Minor | Reproducibility overstated | **Partly repaired.** The MiniCheck install from `main` and the FactCG re-implementation are disclosed. Pinning MiniCheck to a commit is a `[TODO]`. |
| m8 | Minor | "Blind" audit | **Repaired.** Now "pre-registered, single-auditor", with what the auditor knows stated. A second human rater is a suggestion for the author. |
| m9 | Minor | About 40 unadjusted contrasts | **Repaired** (§4.3, §7). |
| m10 | Minor | "Audited rule" without method | **Repaired** (sentence removed). |
| m11 | Minor | Contribution 5 and the novelty wording | **Repaired** ("model cards don't state", "To our knowledge"). |
| m12 | Minor | No funding / competing-interests line | **Repaired.** |

## Still open (for the author)
1. The test audit (§5.6, §8, the abstract's final sentence).
2. Venue and format.
3. A length-stratified gap per checker (M5).
4. Figures (m6).
5. Pinning MiniCheck (m7).
6. A human check of a sample of pilot verdicts; the review packets are ready.
7. Reading the whole draft against `evidence.md` before any submission.

## Checks done after revising
- Every number added in revision 2 was compared with its source file:
  - `tables.md`, README "Prediction check";
  - `flag_by_verdict.md`;
  - `agreement.txt` (v1, v2);
  - `lenient_auroc.md`.
- The pooled, per-task, reweighted and either-rater figures were re-computed by script.
- The test-leak scan is at baseline (4 files, the same pre-existing generic matches).
