"""Print the shape of the RAGTruth annotations (counts, label types, span offsets, examples).

Usage: python3 scripts/inspect_ragtruth.py [data/raw]
Standard library only. Data: https://github.com/ParticleMedia/RAGTruth (see research/ragtruth-notes.md).
"""
import json
import sys
from collections import Counter
from pathlib import Path


# 1. Loading: JSONL = one JSON object per line.
def load_jsonl(path):
    with open(path, encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


def source_text(src):
    """Summary sources are plain strings; QA and Data2txt sources are dicts."""
    info = src["source_info"]
    return info if isinstance(info, str) else json.dumps(info, indent=2, ensure_ascii=False)


def header(title):
    print(f"\n=== {title} ===")


raw = Path(sys.argv[1] if len(sys.argv) > 1 else "data/raw")
responses = load_jsonl(raw / "response.jsonl")
sources = load_jsonl(raw / "source_info.jsonl")

# 2. Join: index sources by source_id so each response can find its source (and task type).
by_id = {s["source_id"]: s for s in sources}
missing = [r["id"] for r in responses if r["source_id"] not in by_id]
print(f"{len(responses)} responses, {len(sources)} sources, {len(missing)} responses with no matching source")

# 3. Counts by split and task type.
header("Responses by split")
for split, n in Counter(r["split"] for r in responses).most_common():
    print(f"  {split:8} {n}")

header("Responses by task type x split")
task_split = Counter((by_id[r["source_id"]]["task_type"], r["split"]) for r in responses)
for task in sorted({t for t, _ in task_split}):
    print(f"  {task:9} train={task_split[(task, 'train')]:5}  test={task_split[(task, 'test')]:5}")

header("Responses by quality field")
for q, n in Counter(r.get("quality") for r in responses).most_common():
    print(f"  {str(q):25} {n}")

# 4. Labels: every span in every response's "labels" list.
spans = [(r, lab) for r in responses for lab in r["labels"]]
header(f"Label types ({len(spans)} spans total)")
for label_type, n in Counter(lab["label_type"] for _, lab in spans).most_common():
    print(f"  {label_type:22} {n}")

header("Per task: responses / responses with >=1 span / spans")
for task in sorted({s["task_type"] for s in sources}):
    rs = [r for r in responses if by_id[r["source_id"]]["task_type"] == task]
    print(f"  {task:9} {len(rs):5} / {sum(1 for r in rs if r['labels']):5} / {sum(len(r['labels']) for r in rs):5}")

header("Span flags (count of spans where the flag is true), by label type")
for flag in ("implicit_true", "due_to_null"):
    flagged = Counter(lab["label_type"] for _, lab in spans if lab.get(flag))
    print(f"  {flag}: {sum(flagged.values())}  {dict(flagged)}")

# 5. Offsets: which text do start/end index into? Test the response and the prompt.
header("Do start/end offsets point into the response?")
in_response = sum(1 for r, lab in spans if r["response"][lab["start"]:lab["end"]] == lab["text"])
in_prompt = sum(1 for r, lab in spans
                if by_id[r["source_id"]]["prompt"][lab["start"]:lab["end"]] == lab["text"])
print(f"  response[start:end] == text : {in_response}/{len(spans)}")
print(f"  prompt[start:end]   == text : {in_prompt}/{len(spans)}")
bad = [(r, lab) for r, lab in spans if r["response"][lab["start"]:lab["end"]] != lab["text"]]
for r, lab in bad[:3]:
    print(f"  mismatch in response {r['id']}: text={lab['text']!r} slice={r['response'][lab['start']:lab['end']]!r}")


# 6. Examples: one per label type.
def mark_spans(text, labs):
    """Wrap each span as [[n|...]] by inserting markers from the end, so earlier offsets stay valid."""
    marks = []
    for n, lab in enumerate(labs, 1):
        marks += [(lab["end"], "]]"), (lab["start"], f"[[{n}|")]
    for pos, m in sorted(marks, key=lambda x: x[0], reverse=True):
        text = text[:pos] + m + text[pos:]
    return text


header("Examples, one per label type")
print("  NOTE: each example is the response with the SHORTEST source for that label type,")
print("  picked for readability. They are not representative of the dataset.")
for label_type in sorted({lab["label_type"] for _, lab in spans}):
    candidates = [r for r in responses if any(lab["label_type"] == label_type for lab in r["labels"])]
    r = min(candidates, key=lambda r: len(source_text(by_id[r["source_id"]])))
    src = by_id[r["source_id"]]
    print(f"\n--- {label_type} | response {r['id']} | {src['task_type']} ({src['source']}) | {r['model']} | {r['split']}")
    print(f"SOURCE:\n{source_text(src)}")
    print(f"RESPONSE (spans marked [[n|...]]):\n{mark_spans(r['response'], r['labels'])}")
    print("SPANS:")
    for n, lab in enumerate(r["labels"], 1):
        flags = [f for f in ("implicit_true", "due_to_null") if lab.get(f)]
        print(f"  {n}. {lab['label_type']} [{lab['start']}:{lab['end']}] {lab['text']!r} "
              f"flags={flags or '-'} meta={lab.get('meta')!r}")
