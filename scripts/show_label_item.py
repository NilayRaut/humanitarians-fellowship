"""Show one label-check item (train only); the AI raters' verdicts stay hidden unless --reveal.

Usage: python scripts/show_label_item.py ITEM_NUMBER [--dir label-check-v2] [--reveal]
  ITEM_NUMBER   1-60 for label-check (v1), 1-120 for label-check-v2
  --reveal      also print both raters' verdicts, reference URLs and reasons.
                Use it only after you've written down your own call.
Prints the gold span, the annotator note, and the source/response for you to read.
"""
import argparse
import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ap = argparse.ArgumentParser()
ap.add_argument("item", type=int)
ap.add_argument("--dir", default="label-check", choices=["label-check", "label-check-v2"])
ap.add_argument("--reveal", action="store_true")
args = ap.parse_args()
LC = ROOT / "research" / "claimcheck-explore" / args.dir
item = args.item

meta = {m["item"]: m for m in json.loads((LC / "sample.json").read_text())}[item]
resp = next(r for r in map(json.loads, open(ROOT / "data/raw/response.jsonl"))
            if r["id"] == meta["response_id"])
assert resp["split"] == "train"  # the label check only uses train spans
src = next(s for s in map(json.loads, open(ROOT / "data/raw/source_info.jsonl"))
           if s["source_id"] == resp["source_id"])
note = next(l["meta"] for l in resp["labels"]
            if l["start"] == meta["start"] and l["end"] == meta["end"])

print(f'ITEM {item} | {meta["task"]} | response {meta["response_id"]}')
print(f'GOLD SPAN: {resp["response"][meta["start"]:meta["end"]]!r}')
print(f'ANNOTATOR NOTE: {note!r}')
for label, pattern in (("RATER 1", "judgements-items-*.tsv"), ("RATER 2", "rater2-items-*.tsv")):
    if not args.reveal:
        print(f"{label}: hidden (write your own call first, then rerun with --reveal)")
        continue
    for f in sorted(LC.glob(pattern)):
        for row in csv.DictReader(f.open(), delimiter="\t"):
            if int(row["item"]) == item:
                print(f'{label}: {row["verdict"]} ({row["confidence"]}) {row["reference_url"]}\n  {row["reason"]}')
print("\n--- RESPONSE ---\n" + resp["response"])
print("\n--- SOURCE (what the generator saw) ---\n" + src["prompt"])
