"""Checker flags on the 180 label-pilot spans, by AI pilot verdict (plan: flag-by-verdict-plan.md).

Train split only (load_train asserts no test row). Existing checker outputs only.
Writes research/claimcheck-explore/results/flag_by_verdict.{json,md}.
"""
import csv
import json
import sys
from collections import defaultdict
from math import sqrt
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from claimcheck.data import load_train, overlaps, span_units  # noqa: E402

CE = Path(__file__).resolve().parent.parent / "research" / "claimcheck-explore"
RES = CE / "results"
GROUP = {"TRUE": "TRUE", "IN_SOURCE": "IN_SOURCE", "GENERIC": "GENERIC", "UNVERIFIABLE": "UNVERIFIABLE",
         "FALSE": "FALSE/CONTRA", "CONTRADICTED_BY_SOURCE": "FALSE/CONTRA"}
ORDER = ["TRUE", "IN_SOURCE", "GENERIC", "UNVERIFIABLE", "FALSE/CONTRA"]


def wilson(k, n, z=1.96):
    if n == 0:
        return None
    p = k / n
    d = 1 + z * z / n
    c = p + z * z / (2 * n)
    h = z * sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return [round(100 * (c - h) / d, 1), round(100 * (c + h) / d, 1)]


def pilot_items():
    items = []
    for folder in ("label-check", "label-check-v2"):
        sample = {s["item"]: s for s in json.loads((CE / folder / "sample.json").read_text())}
        with open(CE / folder / "resolved.tsv") as f:
            for row in csv.DictReader(f, delimiter="\t"):
                s = sample[int(row["item"])]
                items.append({**s, "pilot": folder, "verdict": GROUP[row["resolved"]]})
    return items


def main():
    responses, sources = load_train()
    units = {(u["response_id"], u["start"], u["end"]): u for u in span_units(responses, sources)}
    sent = {ck: {r["key"]: r["score"] for r in map(json.loads, (RES / f"{ck}.jsonl").open())}
            for ck in ("hhem", "minicheck", "factcg")}
    lettuce = {r["response_id"]: r["pred"] for r in map(json.loads, (RES / "lettuce.jsonl").open())}

    cells = defaultdict(lambda: [0, 0])  # (checker, task|ALL, verdict) -> [flagged, n]
    matched = 0
    for it in pilot_items():
        u = units.get((it["response_id"], it["start"], it["end"]))
        if u is None:
            continue
        matched += 1
        flags = {}
        pred = lettuce.get(it["response_id"])
        if pred is not None:
            flags["lettuce_span_hit"] = int(any(overlaps(s, e, u["start"], u["end"]) for s, e, _ in pred))
        if u["pure"]:
            key = f'{u["response_id"]}:{u["sent_start"]}'
            for ck, rows in sent.items():
                if key in rows:
                    flags[ck] = int(rows[key] < 0.5)
        for ck, y in flags.items():
            for t in (it["task"], "ALL"):
                c = cells[(ck, t, it["verdict"])]
                c[0] += y
                c[1] += 1

    out = {"pilot_spans": 180, "matched_to_units": matched, "cells": []}
    lines = [f"Pilot spans matched to train units: {matched} of 180", "",
             "| checker | task | " + " | ".join(ORDER) + " |", "|---|---|" + "---|" * len(ORDER)]
    for ck in ("lettuce_span_hit", "hhem", "minicheck", "factcg"):
        for t in ("ALL", "QA", "Summary", "Data2txt"):
            row = []
            for v in ORDER:
                k, n = cells[(ck, t, v)]
                out["cells"].append({"checker": ck, "task": t, "verdict": v, "flagged": k, "n": n,
                                     "pct": round(100 * k / n, 1) if n else None, "wilson": wilson(k, n)})
                row.append(f"{100 * k / n:.0f}% ({k}/{n})" if n else "–")
            lines.append(f"| {ck} | {t} | " + " | ".join(row) + " |")
    (RES / "flag_by_verdict.json").write_text(json.dumps(out, indent=1))
    (RES / "flag_by_verdict.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
