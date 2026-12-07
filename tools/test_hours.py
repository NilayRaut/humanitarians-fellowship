"""Tests for hours.py. Run from the repo root:
    python3 -m unittest discover -s tools -v
Every test uses a temporary log, never hours/log.csv.
"""
import os
import tempfile
import unittest
from datetime import date
from pathlib import Path
from unittest import mock

import hours


class TruncationTest(unittest.TestCase):
    def test_minutes_to_hours_truncates(self):
        # 69 min = 1.15 exactly; 47 min = 0.7833 -> 0.78; 50 min = 0.8333 -> 0.83
        self.assertEqual(hours.fmt_hours(hours.hundredths(69)), "1.15")
        self.assertEqual(hours.fmt_hours(hours.hundredths(47)), "0.78")
        self.assertEqual(hours.fmt_hours(hours.hundredths(50)), "0.83")
        self.assertEqual(hours.fmt_hours(hours.hundredths(239)), "3.98")

    def test_float_math_would_get_69_minutes_wrong(self):
        # Why hours.py uses integers: 69/60*100 is 114.999..., so int() gives 114.
        self.assertEqual(int(69 / 60 * 100), 114)
        self.assertEqual(hours.hundredths(69), 115)

    def test_totals_add_truncated_rows_not_minutes(self):
        # Week of 2026-11-30: 434 minutes would be 7.23 h, but the file adds rows: 7.21.
        day = date(2026, 12, 1)
        rows = [{"date": day.isoformat(), "end": "x", "category": "research",
                 "hours": hours.fmt_hours(hours.hundredths(m))}
                for m in (50, 63, 31, 84, 47, 22, 68, 69)]
        self.assertEqual(hours.fmt_hours(sum(hours.totals(rows, day, day).values())), "7.21")


class MidnightTest(unittest.TestCase):
    def test_block_crossing_midnight_is_dated_by_start(self):
        row = hours.make_row(date(2026, 12, 3), "23:38", "00:47", "PR fixes",
                             "admin", "", "added")
        self.assertEqual(row["date"], "2026-12-03")
        self.assertEqual(row["minutes"], "69")
        self.assertEqual(row["hours"], "1.15")
        self.assertEqual(row["task"], "PR fixes (ended 2026-12-04)")

    def test_same_day_block_has_no_ended_note(self):
        row = hours.make_row(date(2026, 12, 3), "15:00", "15:22", "office hours",
                             "meeting", "", "added")
        self.assertEqual(row["task"], "office hours")


class TempLogTest(unittest.TestCase):
    """Base class: points HOURS_LOG at a throwaway file for each test."""
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        log = str(Path(self.tmp.name) / "log.csv")
        self.env = mock.patch.dict(os.environ, {"HOURS_LOG": log})
        self.env.start()

    def tearDown(self):
        self.env.stop()
        self.tmp.cleanup()


class DoubleStartTest(TempLogTest):
    def test_second_start_is_refused(self):
        hours.main(["start", "first task"])
        with self.assertRaises(SystemExit) as caught:
            hours.main(["start", "second task"])
        self.assertIn("already running", str(caught.exception))
        rows = hours.read_rows()
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["task"], "first task")


class LongBlockTest(TempLogTest):
    # 22:00 -> 01:30 is 3 h 30 m, over the 3-hour limit. mock.patch swaps input()
    # for a fake that returns the given answer, so the test doesn't wait for typing.
    def test_add_over_3_hours_not_saved_on_no(self):
        with mock.patch("builtins.input", return_value="n"):
            with self.assertRaises(SystemExit):
                hours.main(["add", "2026-12-05", "22:00", "01:30", "x"])
        self.assertEqual(hours.read_rows(), [])

    def test_add_over_3_hours_saved_on_yes(self):
        with mock.patch("builtins.input", return_value="y"):
            hours.main(["add", "2026-12-05", "22:00", "01:30", "x"])
        self.assertEqual(hours.read_rows()[0]["hours"], "3.50")


if __name__ == "__main__":
    unittest.main()
