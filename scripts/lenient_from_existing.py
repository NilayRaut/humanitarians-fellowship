"""Lenient-rule scoping: what the existing claim-check result files already say.

No new checker runs. Reads research/claimcheck-explore/results/{lettuce,hhem,minicheck,factcg}.jsonl
and RAGTruth train (load_train asserts no test row). Writes
research/claimcheck-explore/results/lenient_existing.json.

L1 (lenient, relabel): implicit_true Baseless spans count as Supported.
  - A train response whose every label is implicit_true becomes clean.
  - A checker flag on an implicit_true span/sentence turns from a hit into a false alarm.
"""
import json
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from claimcheck.data import load_train, select_units  # noqa: E402

RES = Path(__file__).resolve().parent.parent / "research" / "claimcheck-explore" / "results"


def main():
    responses, sources = load_train()
    task = {r["id"]: sources[r["source_id"]]["task_type"] for r in responses}
    out = {"response_level_train": {}, "lettuce_on_flipping_responses": {}, "sentence_flag_rates": {}}

    # 1. Which train responses change label under L1.
    c = Counter()
    flip = set()
    for r in responses:
        t = task[r["id"]]
        c[(t, "responses")] += 1
        if r["labels"]:
            c[(t, "hallucinated_strict")] += 1
            if all(l.get("implicit_true") for l in r["labels"]):
                c[(t, "clean_under_L1")] += 1
                flip.add(r["id"])
    for t in ("QA", "Summary", "Data2txt"):
        out["response_level_train"][t] = {k: c[(t, k)] for k in
                                          ("responses", "hallucinated_strict", "clean_under_L1")}

    # 2. LettuceDetect already scored every response that holds an implicit span, so it
    #    covers all flipping responses: how many would it still call hallucinated?
    pred = {json.loads(l)["response_id"]: json.loads(l)["pred"] for l in (RES / "lettuce.jsonl").open()}
    for t in ("QA", "Summary", "Data2txt"):
        ids = [i for i in flip if task[i] == t]
        scored = [i for i in ids if i in pred]
        flagged = sum(1 for i in scored if pred[i])
        out["lettuce_on_flipping_responses"][t] = {
            "flipping": len(ids), "scored": len(scored), "flagged_any_span": flagged,
            "flagged_pct": round(100 * flagged / max(len(scored), 1), 1)}

    # 3. Sentence flag rates by group (same units as the claim-check analysis). Under L1
    #    the implicit rate is a false-alarm rate, next to the clean-sentence rate.
    units = select_units(responses, sources)
    group = {}
    for u in units:
        if u["pure"]:
            group[f'{u["response_id"]}:{u["sent_start"]}'] = (u["task"], u["group"])
    for ck in ("hhem", "minicheck", "factcg"):
        k = Counter()
        for l in (RES / f"{ck}.jsonl").open():
            row = json.loads(l)
            if row["key"] not in group:
                continue
            t, g = group[row["key"]]
            k[(t, g, "n")] += 1
            k[(t, g, "flag")] += row["score"] < 0.5
        out["sentence_flag_rates"][ck] = {
            t: {g: {"n": k[(t, g, "n")],
                    "flag_pct": round(100 * k[(t, g, "flag")] / k[(t, g, "n")], 1) if k[(t, g, "n")] else None}
                for g in ("implicit", "control", "clean")}
            for t in ("QA", "Summary", "Data2txt")}
    (RES / "lenient_existing.json").write_text(json.dumps(out, indent=1))
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
