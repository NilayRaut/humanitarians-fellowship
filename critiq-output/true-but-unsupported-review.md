# CRITIQ review (silent): "True but Unsupported" — preliminary empirical draft

Manuscript: `paper/draft.md` (206 lines, version of 2026-12-23, branch `docs/paper-draft` @ b6859e9). Mode: `/review silent`. Judged against its stated stage: train-split analyses complete, test audit not started. `[DATA NEEDED]` placeholders for the test audit are expected and are not counted as defects.

Line numbers refer to `paper/draft.md`. "Source" means the result file the evidence ledger (`paper/evidence.md`) points to.

Read in full: `draft.md`, `evidence.md`, `references.md`, `research/claimcheck-explore/README.md`, `VERIFICATION.md`, `results/tables.md`, `label-check/CODEBOOK.md`, `PREDICTIONS-claude.md`, the three figures (`flag-rates.png`, `label-check.png`, `lettuce-span-hits.png`), and via git: `lenient-auroc-results.md` and `results/lenient_auroc.md` (docs/lenient-rule-plan), `label-check-v2/README.md` and `agreement.txt` (feat/label-check-v2), `swap-control/README.md` (feat/swap-control), `test-audit/codebook.md` (feat/test-audit-prep). Not read: see the end.

Glossary for terms used below:
- **AUROC** is the chance that a randomly chosen positive gets a higher "unsupported" score than a randomly chosen negative. 0.5 means no separation and 1.0 means perfect separation.
- **Wilson CI** is a confidence interval for a proportion that behaves well at small n. It assumes a simple random sample from the population being described.
- **Cohen's κ** is agreement corrected for chance.

---

## VERDICT

This paper sets out to show how hallucination checkers, and RAGTruth's own labels, treat *correct content that is not in the source*. What it delivers is:
- a careful, well-documented measurement of how four checkers score spans carrying RAGTruth's `implicit_true` **flag** on the training split;
- an AI-judged pilot showing that the flag marks true-and-absent content only about 31% of the time (§5.3).

The two halves are not yet reconciled. The title, the abstract framing and several §5.2/§6 sentences read the checker results as behaviour toward *true* unsupported content, while the paper's own pilot says most flagged spans are in the source, filler, or unverifiable. Several secondary claims are also stated more strongly than their sources allow:
- training status explains the gaps;
- span length "explains" LettuceDetect's gap;
- the predictions were committed before the sensitivity analyses;
- a human spot-checked the verdicts;
- the scoring convention "matters less".

**Recommendation: Major Revision** (for a preliminary draft: the fixes are mostly rewording, plus one cross-tab using judgements already on hand). Nothing here requires a redesign.

## STRUCTURAL DIAGNOSIS

**Title and abstract.**
- The title promises findings about "correct content that is not in the source" (L7). The measured object is the `implicit_true` flag, and by the paper's own §5.3 only 56/180 flagged spans are confirmed correct and absent (see C1).
- The abstract stands alone, and it honestly flags the truth/subtlety confound (L22). It omits the third explanation the paper's own data raise: about a quarter of the flagged spans are in the source, so a checker that does not flag them is right (C1).
- The abstract gives "6% are false" and "31%" as population shares, but they come from a task-stratified sample (M4).

**Introduction.**
- The gap is clearly stated (L33): Gómez García treats the flag as correct and tests one RAGTruth-trained detector.
- The RQs are precise (L36–38).
- Two problems:
  - Prior-work claims rest partly on a paper that was never opened (M7).
  - The motivation, "a checker's measured precision and recall depend on it" (L31), is in tension with the paper's own conclusion that the convention "matters less than the benchmark debate suggests" (L185). This needs reconciling (M6).

**Reverse outline (five words per block).**
- Abstract: checkers lenient; labels often wrong.
- §1: benchmarks disagree; RQ1–3.
- §2: prior work; checkers' training.
- §3: RAGTruth; flag counts; confound.
- §4: units, scores, rules, pilots.
- §5.1: RAGTruth-free checkers more lenient.
- §5.2: rules barely move AUROC.
- §5.3: flag right ~31%.
- §5.4: swap infeasible.
- §6: truth vs subtlety; labels matter.
- §7: limits.

The sequence holds. The narrative breaks between §5.3 and §5.1–5.2. RQ3's answer (the flag is mostly not "true and absent") is never fed back into how RQ1–2 are interpreted, except in one bullet at L183. The open `[AUTHOR DECISION]` at L185, about which result is the main claim, is the symptom. C1 is the fix.

## METHODOLOGICAL REALITY

**Replicability.**
- Units, splitter policy, seeds, thresholds and sample sizes are specified (§4.1–4.2).
- The mixture formula for the lenient rules is exact. I re-derived MiniCheck QA from `lenient_auroc.md`:
  - strict = 0.4128·0.744 + 0.5872·0.830 = 0.794;
  - L1 = 0.9807·0.830 + 0.0193·0.620 = 0.826.

  Both match Table 2.
