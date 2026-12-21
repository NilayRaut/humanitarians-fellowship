"""Hand-audit RAGTruth `implicit_true` spans one at a time in the terminal.

Usage (from the repo root, env hai-fellowship):
  python scripts/audit_test.py --split test --limit 10     # timed pilot: 10 spans
  python scripts/audit_test.py --split test                # carry on (resumes)
  python scripts/audit_test.py --split test --recheck 30   # self-agreement re-check
  python scripts/audit_test.py --split test --agreement    # first pass vs re-check
  python scripts/audit_test.py --split train --out /tmp/x.csv   # practice on train

For each span it shows the span, its sentence, the whole response with the
span marked [[...]], and the source the generator saw. You enter a verdict,
a reference URL, a note, an optional confidence and whether you'd seen the
span before. Each answer is appended to a local CSV with the seconds taken,
so quitting (q) and restarting resumes where you stopped.

Nothing here judges anything: there are no AI verdicts for test spans, and
the tool never pre-fills an answer. Output files end in .local.csv and are
gitignored, because they quote test content. Commit counts and agreement only.
"""
import argparse
import csv
import json
import random
import sys
import time
from collections import Counter
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from claimcheck.data import sentence_bounds, sentence_containing  # noqa: E402

AUDIT = ROOT / "research" / "test-audit"
# Edit this list if the final codebook changes the verdict set (codebook-draft.md, Decision 1).
VERDICTS = ["IN_SOURCE", "CONTRADICTED_BY_SOURCE", "TRUE_NOT_IN_SOURCE", "FALSE", "GENERIC", "UNVERIFIABLE"]
FIELDS = ["item_id", "task", "verdict", "reference_url", "note", "confidence", "seen_before",
          "seconds", "judged_at"]


def load_items(raw, split, seed=0):
    """Every implicit_true span in one split, in a fixed seeded order (so the first 10 are a random pilot)."""
    sources = {}
    with open(Path(raw) / "source_info.jsonl", encoding="utf-8") as f:
        for line in f:
            s = json.loads(line)
            sources[s["source_id"]] = s
    items = []
    with open(Path(raw) / "response.jsonl", encoding="utf-8") as f:
        for line in f:
            r = json.loads(line)
            if r["split"] != split:
                continue
            assert r["split"] == split
            src = sources[r["source_id"]]
            for lab in r["labels"]:
                if lab.get("implicit_true"):
                    items.append({"item_id": f'{r["id"]}:{lab["start"]}:{lab["end"]}', "response_id": r["id"],
                                  "task": src["task_type"], "response": r["response"],
                                  "start": lab["start"], "end": lab["end"], "source": src["prompt"]})
    items.sort(key=lambda it: it["item_id"])
    random.Random(seed).shuffle(items)
    return items


def read_seen(path):
    """Lines of response ids or item ids (id:start:end); '#' starts a comment."""
    if not path or not Path(path).exists():
        return set()
    return {ln.split("#")[0].strip() for ln in open(path) if ln.split("#")[0].strip()}


def read_rows(path):
    if not Path(path).exists():
        return {}
    with open(path, newline="", encoding="utf-8") as f:
        return {row["item_id"]: row for row in csv.DictReader(f)}


def show_item(item, n, total, seen, show):
    text, s, e = item["response"], item["start"], item["end"]
    bounds = sentence_bounds(text)
    sent = sentence_containing(bounds, s) or (s, e)
    flag = "   ** ON YOUR SEEN LIST **" if item["item_id"] in seen or item["response_id"] in seen else ""
    show(f"\n{'=' * 70}\nITEM {n}/{total} | {item['task']} | {item['item_id']}{flag}")
    show(f"SPAN: {text[s:e]!r}")
    show(f"SENTENCE: {text[sent[0]:sent[1]]!r}")
    show("\n--- RESPONSE (span marked [[...]]) ---\n" + text[:s] + "[[" + text[s:e] + "]]" + text[e:])
    show("\n--- SOURCE (what the generator saw) ---\n" + item["source"])


