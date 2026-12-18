"""Figures for research/claimcheck-explore (static PNGs, light mode).

Usage: python scripts/plot_claimcheck_explore.py
Reads results/summary.json (from analyze_claimcheck_explore.py) and the
label-check TSVs; writes figures/*.png.
"""
import csv
import json
from collections import Counter
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent / "research" / "claimcheck-explore"
FIG = ROOT / "figures"
TASKS = ("QA", "Summary", "Data2txt")
# Default validated categorical slots 1-5 (dataviz reference palette, light).
SLOT = ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac"]
TEXT, TEXT2, GRID = "#191919", "#666666", "#e6e6e6"
GROUPS = [("implicit", "implicit_true spans"), ("control", "other Baseless spans"),
          ("clean", "clean sentences")]
CHECKERS = [("minicheck_sentence_flag", "MiniCheck-FT5\n(not trained on RAGTruth)"),
            ("factcg_sentence_flag", "FactCG-DeBERTa\n(not trained on RAGTruth; QA/Summary only)"),
            ("hhem_sentence_flag", "HHEM-2.1-Open\n(trained on RAGTruth)"),
            ("lettuce_sentence_flag", "LettuceDetect\n(trained on RAGTruth)")]


def style(ax):
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    for s in ("left", "bottom"):
        ax.spines[s].set_color(GRID)
    ax.tick_params(colors=TEXT2, length=0)
    ax.yaxis.grid(True, color=GRID, linewidth=0.8)
    ax.set_axisbelow(True)


def flag_rates():
    rows = json.loads((ROOT / "results" / "summary.json").read_text())
    by = {(r["metric"], r["task"]): r for r in rows}
    present = [(m, t) for m, t in CHECKERS if any((m, k) in by for k in TASKS)]
    fig, axes = plt.subplots(1, len(present), figsize=(4.2 * len(present), 4.2),
                             sharey=True, squeeze=False)
    w = 0.26
    for ax, (metric, title) in zip(axes[0], present):
        style(ax)
        for gi, (g, label) in enumerate(GROUPS):
            xs, ys, lo, hi = [], [], [], []
            for ti, task in enumerate(TASKS):
                cell = by.get((metric, task), {}).get(g)
                if not cell:
                    continue
                xs.append(ti + (gi - 1) * w)
                ys.append(100 * cell["rate"])
                lo.append(100 * (cell["rate"] - cell["ci"][0]))
                hi.append(100 * (cell["ci"][1] - cell["rate"]))
            ax.bar(xs, ys, width=w - 0.03, color=SLOT[gi], label=label, zorder=2)
            ax.errorbar(xs, ys, yerr=[lo, hi], fmt="none", ecolor=TEXT2, elinewidth=1,
                        capsize=0, zorder=3)
        ax.set_xticks(range(len(TASKS)), TASKS, color=TEXT)
        ax.set_title(title, color=TEXT, fontsize=10)
        ax.set_ylim(0, 100)
    axes[0][0].set_ylabel("% of sentences flagged as unsupported", color=TEXT)
    handles, labels = axes[0][0].get_legend_handles_labels()
    fig.legend(handles, labels, frameon=False, loc="lower center", ncol=3, fontsize=9,
               labelcolor=TEXT)
    fig.suptitle("How often each checker flags the sentence (RAGTruth train; whiskers = 95% CI;"
                 " LettuceDetect's clean rate is ~0%)", color=TEXT, fontsize=11)
    fig.tight_layout(rect=(0, 0.07, 1, 1))
    fig.savefig(FIG / "flag-rates.png", dpi=160)


def span_hits():
    rows = json.loads((ROOT / "results" / "summary.json").read_text())
    by = {(r["metric"], r["task"]): r for r in rows}
    if not any(("lettuce_span_hit", t) in by for t in TASKS):
        return
    fig, ax = plt.subplots(figsize=(5.5, 4))
    style(ax)
    w = 0.36
    for gi, (g, label) in enumerate(GROUPS[:2]):
        xs, ys, lo, hi = [], [], [], []
        for ti, task in enumerate(TASKS):
            cell = by.get(("lettuce_span_hit", task), {}).get(g)
            if cell:
                xs.append(ti + (gi - 0.5) * w)
                ys.append(100 * cell["rate"])
                lo.append(100 * (cell["rate"] - cell["ci"][0]))
                hi.append(100 * (cell["ci"][1] - cell["rate"]))
        ax.bar(xs, ys, width=w - 0.03, color=SLOT[gi], label=label, zorder=2)
        ax.errorbar(xs, ys, yerr=[lo, hi], fmt="none", ecolor=TEXT2, elinewidth=1, zorder=3)
    ax.set_xticks(range(len(TASKS)), TASKS, color=TEXT)
    ax.set_ylim(0, 100)
    ax.set_ylabel("% of gold spans overlapped by a predicted span", color=TEXT)
    ax.set_title("LettuceDetect span hits (in-sample: it was trained on these labels)",
                 color=TEXT, fontsize=10)
    ax.legend(frameon=False, fontsize=8, labelcolor=TEXT)
    fig.tight_layout()
    fig.savefig(FIG / "lettuce-span-hits.png", dpi=160)


def label_check():
    verdicts = ["TRUE", "GENERIC", "IN_SOURCE", "FALSE", "UNVERIFIABLE"]
    counts = {t: Counter() for t in TASKS}
    # Resolved verdicts of the two AI raters (scripts/label_check_agreement.py).
    for r in csv.DictReader((ROOT / "label-check" / "resolved.tsv").open(), delimiter="\t"):
        counts[r["task"]][r["resolved"]] += 1
    fig, ax = plt.subplots(figsize=(7, 3))
    left = [0] * len(TASKS)
    for vi, v in enumerate(verdicts):
        vals = [counts[t][v] for t in TASKS]
        ax.barh(TASKS, vals, left=left, color=SLOT[vi], label=v, edgecolor="white", linewidth=2)
        for i, x in enumerate(vals):
            if x >= 1:
                ax.text(left[i] + x / 2, i, str(x), ha="center", va="center", color=TEXT, fontsize=8)
        left = [a + b for a, b in zip(left, vals)]
    ax.invert_yaxis()
    for s in ("top", "right", "bottom"):
        ax.spines[s].set_visible(False)
    ax.spines["left"].set_color(GRID)
    ax.tick_params(colors=TEXT, length=0)
    ax.set_xticks([])
    ax.set_title("Is RAGTruth's 'true but not in source' label right? "
                 "(20 train spans per task, 2 AI raters)", color=TEXT, fontsize=10)
    ax.legend(frameon=False, ncol=5, fontsize=8, loc="upper center",
              bbox_to_anchor=(0.5, -0.02), labelcolor=TEXT)
    fig.tight_layout()
    fig.savefig(FIG / "label-check.png", dpi=160)


if __name__ == "__main__":
    FIG.mkdir(exist_ok=True)
    flag_rates()
    span_hits()
    label_check()
    print("wrote", sorted(p.name for p in FIG.glob("*.png")))
