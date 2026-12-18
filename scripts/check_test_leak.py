"""Usage: python3 -I scripts/check_test_leak.py [repo root, default: this repo]
Search branch files (and local drafts) for any 20+ char substring of a TEST implicit_true span.
Prints only file names and counts, never text."""
import json, subprocess, sys
from pathlib import Path
repo = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent.parent
spans = []
for line in open(repo / "data/raw/response.jsonl"):
    r = json.loads(line)
    if r["split"] != "test":
        continue
    for l in r["labels"]:
        if l.get("implicit_true"):
            t = " ".join(r["response"][l["start"]:l["end"]].split()).lower()
            spans.append(t)
# all 20-char windows of each span
windows = set()
for t in spans:
    for i in range(0, max(1, len(t) - 19)):
        w = t[i:i + 20]
        if len(w) == 20:
            windows.add(w)
files = subprocess.run(["git", "-C", str(repo), "ls-files"], capture_output=True, text=True).stdout.split()
files = [f for f in files if not f.startswith("data/")]
files += [str(p.relative_to(repo)) for p in (repo / "local-drafts").rglob("*.md")]
print(f"{len(spans)} test implicit_true spans, {len(windows)} windows, {len(files)} files")
hits = 0
for f in files:
    p = repo / f
    try:
        txt = " ".join(p.read_text(errors="ignore").split()).lower()
    except Exception:
        continue
    n = sum(1 for w in windows if w in txt)
    if n:
        hits += 1
        print(f"  MATCH {f}: {n} windows")
print("files with matches:", hits)