def ask_answers(ask):
    """Return a dict of answers, 'skip', or None to quit."""
    menu = "  ".join(f"{i}={v}" for i, v in enumerate(VERDICTS, 1))
    while True:
        v = ask(f"\nVerdict [{menu}  s=skip  q=quit]: ").strip()
        if v.lower() == "q":
            return None
        if v.lower() == "s":
            return "skip"
        if v.isdigit() and 1 <= int(v) <= len(VERDICTS):
            verdict = VERDICTS[int(v) - 1]
            break
        if v.upper() in VERDICTS:
            verdict = v.upper()
            break
    url = ask("Reference URL (blank if none): ").strip()
    note = ask("Note: ").strip()
    conf = ask("Confidence [h/m/l, blank to skip]: ").strip().lower()[:1]
    seen = ask("Seen this span before? [y/N]: ").strip().lower().startswith("y")
    return {"verdict": verdict, "reference_url": url, "note": note,
            "confidence": {"h": "high", "m": "medium", "l": "low"}.get(conf, ""), "seen_before": "yes" if seen else "no"}


def run(items, out, ask=input, show=print, clock=time.monotonic, seen=frozenset(), limit=None):
    """Show each not-yet-judged item and append the answers to `out`. Returns how many were saved."""
    done = read_rows(out)
    todo = [it for it in items if it["item_id"] not in done]
    show(f"{len(done)} already judged in {out}; {len(todo)} to go.")
    new_file = not Path(out).exists()
    saved = 0
    with open(out, "a", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS)
        if new_file:
            w.writeheader()
        for it in todo:
            if limit is not None and saved >= limit:
                break
            show_item(it, len(done) + saved + 1, len(items), seen, show)
            t0 = clock()
            a = ask_answers(ask)
            if a is None:
                break
            if a == "skip":
                continue
            w.writerow({"item_id": it["item_id"], "task": it["task"], **a,
                        "seconds": round(clock() - t0), "judged_at": datetime.now().isoformat(timespec="seconds")})
            f.flush()
            saved += 1
    show(f"Saved {saved} this session.")
    return saved


def recheck_items(items, first_out, n, seed):
    """A random n of the already-judged items. Earlier answers are never shown."""
    judged = sorted(read_rows(first_out))
    pick = set(random.Random(seed).sample(judged, min(n, len(judged))))
    return [it for it in items if it["item_id"] in pick]


def agreement(first_out, recheck_out, show=print):
    """Raw agreement and Cohen's kappa between first-pass and re-check verdicts. Counts only."""
    a, b = read_rows(first_out), read_rows(recheck_out)
    ids = sorted(set(a) & set(b))
    pairs = [(a[i]["verdict"], b[i]["verdict"]) for i in ids]
    n = len(pairs)
    if not n:
        show("No items in both files.")
        return None
    agree = sum(x == y for x, y in pairs)
    c1, c2 = Counter(x for x, _ in pairs), Counter(y for _, y in pairs)
    pe = sum(c1[v] * c2[v] for v in set(c1) | set(c2)) / n ** 2
    kappa = (agree / n - pe) / (1 - pe) if pe < 1 else 1.0
    show(f"items in both: {n}; raw agreement {agree}/{n} = {agree / n:.0%}; Cohen's kappa {kappa:.2f}")
    show("first-pass verdicts: " + "  ".join(f"{k}={v}" for k, v in sorted(c1.items())))
    show("re-check verdicts:   " + "  ".join(f"{k}={v}" for k, v in sorted(c2.items())))
    return agree, n, kappa


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--split", required=True, choices=["train", "test"])
    p.add_argument("--raw", default=ROOT / "data" / "raw")
    p.add_argument("--out", default=AUDIT / "judgements.local.csv")
    p.add_argument("--recheck-out", default=AUDIT / "judgements-recheck.local.csv")
    p.add_argument("--seen", default=AUDIT / "seen.local.txt")
    p.add_argument("--seed", type=int, default=0, help="item order and re-check sample")
    p.add_argument("--limit", type=int, help="stop after this many new answers (pilot: 10)")
    p.add_argument("--recheck", type=int, metavar="N", help="re-show N random judged items, answers hidden")
    p.add_argument("--agreement", action="store_true", help="print first pass vs re-check agreement")
    args = p.parse_args()
    if args.agreement:
        agreement(args.out, args.recheck_out)
        return
    items = load_items(args.raw, args.split, args.seed)
    seen = read_seen(args.seen)
    if args.recheck:
        items = recheck_items(items, args.out, args.recheck, args.seed)
        run(items, args.recheck_out, seen=seen, limit=args.limit)
    else:
        run(items, args.out, seen=seen, limit=args.limit)


if __name__ == "__main__":
    main()
