# Your re-check packet: label check v1 (20 items)

Claude draft, 2026-12-21. Train data only. The verdict columns are empty on purpose: they're for your calls.

## What this is, in plain words
On 12-18 two AI raters judged 60 train `implicit_true` spans (`CODEBOOK.md`, results in `../README.md` Part 2). Claude re-checked 6 of them (`../VERIFICATION.md` step 5), so 54 had never been looked at by anyone else. This packet is 20 of those 54, picked at random:
- 7 QA, 7 Summary and 6 Data2txt.
- Seed 20261221, from `scripts/review_packet_sample.py`.

Your job: give each one your own verdict, then compare it with the AI's.

## How to do one item (about 5 steps)
1. Run the command in the table (env `hai-fellowship`, from the repo root). It prints the span, RAGTruth's annotator note, the response and the source. The AI verdicts are **hidden**.
2. Decide your verdict with `CODEBOOK.md`: TRUE, FALSE, IN_SOURCE, GENERIC or UNVERIFIABLE. TRUE and FALSE need a URL you opened.
3. Write your verdict, URL and a short note in the table.
4. Only then re-run the same command with `--reveal` to see both AI raters.
5. Fill in "Same as AI?" (yes / no). If no, add a sentence on who you think is right.

## Items
| # | Item | Task | Command | Your verdict | Reference URL | Note | Same as AI? (after --reveal) |
|---|---|---|---|---|---|---|---|
| 1 | 3 | QA | `python scripts/show_label_item.py 3` | | | | |
| 2 | 4 | QA | `python scripts/show_label_item.py 4` | | | | |
| 3 | 5 | QA | `python scripts/show_label_item.py 5` | | | | |
| 4 | 10 | QA | `python scripts/show_label_item.py 10` | | | | |
| 5 | 11 | QA | `python scripts/show_label_item.py 11` | | | | |
| 6 | 13 | QA | `python scripts/show_label_item.py 13` | | | | |
| 7 | 20 | QA | `python scripts/show_label_item.py 20` | | | | |
| 8 | 21 | Summary | `python scripts/show_label_item.py 21` | | | | |
| 9 | 26 | Summary | `python scripts/show_label_item.py 26` | | | | |
| 10 | 27 | Summary | `python scripts/show_label_item.py 27` | | | | |
| 11 | 31 | Summary | `python scripts/show_label_item.py 31` | | | | |
| 12 | 34 | Summary | `python scripts/show_label_item.py 34` | | | | |
| 13 | 35 | Summary | `python scripts/show_label_item.py 35` | | | | |
| 14 | 39 | Summary | `python scripts/show_label_item.py 39` | | | | |
| 15 | 44 | Data2txt | `python scripts/show_label_item.py 44` | | | | |
| 16 | 45 | Data2txt | `python scripts/show_label_item.py 45` | | | | |
| 17 | 47 | Data2txt | `python scripts/show_label_item.py 47` | | | | |
| 18 | 54 | Data2txt | `python scripts/show_label_item.py 54` | | | | |
| 19 | 57 | Data2txt | `python scripts/show_label_item.py 57` | | | | |
| 20 | 60 | Data2txt | `python scripts/show_label_item.py 60` | | | | |
## When you're done
Count how often you matched the AI's resolved verdict (in `resolved.tsv`), overall and by task. That number is the human check the README says is missing ("Nothing here has been checked by a human yet"). Commit this filled-in file. It holds your verdicts and notes, and train text is fine to quote.
