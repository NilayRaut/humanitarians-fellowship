"""Claim-check demo: paste a source and an answer, see what two checkers flag.

Run: python app/demo.py   (opens http://127.0.0.1:7860, local only)

- LettuceDetect (trained on RAGTruth) highlights answer spans it thinks the
  source doesn't support.
- HHEM-2.1-Open scores each answer sentence: the probability the source
  supports it. Below 0.5 = flagged.

The built-in examples are made up for the demo. They include a "true but not
in the source" sentence, the grey zone this project studies: the two
checkers don't have to agree on it.
"""
import re
import sys
from pathlib import Path

import gradio as gr

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
_models = {}
# Don't end a sentence after these (lower-cased, trailing dot included).
ABBREV = {"a.m.", "p.m.", "e.g.", "i.e.", "mr.", "mrs.", "ms.", "dr.", "st.", "u.s.",
          "vs.", "etc.", "inc.", "no.", "approx."}


def sentences(text):
    """Split at . ! ? + whitespace (or newlines), but not after a known abbreviation."""
    out, start = [], 0
    for m in re.finditer(r"(?<=[.!?])\s+|\n+", text):
        last_word = text[start:m.start()].split()[-1:] or [""]
        if last_word[0].lower() in ABBREV:
            continue
        if text[start:m.start()].strip():
            out.append(text[start:m.start()].strip())
        start = m.end()
    if text[start:].strip():
        out.append(text[start:].strip())
    return out


def models():
    # Loaded on the first click, so the page opens fast.
    if not _models:
        from lettucedetect.models.inference import HallucinationDetector

        from claimcheck.detectors import LETTUCE_BASE, Hhem
        _models["lettuce"] = HallucinationDetector(method="transformer", model_path=LETTUCE_BASE)
        _models["hhem"] = Hhem()
    return _models["lettuce"], _models["hhem"]


def check(source, question, answer):
    if not source.strip() or not answer.strip():
        raise gr.Error("Paste a source and an answer.")
    lettuce, hhem = models()
    spans = lettuce.predict(context=[source], question=question.strip() or None,
                            answer=answer, output_format="spans")

    # HighlightedText wants [(text, label or None)] pieces covering the answer.
    pieces, pos = [], 0
    for s in sorted(spans, key=lambda s: s["start"]):
        if s["start"] > pos:
            pieces.append((answer[pos:s["start"]], None))
        pieces.append((answer[s["start"]:s["end"]], f'unsupported {s["confidence"]:.2f}'))
        pos = s["end"]
    if pos < len(answer):
        pieces.append((answer[pos:], None))

    sents = sentences(answer)
    scores = hhem.scores([(source, s) for s in sents])
    table = [[s, round(p, 3), "flagged" if p < 0.5 else "supported"] for s, p in zip(sents, scores)]
    return pieces, table


EXAMPLES = [
    [  # Made up. Sentence 2 is true by world knowledge but NOT in the source.
        "The Riverside Library reopened on Monday after a two-year renovation. "
        "The building now has a rooftop reading garden and 40 new study rooms. "
        "Opening hours are 9 a.m. to 8 p.m. on weekdays.",
        "",
        "The Riverside Library reopened on Monday after two years of renovation. "
        "Libraries in the United States are usually funded by local governments. "
        "It now has a rooftop garden and 40 new study rooms. "
        "It opens at 9 a.m. and closes at 10 p.m. on weekdays.",
    ],
    [  # Made up QA. The answer adds a true but unstated conversion.
        "Q3 report: the plant produced 1,200 tonnes of steel, up from 950 tonnes in Q2. "
        "The average furnace temperature was held at 1,500 degrees Celsius.",
        "How much steel did the plant produce in Q3, and how hot was the furnace?",
        "The plant produced 1,200 tonnes of steel in Q3. "
        "The furnace ran at about 1,500 °C, which is roughly 2,730 °F.",
    ],
]

with gr.Blocks(title="Claim-check demo") as demo:
    gr.Markdown(
        "# Claim-check demo\n"
        "Paste a **source** and an **answer** written from it. Two checkers mark what the "
        "source doesn't support: **LettuceDetect** (spans, trained on RAGTruth) and "
        "**HHEM-2.1-Open** (one score per sentence). The examples are made up. Each one has "
        "a sentence that is *true but not in the source*. Watch whether the checkers call "
        "it a hallucination.")
    with gr.Row():
        with gr.Column():
            src = gr.Textbox(label="Source", lines=8)
            q = gr.Textbox(label="Question (optional)", lines=1)
            ans = gr.Textbox(label="Answer", lines=6)
            btn = gr.Button("Check", variant="primary")
        with gr.Column():
            hl = gr.HighlightedText(label="LettuceDetect: unsupported spans", combine_adjacent=True)
            tbl = gr.Dataframe(headers=["sentence", "HHEM support", "verdict"],
                               label="HHEM-2.1-Open: per-sentence support", wrap=True)
    gr.Examples(EXAMPLES, [src, q, ans])
    btn.click(check, [src, q, ans], [hl, tbl])

if __name__ == "__main__":
    demo.launch(server_name="127.0.0.1")
