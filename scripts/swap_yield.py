"""Swap-control step 3 result: apply the pre-registered usable-pair rule and count the yield.

Reads research/swap-control/candidates.json and the agent judgements in
research/swap-control/judgements/{builder,verify}.jsonl (candidate numbers are
1-based positions in candidates.json). Usable = A TRUE with URL, B produced a
swap, C1 FALSE_CONFIRMED, C2 NEITHER (PLAN.md). Writes yield.tsv, pairs.jsonl
(usable pairs: ids, offsets, the original fact token and its swap) and
figures/yield.png. Train split only (load_train asserts it).
"""
import json
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from claimcheck.data import load_train  # noqa: E402

DIR = Path(__file__).resolve().parent.parent / "research" / "swap-control"
GATE = 60


def main():
    cands = json.loads((DIR / "candidates.json").read_text())
    b = {r["candidate"]: r for r in map(json.loads, (DIR / "judgements" / "builder.jsonl").open())}
    v = {r["item"]: r for r in map(json.loads, (DIR / "judgements" / "verify.jsonl").open())}
    responses, _ = load_train()
    text = {r["id"]: r["response"] for r in responses}
    rows, pairs = [], []
    for k, c in enumerate(cands, 1):
        br, vr = b[k], v.get(k, {})
        usable = (br["verdict_A"] == "TRUE" and br["ref_url"] and br["swap_status"] == "SWAP"
                  and vr.get("c1") == "FALSE_CONFIRMED" and vr.get("c2") == "NEITHER")
        stage = ("A:" + br["verdict_A"] if br["verdict_A"] != "TRUE" else
                 "B:NO_SWAP" if br["swap_status"] != "SWAP" else
                 "C:" + vr.get("c1", "?") + "/" + vr.get("c2", "?") if not usable else "usable")
        rows.append((k, c["task"], c["fact_type"], br["verdict_A"], br["swap_status"],
                     vr.get("c1", ""), vr.get("c2", ""), int(bool(usable)), stage))
        if usable:
            pairs.append({"pair": k, "response_id": c["response_id"], "source_id": c["source_id"],
                          "task": c["task"], "fact_type": c["fact_type"],
                          "span_start": c["span_start"], "span_end": c["span_end"],
                          "sent_start": c["sent_start"], "sent_end": c["sent_end"],
                          "fact_start": c["fact_start"], "fact_end": c["fact_end"],
                          "orig_fact": text[c["response_id"]][c["fact_start"]:c["fact_end"]],
                          "swap": br["swap"], "ref_url": br["ref_url"],
                          "c1_url": vr.get("c1_url", "")})
    with (DIR / "yield.tsv").open("w") as f:
        f.write("candidate\ttask\tfact_type\tverdict_A\tswap_status\tc1\tc2\tusable\tstage\n")
        for r in rows:
            f.write("\t".join(map(str, r)) + "\n")
    (DIR / "pairs.jsonl").write_text("".join(json.dumps(p) + "\n" for p in pairs))

    n = len(cands)
    true_ = sum(r[3] == "TRUE" for r in rows)
    swap = sum(r[4] == "SWAP" for r in rows)
    use = len(pairs)
    print("candidates", n, "| A TRUE", true_, "| B swap", swap, "| usable", use, "| gate", GATE,
          "->", "PASS" if use >= GATE else "STOP")
    print("A verdicts", dict(Counter(r[3] for r in rows)))
    for t in ("QA", "Summary"):
        sub = [r for r in rows if r[1] == t]
        print(t, "candidates", len(sub), "A TRUE", sum(r[3] == "TRUE" for r in sub),
              "usable", sum(r[7] for r in sub), "| A", dict(Counter(r[3] for r in sub)))
    print("usable by fact type", dict(Counter(p["fact_type"] for p in pairs)))

    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    (DIR / "figures").mkdir(exist_ok=True)
    labels = ["Candidates\n(rule)", "Original TRUE\n(pass A)", "Swap written\n(pass B)",
              "Swap confirmed\n(pass C)"]
    vals = [n, true_, swap, use]
    fig, ax = plt.subplots(figsize=(7, 3.6))
    ax.bar(labels, vals)
    ax.axhline(GATE, linestyle="--", color="grey")
    ax.text(3.45, GATE + 1.5, f"gate: {GATE} usable pairs", ha="right", color="grey")
    for i, val in enumerate(vals):
        ax.text(i, val + 1, str(val), ha="center")
    ax.set_ylabel("RAGTruth train spans")
    ax.set_title("Swap-control yield (QA + Summary implicit_true spans)")
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(DIR / "figures" / "yield.png", dpi=150)


if __name__ == "__main__":
    main()
