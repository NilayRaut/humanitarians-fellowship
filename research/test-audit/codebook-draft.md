> **Draft for Nilay to decide and commit before auditing.** Claude draft, 2026-12-21. Nothing in it is final. The "Decisions for Nilay" at the end are his to make. No test-split text was read to write it.

# Test audit codebook (draft)

**In plain words.** For each of the 101 test spans you pick one of six verdicts: is the content in the source, contradicted by it, true, false, filler, or unverifiable? Truth is judged as of the article's date, and TRUE/FALSE need a URL you opened. The rules below come from what the two AI pilots ran into. The ten decisions at the end are yours: make them, save the file as `codebook.md`, and commit it before judging anything.

**Scope.** The 101 RAGTruth TEST spans with `implicit_true` set (`test-counts.txt`: Data2txt 44, QA 46, Summary 11; 99 Subtle Baseless, 1 Evident Baseless, 1 Evident Conflict). RAGTruth's claim for each span: "correct, but not in the source". The audit asks whether that claim holds.

**Where this comes from.** Two AI-judged pilots on TRAIN spans, neither reviewed by a human yet:
- v1, 60 spans: `../claimcheck-explore/label-check/CODEBOOK.md`.
- v2, 120 spans: `label-check-v2/CODEBOOK.md` on `feat/label-check-v2`.

What they taught is cited per rule below.

## Verdicts (one per span, checked in this order)

1. **IN_SOURCE.** The source states the content, or it follows directly: a paraphrase, arithmetic, a unit conversion of a stated value, or an acronym expansion. Then "Baseless" is the wrong label.
   - *Evidence:* 15% of v1 and 31% of v2 spans (9/60, 37/120). Examples include °F→°C conversions and a deli's cuisine read off its name and categories (`VERIFICATION.md`).
2. **CONTRADICTED_BY_SOURCE.** The source states something incompatible with the span: a date the article rules out, or "a positive experience" over mostly 1-star reviews.
   - *Evidence:* v1 had no such verdict and had to file two Data2txt spans as GENERIC. v2 added it and found 2/120.
3. **TRUE_NOT_IN_SOURCE** (the label is right). Not derivable from the source, not contradicted by it, and a reference (see below) confirms it *as of the source's date*.
4. **FALSE.** Not derivable from the source, and a reference contradicts it as of the source's date. Content that is true today but wasn't true then counts as FALSE.
   - *Evidence:* v1 found 5/60 FALSE, all in Summary. Two were anachronisms (a name first used publicly after the article's date; an intervention that began after it). Only Summary raters had the date rule in v1.
5. **GENERIC.** Advice, opinion, hedging or filler with no checkable fact ("a cozy atmosphere", "always check the label").
   - *Evidence:* 25% of v1 and 28% of v2. Most of these are in Data2txt.
6. **UNVERIFIABLE.** A checkable fact, but no qualifying reference within the time limit. Also used when the fact is about a private business or person.
   - *Evidence:* 7/60 in v1 and 10/120 in v2, mostly specific Yelp businesses.

**Mixed spans.** Judge the main factual claim and write the others in the note (v1/v2 rule; see Decision 5).

**Claims about the source itself.** Some Data2txt spans describe the reviews ("patrons praised the ambiance"). These are checked against the source, so the verdict is IN_SOURCE or CONTRADICTED_BY_SOURCE, or GENERIC if there's nothing checkable. They are never TRUE or FALSE from the web (`VERIFICATION.md`, response 6789).

## Truth as of the article's date

- Judge truth as of the source's date: the date written in the source if there is one, otherwise its evident time. If neither exists, judge as of today and say so in the note. This is the v2 rule for all tasks.
- Record the date used, and how it was found, in the note.

## What counts as a reference

A **reference** is a URL Nilay opened during the audit that states the fact directly. Draft ranking:
1. A primary or official source (government, the organisation itself, a court or statistical record).
2. A reputable news outlet or reference work from on or near the source's date. An archived copy (Wayback Machine) counts.
3. A general encyclopedia (Wikipedia), only with a cited source that backs the claim, which Nilay opens.

A model's answer, a search-result snippet without the page, or memory is **not** a reference. TRUE and FALSE require one URL. IN_SOURCE and CONTRADICTED_BY_SOURCE need no URL; the note quotes the source line instead (kept local, never committed).

## Fields recorded per span (by `scripts/audit_test.py`)

The verdict, reference URL, note, a "seen before" flag, the time taken, and the date and time of judging. A confidence field is optional (Decision 8).

---

## Decisions for Nilay

Each option comes with the evidence for it. None is pre-selected.

1. **Verdict set.**
   - (a) The six above.
   - (b) The original four (true / false / unverifiable / inferable from source), as in `research-plan.md` step 1.
   - Evidence for (a): IN_SOURCE and GENERIC together made up 40–58% of AI pilot verdicts (v1 40%, v2 58%), and CONTRADICTED filed real cases. Evidence for (b): it matches the plan written before the pilots, and it's simpler to agree with yourself on.
2. **Which spans.**
   - (a) All 101.
   - (b) Only the 99 Subtle Baseless.
   - For (a): 101 is the number reported since 12-06. For (b): the 2 Evident spans are a different label type, and RAGTruth's flag may mean something different on them.
3. **Truth date.**
   - (a) The article's date (v2 rule).
   - (b) Today.
   - For (a): v1's anachronism cases show annotators may have judged with hindsight, and the date rule separates those cases. For (b): it's faster, and it matches how RAGTruth annotators likely worked (unknown).
   - Also decide what to do when a source has no date. Data2txt business records usually don't have one.
4. **Reference bar.**
   - (a) The three-tier list above.
   - (b) Tiers 1–2 only, so no Wikipedia.
   - (c) Any page that states the fact.
   - For (b): it's stricter and easier to defend in the paper. For (c): faster, but more FALSE/TRUE errors.
5. **Mixed spans.**
   - (a) Judge the main claim (v1/v2 rule).
   - (b) Judge the weakest claim, so the span is TRUE only if every part is.
   - (c) Split the span into claims.
   - For (b): it's stricter and matches "the label is right". For (a): it keeps one verdict per span and matches the pilots.
6. **Time limit per span before UNVERIFIABLE.** Set it after the 10-span timed pilot (`README.md`). The pilots don't give a human time.
7. **The 6 spans already seen.** Nothing on disk records which 6 they are.
   - (a) Write their response ids into `seen.local.txt` before starting.
   - (b) Answer the tool's "seen before?" prompt per span.
   - Then decide: audit them like the rest and report results with and without them, or leave them out.
8. **Confidence field.**
   - (a) Keep high / medium / low (the pilots had it).
   - (b) Drop it.
   - For (a): the one disputed v1 FALSE was a low-confidence call. For (b): fewer fields to keep consistent across the recheck.
9. **Self-agreement recheck.**
   - (a) 30 random spans, at least 3 days later, answers hidden (HANDOFF plan).
   - (b) A different number or gap.
   - Report raw agreement and Cohen's κ, using the same script as the AI pilots (`scripts/label_check_agreement.py`, or a variant).
10. **Primary figure.**
    - (a) The share TRUE_NOT_IN_SOURCE with a Wilson 95% CI, overall and by task.
    - (b) The share "label wrong" (IN_SOURCE + CONTRADICTED + FALSE).
    - Both are comparable to the AI pilots' 40% / 27% TRUE (v1 / v2).

**Before the pilot:** write and commit your own predictions (P1/P2), as the Hard rules require. Claude's predictions for the train exploration are in `../claimcheck-explore/PREDICTIONS-claude.md` and are not yours.
