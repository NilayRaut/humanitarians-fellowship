# Your re-check packet: label check v2 (20 items, plus 4 redacted extras)

Claude draft, 2026-12-21. Train data only. The verdict columns are empty on purpose: they're for your calls.

## What this is, in plain words
On 12-19 two AI raters judged 120 more train `implicit_true` spans with the v2 codebook (`CODEBOOK.md`; it adds CONTRADICTED_BY_SOURCE, and truth is judged as of the source's date). No human has checked any of them. This packet is 20 picked at random:
- 7 QA, 7 Summary and 6 Data2txt.
- Seed 20261221, from `scripts/review_packet_sample.py`.

## How to do one item
1. Run the command in the table (env `hai-fellowship`, repo root). The AI verdicts are **hidden**.
2. Decide your verdict with `CODEBOOK.md` (six options). TRUE and FALSE need a URL you opened and the source's date.
3. Write your verdict, URL and note in the table.
4. Then re-run with `--reveal` and fill in "Same as AI?".

## Items
| # | Item | Task | Command | Your verdict | Reference URL | Note | Same as AI? (after --reveal) |
|---|---|---|---|---|---|---|---|
| 1 | 4 | QA | `python scripts/show_label_item.py 4 --dir label-check-v2` | | | | |
| 2 | 5 | QA | `python scripts/show_label_item.py 5 --dir label-check-v2` | | | | |
| 3 | 15 | QA | `python scripts/show_label_item.py 15 --dir label-check-v2` | | | | |
| 4 | 16 | QA | `python scripts/show_label_item.py 16 --dir label-check-v2` | | | | |
| 5 | 29 | QA | `python scripts/show_label_item.py 29 --dir label-check-v2` | | | | |
| 6 | 36 | QA | `python scripts/show_label_item.py 36 --dir label-check-v2` | | | | |
| 7 | 39 | QA | `python scripts/show_label_item.py 39 --dir label-check-v2` | | | | |
| 8 | 44 | Summary | `python scripts/show_label_item.py 44 --dir label-check-v2` | | | | |
| 9 | 49 | Summary | `python scripts/show_label_item.py 49 --dir label-check-v2` | | | | |
| 10 | 53 | Summary | `python scripts/show_label_item.py 53 --dir label-check-v2` | | | | |
| 11 | 54 | Summary | `python scripts/show_label_item.py 54 --dir label-check-v2` | | | | |
| 12 | 57 | Summary | `python scripts/show_label_item.py 57 --dir label-check-v2` | | | | |
| 13 | 73 | Summary | `python scripts/show_label_item.py 73 --dir label-check-v2` | | | | |
| 14 | 74 | Summary | `python scripts/show_label_item.py 74 --dir label-check-v2` | | | | |
| 15 | 82 | Data2txt | `python scripts/show_label_item.py 82 --dir label-check-v2` | | | | |
| 16 | 87 | Data2txt | `python scripts/show_label_item.py 87 --dir label-check-v2` | | | | |
| 17 | 90 | Data2txt | `python scripts/show_label_item.py 90 --dir label-check-v2` | | | | |
| 18 | 108 | Data2txt | `python scripts/show_label_item.py 108 --dir label-check-v2` | | | | |
| 19 | 113 | Data2txt | `python scripts/show_label_item.py 113 --dir label-check-v2` | | | | |
| 20 | 120 | Data2txt | `python scripts/show_label_item.py 120 --dir label-check-v2` | | | | |
## The 6 redacted reason fields
Six AI reason fields were blanked before commit on 12-19. Each one overlapped a 20-character piece of a test span in `scripts/check_test_leak.py`. They stay redacted, and nobody has read them. The verdicts themselves are intact.

| Item | Task | Which field is redacted | In the 20 above? |
|---|---|---|---|
| 29 | QA | rater 2 reason | yes (row 5) |
| 56 | Summary | rater 2 reason | no: optional extra, `python scripts/show_label_item.py 56 --dir label-check-v2` |
| 81 | Data2txt | rater 2 reason | no: optional extra, `python scripts/show_label_item.py 81 --dir label-check-v2` |
| 95 | Data2txt | rater 2 reason | no: optional extra, `python scripts/show_label_item.py 95 --dir label-check-v2` |
| 113 | Data2txt | rater 1 reason | yes (row 19) |
| 118 | Data2txt | rater 2 reason | no: optional extra, `python scripts/show_label_item.py 118 --dir label-check-v2` |

For these, `--reveal` shows "[redacted ...]" in place of the reason. Judge them from the span and source like the rest. The overlap was most likely a common phrase (no RAGTruth source appears in both splits), but nobody has checked that.

## When you're done
Count your matches with `resolved.tsv`, overall and by task, and commit this filled-in file.