- Gaps an independent researcher would hit:
  - **Unit sets differ between rows of Table 1, and the paper doesn't say so.** LettuceDetect's row is "span hit" over all Baseless implicit spans (n = 800 / 161 / 860 in `tables.md` L3–5). The other rows are flags on *pure sentences* (535 / 141 / 657, or the 150-unit subsample). LettuceDetect's sentence-flag gaps on pure sentences (`tables.md` L6–8: −3.0 [−7, +2], −3.9 [−9, +1], −13.0 [−17, −9]) are the like-for-like comparator, and their QA and Summary CIs include zero (m2).
  - **1,827 vs 1,821.** §3 L66 says 1,827 train spans carry `implicit_true`. §4.1 L79 says "every implicit span". The analysis actually uses 1,821 Baseless spans (README L56; 800 + 161 + 860 = 1,821). The six non-Baseless flagged spans are dropped without comment (m5).
  - **Reproducibility statement (L200)** says checker versions are pinned in `requirements-claimcheck.txt`. The README's reproduce block (README L189) installs MiniCheck from `git+…MiniCheck.git@main`, which is not pinned. FactCG uses a re-implementation of the authors' chunked inference and a `torch.jit.script` shim (README L171–172). Neither is mentioned in the draft (m7).
  - **Results are spread across branches.** They live on at least five branches (`feat/claimcheck-explore`, `docs/lenient-rule-plan`, `feat/label-check-v2`, `feat/swap-control`, `feat/test-audit-prep`), and the paper repo is 3 commits ahead of its remote. `[ASSUMPTION: these branches are not all public yet]`. The L200 claim that everything is "in the project repository" should name the branches or the merged commit (m7).

**Sampling and design.**
- **No power analysis**, which is acceptable for an exploratory train-split study. But the subsample of 150 per cell for MiniCheck and FactCG gives CIs of ±10–13 pp on the headline gaps (Table 1). The draft should say this was a CPU-time choice (PREDICTIONS L42), not a powered design.
- **Pre-registration is misstated (M3).** L86 says "Predictions for these analyses were committed before any checker was run", listing span-length bins, the Data2txt Subtle-only contrast, fragment removal and AUROC.
  - `PREDICTIONS-claude.md` L46–52 lists the fragment check, AUROC, the Subtle-only extra runs and the same-units P-E test as **added after the results**.
  - Amendment 1 (L37), which reclassified HHEM, was written after a smoke-test table had been seen (L47).
  - FactCG was added after the other results were known (L54–55). The draft does say "added later, as a robustness check" (L79).
  - The predictions are Claude's, not the author's (PREDICTIONS L3–5). The draft does not say whose predictions they are.
- **Missing control for the main confound.** The paper names subtlety as the confound (L22, L69, L182). The data it already has hold a second one it does not use: label heterogeneity within the implicit group (C1). A third one is applied to LettuceDetect only: span length and dilution inside a sentence (M5).

**Execution / blinding.**
- **AI raters.** Both pilots used two raters "from the same model family" (L101). That family is also the one that built the pipeline and drafted the paper (L203). This is disclosed, and κ is correctly called an upper bound (L170). The residual issue is shared bias, not only inflated agreement.
- **"Blind" hand audit (L19, L44).** The audit is not blind to RAGTruth's label: every span carries the flag. The auditor has seen 6 of the 101 spans before (test codebook Decision 7). "Blind" should be defined, or replaced with "pre-registered, single-auditor" (m8).

**Regulatory.** No human subjects. Not applicable.

## STATISTICAL INTEGRITY

**Numbers I checked against the sources, and they match:**
- Table 1, every cell, against `tables.md` L3–16. One small exception: LettuceDetect Summary's upper bound is "−0" in the source and "0" in the draft (m2).
- Table 2, every cell, against `lenient-auroc-results.md` and `lenient_auroc.md`.
- A(c,i) 0.56–0.66, A(c,k) 0.80–0.98, w 0.14–0.41, v 0.7–3.9%.
- §5.3 table, against v1 README L114–120 and v2 README / `agreement.txt`.
- 56/180, Wilson 24.8–38.2% (re-computed); 46 / 48 / 11 / 9-in-Summary.
- §5.4 swap counts.
- Test-split composition (44 / 46 / 11; 99 / 1 / 1) against the test codebook.

**Mismatches and unsupported statements:**

1. **"Mostly in Data2txt" is wrong (L167).** GENERIC by task, v1 + v2: QA 5 + 16 = **21**, Summary 3 + 4 = 7, Data2txt 7 + 13 = **20** (v1 README L117; v2 `agreement.txt`). QA has the most filler. The same error is in the test codebook ("Most of these are in Data2txt") (m1).

