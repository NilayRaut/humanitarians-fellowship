"""Run one checker over the fixed train-split unit set; write scores only.

Usage: python scripts/run_claimcheck_explore.py {lettuce|hhem} [--limit N]
Output: research/claimcheck-explore/results/<checker>.jsonl (ids, offsets and
scores; no response text). Resumable: rows already written are skipped.
"""
import argparse
import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from claimcheck.data import context_text, load_train, select_units  # noqa: E402

OUT = Path(__file__).resolve().parent.parent / "research" / "claimcheck-explore" / "results"

ap = argparse.ArgumentParser()
ap.add_argument("checker", choices=["lettuce", "hhem"])
ap.add_argument("--limit", type=int, default=None, help="stop after N new items (timing)")
args = ap.parse_args()

responses, sources = load_train()
by_id = {r["id"]: r for r in responses}
units = select_units(responses, sources)
out_path = OUT / f"{args.checker}.jsonl"
done = set()
if out_path.exists():
    done = {json.loads(l)["key"] for l in out_path.open()}

t0, n = time.time(), 0
with out_path.open("a") as out:
    if args.checker == "lettuce":
        # One pass per response covers every unit in it.
        from claimcheck.detectors import Lettuce
        det = Lettuce()
        for rid in sorted({u["response_id"] for u in units}, key=int):
            if rid in done:
                continue
            r = by_id[rid]
            spans = det.spans(context_text(sources[r["source_id"]]), r["response"])
            out.write(json.dumps({"key": rid, "response_id": rid,
                                  "pred": [[s["start"], s["end"], round(s["confidence"], 4)]
                                           for s in spans]}) + "\n")
            n += 1
            if args.limit and n >= args.limit:
                break
    else:
        from claimcheck.detectors import Hhem
        det = Hhem()
        sents = {}
        for u in units:
            if u["pure"]:
                sents[f'{u["response_id"]}:{u["sent_start"]}'] = u
        for key, u in sents.items():
            if key in done:
                continue
            r = by_id[u["response_id"]]
            hyp = r["response"][u["sent_start"]:u["sent_end"]].strip()
            score = det.scores([(context_text(sources[r["source_id"]]), hyp)])[0]
            out.write(json.dumps({"key": key, "response_id": u["response_id"],
                                  "sent_start": u["sent_start"], "score": round(score, 5)}) + "\n")
            n += 1
            if args.limit and n >= args.limit:
                break
        out.flush()
print(f"{args.checker}: {n} new items in {time.time() - t0:.1f}s "
      f"({(time.time() - t0) / max(n, 1):.2f}s/item)", file=sys.stderr)
