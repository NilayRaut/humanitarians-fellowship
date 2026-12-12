# WiCE hand check: 25 sampled survivors

Sample from `scripts/wice_sample.py` (seed 0, pool of 284 train + test survivors). Item details: `data/wice-handcheck/00-sample.txt`; remaining evidence per item: `data/wice-handcheck/<id>.txt` (both gitignored, regenerate with the script).

A pair counts only if Clean swap = yes and Leftover support = no.

Primary count uses the tight rule (pool 233; see `wice-pilot-notes.md`). Items marked "fails tight rule" are judged but left out of the main rate.

- **Clean swap:** is there a missing fact you could replace with a same-type value (date for date, name for name)? yes / no
- **Leftover support:** does the remaining evidence still support the claim (alias, paraphrase, inferable fact)? yes / no / can't tell
- **Time:** per item.

| # | id | Clean swap | Leftover support | Time | Notes |
|---|---|---|---|---|---|
| 1 | train18088 |  |  |  |  |
| 2 | train38245 |  |  |  |  |
| 3 | train38368 |  |  |  |  |
| 4 | train39117 |  |  |  |  |
| 5 | test03568 |  |  |  |  |
| 6 | test03300 |  |  |  | fails tight rule |
| 7 | train19474 |  |  |  |  |
| 8 | train01613 |  |  |  |  |
| 9 | test00238 |  |  |  |  |
| 10 | train01389 |  |  |  | fails tight rule |
| 11 | train07766 |  |  |  |  |
| 12 | test00057 |  |  |  |  |
| 13 | train21522 |  |  |  |  |
| 14 | train10603 |  |  |  | fails tight rule |
| 15 | train18862 |  |  |  |  |
| 16 | train18794 |  |  |  |  |
| 17 | test02269 |  |  |  |  |
| 18 | train11072 |  |  |  |  |
| 19 | train24139 |  |  |  |  |
| 20 | train26357 |  |  |  |  |
| 21 | train48371 |  |  |  |  |
| 22 | train00609 |  |  |  | fails tight rule |
| 23 | test03215 |  |  |  |  |
| 24 | train37533 |  |  |  |  |
| 25 | train22650 |  |  |  |  |
