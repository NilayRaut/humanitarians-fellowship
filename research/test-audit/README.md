# Test audit: how to run it

Claude draft, 2026-12-21. Claude Code wrote everything in this folder (the counts script and its output, the codebook draft, this guide) and the tool `scripts/audit_test.py`. The judging is Nilay's; nothing here makes a judgement.

## In one paragraph
RAGTruth marks 101 test spans as "correct, but not in the source" (`implicit_true`). The audit checks, by hand, whether that's right for each one. `scripts/audit_test.py` shows you one span at a time and saves your answers to a local file that never gets committed. You start with a 10-span timed pilot, then do the rest, then re-judge 30 of them a few days later to measure how consistent you are with yourself. Only counts and agreement numbers get committed. No test text ever does.

## Before you start (in this order)
1. **Decide the codebook.** Read `codebook-draft.md` and make its 10 decisions. Save the result as `codebook.md`, remove the draft banner, and commit it. If the verdict list changes, edit `VERDICTS` at the top of `scripts/audit_test.py` to match.
2. **Write your predictions** (P1/P2) and commit them before the pilot. The Hard rules say predictions come before results, and Claude's predictions don't count as yours. (Update 2026-12-27: the committed predictions are AI-assisted; `predictions.md` says so.)
3. **The 6 spans you've already seen.** Nothing on disk records which ones they are. If you can recover their response ids, put one per line in `research/test-audit/seen.local.txt`; the tool then marks them "ON YOUR SEEN LIST". Either way, the tool asks "Seen this span before?" on every span.

## Step 1: the 10-span timed pilot
```bash
conda activate hai-fellowship
cd ~/Projects/humanitarians-fellowship
python scripts/audit_test.py --split test --limit 10
```
- For each span you see four things: the span, the sentence it's in, the whole response with the span in `[[...]]`, and the source the model was given.
- You answer five prompts:
  - **Verdict**: type a number 1–6 or the name.
  - **Reference URL**: blank if none.
  - **Note**: free text.
  - **Confidence**: h, m, l, or blank.
  - **Seen before?**: y or n.
- `s` skips a span (it comes back next time). `q` quits. Your answers are saved after every span.
- **Timing:** each row gets the seconds from showing the span to saving your answer.
- After the pilot, look at the times (`seconds` column in `judgements.local.csv`) and set the time limit per span (Decision 6). If the pilot shows the codebook doesn't work, change it and commit the change before going on, with the date and the reason.

## Step 2: the remaining spans
```bash
python scripts/audit_test.py --split test
```
It resumes where you stopped and skips anything already answered. Spans come in a fixed random order (seed 0), so the pilot's 10 are a random sample, not the first 10 in the file.

## Step 3: self-agreement re-check (several days later, at least 3)
```bash
python scripts/audit_test.py --split test --recheck 30
python scripts/audit_test.py --split test --agreement
```
- `--recheck 30` re-shows a random 30 of the spans you've judged, without your earlier answers.
- Re-check answers go to a separate file (`judgements-recheck.local.csv`). Your first answers are never changed.
- `--agreement` prints raw agreement, Cohen's κ (agreement corrected for chance) and the verdict counts. It prints counts only, no text.

## What gets committed, and what never does
| Committed | Never committed (gitignored: `research/test-audit/*.local.*`) |
|---|---|
| `codebook.md`, your predictions, verdict counts per task, the `--agreement` output, the time per span (median) | `judgements.local.csv`, `judgements-recheck.local.csv`, `seen.local.txt`: they quote test spans and sources |

Before any commit that touches this folder, run `python3 -I scripts/check_test_leak.py`. It checks that no committed file contains a 20-character piece of a test span.

## Practice on train first (optional)
`python scripts/audit_test.py --split train --out /tmp/practice.csv` runs the same tool on the 1,827 train spans and writes to a throwaway file.

## How the tool works (to read before trusting it)
`scripts/audit_test.py`, top to bottom:
1. **`load_items(raw, split)`**
   - Reads `data/raw/response.jsonl` and keeps only rows of the split you named. `--split` has no default, so the tool can't open test by accident.
   - Turns every label with `implicit_true` into one item, with id `response_id:start:end`.
   - Sorts the items, then shuffles them with a fixed seed. This is why the order is random but the same every run.
2. **`show_item`**
   - Prints the span, then finds its sentence with `sentence_bounds` / `sentence_containing` from `claimcheck/data.py`, the same splitter as the exploration.
   - Then prints the response with the span marked, and the source.
3. **`ask_answers`** asks the five questions. It loops until the verdict is valid, and returns `"skip"` for `s` and `None` for `q`.
4. **`run`**
   - Reads the CSV, if one exists, to find what's already done.
   - Opens the CSV in append mode and writes one row per answer, flushing after each so nothing is lost on a crash.
   - `--limit` stops it after N new answers.
5. **`recheck_items`** draws a seeded random sample from the ids already in your first-pass CSV.
6. **`agreement`** is the same Cohen's κ formula as `scripts/label_check_agreement.py`: (observed − chance) / (1 − chance).

Tests: `claimcheck/test_audit_tool.py`, 7 tests on a made-up fixture with one fake "test" row. They check that the test row is never shown, and that answers, resume, limit, skip and quit, the seen list, the re-check and κ all work.
- Run them with `python -m pytest claimcheck -q`.
- They never touch real test data.
