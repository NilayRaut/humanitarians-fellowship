"""Load RAGTruth's TRAIN split and build the units the exploration scores.

The test split is never loaded: it holds the 101 implicit_true spans kept back
for the hand audit. `load_train` drops test rows as it reads them and asserts
that none got through.

Units:
- span unit: one labelled Baseless span in a train response (gold span offsets)
- sentence unit: the response sentence that contains a span, or a sentence from
  a clean response (labels == []) as the false-alarm baseline
"""
import json
import random
import re
from pathlib import Path

RAW = Path(__file__).resolve().parent.parent / "data" / "raw"
BASELESS = {"Subtle Baseless Info", "Evident Baseless Info"}


def load_train(raw=RAW):
    """Return (train responses, sources by id). Test rows are dropped on read."""
    responses = []
    with open(Path(raw) / "response.jsonl", encoding="utf-8") as f:
        for line in f:
            r = json.loads(line)
            if r["split"] == "train":
                responses.append(r)
    assert all(r["split"] == "train" for r in responses), "test row leaked"
    sources = {}
    with open(Path(raw) / "source_info.jsonl", encoding="utf-8") as f:
        for line in f:
            s = json.loads(line)
            sources[s["source_id"]] = s
    return responses, sources


def sentence_bounds(text):
    """Split text into sentences; return [(start, end)] char offsets.

    Rule: a sentence ends at . ! or ? followed by whitespace, or at a newline.
    Simple on purpose: the same rule is applied to every group, so its errors
    are shared rather than biasing one group.
    """
    bounds, start = [], 0
    for m in re.finditer(r"(?<=[.!?])\s+|\n+", text):
        if text[start:m.start()].strip():
            bounds.append((start, m.start()))
        start = m.end()
    if text[start:].strip():
        bounds.append((start, len(text)))
    return bounds


def sentence_containing(bounds, pos):
    for s, e in bounds:
        if s <= pos < e:
            return s, e
    return None


def overlaps(a_start, a_end, b_start, b_end):
    return a_start < b_end and b_start < a_end


def span_units(responses, sources):
    """One unit per Baseless span. group = 'implicit' or 'control'."""
    units = []
    for r in responses:
        task = sources[r["source_id"]]["task_type"]
        bounds = sentence_bounds(r["response"])
        for i, lab in enumerate(r["labels"]):
            if lab["label_type"] not in BASELESS:
                continue
            sent = sentence_containing(bounds, lab["start"])
            # A sentence is "pure" if no OTHER labelled span touches it, so a
            # sentence-level score can be read as a verdict on this span alone.
            pure = sent is not None and lab["end"] <= sent[1] and not any(
                overlaps(o["start"], o["end"], *sent)
                for j, o in enumerate(r["labels"]) if j != i
            )
            units.append({
                "response_id": r["id"],
                "task": task,
                "label_type": lab["label_type"],
                "group": "implicit" if lab.get("implicit_true") else "control",
                "start": lab["start"],
                "end": lab["end"],
                "span_chars": lab["end"] - lab["start"],
                "sent_start": sent[0] if sent else None,
                "sent_end": sent[1] if sent else None,
                "pure": pure,
            })
    return units


def clean_sentence_units(responses, sources, per_task, seed=0):
    """Sample `per_task` sentences per task from clean, good-quality responses."""
    rng = random.Random(seed)
    units = []
    for task in ("QA", "Summary", "Data2txt"):
        pool = [r for r in responses
                if sources[r["source_id"]]["task_type"] == task
                and not r["labels"] and r.get("quality") == "good"]
        for r in rng.sample(pool, per_task):
            s, e = rng.choice(sentence_bounds(r["response"]))
            units.append({"response_id": r["id"], "task": task,
                          "label_type": None, "group": "clean",
                          "start": None, "end": None, "span_chars": None,
                          "sent_start": s, "sent_end": e, "pure": True})
    return units


def context_text(source):
    """The text the generator saw: RAGTruth's own prompt (source included)."""
    return source["prompt"]


def select_units(responses, sources, seed=0):
    """The fixed unit set from PREDICTIONS-claude.md.

    - every implicit Baseless span
    - 500 control Baseless spans per task (seed 0), plus every Data2txt
      Subtle Baseless control (the label-type-matched contrast)
    - 300 clean sentences per task (seed 0)
    """
    spans = span_units(responses, sources)
    rng = random.Random(seed)
    chosen = [u for u in spans if u["group"] == "implicit"]
    for task in ("QA", "Summary", "Data2txt"):
        pool = [u for u in spans if u["group"] == "control" and u["task"] == task]
        picked = rng.sample(pool, min(500, len(pool)))
        if task == "Data2txt":
            ids = {id(u) for u in picked}
            picked += [u for u in pool if u["label_type"] == "Subtle Baseless Info"
                       and id(u) not in ids]
        chosen += picked
    return chosen + clean_sentence_units(responses, sources, per_task=300, seed=seed)


def subtle_extra_units(responses, sources):
    """Post-hoc (added after the main results): every Subtle Baseless span NOT flagged
    implicit_true in QA and Summary. These are the only label-type-matched controls
    there (84 spans in train), so the subtlety confound can be looked at directly."""
    return [u for u in span_units(responses, sources)
            if u["task"] in ("QA", "Summary") and u["group"] == "control"
            and u["label_type"] == "Subtle Baseless Info"]