2. **Pooled pilot shares are not population shares (M4).**
   - v1 and v2 each sample equal numbers per task: 60 per task pooled. The flagged Baseless spans in train are about 800 QA / 161 Summary / 860 Data2txt (`tables.md` L3–5).
   - Summary is 33% of the sample but about 9% of the population, and it is where TRUE (25/60) and FALSE (9/11) concentrate.
   - Reweighting the per-task pilot rates to those counts gives:

     | Verdict | Pooled as reported | Reweighted to task shares |
     |---|---|---|
     | TRUE | 31% | about 27% |
     | IN_SOURCE | 26% | about 27% |
     | GENERIC | 27% | about 32% |
     | FALSE | 6% | **about 3%** |

     `[ASSUMPTION: the 1,821 Baseless implicit spans per task, the n of lettuce_span_hit implicit in tables.md, are the right population weights.]`
   - A single Wilson CI over a stratified sample from two different codebooks (L170 admits they differ) is not a valid interval for the population share. v1 applied the date rule to Summary raters only (v1 README L178). v2 applied it to all tasks.

3. **The resolution rule biases TRUE downward, and the draft doesn't say so (M4).**
   - "TRUE only if both raters said TRUE" (L101) is conservative.
   - In v2, seven disagreements had one rater saying TRUE (items 14, 61, 67, 81, 92, 95, 104; `agreement.txt`). An either-rater rule gives 39/120 (33%) instead of 32/120 (27%).
   - The rule for non-TRUE disagreements is not stated in the draft. v1 README L127 shows a tie-break that "kept rater 1".
   - Calling 31% "only" (L19) and "less than a third" (L183) should come with the bound.

4. **"Right" vs "not confirmed" is conflated (L183).** "In the AI pilots it was right less than a third of the time" treats GENERIC (48) and UNVERIFIABLE (17) as wrong. The codebook's own "label wrong" figure is IN_SOURCE + CONTRADICTED + FALSE = 59/180 (33%) (test codebook Decision 10). The honest three-way split is:
   - confirmed right: 31%;
   - confirmed wrong: 33%;
   - undetermined: 36%.

   This is folded into C1.

5. **The training-status comparison is not supported by the test the authors ran (M2).**
   - L127: "The RAGTruth-trained checkers show smaller gaps there." L181: "the effect is largest for checkers trained without RAGTruth".
   - FactCG QA −10.0 [−19, −2] and HHEM QA −9.9 [−17, −2] are the same.
   - The pre-registered same-units test P-E (README L87–89, `pe_same_units.json`) found:
     - MiniCheck vs HHEM: **not significant**, −7.3 [−20, +4] (QA) and −12.2 [−26, +1] (Summary);
     - Data2txt: the order **reverses**, +11.3 [+2, +21] vs LettuceDetect and +10.7 [−0, +22] vs HHEM.

     None of this is in the draft.
   - With two checkers per group, "trained on RAGTruth" is confounded with:
     - architecture (Flan-T5 vs DeBERTa vs T5-based HHEM vs a token classifier);
     - output type (span vs sentence);
     - sample size (150 vs full);
     - in-sample evaluation. HHEM and LettuceDetect are scored on their own training data, so a smaller gap may reflect memorisation, not what training on the convention teaches.

6. **The length confound is applied to one checker (M5).**
   - L127 says LettuceDetect's QA/Summary gap "disappears within span-length bins, so for it span length explains the gap".
   - The Summary short-span bin is −7.7 [−23, +5] (`tables.md` L31), larger than the overall −4.7. The gap does not disappear; the CIs widen past zero as n drops to 59. That is absence of evidence, not an explanation.
   - The same logic is not applied to the sentence checkers, though the dilution mechanism hits them harder: a short span inside a long sentence barely changes a sentence score (README L166).
     - MiniCheck's gap is concentrated in short spans: −32.9 QA and −24.1 Summary for spans under 30 characters (`tables.md` L36–37).
     - Several of its mid and long bins cross zero: QA 30–60 −18.8 [−39, +3]; QA 60+ −7.1 [−19, +5]; Summary 30–60 −11.6 [−31, +9]; Summary 60+ −15.6 [−33, +3].
   - Report a length-adjusted gap (a stratified estimate across bins) for every checker, or none.

7. **Subtle-matched results are omitted (m3).**
   - §3 L69 and §7 L189 say there are 84 subtle controls. Only **47** are pure sentences (README L92), so the usable n is 18 (QA) and 29 (Summary).
   - The results exist and point toward subtlety explaining part of the gap:
     - MiniCheck QA −0.9 [−22, +29];
     - HHEM Summary **+8.2** [−14, +28], a sign reversal (`tables.md` L60–61).

     They are uninformative, but reporting them is the honest form of "can't be told apart".
   - The pre-specified Data2txt Subtle-only contrast (L86) is listed in methods but its results (HHEM −20.1 [−25, −15]; MiniCheck −4.2 [−11, +3]) are not reported anywhere. The fragment check is listed and not reported either.

