"""Label check v2: draw 120 new train implicit_true Baseless spans (seed 1, 40 per task),
excluding the 60 v1 items. Writes research/claimcheck-explore/label-check-v2/sample.json
(ids and offsets only, no text). Train split only (load_train asserts it)."""
import json
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from claimcheck.data import load_train, span_units  # noqa: E402

LC = Path(__file__).resolve().parent.parent / "research" / "claimcheck-explore"
v1 = {(m["response_id"], m["start"], m["end"]) for m in json.loads((LC / "label-check" / "sample.json").read_text())}
responses, sources = load_train()
pool = [u for u in span_units(responses, sources)
        if u["group"] == "implicit" and (u["response_id"], u["start"], u["end"]) not in v1]
rng = random.Random(1)
out, item = [], 1
for task in ("QA", "Summary", "Data2txt"):
    for u in rng.sample([u for u in pool if u["task"] == task], 40):
        out.append({"item": item, "task": task, "response_id": u["response_id"],
                    "start": u["start"], "end": u["end"]})
        item += 1
(LC / "label-check-v2" / "sample.json").write_text(json.dumps(out, indent=1))
print(len(out), "items; pool", len(pool), "; v1 excluded", len(v1))
