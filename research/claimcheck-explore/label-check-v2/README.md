# Label check v2: 120 more train `implicit_true` spans (AI-judged)

Date 2026-12-19. Built by Claude Code. **AI judgements, not Nilay's audit; not reviewed by him.** Train split only; the 101 test spans are untouched.

**Fixed before any judging (commit 113f6a1):** `CODEBOOK.md` (adds CONTRADICTED_BY_SOURCE; truth as of the source's date for every task) and `sample.json` (seed 1, 40 per task, excluding the 60 v1 items; `scripts/label_check_v2_sample.py`).
**Raters:** two independent Claude research agents per task with web search; rater 2 never saw rater 1's files. Agreement and resolution: `scripts/label_check_agreement.py --dir label-check-v2` → `agreement.txt`, `resolved.tsv` (TRUE only if both raters said TRUE, as in v1).

## Result
| Resolved verdict | QA | Summary | Data2txt | All 120 (Wilson 95% CI) |
|---|---|---|---|---|
| TRUE (label right) | 10 | 16 | 6 | **32 (27%, 20–35%)** |
| IN_SOURCE | 13 | 11 | 13 | 37 (31%) |
| GENERIC | 16 | 4 | 13 | 33 |
| UNVERIFIABLE | 0 | 3 | 7 | 10 |
| FALSE | 1 | 4 | 1 | 6 (5%) |
| CONTRADICTED_BY_SOURCE | 0 | 2 | 0 | 2 |

- Raw agreement 106/120 (88%), Cohen's κ 0.84. Both raters are the same model family, so this is an upper bound on reliability.
- **Compared with v1** (60 spans, seed 0: 24 TRUE, 40%): v2 confirms fewer labels (27%) and finds more IN_SOURCE (31% vs 15%). Pooled: 56 of 180 TRUE (31%, 25–38%). The v2 codebook differs (new verdict, date rule for all tasks), so the two are not a clean replication.
- Summary remains the task where labels most often hold (16/40) and where all but two FALSE verdicts sit; Data2txt is mostly filler, paraphrase or uncheckable.

## Limitations
- AI raters only; web checks can be wrong; same model family for both raters.
- **Six reason/URL fields were redacted unread** before commit, because they overlapped a 20-character window of a test `implicit_true` span in `scripts/check_test_leak.py` (marked "[redacted ...]"). Verdicts are unchanged.
- Not a substitute for Nilay's blind test audit; this is a larger pilot of the codebook.
