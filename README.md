# Humanitarians AI Fellowship: when do hallucination checkers let true-but-unsupported content through?

Research by Nilay R. (AI Research Engineer, Humanitarians AI) on source-grounded hallucination checks for LLM/RAG systems. The required output is a research paper (`paper/`).

## The question
RAGTruth labels some hallucinations `implicit_true`: content that isn't in the source but that annotators judged **correct**. Do hallucination checkers flag these like other unsupported content, does that depend on whether a checker was trained on RAGTruth, and are the labels themselves right?

## Headline finding so far (exploratory, RAGTruth train split only)
- **Two checkers not trained on RAGTruth flag `implicit_true` sentences less often** than other unsupported sentences in QA and summaries:
  - MiniCheck-FT5: −16.7 and −19.0 points;
  - FactCG: −10.0 and −17.4 points.
- **RAGTruth can't say whether that's because the content is true or because it's subtle.**
- **An AI-judged check of 60 labels** confirmed "true and not in the source" for only 40% of them.
- **Status.**
  - Built by Claude Code.
  - Nilay ran 5 of 7 verification checks (`research/claimcheck-explore/VERIFICATION.md`). The rest is reported, not yet verified.
  - The 101 test-split `implicit_true` spans are kept back, untouched, for a blind hand audit.

## Where the results are
| What | Where |
|---|---|
| Full write-up, tables, figures, label check | [`research/claimcheck-explore/README.md`](research/claimcheck-explore/README.md) |
| Who checked what | [`research/claimcheck-explore/VERIFICATION.md`](research/claimcheck-explore/VERIFICATION.md) |
| Research question and its history | [`research/question.md`](research/question.md) |
| Weekly reports, hours, decks | fellows folder `fellows/nilay-r/` on [PR #485](https://github.com/nikbearbrown/humanitarians-youtube/pull/485) |

## Run the demo
```bash
conda create -n hai-fellowship python=3.11 && conda activate hai-fellowship
pip install --index-url https://download.pytorch.org/whl/cpu torch
pip install -r requirements-claimcheck.txt
python app/demo.py   # opens http://127.0.0.1:7860
```
- **What it shows.** Paste a source and an answer. LettuceDetect highlights unsupported spans, and HHEM gives each sentence a support score.
- **No dataset needed.** The demo runs on CPU. Reproducing the results also needs RAGTruth in `data/raw/`; the steps are at the end of the write-up.

## Layout
- `claimcheck/`: train-only loader, checker wrappers, tests.
- `scripts/`: runs, analysis, figures, checks (`check_test_leak.py`).
- `app/`: the demo.
- `research/`: notes and results.
- `paper/`: drafts.
- `tools/hours.py`: local time logger. Published hours are in the fellows folder.
