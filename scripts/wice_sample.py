"""Draw a fixed-seed sample of 25 WiCE survivors (train + test) for the hand check.

Usage (from the repo root): python3 scripts/wice_sample.py
Prints id, claim, missing facts and deleted support sentences for each item.
Writes each item's remaining evidence to data/wice-handcheck/<id>.txt (gitignored).
"""
import random
from pathlib import Path

from wice_pilot import (CLAIM_DIR, delete_support, load_supported,
                        missing_facts, starts_with_pronoun, support_union)

SEED = 0
N = 25
OUT_DIR = Path("data/wice-handcheck")

# Same filter chain as wice_pilot.py, train then test, in file order.
survivors = []
for split in ["train", "test"]:
    for r in load_supported(CLAIM_DIR / f"{split}.jsonl"):
        if not starts_with_pronoun(r["claim"]) and missing_facts(r["claim"], delete_support(r)):
            survivors.append(r)

sample = random.Random(SEED).sample(survivors, N)

OUT_DIR.mkdir(parents=True, exist_ok=True)
print(f"\npool: {len(survivors)} survivors (train + test), sample: {N}, seed: {SEED}")

for n, r in enumerate(sample, 1):
    rid = r["meta"]["id"]
    union = support_union(r)
    facts = sorted(missing_facts(r["claim"], delete_support(r)))

    print(f"\n=== {n}. {rid} ===")
    print("claim:", r["claim"])
    print("missing facts:", facts)
    print("deleted support:")
    for i in sorted(union):
        print(f"  [{i}] {r['evidence'][i]}")

    # Remaining evidence keeps its original indices, so a sentence can be cited by number.
    lines = [f"{rid}", f"claim: {r['claim']}", f"missing facts: {facts}", "", "remaining evidence:"]
    lines += [f"[{i}] {s}" for i, s in enumerate(r["evidence"]) if i not in union]
    (OUT_DIR / f"{rid}.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
