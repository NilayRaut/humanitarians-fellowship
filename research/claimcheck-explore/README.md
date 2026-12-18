# Claim-check exploration: how checkers treat "true but not in the source" (RAGTruth train)

Date: 2026-12-18. Status: **exploratory, train split only, AI-assisted** (see Authorship). Nothing here touches the 101 test `implicit_true` spans kept back for the hand audit.

## Plain English
1. **HHEM and MiniCheck flag "true but not in the source" sentences less often than other unsupported ones.** The point estimates are lower in all three tasks, and the 95% CI excludes zero in 4 of the 6 checker × task cells.
   **LettuceDetect, which is verified to train on these spans as hallucinations, misses more of them only in Data2txt.** Its QA and Summary gap disappears once span length is held fixed, because `implicit_true` spans are shorter. HHEM was trained on RAGTruth too, but how it treated the flag is not public.
2. **Two checkers not trained on RAGTruth flag them 10–19 points less often in QA and summaries:** MiniCheck −16.7 / −19.0, and FactCG −10.0 / −17.4 (robustness check). That fits published results on LLM judges. But RAGTruth can't say whether this happens because the content is *true* or because it's *subtle*: there are only 84 label-matched controls.
3. **An AI check of 60 train labels (two AI raters) confirmed the label for 40% (24 of 60).**
   - **23% are clearly wrong.**
     - 15% are actually supported by the source, so the *Baseless* label itself is wrong.
     - 8% are false: 2 solid, 2 that depend on judging truth as of the article's date, and 1 disputed.
   - **37% have nothing to check** (filler) or couldn't be checked.
4. **Reading the checkers' code and papers turned up three things the model cards don't say:**
   - LettuceDetect trains on these spans as hallucinations.
   - HHEM was trained on RAGTruth.
   - LettuceDetect's published checkpoint was probably chosen on the test set.
5. **What it means:** the test audit is worth doing, with three added categories. A controlled true-vs-false swap (E′) is the clean way to separate truth from subtlety. **Decision for Nilay:** whether, and how, any of this goes into this week's report.

## What's in this folder
| File | What it is |
|---|---|
| `PREDICTIONS-claude.md` | Claude's dated predictions plus one amendment. Both were committed before the relevant checker ran. They are not Nilay's P1/P2. |
| `results/tables.md`, `results/summary.json`, `results/auroc.json` | Every rate, contrast and CI (from `scripts/analyze_claimcheck_explore.py`) |
| `results/{lettuce,hhem,minicheck,factcg}.jsonl` | Raw checker outputs: ids, offsets and scores only, no text |
| `figures/*.png` | Charts (from `scripts/plot_claimcheck_explore.py`) |
| `label-check/` | The AI-judged check of 60 train `implicit_true` labels: codebook, sample, both raters, agreement, resolved verdicts |
| `detector-audit.md` | What each checker was trained on, with code and model-card citations [AI-reported] |
| `close-read-gomezgarcia-verigray.md` | Methods of the two closest papers [AI-reported] |
| `prior-work-search.md` | Literature and tool search, 23 papers and 16 tools [AI-reported] |

Code: `claimcheck/` (loader, checker wrappers, tests), `scripts/run_claimcheck_explore.py`, `scripts/analyze_claimcheck_explore.py`, `scripts/plot_claimcheck_explore.py`, `scripts/label_check_agreement.py`, `app/demo.py`.

## The question
RAGTruth labels some hallucination spans `implicit_true`: "correct, but not in the source". Three things are unknown:
1. Do checkers flag those spans like other unsupported content, or let them through?
2. Does that depend on whether the checker was trained on RAGTruth, where these spans count as hallucinations?
3. Are the labels right: is the content actually true, and actually absent from the source?

## What was already known (details in `prior-work-search.md` and `close-read-gomezgarcia-verigray.md`)
- **LLM judges on summarisation mostly miss true-but-unsupported content.**
  - Qi et al. 2025 (Findings of ACL, arXiv 2503.01670): GPT-4o caught 40.5% of factual hallucinations vs 94.9% of non-factual ones.
  - Peisakhovsky et al. 2025 (arXiv 2509.22582): "Extrinsic Correct" is the most common miss for all four frontier LLMs tested.
  - VeriGray (arXiv 2510.21118): Out-Dependent sentences are "mainly misclassified as faithful".