8. **The ordering claim is not settled (M6).**
   - "The order of the checkers within each task is the same under all three rules" (L151; abstract L18).
   - The source itself says: "In Summary, HHEM and MiniCheck are within 0.015 under every rule, and no CI was computed for the mixed AUROCs, so their order there is not settled" (`lenient-auroc-results.md`, point 1). Under L1 and L2 that gap is 0.006.
   - MiniCheck's AUROCs also come from a different, 150-unit sample than HHEM's.
   - The draft drops the caveat.

9. **The LettuceDetect A(c,i) claim is wrong as stated, and it reframes a failed prediction (M3).**
   - L150: LettuceDetect's "A(c,i) is no closer to 0.5 than the others'".
   - QA: LettuceDetect 0.583 is closer to 0.5 than MiniCheck 0.620 and FactCG 0.599.
   - Data2txt: LettuceDetect 0.621 is closer than HHEM 0.656.
   - What the source supports is "not the closest". That was Claude's prediction P4, which **failed** in all three tasks (`lenient-auroc-results.md`, prediction check). Lenient P2 (|L1 − strict| < 0.02) also failed for MiniCheck QA, and P-C failed in Data2txt.
   - L94 says the predictions "were committed before it ran" but never says which ones failed.
   - All A(c,i) CIs overlap heavily, so no between-checker difference in A(c,i) is shown.

10. **Multiplicity.** More than 40 contrasts are computed: 4 checkers × 3 tasks × the main contrast, plus length bins, Subtle-only, fragments and AUROC. No correction is applied, and none is mentioned. Given the exploratory framing, a sentence saying the CIs are unadjusted is enough (m9).

**Graphics.**
- The draft contains **no figures**. The repo has three that would carry the argument. Two of them do not match the draft as it stands:
  - `flag-rates.png` plots LettuceDetect's **sentence-flag** rates, while Table 1 uses span hit.
  - `label-check.png` shows v1 only (60 spans), not the 180 the text reports.
- Axes, units and whisker definitions in `flag-rates.png` are clear (title: "whiskers = 95% CI"). Colour is the only cue separating the three series. Add hatching, or direct labels (m6).

## RESULTS & DISCUSSION

- **Results are mostly pure reporting.** There is interpretation inside §5.1 L127 ("so for it span length explains the gap") and §5.2 L150 ("So no checker treats true-but-unsupported content as a separate category, whatever its training. The gaps in §5.1 are a shift in degree."). The second claims a categorical property from point estimates without defining what a "separate category" would look like in A(c,i). Move it to §6 and qualify it (C1, M3).
- **§6 L181** restates the RQ2 overclaim (M2).
- **§6 L185, "The scoring convention matters less than the benchmark debate suggests" (M6).**
  - The evidence is sentence-level AUROC on pure sentences against clean-response negatives.
  - The draft's own §5.2 L152 explains why L1 *cannot* move this metric much: implicit sentences are 0.7–3.9% of the negatives. That is a property of the metric and the prevalence, not evidence about the convention in general.
  - Missing comparisons:
    - thresholded precision, recall and F1;
    - response-level scoring. §3 L67 shows 49 of 943 hallucinated test responses would flip to clean under a lenient rule, a response-level effect the draft never connects to §6;
    - span recall, where Gómez García's 90.5% cap (L33) shows the convention does matter.
  - Restrict the claim to "sentence-level ranking AUROC".
- **§6 "audited rule" (L185).** No method is given for how checker scores on the test split would be obtained: the plan runs no checker on test. Because an audited rule relabels a subset of what L1 relabels, at sentence level it will land roughly between strict and L1. Under the current metric that is at most 0.036, so the predicted payoff is small. Either specify a response-level or thresholded metric where it can matter, or drop the sentence (m10).
- **§5.4 and Contribution 3 (L43), "a controlled true-vs-false swap can't be built from RAGTruth at a useful size" (M8).** This is shown only for the specific candidate rule:
  - a substring test for "absent";
  - pure sentences only;
  - QA and Summary only;
  - swappable names, numbers and months;
  - a self-set gate of 60.

  The swap README says relaxing the pure-sentence restriction "would add candidates" but was not done, to keep the pre-registration. The claim should be scoped to that rule. Minor omissions: the swap's pass A is a third label check on a fact-bearing subset (40% TRUE, 12% FALSE). It is not reconciled with §5.3. Two of the 29 pairs (candidates 29 and 41) have original-is-true URLs written from memory and not opened.
