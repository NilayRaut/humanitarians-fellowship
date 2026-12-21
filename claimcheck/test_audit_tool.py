"""Tests for scripts/audit_test.py, on a small made-up fixture (one train file, never real test data).

Run: python -m pytest claimcheck -q
"""
import importlib.util
import json
from pathlib import Path

import pytest

spec = importlib.util.spec_from_file_location(
    "audit", Path(__file__).resolve().parent.parent / "scripts" / "audit_test.py")
audit = importlib.util.module_from_spec(spec)
spec.loader.exec_module(audit)


@pytest.fixture
def raw(tmp_path):
    """Two train responses with implicit_true spans, one test response that must never appear."""
    rows = [
        {"id": "1", "source_id": "s1", "split": "train", "response": "Paris is big. It has a tower.",
         "labels": [{"start": 14, "end": 29, "label_type": "Subtle Baseless Info", "implicit_true": True}]},
        {"id": "2", "source_id": "s1", "split": "train", "response": "Rome is old. Not flagged here.",
         "labels": [{"start": 0, "end": 12, "label_type": "Subtle Baseless Info", "implicit_true": True},
                    {"start": 13, "end": 30, "label_type": "Evident Conflict", "implicit_true": False}]},
        {"id": "3", "source_id": "s1", "split": "test", "response": "SECRET TEST RESPONSE.",
         "labels": [{"start": 0, "end": 6, "label_type": "Subtle Baseless Info", "implicit_true": True}]},
    ]
    (tmp_path / "response.jsonl").write_text("\n".join(json.dumps(r) for r in rows))
    (tmp_path / "source_info.jsonl").write_text(json.dumps(
        {"source_id": "s1", "task_type": "QA", "prompt": "A source about cities."}))
    return tmp_path


def answers(*seqs):
    """Feed scripted answers to the tool in place of the keyboard."""
    it = iter([a for seq in seqs for a in seq])
    return lambda prompt: next(it)


def test_load_items_keeps_only_the_requested_split_and_implicit_spans(raw):
    items = audit.load_items(raw, "train")
    assert sorted(it["item_id"] for it in items) == ["1:14:29", "2:0:12"]
    assert all(it["response_id"] != "3" for it in items)


def test_run_never_shows_test_text_and_writes_answers(raw, tmp_path):
    out = tmp_path / "j.csv"
    shown = []
    clock = iter([0, 7, 10, 22]).__next__
    audit.run(audit.load_items(raw, "train"), out, show=shown.append, clock=clock,
              ask=answers(["3", "http://x", "note a", "h", "n"], ["5", "", "", "", "y"]))
    assert "SECRET" not in "\n".join(shown)
    rows = audit.read_rows(out)
    assert {r["verdict"] for r in rows.values()} == {"TRUE_NOT_IN_SOURCE", "GENERIC"}
    assert sorted(r["seconds"] for r in rows.values()) == ["12", "7"]


def test_run_resumes_and_respects_limit(raw, tmp_path):
    out = tmp_path / "j.csv"
    items = audit.load_items(raw, "train")
    assert audit.run(items, out, show=lambda s: None, limit=1, ask=answers(["1", "", "", "", ""])) == 1
    assert audit.run(items, out, show=lambda s: None, ask=answers(["2", "", "", "", ""])) == 1
    assert len(audit.read_rows(out)) == 2


def test_quit_and_skip_save_nothing(raw, tmp_path):
    out = tmp_path / "j.csv"
    assert audit.run(audit.load_items(raw, "train"), out, show=lambda s: None, ask=answers(["s"], ["q"])) == 0
    assert audit.read_rows(out) == {}


def test_seen_list_flags_the_item(raw, tmp_path):
    seen_file = tmp_path / "seen.txt"
    seen_file.write_text("# ids Nilay saw before\n2\n")
    shown = []
    audit.run(audit.load_items(raw, "train"), tmp_path / "j.csv", show=shown.append,
              seen=audit.read_seen(seen_file), ask=answers(["q"], ["q"]))
    text = "\n".join(shown)
    first = audit.load_items(raw, "train")[0]["response_id"]
    assert ("ON YOUR SEEN LIST" in text) == (first == "2")


def test_recheck_uses_judged_items_only_and_keeps_first_pass(raw, tmp_path):
    first, again = tmp_path / "j.csv", tmp_path / "r.csv"
    items = audit.load_items(raw, "train")
    audit.run(items, first, show=lambda s: None, limit=1, ask=answers(["3", "", "", "", ""]))
    before = first.read_text()
    picked = audit.recheck_items(items, first, 30, seed=0)
    assert [it["item_id"] for it in picked] == list(audit.read_rows(first))
    audit.run(picked, again, show=lambda s: None, ask=answers(["4", "", "", "", ""]))
    assert first.read_text() == before
    agree, n, _ = audit.agreement(first, again, show=lambda s: None)
    assert (agree, n) == (0, 1)


def test_kappa_matches_hand_count(tmp_path):
    a, b = tmp_path / "a.csv", tmp_path / "b.csv"
    for path, verdicts in ((a, ["TRUE_NOT_IN_SOURCE", "TRUE_NOT_IN_SOURCE", "GENERIC", "GENERIC"]),
                           (b, ["TRUE_NOT_IN_SOURCE", "GENERIC", "GENERIC", "GENERIC"])):
        path.write_text("item_id,verdict\n" + "\n".join(f"{i},{v}" for i, v in enumerate(verdicts)))
    # observed 3/4; chance = (2*1 + 2*3)/16 = 0.5; kappa = (0.75 - 0.5) / 0.5 = 0.5
    assert audit.agreement(a, b, show=lambda s: None) == (3, 4, 0.5)
