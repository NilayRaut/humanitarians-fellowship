"""Compare the two AI raters on the 60-span label check.

Usage: python scripts/label_check_agreement.py [--dir label-check-v2]
Reads label-check/judgements-items-*.tsv (rater 1) and rater2-items-*.tsv
(rater 2). Prints verdict counts, raw agreement, Cohen's kappa, the
disagreements, and the counts after resolving disagreements conservatively.
"""
import argparse
import csv
from collections import Counter
from pathlib import Path

ap = argparse.ArgumentParser()
ap.add_argument("--dir", default="label-check", help="folder under research/claimcheck-explore/")
D = Path(__file__).resolve().parent.parent / "research" / "claimcheck-explore" / ap.parse_args().dir
V = ["TRUE", "GENERIC", "IN_SOURCE", "FALSE", "UNVERIFIABLE"]


def read(pattern):
    rows = {}
    for f in sorted(D.glob(pattern)):
        for r in csv.DictReader(f.open(), delimiter="\t"):
            rows[int(r["item"])] = r
    return rows


r1, r2 = read("judgements-items-*.tsv"), read("rater2-items-*.tsv")
items = sorted(set(r1) & set(r2))
pairs = [(r1[i]["verdict"], r2[i]["verdict"]) for i in items]
# v2 adds CONTRADICTED_BY_SOURCE; list any verdict beyond the v1 five so v1 output is unchanged.
V = V + sorted({v for p in pairs for v in p} - set(V))
n = len(pairs)
agree = sum(a == b for a, b in pairs)
# Cohen's kappa: (observed - chance agreement) / (1 - chance agreement)
c1, c2 = Counter(a for a, _ in pairs), Counter(b for _, b in pairs)
pe = sum(c1[v] * c2[v] for v in V) / n ** 2
kappa = (agree / n - pe) / (1 - pe)
print(f"items both rated: {n}; raw agreement {agree}/{n} = {agree / n:.0%}; Cohen's kappa {kappa:.2f}")
print("disagreements (item, task, rater1, rater2):")
for i, (a, b) in zip(items, pairs):
    if a != b:
        print(f"  {i:2} {r1[i]['task']:8} {a:12} {b}")
# Resolution rule, written after rater 2's summaries for items 1-20 and 41-60 had come
# back (so the 42/50 disagreements were known) but before agreement was computed. When the raters
# differ, a span counts as TRUE only if both said TRUE; otherwise the non-TRUE
# verdict wins (conservative about confirming the label).
final = {}
for i, (a, b) in zip(items, pairs):
    final[i] = a if a == b else (b if a == "TRUE" else a)
for task in ("QA", "Summary", "Data2txt", None):
    sel = [i for i in items if task is None or r1[i]["task"] == task]
    c = Counter(final[i] for i in sel)
    print(f"{task or 'ALL':8} n={len(sel)}  " + "  ".join(f"{v} {c[v]}" for v in V))
with (D / "resolved.tsv").open("w") as f:
    f.write("item\ttask\trater1\trater2\tresolved\n")
    for i, (a, b) in zip(items, pairs):
        f.write(f"{i}\t{r1[i]['task']}\t{a}\t{b}\t{final[i]}\n")
