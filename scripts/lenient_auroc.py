"""Lenient-rule AUROC on existing train checker scores (plan: lenient-auroc-plan.md).

No checker is re-run. Reads results/{hhem,minicheck,factcg,lettuce}.jsonl and
RAGTruth train (load_train asserts no test row). Writes results/lenient_auroc.json
and results/lenient_auroc.md.

Pairwise AUROCs (control>clean, implicit>clean, control>implicit) are mixed into
strict / L1 / L2 with natural train counts of pure sentences.
"""
import json
import sys
from collections import Counter
from pathlib import Path

import numpy as np
from sklearn.metrics import roc_auc_score

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from claimcheck.data import load_train, overlaps, select_units, sentence_bounds, span_units  # noqa: E402

RES = Path(__file__).resolve().parent.parent / "research" / "claimcheck-explore" / "results"
TASKS = ("QA", "Summary", "Data2txt")
PAIRS = {"A_ck": ("control", "clean"), "A_ik": ("implicit", "clean"), "A_ci": ("control", "implicit")}


def read(name):
    p = RES / f"{name}.jsonl"
    return [json.loads(l) for l in p.open()] if p.exists() else []


def auroc(pos, neg):
    """P(score of a random positive > score of a random negative), ties count half."""
    if not pos or not neg:
        return None
    y = np.r_[np.ones(len(pos)), np.zeros(len(neg))]
    return float(roc_auc_score(y, np.r_[pos, neg]))


def boot_ci(pos, neg, n=1000, seed=0):
    rng = np.random.default_rng(seed)
    pos, neg = np.asarray(pos), np.asarray(neg)
    vals = []
    for _ in range(n):
        p = rng.choice(pos, len(pos)); q = rng.choice(neg, len(neg))
        vals.append(auroc(list(p), list(q)))
    return [round(float(np.percentile(vals, 2.5)), 3), round(float(np.percentile(vals, 97.5)), 3)]


def natural_counts(responses, sources):
    """Pure implicit / control sentences and clean good-quality sentences, per task (before sampling)."""
    c = Counter()
    for u in span_units(responses, sources):
        if u["pure"]:
            c[(u["task"], u["group"])] += 1
    for r in responses:
        t = sources[r["source_id"]]["task_type"]
        if not r["labels"] and r.get("quality") == "good":
            c[(t, "clean")] += len(sentence_bounds(r["response"]))
    return c


def main():
    responses, sources = load_train()
    units = [u for u in select_units(responses, sources) if u["pure"]]
    nat = natural_counts(responses, sources)

    scorers = {}
    for ck in ("hhem", "minicheck", "factcg"):
        rows = {r["key"]: r["score"] for r in read(ck)}
        scorers[ck] = lambda u, rows=rows: (None if (k := f'{u["response_id"]}:{u["sent_start"]}') not in rows
                                            else 1.0 - rows[k])
    lrows = {r["response_id"]: r["pred"] for r in read("lettuce")}

    def lettuce(u):
        pred = lrows.get(u["response_id"])
        if pred is None:
            return None
        return max([c for s, e, c in pred if overlaps(s, e, u["sent_start"], u["sent_end"])], default=0.0)
    scorers["lettuce"] = lettuce

    out = {"natural_counts": {t: {g: nat[(t, g)] for g in ("implicit", "control", "clean")} for t in TASKS},
           "results": []}
    for ck, f in scorers.items():
        for t in TASKS:
            s = {g: [] for g in ("implicit", "control", "clean")}
            for u in units:
                if u["task"] == t:
                    v = f(u)
                    if v is not None:
                        s[u["group"]].append(v)
            row = {"checker": ck, "task": t, "n": {g: len(v) for g, v in s.items()}}
            for name, (p, q) in PAIRS.items():
                a = auroc(s[p], s[q])
                row[name] = None if a is None else round(a, 3)
                row[name + "_ci"] = None if a is None else boot_ci(s[p], s[q])
            ni, nc, nk = nat[(t, "implicit")], nat[(t, "control")], nat[(t, "clean")]
            w, v = ni / (ni + nc), ni / (ni + nk)
            row["w"], row["v"] = round(w, 4), round(v, 4)
            if row["A_ck"] is not None and row["A_ik"] is not None:
                row["strict"] = round(w * row["A_ik"] + (1 - w) * row["A_ck"], 3)
                row["L1"] = round(v * row["A_ci"] + (1 - v) * row["A_ck"], 3)
                row["L2"] = row["A_ck"]
            else:
                row["strict"] = row["L1"] = row["L2"] = None
            out["results"].append(row)

    (RES / "lenient_auroc.json").write_text(json.dumps(out, indent=1))
    lines = ["| checker | task | n (impl/ctrl/clean) | A(c,k) | A(i,k) | A(c,i) | w | v | strict | L1 | L2 |",
             "|---|---|---|---|---|---|---|---|---|---|---|"]
    fmt = lambda r, k: "–" if r[k] is None else f'{r[k]:.3f} [{r[k + "_ci"][0]:.2f}, {r[k + "_ci"][1]:.2f}]'
    for r in out["results"]:
        n = r["n"]
        lines.append(f'| {r["checker"]} | {r["task"]} | {n["implicit"]}/{n["control"]}/{n["clean"]} | '
                     f'{fmt(r, "A_ck")} | {fmt(r, "A_ik")} | {fmt(r, "A_ci")} | {r["w"]} | {r["v"]} | '
                     + " | ".join("–" if r[k] is None else f"{r[k]:.3f}" for k in ("strict", "L1", "L2")) + " |")
    (RES / "lenient_auroc.md").write_text("\n".join(lines) + "\n")
    print(json.dumps(out["natural_counts"]))
    print("\n".join(lines))


if __name__ == "__main__":
    main()