- **Limitations (§7) are more than one sentence, which is good, but they omit:**
  - label heterogeneity inside the implicit group as a confound for RQ1–2 (C1);
  - span-length dilution for sentence checkers (M5);
  - task-stratified pilot sampling and the conservative TRUE rule (M4);
  - "clean" negatives drawn only from clean responses, with unlabelled sentences of hallucinated responses excluded (`lenient-auroc-results.md` Limits);
  - that the predictions are AI-written;
  - unadjusted multiplicity.
- **L193 misstates verification (M1).**
  - "A human has spot-checked only a few verdicts."
  - `VERIFICATION.md` L3 says step 5, the six re-judged label items, and the spot-check verdicts "were done by **Claude Code, not Nilay**". `evidence.md` L15–16 says v1 had "6/60 re-checked by Claude" and v2 "none re-checked by a human".
  - On the evidence supplied, no human has checked any pilot verdict. `[ASSUMPTION: no human check exists outside the files read.]`
  - The authorship note (L203) says Nilay "ran the verification steps recorded in `VERIFICATION.md`". Steps 5 and 6 were Claude's.
  - More broadly, `evidence.md` marks Table 2, the v2 pilot and the swap results as "AI-run / not reviewed by Nilay", and the claimcheck README L203 says "Not reviewed by Nilay yet". The draft body does not tell the reader which results have had human review.

## WRITING AS DESIGN

- **Jargon.** Mostly defined: RAG, QA, AUROC, "pure" sentence (§4.1), "span hit" (§4.2).
  - The three pairwise AUROCs are named in words in §4.4 (L94). The A(c,i) notation first appears in the Table 2 lead-in (L131).
  - w is introduced inline at L152 ("weight among the positives"). Its L1 counterpart (the share of implicit sentences among the negatives, 0.7–3.9%) has no symbol. Defining both in §4.4 would make the "Why" bullet easier to follow.
- **Claim calibration.** The main problem in this draft. The verbs that outrun the evidence:
  - "explains" (L127);
  - "no checker treats … whatever its training" (L150);
  - "matters less than the benchmark debate suggests" (L185);
  - "can't be built from RAGTruth" (L43, heading at L172);
  - "right less than a third of the time" (L183);
  - "a human has spot-checked" (L193);
  - "blind" (L19, L44).

  Each is addressed in a ranked item.
- **Cognitive load.** Good: short bullets, results by task, a clear status banner.
- **Dangling references.** L4 and L203 cite `review.md`, which is not in `paper/` (the directory holds `draft.md`, `evidence.md`, `README.md`, `references.md`) (m4).
- **Contribution 5 (L45)** calls the HHEM training fact something "the checkers' documentation doesn't state". It is stated in tamber2025, a Vectara-coauthored paper, which the draft itself cites. "Not on the model card" is accurate; "a contribution" is generous. LettuceDetect dropping the flag is a fair finding from code reading (m11).

## ETHICAL SCREENING

- **AI use** is disclosed (L5, L202–203), and the disclosure is specific: who built, ran, rated and drafted. Good. The verification misstatement (M1) is the one place where the disclosure overstates human involvement.
- **Conflicts and funding.** The affiliation is given (Humanitarians AI). There is no funding or competing-interests statement. Add one line, even if it says "none" (m12).
- **Citations (M7).** Several substantive claims rest on papers the evidence ledger marks "not opened", "not re-opened" or "metadata only":
  - **peisakhovsky2026** is cited at L33 for a finding, with no `[CITATION NEEDED]` tag there, and at L61 for the swap design. The ledger says the paper was **not opened** (arXiv HTML 404). L51 does carry the tag.
  - **"All three studies use summarisation" (L51)** describes two papers (peisakhovsky2026, ding2025) that were not opened in this session.
  - **dubanowska2025 (L59)**: "task type alone explains much of a detector's apparent skill on RAGTruth" rests on metadata only. Its title ("Representation-based Broad Hallucination Detectors Fail to Generalize Out of Distribution") does not by itself show this claim.
  - **bao2025 (L28)**: "scores it as consistent" rests on metadata only.
  - **tang2024 / lei2025 (L56)**: "not on RAGTruth" rests on the AI-reported `detector-audit.md`, and the papers were "not re-opened". This classification is the backbone of RQ2, so it needs a primary-source quote.

  None of these is fabricated. They are unverified, and the draft's own rule is to mark them.
- **Novelty claim.** "Our work does both" (L53) rests on an AI-run prior-work search. Add "to our knowledge" (m11).
- **Narrow sample.** All results are on one benchmark's training split, with the in-sample caveat for two checkers. The draft does not present the findings as universal. Good.

## RANKED IMPROVEMENTS

Ordered by how much each one decides the paper's fate. Every item points back to the section above.

