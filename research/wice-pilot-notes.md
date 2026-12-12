# WiCE pilot: notes

Pilot: take WiCE claims labeled `supported`, delete the evidence sentences that support them, and use the result as claims whose support has been removed. Counts below come from `scripts/wice_pilot.py` run on 2026-12-12.

## Source and license

- **Release:** https://github.com/ryokamoi/wice
- **Pinned commit:** `ddeb6c183665e2a20c5f03c5aa07f03888b9870f` (2023-12-14). Cloned into `data/raw/wice/` (gitignored).
- **License (`LICENSE.md`, Dataset section):** built from Wikipedia articles and web pages archived by Common Crawl. Most Wikipedia text is CC-BY-SA; users are also bound by the Common Crawl terms of use.
- **Files used:** `data/entailment_retrieval/claim/{train,dev,test}.jsonl`, one claim per line.

## Counts (2026-12-12)

| Split | Lines | `supported` | After pronoun filter |
|---|---|---|---|
| train | 1,260 | 460 | 337 |
| dev | 349 | 115 | 89 |
| test | 358 | 111 | 83 |

- Label counts were cross-checked with `grep` on the raw files: train 460 / 633 / 167 (supported / partially_supported / not_supported), dev 115 / 191 / 43, test 111 / 215 / 32. Each split sums to its line count.
- Checked on the kept claims (all splits): none has an empty `supporting_sentences`, no support index is out of range, and every claim loses at least one evidence sentence when its support is deleted.

## Hand-check sample (2026-12-12)

- `scripts/wice_sample.py`: pool = train + test survivors (supported, pronoun filter, at least one `missing_facts`), train then test in file order. 284 records. `random.Random(0).sample(pool, 25)`.
- Run with Python 3.12.12. Two runs, and runs with different `PYTHONHASHSEED` values, gave the same 25 ids. Python guarantees a stable seeded `random()` across versions, not `sample()`'s algorithm, so the ids are recorded here and in `wice-handcheck.md`.
- Ids, in sample order: train18088, train38245, train38368, train39117, test03568, test03300, train19474, train01613, test00238, train01389, train07766, test00057, train21522, train10603, train18862, train18794, test02269, train11072, train24139, train26357, train48371, train00609, test03215, train37533, train22650.
- **Fixed parameters:** seed 0, pool 284, N = 25. Changing any of these, or either rule below, changes the sample.
- **Pronoun rule:** drop a claim if its first word, lowercased and stripped of punctuation, is one of: he, she, it, they, his, her, its, their, this, these, those, it's.
- **Fact rule:** candidate facts are (a) every number matched by `\d[\d,.]*`, with trailing `.` or `,` removed, and (b) every word after the first that starts with a capital letter, stripped of punctuation and a trailing `'s`. A fact is missing if it is not a substring of the remaining evidence joined with spaces. A claim survives if at least one fact is missing.
- **Judging rule (entity swap):** the fact rule works word by word, so a multi-word name shows up as separate words (test00057: Cornelius, Diego, Granby, San, Zoo; train39117: Broomloan, Firm, Old, Stand). For "clean swap?", swap the whole entity ("San Diego Zoo" becomes another zoo), not one word of it. Applies to all 25 items.
- The pool still includes the survivors whose missing facts never appeared in the full evidence (51 of 284: `missing_facts` checks only the remaining evidence, not whether the fact was in the page before deletion). If `missing_facts` changes, redraw from the new pool and use its size as the multiplier.
- **Primary rule: tight (decided 2026-12-12, before any judgements).** A claim counts only if at least one of its missing facts appears in the full evidence before deletion, so the deletion actually removed it. Tight pool: **233** of 284. The main estimate is (clean rate on the tight items) × 233, compared against the 200 bar; 284 is reported as the loose upper bound. Sampled items that fail the tight rule: test03300, train01389, train10603, train00609. They are still judged, but the main rate uses the other 21: a random sample of the 284 cut down to the tight items is still a random sample of the 233. `wice_pilot.py` prints the tight count per split (train 186, dev 60, test 47; train + test 233): it keeps survivors where some missing fact is a substring of the full evidence joined with spaces.

## Limitations

1. **Pronoun filter checks only the first word.** A claim like "In 2010, he moved to Paris" passes the filter. The kept counts are an upper bound on claims that stand alone without context.
2. **`"it's"` matches only a straight apostrophe.** A curly `it’s` would not be filtered. No kept claim starts with one, so this did not affect the counts above.
3. **The MISMATCH check is weak.** `support_union` returns a set, so `len(remaining) == len(evidence) - len(union)` holds whenever every index is in range. A clean run shows only that no support index is out of range, not that the deletion is correct.
