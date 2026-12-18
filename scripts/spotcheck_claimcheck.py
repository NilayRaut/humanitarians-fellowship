"""Print random train units with every checker's verdict, for checking by hand.

Usage: python scripts/spotcheck_claimcheck.py [N] [seed]
Train split only (same loader as the study). For each unit: task, group,
the gold span, its sentence, and what each checker said about it.
"""
import json
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from claimcheck.data import load_train, overlaps, select_units  # noqa: E402

RES = Path(__file__).resolve().parent.parent / "research" / "claimcheck-explore" / "results"
n = int(sys.argv[1]) if len(sys.argv) > 1 else 3
rng = random.Random(int(sys.argv[2]) if len(sys.argv) > 2 else 1)

responses, sources = load_train()
text = {r["id"]: r["response"] for r in responses}
units = [u for u in select_units(responses, sources) if u["pure"] and u["group"] != "clean"]
lettuce = {json.loads(l)["response_id"]: json.loads(l)["pred"] for l in open(RES / "lettuce.jsonl")}
scores = {c: {json.loads(l)["key"]: json.loads(l)["score"] for l in open(RES / f"{c}.jsonl")}
          for c in ("hhem", "minicheck", "factcg")}

for u in rng.sample(units, n):
    t, key = text[u["response_id"]], f'{u["response_id"]}:{u["sent_start"]}'
    print("=" * 70)
    print(f'response {u["response_id"]} | {u["task"]} | group={u["group"]} | {u["label_type"]}')
    print(f'GOLD SPAN [{u["start"]}:{u["end"]}]: {t[u["start"]:u["end"]]!r}')
    print(f'SENTENCE: {t[u["sent_start"]:u["sent_end"]]!r}')
    pred = lettuce.get(u["response_id"], [])
    hit = any(overlaps(s, e, u["start"], u["end"]) for s, e, _ in pred)
    print(f'LettuceDetect spans: {[t[s:e] for s, e, _ in pred]} -> span hit = {hit}')
    for c, d in scores.items():
        if key in d:
            print(f'{c:9} support = {d[key]:.3f} -> {"FLAGGED" if d[key] < 0.5 else "supported"}')
        else:
            print(f'{c:9} (not in its sample)')
