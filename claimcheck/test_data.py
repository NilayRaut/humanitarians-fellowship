"""Tests for the loader's test-split guard and the span/sentence helpers.

Run: python -m pytest claimcheck -q
"""
import json

from claimcheck.data import (load_train, overlaps, sentence_bounds,
                             sentence_containing, span_units)


def test_sentence_bounds_splits_on_punctuation_and_newlines():
    text = "First one. Second one!\nThird"
    assert [text[s:e] for s, e in sentence_bounds(text)] == ["First one.", "Second one!", "Third"]


def test_sentence_containing_finds_the_right_sentence():
    text = "Alpha beta. Gamma delta."
    b = sentence_bounds(text)
    assert text[slice(*sentence_containing(b, text.index("Gamma")))] == "Gamma delta."


def test_overlaps_is_half_open():
    assert overlaps(0, 5, 4, 8)
    assert not overlaps(0, 5, 5, 8)


def test_load_train_never_returns_test_rows(tmp_path):
    rows = [{"id": "1", "source_id": "s", "split": "train", "labels": [], "response": "x"},
            {"id": "2", "source_id": "s", "split": "test", "labels": [], "response": "y"}]
    (tmp_path / "response.jsonl").write_text("\n".join(json.dumps(r) for r in rows))
    (tmp_path / "source_info.jsonl").write_text(json.dumps(
        {"source_id": "s", "task_type": "QA", "prompt": "p"}))
    responses, _ = load_train(tmp_path)
    assert [r["id"] for r in responses] == ["1"]


def test_span_purity_excludes_sentences_with_other_spans():
    text = "Paris is in France. It has 2 million people and a tower."
    labs = [{"start": 27, "end": 36, "label_type": "Subtle Baseless Info", "implicit_true": True},
            {"start": 43, "end": 50, "label_type": "Evident Conflict", "implicit_true": False}]
    r = {"id": "1", "source_id": "s", "labels": labs, "response": text}
    units = span_units([r], {"s": {"task_type": "QA"}})
    assert len(units) == 1 and units[0]["group"] == "implicit" and units[0]["pure"] is False


def test_auroc_matches_hand_count():
    import importlib.util
    import pathlib
    p = pathlib.Path(__file__).resolve().parent.parent / "scripts" / "analyze_claimcheck_explore.py"
    spec = importlib.util.spec_from_file_location("an", p)
    an = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(an)
    # pairs (pos > neg): 0.9>0.1, 0.9>0.5, 0.5=0.5 (half), 0.5>0.1 -> 3.5 of 4
    assert an.auroc([0.9, 0.5], [0.1, 0.5]) == 3.5 / 4
