"""Turn checker outputs into the rates and contrasts fixed in PREDICTIONS-claude.md.

Usage: python scripts/analyze_claimcheck_explore.py
Reads research/claimcheck-explore/results/{lettuce,hhem,minicheck}.jsonl (either may be
partial or missing) and writes results/summary.json + results/tables.md.

Metrics
- lettuce span hit: a predicted span overlaps the gold span by >= 1 char
- lettuce sentence flag: a predicted span overlaps the (pure) sentence
- hhem / minicheck sentence flag: support score < 0.5
Contrast: implicit minus control within task; 95% CI from a bootstrap that
resamples sources (6 responses share a source, so rows aren't independent).
"""
import json
import random
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from claimcheck.data import load_train, overlaps, select_units, subtle_extra_units  # noqa: E402

RES = Path(__file__).resolve().parent.parent / "research" / "claimcheck-explore" / "results"
TASKS = ("QA", "Summary", "Data2txt")
B = 2000


def read_jsonl(path):
    return [json.loads(l) for l in path.open()] if path.exists() else []


def rate(rows):
    return sum(rows) / len(rows) if rows else float("nan")


def boot_diff(a, b, seed=0):
    """a, b: {source_id: [0/1 outcomes]}. 95% CI of mean(a) - mean(b), sources resampled."""
    rng = random.Random(seed)
    sa, sb = list(a), list(b)
    diffs = []
    for _ in range(B):
        xa = [v for s in rng.choices(sa, k=len(sa)) for v in a[s]]
        xb = [v for s in rng.choices(sb, k=len(sb)) for v in b[s]]
        diffs.append(rate(xa) - rate(xb))
    diffs.sort()
    return diffs[int(0.025 * B)], diffs[int(0.975 * B)]


def boot_rate(a, seed=0):
    rng = random.Random(seed)
    sa = list(a)
    vals = sorted(rate([v for s in rng.choices(sa, k=len(sa)) for v in a[s]]) for _ in range(B))
    return vals[int(0.025 * B)], vals[int(0.975 * B)]


def auroc(pos, neg):
    """Mann-Whitney AUROC: share of (pos, neg) pairs where pos > neg (ties count half)."""
    allv = sorted([(v, 1) for v in pos] + [(v, 0) for v in neg])
    rank_sum, i = 0.0, 0
    while i < len(allv):
        j = i
        while j < len(allv) and allv[j][0] == allv[i][0]:
            j += 1
        avg_rank = (i + j + 1) / 2  # ranks are 1-based; ties share the average rank
        rank_sum += avg_rank * sum(lab for _, lab in allv[i:j])
        i = j
    return (rank_sum - len(pos) * (len(pos) + 1) / 2) / (len(pos) * len(neg))


def outcomes(units, checker_rows, metric):
    """Return {(task, group): {source_id: [outcome, ...]}} for one metric."""
    out = defaultdict(lambda: defaultdict(list))
    for u in units:
        y = metric(u, checker_rows)
        if y is not None:
            out[(u["task"], u["group"])][u["source_id"]].append(y)
    return out


def lettuce_span_hit(u, rows):
    pred = rows.get(u["response_id"])
    if pred is None or u["group"] == "clean":
        return None
    return int(any(overlaps(s, e, u["start"], u["end"]) for s, e, _ in pred))


def lettuce_sent_flag(u, rows):
    pred = rows.get(u["response_id"])
    if pred is None or not u["pure"]:
        return None
    return int(any(overlaps(s, e, u["sent_start"], u["sent_end"]) for s, e, _ in pred))


def score_flag(u, rows):
    score = rows.get(f'{u["response_id"]}:{u["sent_start"]}')
    if score is None or not u["pure"]:
        return None
    return int(score < 0.5)


def summarise(name, table, subset=None):
    rows = []
    for task in TASKS:
        cells = {g: table.get((task, g), {}) for g in ("implicit", "control", "clean")}
        if subset:
            cells = subset(task, cells)
            if cells is None:
                continue
        row = {"metric": name, "task": task}
        for g, d in cells.items():
            flat = [v for vs in d.values() for v in vs]
            if flat:
                row[g] = {"n": len(flat), "sources": len(d), "rate": rate(flat),
                          "ci": boot_rate(d)}
        if cells["implicit"] and cells["control"]:
            flat_i = [v for vs in cells["implicit"].values() for v in vs]
            flat_c = [v for vs in cells["control"].values() for v in vs]
            row["diff"] = rate(flat_i) - rate(flat_c)
            row["diff_ci"] = boot_diff(cells["implicit"], cells["control"])
        rows.append(row)
    return rows


def fmt(cell):
    if not cell:
        return "–"
    lo, hi = cell["ci"]
    return f'{100 * cell["rate"]:.1f}% [{100 * lo:.0f}–{100 * hi:.0f}] (n={cell["n"]})'