- **Gómez García 2026 is the one RAGTruth-specific study** (Zenodo 21693377, a preprint, not peer-reviewed).
  - It quantifies the subclass and shows that excluding it caps span recall at 90.5%.
  - It tests one RAGTruth-trained detector on the test split, at the response level (26/47 vs 14/30, p = 0.491).
  - It does not check whether the labels are true, and it tests no detector that wasn't trained on RAGTruth.
- **Still open before this work:**
  - Per-detector behaviour on these spans for checkers *not* trained on RAGTruth, at the span or sentence level, for QA and data-to-text.
  - Any check of whether the `implicit_true` labels are correct.

## Part 1: what the checkers do
**Design** (fixed in `PREDICTIONS-claude.md` before the runs; amendment 1 came before MiniCheck ran):
- **Units.** Every train span labelled Baseless:
  - 1,821 flagged `implicit_true`: the **implicit** group.
  - A seed-0 sample of the rest: the **control** group, 500 per task plus every Data2txt Subtle control.
  - 300 sentences per task from clean responses: the false-alarm baseline.
- **How each checker is scored.**
  - LettuceDetect predicts spans. Its two metrics are whether a predicted span overlaps the gold span ("span hit") and whether one touches the sentence.
  - HHEM and MiniCheck score the sentence that holds the span, using only sentences with no other labelled span in them. Support below 0.5 counts as flagged.
  - Every checker sees exactly the prompt the generator saw.
- **Sample sizes.** MiniCheck ran on up to 150 sentences per cell (pre-specified, for CPU time). The other two ran on everything.
- **Confidence intervals.** 95% CIs come from a bootstrap that resamples sources.

![flag rates](figures/flag-rates.png)

**Implicit minus control, in percentage points [95% CI]** (all rates are in `results/tables.md`):

| Checker | Trained on RAGTruth? | QA | Summary | Data2txt |
|---|---|---|---|---|
| MiniCheck-FT5, sentence flag | no | **−16.7** [−27, −7] | **−19.0** [−32, −7] | −4.7 [−10, +1] |
| FactCG-DeBERTa, sentence flag (amendment 2, robustness) | no | **−10.0** [−19, −2] | **−17.4** [−29, −7] | not run |
| HHEM-2.1-Open, sentence flag | yes (in-sample) | −9.9 [−17, −2] | −8.0 [−19, +3] | −17.7 [−22, −13] |
| LettuceDetect, span hit | yes (in-sample) | −4.6 [−8, −1] | −4.7 [−10, −0] | −13.3 [−17, −10] |
| LettuceDetect, sentence flag | yes (in-sample) | −3.0 [−7, +2] | −3.9 [−9, +1] | −13.0 [−17, −9] |

