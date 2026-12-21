"""Pick the label-check items for Nilay's re-check packets (train only). Prints item numbers only.

Usage: python3 scripts/review_packet_sample.py
- v1: 20 of the 54 items nobody has re-checked (the 60 minus the 6 Claude re-judged in
  VERIFICATION.md step 5: 2, 9, 18, 24, 25, 29).
- v2: 20 of the 120.
Both take 7 QA, 7 Summary, 6 Data2txt at random with seed 20261221 (Data2txt gets one fewer
because both AI pilots found it mostly filler). Sorted within each task.
"""
import json
import random
from pathlib import Path

LC = Path(__file__).resolve().parent.parent / "research" / "claimcheck-explore"
SEED = 20261221
PER_TASK = {"QA": 7, "Summary": 7, "Data2txt": 6}
ALREADY_RECHECKED_V1 = {2, 9, 18, 24, 25, 29}


def pick(sample_file, exclude=()):
    sample = json.loads(sample_file.read_text())
    rng = random.Random(SEED)
    out = {}
    for task, n in PER_TASK.items():
        pool = sorted(m["item"] for m in sample if m["task"] == task and m["item"] not in exclude)
        out[task] = sorted(rng.sample(pool, n))
    return out


for name, f, ex in (("v1", LC / "label-check" / "sample.json", ALREADY_RECHECKED_V1),
                    ("v2", LC / "label-check-v2" / "sample.json", ())):
    for task, items in pick(f, ex).items():
        print(name, task, " ".join(map(str, items)))
