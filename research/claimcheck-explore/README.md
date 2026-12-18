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
These change how anyone should read RAGTruth numbers for these checkers.

1. **LettuceDetect trains and scores `implicit_true` spans as hallucinations.**
   - Its RAGTruth preprocessing copies only `start`, `end` and `label_type`. It drops `implicit_true` and `due_to_null`: `lettucedetect/preprocess/preprocess_ragtruth.py`, `create_sample`, in the installed v0.2.3 (checked by Claude) and at the 2025-02-10 upload-time commit (checked by an agent, permalinks in `detector-audit.md`).
   - So the most-used open RAGTruth detector learns "true but not in source" as a hallucination, and its published scores reward that.
2. **HHEM-2.1-Open was trained on RAGTruth train, though its model card doesn't say so.**
   - Source: Tamber et al., arXiv 2505.04847v2 §2, a Vectara-coauthored paper: "While specific training details remain confidential, we note that HHEM-2.1-open was trained using the RAGTruth training set among other datasets." Claude checked this sentence in the paper's text.
   - So HHEM's RAGTruth results are in-domain, and its train-split numbers here are in-sample.
3. **LettuceDetect v1's published test scores were probably chosen on the test set.** [AI-reported, inferred; check before citing]
   - The v1 weights were uploaded on 2025-02-10.
   - At the last commit before that (`ad78c3e`), the training script used the RAGTruth **test** set as its evaluation loader and saved the epoch with the best F1 on it: `scripts/train.py` L19-24, `lettucedetect/models/trainer.py` L104-111.
   - A 10% dev split only appears on 2025-03-21. The paper says only "saving the best-performing checkpoint".
   - If this is right, the published 76.07 / 79.22 example-F1 is slightly optimistic, and v1 saw all of RAGTruth train, with no held-out slice.
4. **MiniCheck (Flan-T5-L, RoBERTa-L, DeBERTa-L) and FactCG-DeBERTa are the RAGTruth-free options** (ANLI plus synthetic data). RAGTruth appears only in their LLM-AggreFact *evaluation*. That's why MiniCheck-FT5 is the out-of-sample checker here.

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