**Checking the predictions** (all of them are Claude's):
- **P-A (MiniCheck flags implicit sentences at least 10 points less, in 2 or more tasks): supported.** QA −16.7 and Summary −19.0. Data2txt is −4.7.
  - **FactCG replicates this** (amendment 2, scoped and committed before it ran, on the same 591 sentences): QA −10.0 [−19, −2] and Summary −17.4 [−29, −7]; AUROC 0.60 and 0.65. QA sits exactly at the 10-point bar.
- **P-B (implicit sentences flagged more often than clean ones): supported** for all three checkers in all three tasks. For example, MiniCheck in Summary flags 49.6% of implicit sentences vs 10.7% of clean ones.
- **P-C (LettuceDetect's implicit hit rate within 10 points of control): holds in QA and Summary (−4.6, −4.7), fails in Data2txt (−13.3).**
  - Its QA and Summary gaps vanish within span-length bins (QA +1.6 / +1.3 / −0.2; Summary −7.7 / −2.1 / 0.0). They come from `implicit_true` spans being shorter, not from the content being true.
  - Only the Data2txt gap survives within bins (−21.7 / −8.0 / −2.3).
  - HHEM and MiniCheck keep their gaps at short and mid lengths in every task (`results/tables.md`, `|len` rows).
- **P-D (Data2txt Subtle-only contrast goes the same way): both checkers point the same way.** HHEM −20.1 [−25, −15]. MiniCheck −4.2 [−11, +3], which can't be told apart from 0.
- **P-E (the out-of-sample gap is bigger than the in-sample gaps): tested on the same 1,341 sentences, with a paired bootstrap on the difference of gaps (`results/pe_same_units.json`, added after review).**
  - **QA and Summary:** MiniCheck's gap is larger than LettuceDetect's: −12.0 [−23, −1] and −13.8 [−27, −1]. Against HHEM the difference is in the predicted direction but not significant: −7.3 [−20, +4] and −12.2 [−26, +1].
  - **Data2txt:** the order reverses: +11.3 [+2, +21] vs LettuceDetect, +10.7 [−0, +22] vs HHEM. There MiniCheck flags 60% of *clean* sentences and HHEM 48%. Sentence checkers misfire on the JSON business records, which leaves little room for a gap.

**Checks added after seeing the results** (exploratory):
- **Subtlety.** In QA and Summary nearly every Subtle Baseless span is `implicit_true`. Only 84 aren't, and just 47 of those are "pure" sentences. On those, MiniCheck's gap is −0.9 [−22, +29] (QA, n = 18) and −18.5 [−39, +3] (Summary, n = 29). **Too few to separate "true" from "subtle".**
  - This is a limit of RAGTruth's natural labels.
  - It is the reason a controlled swap that holds subtlety fixed (E′ on WiCE) is the better test.
- **Span length.** MiniCheck's gap is largest for short spans in QA and Summary (−33 and −24 points for spans under 30 characters). Short true additions inside otherwise supported sentences pass most easily.
- **Without the 0.5 threshold.** AUROC (implicit scored as more supported than control) is 0.62 / 0.63 / 0.57 for MiniCheck and 0.56 / 0.56 / 0.66 for HHEM. Same direction, modest size.
- **Fragments.** Dropping fragment sentences moves the clean baseline (MiniCheck QA clean 32.7% → 23.5%) but no contrast.

**What this adds to the prior work:**
- As far as the prior-work search found, this is the first per-checker, span- and sentence-level look at RAGTruth `implicit_true` spans for a checker *not* trained on RAGTruth, across QA, summaries and data-to-text.
- It reproduces the direction of the LLM-judge findings (Qi et al. 2025, VeriGray) with a small open NLI checker.
- It also shows that RAGTruth alone can't settle *why*.

## Part 2: are the `implicit_true` labels right? (AI-judged, 60 train spans)
**Method** (`label-check/CODEBOOK.md`, committed before any judging):
- **Sample.** 20 train `implicit_true` Baseless spans per task, seed 0.
- **Verdicts.** Each span gets one of: TRUE, FALSE, IN_SOURCE (the source does say it, or it follows directly), GENERIC (no checkable fact), UNVERIFIABLE.
- **Raters.** Two independent AI raters, each a Claude research agent with web search. Rater 2 never saw rater 1's verdicts. TRUE and FALSE needed a reference URL.
- **Agreement.** 56 of 60 (Cohen's κ 0.91). Both raters are the same model, so this is an **upper bound** on reliability, not a human-agreement figure.
- **Resolving disagreements.** A span counts as TRUE only if both raters said TRUE (`scripts/label_check_agreement.py`).

![label check](figures/label-check.png)

| Resolved verdict | QA | Summary | Data2txt | All 60 (Wilson 95% CI) |
|---|---|---|---|---|
| TRUE (label right) | 11 | 9 | 4 | **24 (40%, 29–53%)** |
| GENERIC (nothing to check) | 5 | 3 | 7 | 15 (25%, 16–37%) |
| IN_SOURCE (the source does support it) | 3 | 2 | 4 | 9 (15%, 8–26%) |
| FALSE | 0 | 5 | 0 | 5 (8%, 4–18%) |
| UNVERIFIABLE | 1 | 1 | 5 | 7 |

**What it shows:**
- **Confirmed for 40% of these spans, clearly wrong for 23%.**
  - The wrong ones are IN_SOURCE, where the *Baseless* label itself is wrong, or FALSE.
  - The other 37% have nothing to check, or couldn't be checked (mostly specific Yelp businesses).
- **The 5 FALSE cases are all news summaries.**
  - Item 37 is disputed: rater 1 said FALSE with low confidence, rater 2 said UNVERIFIABLE, and the tie-break kept rater 1.
  - The other four come in two kinds:
  - **Plain errors the source's own dates rule out.** Both raters agreed, with high confidence. One span dates a 2014 detention to "April 2013". Another dates a January 2015 drone strike to "early 2012" and credits the estimate to the wrong source.
  - **Anachronisms: true today, false when the article was written.** In an April 2015 article, one span says "now known as Caitlyn" (the name was first used publicly on 2015-06-01). Another mentions "Russia's military intervention in Syria" (it began 2015-09-30).
  - So annotators seem to have judged "true" with hindsight. "True" needs a date.
- **Data2txt `implicit_true` is mostly not about truth.** Only 4 of 20 are checkable and true. 7 are filler ("cozy", "hidden gem") and 4 paraphrase the reviews.
- **The codebook had a gap.** Two Data2txt spans arguably *contradict* the source (a "positive experience" over mostly 1-star reviews; "customers praised a cozy atmosphere" that no review mentions). There was no verdict for that, so both were recorded as GENERIC.

**For the 101-span test audit** (suggestions for Nilay to accept or drop):
- Add IN_SOURCE and GENERIC categories next to true / false / unverifiable.
- Add a "contradicted by the source" category.
- Fix the date at which truth is judged: the article's date, not today's.

## Part 3: findings from reading the checkers' code and cards
These change how anyone should read RAGTruth numbers for these checkers.

1. **LettuceDetect trains and scores `implicit_true` spans as hallucinations.**
   - Its RAGTruth preprocessing copies only `start`, `end` and `label_type`. It drops `implicit_true` and `due_to_null`: `lettucedetect/preprocess/preprocess_ragtruth.py`, `create_sample`, in the installed v0.2.3 (checked by Claude) and at the 2025-02-10 upload-time commit (checked by an agent, permalinks in `detector-audit.md`).
   - So the most-used open RAGTruth detector learns "true but not in source" as a hallucination, and its published scores reward that.
2. **HHEM-2.1-Open was trained on RAGTruth train, though its model card doesn't say so.**
   - Source: Tamber et al., arXiv 2505.04847v2 §2, a Vectara-coauthored paper: "While specific training details remain confidential, we note that HHEM-2.1-open was trained using the RAGTruth training set among other datasets." Claude checked this sentence in the paper's text.
   - So HHEM's RAGTruth results are in-domain, and its train-split numbers here are in-sample.
3. **LettuceDetect v1's published test scores were probably chosen on the test set.** [AI-reported, inferred; check before citing]
   - The v1 weights were uploaded on 2025-02-10.
   - At the last commit before that (`ad78c3e`), the training script used the RAGTruth **test** set as its evaluation loader and saved the epoch with the best F1 on it: `scripts/train.py` L19-24, `lettucedetect/models/trainer.py` L104-111.
   - A 10% dev split only appears on 2025-03-21. The paper says only "saving the best-performing checkpoint".
   - If this is right, the published 76.07 / 79.22 example-F1 is slightly optimistic, and v1 saw all of RAGTruth train, with no held-out slice.
4. **MiniCheck (Flan-T5-L, RoBERTa-L, DeBERTa-L) and FactCG-DeBERTa are the RAGTruth-free options** (ANLI plus synthetic data). RAGTruth appears only in their LLM-AggreFact *evaluation*. That's why MiniCheck-FT5 and FactCG are the out-of-sample checkers here.

## Demo
`python app/demo.py` opens a local page (http://127.0.0.1:7860). Paste a source and an answer:
- LettuceDetect highlights the spans it thinks are unsupported.
- HHEM gives each sentence a support score.

The built-in examples are made up, and each contains a "true but not in the source" sentence. In testing, the first example also showed **LettuceDetect missing a plain contradiction** (8 p.m. → 10 p.m.) that HHEM caught. Both flagged a correct °C → °F conversion of a value the source states, which is exactly the grey zone this work is about.

## Limitations
- **Train split only.** LettuceDetect and HHEM are in-sample there (they trained on these labels). Nothing here says how they behave on test.
- **Subtlety confound.** In QA and Summary, "implicit" and "Subtle" almost coincide, and the 84 matched controls are too few (see above).
- **Sentence-level checkers judge the whole sentence, not the span.** A short span inside a supported sentence is diluted. That's partly what the length bins show.
- **One fixed threshold (0.5) for every checker and task.** Sentence checkers over-flag Data2txt's JSON sources (48–60% of clean sentences), so their Data2txt contrasts are hard to read.
- **Simple sentence splitter.** It splits on "a.m." and list numbers. The fragment check shows this doesn't change any contrast, and the demo uses a better splitter.
- **MiniCheck used a stratified subsample:** 150 per cell, 1,341 sentences.
- **FactCG is narrower still:** only those sentences' QA and Summary implicit/control cells (591), with no clean baseline and no Data2txt.
  - It uses a re-implementation of the authors' chunked inference (`claimcheck/detectors.py`).
  - It needs a no-op shim for `torch.jit.script`, which torch 2.16 removed.
  - It was added after the other results were known.
- **The bootstrap resamples sources but not generator models.**
- **Label check:**
  - It used only 60 spans and two AI raters running on the same model. The κ is an upper bound.
  - Web checks can be wrong.
  - Only the Summary raters got the "judge truth as of the article's date" instruction, which is where the anachronism FALSE verdicts come from.
  - The codebook had no "contradicted by the source" verdict.
  - It is **not** a substitute for Nilay's audit; it's a pilot of the codebook.
- **Test-split leak check** (`scripts/check_test_leak.py`). Every committed text file and the local drafts were searched for any 20-character piece of the 101 test `implicit_true` spans. Two files matched, both only on generic phrases ("in the united states", "...and discrimination"). No test content is in this folder, so it's safe to read before the audit.
- **Nothing here has been checked by a human yet.**

## Reproduce
```bash
conda create -n hai-fellowship python=3.11 && conda activate hai-fellowship
pip install --index-url https://download.pytorch.org/whl/cpu torch
pip install -r requirements-claimcheck.txt
pip install --no-deps "minicheck @ git+https://github.com/Liyan06/MiniCheck.git@main"
# RAGTruth: response.jsonl + source_info.jsonl from github.com/ParticleMedia/RAGTruth into data/raw/
python -m pytest claimcheck -q
CC_THREADS=4 python scripts/run_claimcheck_explore.py lettuce
CC_THREADS=4 python scripts/run_claimcheck_explore.py hhem
CC_THREADS=6 python scripts/run_claimcheck_explore.py minicheck --per-cell 150
CC_THREADS=14 python scripts/run_claimcheck_explore.py factcg --per-cell 150 --cells QA:implicit,QA:control,Summary:implicit,Summary:control
python scripts/analyze_claimcheck_explore.py && python scripts/plot_claimcheck_explore.py
python scripts/label_check_agreement.py
```
CPU only. On an 8-core Ryzen 7 7735HS with the three running side by side, LettuceDetect took 1.74 s per response, HHEM 1.76 s per sentence, and MiniCheck 4.35 s per sentence (measured over the full runs). FactCG, run alone afterwards, took 2.07 s per sentence.

## Authorship
- **Built by Claude Code** on 2026-12-18. That covers the code, analysis, predictions, figures, this README, the demo, and the research agents' notes and label judgements.
- **Not reviewed by Nilay yet.** Nothing here counts as a checked result until he reviews it.
- **Tags.** [AI-reported] = written by a research agent from sources; checked against the source only where it says so.