1. **[CRITICAL] C1: The title and the interpretation of RQ1–2 claim behaviour toward "correct content not in the source", but what was measured is the `implicit_true` flag. By the paper's own RQ3 pilot, the flagged spans are:**
   - 31% confirmed true and absent (about 27% after task reweighting);
   - 26% in the source;
   - 27% filler;
   - 6% false.

   Locations:
   - title, L7;
   - §5.1 heading, L116;
   - L150 ("no checker treats true-but-unsupported content as a separate category");
   - L181;
   - L183 ("right less than a third", which conflates *not confirmed* with *wrong*: confirmed wrong is 33%, undetermined 36%).

   Leniency toward flagged spans has at least three explanations the draft does not separate: truth, subtlety, and the span actually being supported, in which case the checker is right.
   → **Smallest fix:**
   - Retitle around "RAGTruth's `implicit_true` flag".
   - Say "flagged" rather than "true" wherever checker results are described.
   - Add the in-source explanation to the abstract (L22) and to §5.1.
   - Report right / wrong / undetermined as three numbers.
   - **Stronger fix with data already on hand:** cross-tabulate the checker flag rate by pilot verdict (TRUE vs IN_SOURCE vs GENERIC) for the 180 judged spans that fall in the pure-sentence unit set. HHEM and LettuceDetect already scored every pure implicit unit. MiniCheck would need on the order of 180 extra sentences (about 13 CPU-minutes at the README's 4.35 s per sentence). `[ASSUMPTION: a useful share of the 180 pilot spans are pure sentences.]` This is the one analysis that directly tests what the title claims.

   → **Why:** a reviewer reads the title, then §5.3, and concludes the paper refutes its own premise. This also resolves the `[AUTHOR DECISION]` at L185: the flag audit (RQ3) is the main claim, and RQ1–2 are behaviour toward a mixed label.

2. **[MAJOR] M1: §7 L193 says "a human has spot-checked only a few verdicts".** `VERIFICATION.md` L3 and `evidence.md` L15–16 say the only re-checks were by Claude, and v2 had none. The authorship note at L203 also credits Nilay with all of `VERIFICATION.md`, but steps 5 and 6 were Claude's.
   → Fix:
   - Change L193 to "no pilot verdict has been checked by a human".
   - Fix L203 to "ran verification steps 1–4 and 7".
   - Add one line in §5 saying which results have had human review (Table 1 numbers, by re-computation) and which have not (Table 2, v2, swap).
   → Why: this is a factual misstatement in the honesty-critical part of the paper, and it is the easiest fix on this list.

3. **[MAJOR] M2: RQ2 overclaim (§5.1 L127, §6 L181).** "RAGTruth-trained checkers show smaller gaps" and "the effect is largest for checkers trained without RAGTruth" are not supported:
   - FactCG QA −10.0 ≈ HHEM QA −9.9.
   - The pre-registered same-units P-E test found MiniCheck vs HHEM non-significant (QA −7.3 [−20, +4], Summary −12.2 [−26, +1]), with the order reversing in Data2txt. It is omitted.
   - Two checkers per group confound training with architecture, output type, sample size and in-sample evaluation.
   → Fix:
   - Report the P-E paired results.
   - Rephrase to "point estimates are larger for MiniCheck than for the in-sample checkers in QA and Summary. Against HHEM the difference is not significant, and in Data2txt it reverses."
   - Add the confounds to §7.
   - Use LettuceDetect's sentence-flag row as the like-for-like comparator, or state that the span-hit row uses a different unit set.
   → Why: RQ2 is one of three research questions, and its answer currently depends on omitting the authors' own test.

4. **[MAJOR] M3: Pre-registration is misstated, and failed predictions go unreported.**
   - L86 says the predictions for all the sensitivity analyses were committed before any checker ran. The fragment check, AUROC and the Subtle-only extras were post hoc (PREDICTIONS L46–52). Amendment 1 followed a seen smoke test.
   - L94 implies the lenient predictions passed. P2 and P4 failed (`lenient-auroc-results.md`).
   - L150 turns P4's failure into a new claim ("no closer to 0.5 than the others'"), which is itself wrong: LettuceDetect is closer than MiniCheck and FactCG in QA, and closer than HHEM in Data2txt.
   - The draft never says the predictions were written by Claude.
   → Fix:
   - Split the sensitivity analyses into pre-specified (length bins, Data2txt Subtle-only) and post hoc (fragments, AUROC, QA/Summary Subtle-only, P-E).
   - Add a short prediction-outcome table: P-A held; P-B held; P-C failed in Data2txt; P-D was mixed; P-E was mixed; lenient P1 held; P2 failed; P3 held; P4 failed.
   - Replace the L150 sentence with "LettuceDetect's A(c,i) is not the closest to 0.5, and all A(c,i) CIs overlap".
   - State the predictions' authorship.
   → Why: pre-registration is offered as a credibility signal. Misdescribing it costs more credibility than not claiming it.

5. **[MAJOR] M4: The pilot statistics in the abstract (L19) and §5.3 (L165–170) treat a task-stratified, two-codebook sample as one simple random sample.**
   - Reweighted to the train task mix, FALSE is about 3%, not 6%, and TRUE is about 27%, not 31%.
   - The conservative "both raters TRUE" rule lowers TRUE: under either-rater TRUE, v2 gives 39/120 (33%) instead of 32/120 (27%).
   - The non-TRUE tie-break rule is unstated.
   → Fix:
   - Lead with per-task rates, which are what the design supports.
   - If a pooled figure is kept, report a task-reweighted estimate, and say the Wilson CI ignores the codebook change.
   - Report the either-rater bound alongside the conservative figure.
   - State the tie-break rule.
   → Why: these are the headline RQ3 numbers until the test audit replaces them, and "6% false" is mostly a Summary-only phenomenon.

6. **[MAJOR] M5: The length confound is applied to LettuceDetect only (L127).**
   - Its Summary short-span gap (−7.7 [−23, +5]) is *larger* than its overall gap. The bins show wide CIs, not an explanation.
   - Meanwhile MiniCheck's gap concentrates in short spans (−33 and −24 under 30 characters), several of its longer bins cross zero, and sentence-level dilution of short spans is never named as a confound for the sentence checkers.
   → Fix:
   - Report a length-stratified gap for every checker, from existing data.
   - Change "explains" to "is consistent with".
   - Add span length / dilution to §7.
   → Why: the out-of-sample checkers' headline gaps (abstract L16) may be partly a length artefact, and the draft currently argues this only for the checker whose gap it wants to discount.

7. **[MAJOR] M6: The scoring-rule claims outrun the metric.** Locations: abstract L18, §5.2 L151, §6 L185.
   - "Doesn't change the order of the checkers": the source says HHEM vs MiniCheck in Summary is "not settled" (0.006 apart under L1 and L2, no CI, different samples).
   - "Matters less than the benchmark debate suggests": sentence-level AUROC is mechanically insensitive to L1 because v is 0.7–3.9% (the draft's own L152). Thresholded, response-level and span-recall metrics, where the convention does bite (§3 L67's 49 responses; Gómez García's 90.5% cap), were not computed.
   → Fix:
   - Add the Summary caveat.
   - Scope L185 to "sentence-level ranking AUROC on pure sentences".
   - Either compute response-level precision/recall under strict vs L1 on train, which is possible from existing scores, or list its absence as the main limitation of RQ2's rule half.
   → Why: as written, a reader takes away "the benchmark debate doesn't matter", which the evidence cannot show.

8. **[MAJOR] M7: Unverified citations carry substantive claims.**
   - peisakhovsky2026 (L33, L61) was not opened, and L33 has no `[CITATION NEEDED]` tag.
   - "All three studies use summarisation" (L51) covers two unopened papers.
   - dubanowska2025 (L59) and bao2025 (L28) rest on metadata only.
   - tang2024 / lei2025 (L56) underpin the RQ2 grouping but rest on an AI-reported audit.
   → Fix:
   - Tag L33 and L61.
   - Open each paper and add a section or table locator, or cut the claim.
   - For MiniCheck and FactCG, quote the training-data sentence from each paper.
   → Why: the "RAGTruth-free" classification of two of four checkers is the design's independent variable for RQ2.

9. **[MAJOR] M8: Swap infeasibility is overgeneralised (Contribution 3 L43, heading L172, L174, L182).** It is shown for one candidate rule: substring absence, pure sentences, QA and Summary, swappable tokens, a self-set gate of 60.
   → Fix: say "under our pre-registered candidate rule, RAGTruth train yields 29 usable pairs (gate 60)", and note that relaxing the pure-sentence restriction was not tried.
   → Why: "can't be built from RAGTruth" is a claim about the dataset. The evidence is about one rule.

10. **[MINOR] m1: "mostly in Data2txt" (L167) is wrong.** GENERIC is QA 21, Data2txt 20, Summary 7. → Say "mostly in QA and Data2txt". Fix the test codebook's matching sentence too. That edit is outside this review's scope.
11. **[MINOR] m2: Table 1's LettuceDetect row uses a different unit set (all spans, span hit) from the other rows (pure sentences).** Summary's upper bound is "−0" in the source and "0" in the draft. → Footnote the unit difference, add or footnote the sentence-flag row, and print "−0" or "<0".
12. **[MINOR] m3: The subtle-control count is 84 at L69 and L189, but only 47 are usable pure sentences.** The QA/Summary Subtle-only results and the pre-specified Data2txt Subtle-only results are listed in methods (L86) but not reported. The fragment check is not reported either. → Report n = 18 / 29 and the results (MiniCheck QA −0.9 [−22, +29]; HHEM Summary +8.2 [−14, +28]; Data2txt HHEM −20.1, MiniCheck −4.2), or a one-line supplement pointer.
13. **[MINOR] m4: `review.md` is cited (L4, L203) but does not exist in `paper/`.** → Add it, or point to this file.
14. **[MINOR] m5: 1,827 flagged train spans (L66) vs 1,821 analysed (README L56).** → One sentence: the analysis uses Baseless spans only, and say how many were dropped.
15. **[MINOR] m6: No figures.** → Include `flag-rates.png` (with a caption noting LettuceDetect is plotted as sentence flags), and regenerate `label-check.png` for v1 + v2, by task. Add a non-colour cue.
16. **[MINOR] m7: The reproducibility statement (L200) overstates.** MiniCheck is installed from `@main`, the FactCG re-implementation and torch shim are undisclosed, and results span unmerged branches. → Pin MiniCheck to a commit, mention the FactCG re-implementation, and cite branch@commit or a merged tag.
17. **[MINOR] m8: "Blind" audit (L19, L44).** It is not blind to the label, and 6 of the 101 spans were seen before. → Define what is blinded (earlier answers during the re-judge), or say "pre-registered single-auditor audit". Consider a second human rater on about 20 spans, since self-agreement does not measure the auditor's bias (L194).
18. **[MINOR] m9: About 40 unadjusted contrasts.** → One sentence: the CIs are per-comparison and unadjusted, and the analysis is exploratory.
19. **[MINOR] m10: The "audited rule" (L185) has no method and a small expected payoff at sentence level.** It is bounded roughly by strict to L1, which is at most 0.036. → Specify the metric and the test-side checker scores, or drop the sentence.
20. **[MINOR] m11: Contribution 5 (L45) and novelty (L53).** The HHEM fact is already in tamber2025. "Our work does both" rests on an AI-run search. → "not stated on the model card", and "to our knowledge".
21. **[MINOR] m12: No funding or competing-interests line.** → Add one.

**Feasibility.** Everything above except C1's optional cross-tab, M6's optional response-level metric and m8's second rater is rewording or reporting numbers already in result files. The three optional analyses use existing train-split scores or about 180 extra MiniCheck sentences. None needs the test split, and none approaches the six-month bar.

## WHAT WORKS

- **The arithmetic is clean.** Every cell of Table 1 and Table 2, the §5.3 table, the pooled 56/180 with its Wilson CI, and the swap funnel match their source files. The lenient-rule mixture formula reproduces exactly (§4.4).
- **Leakage discipline.** The test split is held out by assertion plus a 20-character leak scan (§3 L68). v2 even redacted rater notes that overlapped test windows. This is unusually careful.
- **Honest status signalling.** The status banner (L1–5), the `[DATA NEEDED]` and `[CITATION NEEDED]` markers, and the evidence ledger, which records what was *not* opened, let a reviewer see exactly what is and isn't verified. Removing the unverifiable Qi et al. percentages (`evidence.md` L34) was the right call.
- **Task-stratified reporting throughout (§2 L59, Tables 1–2).** This avoids the pooled-AUROC trap the draft cites.
- **The truth/subtlety confound is named in the abstract (L22) rather than buried.** The swap was stopped at a pre-set gate instead of run on too few pairs (§5.4). That is the right behaviour.
- **RQ3 is the strongest contribution.** No prior work checks whether the flag is right, and the codebook's evolution from v1 to v2 to the test audit is documented with the evidence behind each rule (test codebook). The test audit's design is strong for a single-auditor study: a fixed codebook, a truth date, a tiered reference bar, and a delayed self-agreement recheck.

---

## Not read (and therefore not assessed)
- `research/claimcheck-explore/detector-audit.md`: the LettuceDetect preprocessing and checkpoint claims were taken from the README's summary only.
- `lenient-auroc-plan.md` (the prediction text for P1–P4 was taken from the results file's prediction check), `results/lenient_auroc.json`, `results/pe_same_units.json` (P-E numbers taken from README L87–89), `results/auroc.json`, `summary.json`.
- v1 `label-check/agreement.txt` and `resolved.tsv`: the v1 disagreement pattern, and so the either-rater bound for v1, was not checked.
- `requirements-claimcheck.txt`: the pinning claim was judged from the README's reproduce block only.
- `research/test-audit/test-counts.txt`: only its size was checked. The 49/943 (5.2%) figure at L67 and the 15,090 / 2,700 split at L65 were not verified.
- None of the outside papers were opened in this session. Citation findings rest on `evidence.md`'s access states.
- The RAGTruth MIT-licence claim (L200) was not checked.
- No RAGTruth data, test-split text or repo script was opened or run.