def main():
    responses, sources = load_train()
    src_of = {r["id"]: r["source_id"] for r in responses}
    units = select_units(responses, sources)
    for u in units:
        u["source_id"] = src_of[u["response_id"]]

    # Sensitivity: the simple splitter makes short fragments (list markers, "a.m."),
    # mostly in the clean QA baseline. Mark them so the clean rate can be re-read
    # without them.
    text_of = {r["id"]: r["response"] for r in responses}
    for u in units:
        u["fragment"] = len(text_of[u["response_id"]][u["sent_start"]:u["sent_end"]].split()) < 4

    lettuce = {r["response_id"]: r["pred"] for r in read_jsonl(RES / "lettuce.jsonl")}
    hhem = {r["key"]: r["score"] for r in read_jsonl(RES / "hhem.jsonl")}
    minicheck = {r["key"]: r["score"] for r in read_jsonl(RES / "minicheck.jsonl")}
    factcg = {r["key"]: r["score"] for r in read_jsonl(RES / "factcg.jsonl")}  # amendment 2

    all_rows = []
    if lettuce:
        all_rows += summarise("lettuce_span_hit", outcomes(units, lettuce, lettuce_span_hit))
        all_rows += summarise("lettuce_sentence_flag", outcomes(units, lettuce, lettuce_sent_flag))
    if hhem:
        all_rows += summarise("hhem_sentence_flag", outcomes(units, hhem, score_flag))
    if minicheck:
        all_rows += summarise("minicheck_sentence_flag", outcomes(units, minicheck, score_flag))
    if factcg:
        all_rows += summarise("factcg_sentence_flag", outcomes(units, factcg, score_flag))

    # Sensitivity: drop fragment sentences everywhere (mainly changes the clean baseline).
    nofrag = [u for u in units if not u["fragment"]]
    if lettuce:
        all_rows += summarise("lettuce_sentence_flag|no_fragments",
                              outcomes(nofrag, lettuce, lettuce_sent_flag))
    if hhem:
        all_rows += summarise("hhem_sentence_flag|no_fragments", outcomes(nofrag, hhem, score_flag))
    if minicheck:
        all_rows += summarise("minicheck_sentence_flag|no_fragments",
                              outcomes(nofrag, minicheck, score_flag))

    # Secondary 1: Data2txt Subtle Baseless only (same label type on both sides).
    subtle = [u for u in units if u["group"] == "clean" or
              (u["task"] == "Data2txt" and u["label_type"] == "Subtle Baseless Info")]
    only_d2t = lambda task, cells: cells if task == "Data2txt" else None  # noqa: E731
    if lettuce:
        all_rows += summarise("lettuce_span_hit|d2t_subtle",
                              outcomes(subtle, lettuce, lettuce_span_hit), only_d2t)
    if hhem:
        all_rows += summarise("hhem_sentence_flag|d2t_subtle",
                              outcomes(subtle, hhem, score_flag), only_d2t)
    if minicheck:
        all_rows += summarise("minicheck_sentence_flag|d2t_subtle",
                              outcomes(subtle, minicheck, score_flag), only_d2t)

    # Secondary 2: span length bins (chars), implicit vs control per task.
    bins = [(0, 30), (30, 60), (60, 10_000)]
    for lo, hi in bins:
        sub = [u for u in units if u["group"] != "clean" and lo <= u["span_chars"] < hi]
        tag = f"len{lo}-{hi}"
        if lettuce:
            all_rows += summarise(f"lettuce_span_hit|{tag}", outcomes(sub, lettuce, lettuce_span_hit))
        if hhem:
            all_rows += summarise(f"hhem_sentence_flag|{tag}", outcomes(sub, hhem, score_flag))
        if minicheck:
            all_rows += summarise(f"minicheck_sentence_flag|{tag}",
                                  outcomes(sub, minicheck, score_flag))

    # Secondary 4 (post-hoc, added after the main results): Subtle Baseless only in
    # QA and Summary. Implicit = Subtle implicit spans from the main run; control =
    # every Subtle non-implicit span in QA/Summary (scored into *-subtle-extra.jsonl).
    extra = subtle_extra_units(responses, sources)
    for u in extra:
        u["source_id"] = src_of[u["response_id"]]
        u["fragment"] = False
    subtle_qs = [u for u in units if u["task"] in ("QA", "Summary") and
                 u["label_type"] == "Subtle Baseless Info" and u["group"] == "implicit"] + extra
    only_qs = lambda task, cells: cells if task in ("QA", "Summary") else None  # noqa: E731
    lx = {**lettuce, **{r["response_id"]: r["pred"]
                        for r in read_jsonl(RES / "lettuce-subtle-extra.jsonl")}}
    hx = {**hhem, **{r["key"]: r["score"] for r in read_jsonl(RES / "hhem-subtle-extra.jsonl")}}
    mx = {**minicheck, **{r["key"]: r["score"]
                          for r in read_jsonl(RES / "minicheck-subtle-extra.jsonl")}}
    if lettuce:
        all_rows += summarise("lettuce_span_hit|subtle_only_posthoc",
                              outcomes(subtle_qs, lx, lettuce_span_hit), only_qs)
    if hhem:
        all_rows += summarise("hhem_sentence_flag|subtle_only_posthoc",
                              outcomes(subtle_qs, hx, score_flag), only_qs)
    if minicheck:
        all_rows += summarise("minicheck_sentence_flag|subtle_only_posthoc",
                              outcomes(subtle_qs, mx, score_flag), only_qs)

    # Secondary 3 (added after PREDICTIONS-claude.md, so exploratory): threshold-free
    # AUROC = P(a random implicit sentence gets a HIGHER support score than a random
    # control sentence). 0.5 = no difference; >0.5 = implicit looks more supported.
    auroc_rows = []
    for name, scores in (("hhem", hhem), ("minicheck", minicheck), ("factcg", factcg)):
        for task in TASKS:
            got = {g: [scores[k] for k in sorted({f'{u["response_id"]}:{u["sent_start"]}'
                                           for u in units if u["pure"] and u["task"] == task
                                           and u["group"] == g}) if k in scores]
                   for g in ("implicit", "control", "clean")}
            if got["implicit"] and got["control"]:
                auroc_rows.append({"checker": name, "task": task,
                                   "auroc_implicit_vs_control": auroc(got["implicit"], got["control"]),
                                   "mean_support": {g: sum(v) / len(v) for g, v in got.items() if v}})
    (RES / "auroc.json").write_text(json.dumps(auroc_rows, indent=1))

    # Secondary 5 (added after review): P-E needs the SAME sentences for every checker.
    # Restrict to MiniCheck's 1,341 keys, then bootstrap (resampling sources) the
    # difference of gaps: (MiniCheck gap) - (other checker gap). Negative gaps mean
    # implicit flagged less, so a MORE negative MiniCheck gap gives a negative difference.
    def flags_for(u, checker):
        key = f'{u["response_id"]}:{u["sent_start"]}'
        if checker == "lettuce":
            pred = lettuce.get(u["response_id"])
            return None if pred is None else int(any(
                overlaps(s0, e0, u["sent_start"], u["sent_end"]) for s0, e0, _ in pred))
        sc = (hhem if checker == "hhem" else minicheck).get(key)
        return None if sc is None else int(sc < 0.5)

    pe_rows = []
    if minicheck and hhem and lettuce:
        seen, shared = set(), []
        for u in units:
            key = f'{u["response_id"]}:{u["sent_start"]}'
            if u["pure"] and key in minicheck and key not in seen and u["group"] != "clean":
                seen.add(key)
                shared.append(u)
        for task in TASKS:
            by_src = defaultdict(list)
            for u in shared:
                if u["task"] == task:
                    by_src[u["source_id"]].append(
                        (u["group"], {c: flags_for(u, c) for c in ("minicheck", "hhem", "lettuce")}))

            def gap(rows, c):
                i = [f[c] for g, f in rows if g == "implicit"]
                k = [f[c] for g, f in rows if g == "control"]
                return rate(i) - rate(k)

            flat = [x for v in by_src.values() for x in v]
            row = {"task": task, "n": len(flat),
                   "gap": {c: gap(flat, c) for c in ("minicheck", "hhem", "lettuce")}}
            rng, srcs = random.Random(0), list(by_src)
            for other in ("hhem", "lettuce"):
                diffs = []
                for _ in range(B):
                    sample = [x for s0 in rng.choices(srcs, k=len(srcs)) for x in by_src[s0]]
                    diffs.append(gap(sample, "minicheck") - gap(sample, other))
                diffs.sort()
                row[f"minicheck_minus_{other}"] = {
                    "diff": row["gap"]["minicheck"] - row["gap"][other],
                    "ci": [diffs[int(0.025 * B)], diffs[int(0.975 * B)]]}
            pe_rows.append(row)
        (RES / "pe_same_units.json").write_text(json.dumps(pe_rows, indent=1))
        for r in pe_rows:
            print(f'P-E same units {r["task"]} n={r["n"]} gaps ' +
                  " ".join(f'{c}={100 * v:+.1f}' for c, v in r["gap"].items()) + " | " +
                  " ".join(f'MC-{o}={100 * r[f"minicheck_minus_{o}"]["diff"]:+.1f} '
                           f'[{100 * r[f"minicheck_minus_{o}"]["ci"][0]:+.0f},'
                           f'{100 * r[f"minicheck_minus_{o}"]["ci"][1]:+.0f}]'
                           for o in ("hhem", "lettuce")), file=sys.stderr)

    (RES / "summary.json").write_text(json.dumps(all_rows, indent=1))
    lines = ["| metric | task | implicit | control | clean | implicit − control [95% CI] |",
             "|---|---|---|---|---|---|"]
    for r in all_rows:
        d = (f'{100 * r["diff"]:+.1f} [{100 * r["diff_ci"][0]:+.0f}, {100 * r["diff_ci"][1]:+.0f}]'
             if "diff" in r else "–")
        lines.append(f'| {r["metric"]} | {r["task"]} | {fmt(r.get("implicit"))} | '
                     f'{fmt(r.get("control"))} | {fmt(r.get("clean"))} | {d} |')
    (RES / "tables.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
