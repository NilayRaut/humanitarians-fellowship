"""Show one label-check item (train only) next to both raters' verdicts.

Usage: python scripts/show_label_item.py ITEM_NUMBER   (1-60)
Prints the gold span, the annotator note, both raters' verdicts with their
reference URL and reason, and the source/response for you to read.
"""
import csv
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LC = ROOT / "research" / "claimcheck-explore" / "label-check"
item = int(sys.argv[1])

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
    for f in sorted(LC.glob(pattern)):
        for row in csv.DictReader(f.open(), delimiter="\t"):
            if int(row["item"]) == item:
                print(f'{label}: {row["verdict"]} ({row["confidence"]}) {row["reference_url"]}\n  {row["reason"]}')
print("\n--- RESPONSE ---\n" + resp["response"])
print("\n--- SOURCE (what the generator saw) ---\n" + src["prompt"])
