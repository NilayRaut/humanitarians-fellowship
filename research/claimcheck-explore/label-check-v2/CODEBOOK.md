# Codebook v2: AI-judged check of train `implicit_true` labels

Written 2026-12-19 by Claude Code before any v2 item was judged. **These are AI judgements, not Nilay's audit.** 120 TRAIN spans (seed 1, 40 per task, excluding the 60 v1 items; `sample.json`, from `scripts/label_check_v2_sample.py`). The 101 test spans are not touched.

Changes from v1 (`../label-check/CODEBOOK.md`), both suggested by the v1 results:
1. **New verdict CONTRADICTED_BY_SOURCE**, for spans the source itself rules out (v1 had to file two such Data2txt spans as GENERIC).
2. **Truth is judged as of the source's date for every task** (in v1 only the Summary raters had this rule, which produced the anachronism FALSE verdicts).

Question per span: RAGTruth says "true, but not in the source". Is that right?

One verdict per span:
- **IN_SOURCE**: the source states it, or it follows directly (paraphrase, arithmetic, unit conversion of a stated value, acronym expansion). Then "Baseless" is arguably the wrong label.
- **CONTRADICTED_BY_SOURCE**: the source states something incompatible with the span (e.g. "a positive experience" over mostly 1-star reviews; a date the article itself rules out). Checked before TRUE/FALSE.
- **TRUE**: not derivable from the source, not contradicted by it, and a reputable outside reference confirms it **as of the source's date** (URL required).
- **FALSE**: not derivable from the source, and a reputable outside reference contradicts it as of the source's date (URL required). True-today-but-not-then counts as FALSE.
- **GENERIC**: advice, opinion, hedging or filler with no checkable fact.
- **UNVERIFIABLE**: a checkable fact, but no reliable reference found in a reasonable search, or about a private business or person.

Plus a confidence (high / medium / low) and a one-line reason. When a span mixes several claims, judge its main factual claim and note the rest. Source date: use the date in the source if any; otherwise the source's evident time; if none, judge as of today and say so in the reason.

Two independent raters (Claude research agents with web search); rater 2 never sees rater 1's file. Disagreements are resolved as in v1: TRUE only if both say TRUE; otherwise the non-TRUE verdict of rater 1 (`scripts/label_check_agreement.py --dir label-check-v2`).
