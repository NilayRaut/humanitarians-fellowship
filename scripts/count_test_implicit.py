"""Count RAGTruth TEST-split `implicit_true` spans and responses. Prints counts only.

Usage: python3 -I scripts/count_test_implicit.py [data/raw]
Standard library only. Prints numbers and their definitions, never span text,
response text, source text or response ids: the test split is kept blind for
Nilay's hand audit (research/test-audit/).
"""
import json
import sys
from collections import Counter
from pathlib import Path

raw = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent.parent / "data" / "raw"

# Only the task type is needed from each source (no source text is kept).
task_of = {}
with open(raw / "source_info.jsonl", encoding="utf-8") as f:
    for line in f:
        s = json.loads(line)
        task_of[s["source_id"]] = s["task_type"]

# Keep only test rows, and from them only the label flags (no text).
rows = []
with open(raw / "response.jsonl", encoding="utf-8") as f:
    for line in f:
        r = json.loads(line)
        if r["split"] == "test":
            rows.append({"split": r["split"], "task": task_of[r["source_id"]],
                         "labels": [(l["label_type"], bool(l.get("implicit_true")), bool(l.get("due_to_null")))
                                    for l in r["labels"]]})
assert rows and all(r["split"] == "test" for r in rows), "non-test row got through"

tasks = sorted({r["task"] for r in rows})


def by_task(pred_rows):
    c = Counter(r["task"] for r in pred_rows)
    return "  ".join(f"{t}={c[t]}" for t in tasks)


def span_by_task(pred):
    c = Counter(r["task"] for r in rows for lab in r["labels"] if pred(lab))
    return sum(c.values()), "  ".join(f"{t}={c[t]}" for t in tasks)


print("RAGTruth TEST split: counts only (no text, no ids)")
print(f"test responses: {len(rows)}  ({by_task(rows)})")
halluc = [r for r in rows if r["labels"]]
print(f"test responses with >=1 labelled span (hallucinated): {len(halluc)}  ({by_task(halluc)})")
n, t = span_by_task(lambda lab: True)
print(f"labelled spans, all types: {n}  ({t})")

n, t = span_by_task(lambda lab: lab[1])
print(f"\nimplicit_true spans (raw flag): {n}  ({t})")
lt = Counter(lab[0] for r in rows for lab in r["labels"] if lab[1])
print("  by label type: " + "  ".join(f"{k}={v}" for k, v in sorted(lt.items())))
n, t = span_by_task(lambda lab: lab[1] and not lab[2])
print(f"implicit_true and not due_to_null (strict flag): {n}  ({t})")
n, t = span_by_task(lambda lab: lab[2])
print(f"due_to_null spans: {n}  ({t})")

only = [r for r in halluc if all(lab[1] for lab in r["labels"])]
print(f"\nhallucinated responses whose every span is implicit_true: {len(only)} of {len(halluc)}"
      f" = {100 * len(only) / len(halluc):.1f}%  ({by_task(only)})")
some = [r for r in halluc if any(lab[1] for lab in r["labels"])]
print(f"hallucinated responses with >=1 implicit_true span: {len(some)}  ({by_task(some)})")
