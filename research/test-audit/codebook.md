# Test audit codebook

**In plain words.** For each of the 101 test spans the auditor picks one of six verdicts: is the content in the source, contradicted by it, true, false, filler, or unverifiable? Truth is judged as of the article's date, and TRUE/FALSE need a URL the auditor opened. The rules come from what the two AI pilots ran into.

**Status.** Fixed on 2026-12-23, before any test span was judged (no `judgements.local.csv` exists). Any change after the 10-span pilot is added below as a dated amendment with its reason; nothing above it is rewritten. Earlier draft: `codebook-draft.md`.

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
   - *Evidence:* 25% of v1 and 28% of v2, mostly in QA and Data2txt (v1 + v2: QA 21, Data2txt 20, Summary 7).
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

---

## Decisions (fixed 2026-12-23)

Options and the evidence for each are in `codebook-draft.md`. Rule used where options were close: keep what the v1/v2 AI pilots used, so the audit can be compared with them.

1. **Verdict set:** the six verdicts above (option a). Departs from the four in `research-plan.md` step 1: IN_SOURCE and GENERIC made up 40–58% of pilot verdicts, and CONTRADICTED_BY_SOURCE filed real cases.
2. **Which spans:** all 101 (a). The 99 Subtle Baseless spans are also reported on their own as a sensitivity line.
3. **Truth date:** the article's date (a, v2 rule). An undated source is judged as of today, and the note says "undated".
4. **Reference bar:** the three-tier list (a). The note records the tier of each URL, so a tiers 1–2-only count can be reported too.
5. **Mixed spans:** judge the main claim (a, v1/v2 rule). The other claims go in the note, and the note marks a span "mixed".
6. **Time limit per span:** provisional 5 minutes. Final value set from the 10-span pilot times and added as an amendment before the remaining 91.
7. **The 6 spans already seen:** answer the tool's "seen before?" prompt per span (b). They're audited like the rest, and results are reported with and without them.
8. **Confidence field:** kept, high / medium / low (a).
9. **Self-agreement recheck:** 30 random spans, at least 3 days after the first pass, answers hidden (a). Raw agreement and Cohen's κ via `scripts/audit_test.py --agreement`.
10. **Primary figure:** the share TRUE_NOT_IN_SOURCE with a Wilson 95% CI, overall and by task (a). Secondary: the share "label wrong" (IN_SOURCE + CONTRADICTED_BY_SOURCE + FALSE).

**Before the pilot:** the auditor's own predictions (P1/P2) are committed in `predictions.md` before any span is judged.

## Amendments

**2026-12-27, before the pilot (no test span judged).** Order of checks changed: GENERIC is now asked third, before TRUE_NOT_IN_SOURCE and FALSE. The order is IN_SOURCE, CONTRADICTED_BY_SOURCE, GENERIC, TRUE_NOT_IN_SOURCE, FALSE, UNVERIFIABLE.
- *Reason:* it saves searching for a reference when a span has no checkable fact.
- *Unchanged:* the six definitions, and the number keys in `scripts/audit_test.py` (GENERIC is still 5).
- *Comparison with the AI pilots:* their codebooks list GENERIC after TRUE and FALSE but set no explicit order for it, so a borderline GENERIC / TRUE span could be filed differently here.

**2026-12-27, before the pilot.** The "Before the pilot" line above calls the predictions the auditor's own. They were AI-assisted: see the disclosure in `predictions.md`.
