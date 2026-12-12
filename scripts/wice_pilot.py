import json
import re
import string
from pathlib import Path

CLAIM_DIR = Path("data/raw/wice/data/entailment_retrieval/claim")

PRONOUNS = {"he", "she", "it", "they", "his", "her", "its", "their",
            "this", "these", "those", "it's"}


def load_supported(path):
    records = []
    with open(path, encoding="utf-8") as f:
        for line in f:
            if not line.strip():
                continue
            record = json.loads(line)
            if record["label"] == "supported":
                records.append(record)
    return records


def starts_with_pronoun(claim):
    words = claim.split()
    if not words:
        return False
    first = words[0].lower().strip(string.punctuation)
    return first in PRONOUNS


def support_union(record):
    return {i for s in record["supporting_sentences"] for i in s}


def delete_support(record):
    union = support_union(record)
    return [sent for i, sent in enumerate(record["evidence"]) if i not in union]


def candidate_facts(claim):
    facts = set()

    for num in re.findall(r"\d[\d,.]*", claim):
        facts.add(num.rstrip(".,"))

    for word in claim.split()[1:]:
        word = word.strip(string.punctuation)
        if word.endswith("'s"):
            word = word[:-2]
        if word and word[0].isupper():
            facts.add(word)

    return facts


def missing_facts(claim, remaining):
    text = " ".join(remaining)
    return [f for f in candidate_facts(claim) if f not in text]


if __name__ == "__main__":
    totals = {}
    tight_totals = {}
    for split in ["train", "dev", "test"]:
        supported = load_supported(CLAIM_DIR / f"{split}.jsonl")
        kept = [r for r in supported if not starts_with_pronoun(r["claim"])]

        for r in kept:
            remaining = delete_support(r)
            union = support_union(r)
            if len(remaining) != len(r["evidence"]) - len(union):
                print("  MISMATCH:", split, r.get("meta", r["claim"][:60]))

        survivors = [r for r in kept if missing_facts(r["claim"], delete_support(r))]
        # Tight rule: some missing fact was in the full evidence, so the deletion removed it.
        tight = [r for r in survivors
                 if any(f in " ".join(r["evidence"]) for f in missing_facts(r["claim"], delete_support(r)))]
        totals[split] = len(survivors)
        tight_totals[split] = len(tight)
        print(split, "supported:", len(supported),
              "after pronoun filter:", len(kept),
              "both-absent survivors:", len(survivors),
              "tight:", len(tight))

    print("train + test survivors:", totals["train"] + totals["test"],
          "tight:", tight_totals["train"] + tight_totals["test"])
