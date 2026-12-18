"""Run one checker over the fixed train-split unit set; write scores only.

Usage: python scripts/run_claimcheck_explore.py {lettuce|hhem|minicheck|factcg} [--limit N] [--per-cell N]
Output: research/claimcheck-explore/results/<checker>.jsonl (ids, offsets and
scores; no response text). Resumable: rows already written are skipped.
"""
import argparse
import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from claimcheck.data import context_text, load_train, select_units, subtle_extra_units  # noqa: E402

OUT = Path(__file__).resolve().parent.parent / "research" / "claimcheck-explore" / "results"

ap = argparse.ArgumentParser()
ap.add_argument("checker", choices=["lettuce", "hhem", "minicheck", "factcg"])
ap.add_argument("--per-cell", type=int, default=None,
                help="sentence checkers: cap each (task, group) cell at N units, seed 0")
ap.add_argument("--subtle-extra", action="store_true",
                help="post-hoc: score QA/Summary Subtle non-implicit controls into <checker>-subtle-extra.jsonl")
ap.add_argument("--cells", default=None,
                help="after --per-cell sampling, keep only these task:group cells, comma-separated")
ap.add_argument("--limit", type=int, default=None, help="stop after N new items (timing)")
args = ap.parse_args()

responses, sources = load_train()
by_id = {r["id"]: r for r in responses}
units = select_units(responses, sources)
out_path = OUT / f"{args.checker}.jsonl"
if args.subtle_extra:
    units = subtle_extra_units(responses, sources)
    out_path = OUT / f"{args.checker}-subtle-extra.jsonl"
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
        if args.checker == "hhem":
            from claimcheck.detectors import Hhem
            det = Hhem()
        elif args.checker == "factcg":
            from claimcheck.detectors import FactCG
            det = FactCG()
        else:
            from claimcheck.detectors import MiniCheckFT5
            det = MiniCheckFT5()
        pure = [u for u in units if u["pure"]]
        if args.per_cell:
            import random
            rng = random.Random(0)
            cells = {}
            for u in pure:
                cells.setdefault((u["task"], u["group"]), []).append(u)
            pure = [u for k in sorted(cells) for u in
                    rng.sample(cells[k], min(args.per_cell, len(cells[k])))]
        if args.cells:
            keep = {tuple(c.split(":")) for c in args.cells.split(",")}
            pure = [u for u in pure if (u["task"], u["group"]) in keep]
        sents = {}
        for u in pure:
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
