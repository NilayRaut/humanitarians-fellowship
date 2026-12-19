"""Swap-control step 1: find train QA/Summary implicit_true spans with a swappable fact.

Written rule (fixed before any pair is built or scored; see research/swap-control/PLAN.md):
1. Unit: a train Baseless span flagged implicit_true, task QA or Summary, in a
   "pure" sentence (no other labelled span touches it), as in the claim-check run.
2. Fact tokens in the span:
   - NUMBER: a digit run like 1987, 3.5, 12,000 (years included)
   - MONTH: a month name
   - ENTITY: a run of capitalised words in mid-sentence: the text before it must end in a
     letter, digit or comma (so list items after ":" / "*", headings, quoted titles and
     parenthesised acronyms don't count), and it isn't a unit word (Fahrenheit, Celsius)
3. A fact token counts only if it does NOT appear in the source prompt
   (case-insensitive substring). Facts the source states can't make a
   "true but not in the source" pair.
4. Excluded: spans that look like a unit conversion of a stated value, i.e. a
   number followed by a unit inside parentheses, e.g. "(200°C)", "(10-15°C)".
5. A span is a candidate if at least one fact token survives 3 and 4.
   The fact to swap is the first surviving token, preferring NUMBER, then MONTH,
   then ENTITY (numbers and dates are the easiest to swap cleanly).

Usage: python scripts/swap_candidates.py [--write]
--write saves research/swap-control/candidates.json (ids, offsets, fact type and
the fact's offsets in the response; no response or source text).
The test split is never loaded (load_train asserts it).
"""
import argparse
import json
import re
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from claimcheck.data import context_text, load_train, span_units  # noqa: E402

OUT = Path(__file__).resolve().parent.parent / "research" / "swap-control"

MONTHS = ("January|February|March|April|May|June|July|August|September|October|"
          "November|December")
NUMBER = re.compile(r"\d[\d,]*(?:\.\d+)?")
MONTH = re.compile(rf"\b(?:{MONTHS})\b")
ENTITY = re.compile(r"\b[A-Z][a-zA-Z'\-]+(?:\s+(?:of|the|de|and|&)?\s*[A-Z][a-zA-Z'\-]+)*")
UNITS = r"(?:°\s?[CF]|degrees|km|kilomet\w*|miles?|mi|kg|kilograms?|pounds?|lbs?|cm|inch\w*|met\w*|feet|ft|m|liters?|litres?|gallons?|ml|oz|ounces?|mph|km/h)"
CONVERSION = re.compile(rf"\([^)]*\d[^)]*{UNITS}[^)]*\)", re.I)
# Capitalised words that are not entities on their own.
STOP = {"I", "The", "A", "An", "This", "That", "These", "Those", "It", "In", "On", "At",
        "However", "Additionally", "Overall", "Also", "As", "For", "If", "But", "And"}
UNIT_WORDS = {"Fahrenheit", "Celsius", "F", "C"}


def fact_tokens(span_text, span_abs_start, sent_abs_start, response):
    """[(type, abs_start, abs_end, text)] of fact tokens in the span."""
    out = []
    for m in NUMBER.finditer(span_text):
        out.append(("NUMBER", m.start(), m.end(), m.group()))
    for m in MONTH.finditer(span_text):
        out.append(("MONTH", m.start(), m.end(), m.group()))
    for m in ENTITY.finditer(span_text):
        abs_s = span_abs_start + m.start()
        if abs_s == sent_abs_start or MONTH.fullmatch(m.group()):
            continue  # sentence-initial capital, or already a MONTH
        words = m.group().split()
        if len(words) == 1 and words[0] in STOP:
            continue
        before = response[:abs_s].rstrip()
        if not before or not (before[-1].isalnum() or before[-1] == ","):
            continue  # list item, heading, quoted title or parenthesised acronym
        if words[0] in UNIT_WORDS:
            continue
        out.append(("ENTITY", m.start(), m.end(), m.group()))
    return [(t, span_abs_start + s, span_abs_start + e, x) for t, s, e, x in out]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--write", action="store_true")
    args = ap.parse_args()
    responses, sources = load_train()
    by_id = {r["id"]: r for r in responses}
    units = [u for u in span_units(responses, sources)
             if u["group"] == "implicit" and u["task"] in ("QA", "Summary") and u["pure"]]
    counts, cands = Counter(), []
    for u in units:
        r = by_id[u["response_id"]]
        src = context_text(sources[r["source_id"]]).lower()
        span = r["response"][u["start"]:u["end"]]
        counts[(u["task"], "pure implicit spans")] += 1
        if CONVERSION.search(span):
            counts[(u["task"], "excluded: conversion")] += 1
            continue
        toks = [t for t in fact_tokens(span, u["start"], u["sent_start"], r["response"])
                if t[3].lower() not in src]
        if not toks:
            counts[(u["task"], "excluded: no fact absent from source")] += 1
            continue
        order = {"NUMBER": 0, "MONTH": 1, "ENTITY": 2}
        t = sorted(toks, key=lambda x: (order[x[0]], x[1]))[0]
        counts[(u["task"], f"candidate: {t[0]}")] += 1
        cands.append({"response_id": u["response_id"], "task": u["task"],
                      "span_start": u["start"], "span_end": u["end"],
                      "sent_start": u["sent_start"], "sent_end": u["sent_end"],
                      "source_id": r["source_id"],
                      "fact_type": t[0], "fact_start": t[1], "fact_end": t[2]})
    for k in sorted(counts):
        print(f"{k[0]:8s} {k[1]:40s} {counts[k]}")
    print("candidates:", len(cands), dict(Counter(c["task"] for c in cands)))
    if args.write:
        OUT.mkdir(parents=True, exist_ok=True)
        (OUT / "candidates.json").write_text(json.dumps(cands, indent=1))
        print("wrote", OUT / "candidates.json")


if __name__ == "__main__":
    main()
