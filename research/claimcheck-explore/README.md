# Claim-check exploration: how checkers treat "true but not in the source" (RAGTruth train)

Date: 2026-12-18. Status: **exploratory, train split only, AI-assisted** (see Authorship). Nothing here touches the 101 test `implicit_true` spans kept back for the hand audit.

## Plain English
<!-- PLAIN-ENGLISH -->

## What's in this folder
| File | What it is |
|---|---|
| `PREDICTIONS-claude.md` | Claude's dated predictions plus one amendment. Both were committed before the relevant checker ran. They are not Nilay's P1/P2. |
| `results/tables.md`, `results/summary.json`, `results/auroc.json` | Every rate, contrast and CI (from `scripts/analyze_claimcheck_explore.py`) |
| `results/{lettuce,hhem,minicheck}.jsonl` | Raw checker outputs: ids, offsets and scores only, no text |
| `figures/*.png` | Charts (from `scripts/plot_claimcheck_explore.py`) |
| `label-check/` | The AI-judged check of 60 train `implicit_true` labels: codebook, sample, both raters, agreement, resolved verdicts |
| `detector-audit.md` | What each checker was trained on, with code and model-card citations [AI-reported] |
| `close-read-gomezgarcia-verigray.md` | Methods of the two closest papers [AI-reported] |
| `prior-work-search.md` | Literature and tool search, 23 papers and 16 tools [AI-reported] |

Code: `claimcheck/` (loader, checker wrappers, tests), `scripts/run_claimcheck_explore.py`, `scripts/analyze_claimcheck_explore.py`, `scripts/plot_claimcheck_explore.py`, `scripts/label_check_agreement.py`, `app/demo.py`.

## The question
RAGTruth labels some hallucination spans `implicit_true`: "correct, but not in the source". Three things are unknown:
1. Do checkers flag those spans like other unsupported content, or let them through?
2. Does that depend on whether the checker was trained on RAGTruth, where these spans count as hallucinations?
3. Are the labels right: is the content actually true, and actually absent from the source?

## What was already known (details in `prior-work-search.md` and `close-read-gomezgarcia-verigray.md`)
- **LLM judges on summarisation mostly miss true-but-unsupported content.**
  - Qi et al. 2025 (Findings of ACL, arXiv 2503.01670): GPT-4o caught 40.5% of factual hallucinations vs 94.9% of non-factual ones.
  - Peisakhovsky et al. 2025 (arXiv 2509.22582): "Extrinsic Correct" is the most common miss for all four frontier LLMs tested.
  - VeriGray (arXiv 2510.21118): Out-Dependent sentences are "mainly misclassified as faithful".
- **Gómez García 2026 is the one RAGTruth-specific study** (Zenodo 21693377, a preprint, not peer-reviewed).
  - It quantifies the subclass and shows that excluding it caps span recall at 90.5%.
  - It tests one RAGTruth-trained detector on the test split, at the response level (26/47 vs 14/30, p = 0.491).
  - It does not check whether the labels are true, and it tests no detector that wasn't trained on RAGTruth.
- **Still open before this work:**
  - Per-detector behaviour on these spans for checkers *not* trained on RAGTruth, at the span or sentence level, for QA and data-to-text.
  - Any check of whether the `implicit_true` labels are correct.

## Part 1: what the checkers do
<!-- PART1 -->

## Part 2: are the `implicit_true` labels right? (AI-judged, 60 train spans)
<!-- PART2 -->

## Part 3: findings from reading the checkers' code and cards
<!-- PART3 -->

## Demo
`python app/demo.py` opens a local page (http://127.0.0.1:7860). Paste a source and an answer:
- LettuceDetect highlights the spans it thinks are unsupported.
- HHEM gives each sentence a support score.

The built-in examples are made up, and each contains a "true but not in the source" sentence. In testing, the first example also showed **LettuceDetect missing a plain contradiction** (8 p.m. → 10 p.m.) that HHEM caught. Both flagged a correct °C → °F conversion of a value the source states, which is exactly the grey zone this work is about.

## Limitations
<!-- LIMITATIONS -->

## Reproduce
```bash
conda create -n hai-fellowship python=3.11 && conda activate hai-fellowship
pip install --index-url https://download.pytorch.org/whl/cpu torch
pip install -r requirements-claimcheck.txt
pip install --no-deps "minicheck @ git+https://github.com/Liyan06/MiniCheck.git@main"
# RAGTruth: response.jsonl + source_info.jsonl from github.com/ParticleMedia/RAGTruth into data/raw/
python -m pytest claimcheck -q
CC_THREADS=4 python scripts/run_claimcheck_explore.py lettuce
CC_THREADS=4 python scripts/run_claimcheck_explore.py hhem
CC_THREADS=6 python scripts/run_claimcheck_explore.py minicheck --per-cell 150
python scripts/analyze_claimcheck_explore.py && python scripts/plot_claimcheck_explore.py
python scripts/label_check_agreement.py
```
CPU only. On an 8-core Ryzen 7 7735HS with the three running side by side, LettuceDetect took about 1.5 s per response, HHEM about 1.5 s per sentence, and MiniCheck about 5–7 s per sentence.

## Authorship
- **Built by Claude Code** on 2026-12-18. That covers the code, analysis, predictions, figures, this README, the demo, and the research agents' notes and label judgements.
- **Not reviewed by Nilay yet.** Nothing here counts as a checked result until he reviews it.
- **Tags.** [AI-reported] = written by a research agent from sources; checked against the source only where it says so.
