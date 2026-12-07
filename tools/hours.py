"""hours: a small local time log for fellowship work (standard library only).

The log is hours/log.csv (gitignored). Set HOURS_LOG to use a different file.
The published record stays in the fork's weekly-hours files.

Rules (REQUIREMENTS.md, "Self-set rules > Hours"):
- hours = minutes / 60, truncated to 2 decimals
- a row is dated by its start; a block that crosses midnight stays one row
  with "(ended YYYY-MM-DD)" in the task
- totals add up the rows' truncated hours (what the weekly-hours files do)
"""
import argparse
import csv
import os
import re
import sys
from datetime import date, datetime, timedelta
from pathlib import Path

FIELDS = ["date", "start", "end", "minutes", "hours", "category", "task", "record", "source"]
CATEGORIES = ["research", "writing", "video", "meeting", "admin"]
LONG_BLOCK_MINUTES = 3 * 60
DEFAULT_LOG = Path(__file__).resolve().parent.parent / "hours" / "log.csv"


# ---------- time and hours math (pure functions, no files) ----------

def hundredths(minutes):
    """Minutes -> hours as a whole number of hundredths, truncated. 69 -> 115 (1.15 h)."""
    return minutes * 100 // 60


def fmt_hours(h):
    """115 -> '1.15'."""
    return f"{h // 100}.{h % 100:02d}"


def parse_hours(text):
    """'1.15' -> 115, '1.0' -> 100. Inverse of fmt_hours, without floats."""
    whole, _, frac = text.partition(".")
    return int(whole) * 100 + int((frac + "00")[:2])


def parse_hm(text):
    """'23:38' -> a time object. Raises ValueError on bad input."""
    return datetime.strptime(text, "%H:%M").time()


def block(day, start, end):
    """Minutes and end date of a block starting on `day`.
    An end earlier than the start means it ended the next day."""
    t0 = datetime.combine(day, parse_hm(start))
    t1 = datetime.combine(day, parse_hm(end))
    if t1 < t0:
        t1 += timedelta(days=1)
    return int((t1 - t0).total_seconds()) // 60, t1.date()


def make_row(day, start, end, task, category, record, source):
    """Build one finished log row."""
    minutes, end_day = block(day, start, end)
    if end_day != day:
        task = f"{task} (ended {end_day.isoformat()})"
    return {
        "date": day.isoformat(), "start": start, "end": end,
        "minutes": str(minutes), "hours": fmt_hours(hundredths(minutes)),
        "category": category, "task": task, "record": record, "source": source,
    }


def needs_confirm(minutes):
    return minutes > LONG_BLOCK_MINUTES


def totals(rows, first, last):
    """{category: hundredths} for finished rows dated first..last (inclusive)."""
    out = {}
    for r in rows:
        if r["end"] and first <= date.fromisoformat(r["date"]) <= last:
            out[r["category"]] = out.get(r["category"], 0) + parse_hours(r["hours"])
    return out


# ---------- the log file ----------

def log_path():
    return Path(os.environ.get("HOURS_LOG", DEFAULT_LOG))


def read_rows():
    path = log_path()
    if not path.exists():
        return []
    with path.open(newline="") as f:
        return list(csv.DictReader(f))


def write_rows(rows):
    """Rewrite the whole log. Writes a temp file first, then swaps it in,
    so a crash mid-write can't leave a half-written log."""
    path = log_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + ".tmp")
    with tmp.open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(rows)
    os.replace(tmp, path)


def running(rows):
    """The open block (a row with no end yet), or None."""
    for r in rows:
        if r["end"] == "":
            return r
    return None


# ---------- commands ----------

def confirm_long(row, refusal):
    """If the row is over 3 hours, ask before saving it. Exits with `refusal` unless 'y'."""
    minutes = int(row["minutes"])
    if needs_confirm(minutes):
        answer = input(f"This block is {minutes // 60}h{minutes % 60:02d}m "
                       f"({row['start']}-{row['end']}). Over 3 hours. Keep it? [y/N] ")
        if answer.strip().lower() != "y":
            sys.exit(refusal)


def cmd_start(args):
    rows = read_rows()
    current = running(rows)
    if current:
        sys.exit(f"error: already running since {current['date']} {current['start']}: "
                 f"{current['task']}. Stop it first.")
    now = datetime.now()
    start = args.at or now.strftime("%H:%M")
    if datetime.combine(now.date(), parse_hm(start)) > now:
        sys.exit(f"error: --at {start} is in the future")
    rows.append({"date": now.date().isoformat(), "start": start, "end": "", "minutes": "",
                 "hours": "", "category": args.category, "task": args.task,
                 "record": "", "source": "live"})
    write_rows(rows)
    print(f"Started {start} [{args.category}] {args.task}")


def cmd_stop(args):
    rows = read_rows()
    current = running(rows)
    if not current:
        sys.exit("error: no block is running")
    day = date.fromisoformat(current["date"])
    if args.at:
        end = args.at
    else:
        now = datetime.now()
        if now - datetime.combine(day, parse_hm(current["start"])) >= timedelta(days=1):
            sys.exit("error: this block has run over 24 h; stop it with --at HH:MM")
        end = now.strftime("%H:%M")
    row = make_row(day, current["start"], end, current["task"], current["category"],
                   args.record or "", "live")
    confirm_long(row, "Not stopped. Rerun with --at HH:MM to give the real end time.")
    rows[rows.index(current)] = row
    write_rows(rows)
    print(f"Stopped: {row['date']} {row['start']}-{row['end']} = {row['hours']} h  {row['task']}")


def cmd_status(args):
    current = running(read_rows())
    if not current:
        print("No block running.")
        return
    started = datetime.combine(date.fromisoformat(current["date"]), parse_hm(current["start"]))
    minutes = int((datetime.now() - started).total_seconds()) // 60
    print(f"Running since {current['date']} {current['start']} [{current['category']}] "
          f"{current['task']}: {minutes // 60}h{minutes % 60:02d}m "
          f"({fmt_hours(hundredths(minutes))} h)")


def cmd_add(args):
    rows = read_rows()
    row = make_row(args.date, args.start, args.end, args.task, args.category,
                   args.record or "", "added")
    confirm_long(row, "Not added. Check the start and end times.")
    rows.append(row)
    write_rows(rows)
    print(f"Added: {row['date']} {row['start']}-{row['end']} = {row['hours']} h  {row['task']}")


def print_totals(label, rows, first, last):
    by_cat = totals(rows, first, last)
    print(label)
    for cat in sorted(by_cat):
        print(f"  {cat:<10}{fmt_hours(by_cat[cat]):>7}")
    print(f"  {'total':<10}{fmt_hours(sum(by_cat.values())):>7}")
    if running(rows):
        print("  (a running block is not counted)")


def cmd_today(args):
    today = date.today()
    print_totals(f"Today {today}", read_rows(), today, today)


def cmd_week(args):
    day = args.date or date.today()
    monday = day - timedelta(days=day.weekday())
    sunday = monday + timedelta(days=6)
    print_totals(f"Week {monday} to {sunday}", read_rows(), monday, sunday)


# ---------- import from the fork's weekly-hours markdown ----------

# "2026-12-03, 23:38-00:47 (ended 2026-12-04) — task text"
ACTIVITY = re.compile(r"^(\d{4}-\d{2}-\d{2}), (\d{2}:\d{2})-(\d{2}:\d{2})"
                      r"(?: \(ended (\d{4}-\d{2}-\d{2})\))? — (.+)$")


def parse_week_file(path):
    """Read one weekly-hours .md file. Returns (rows, problems, file_total).
    Each row is (log_row, stated_hundredths); problems is a list of strings."""
    rows, problems, file_total = [], [], None
    for n, line in enumerate(Path(path).read_text().splitlines(), 1):
        if not line.startswith("|") or line.startswith("|---") or line.startswith("| Activity"):
            continue
        cells = [c.strip() for c in line.strip()[1:-1].split("|")]
        if len(cells) != 3:
            problems.append(f"line {n}: expected 3 cells, got {len(cells)}")
            continue
        activity, stated, record = cells
        if activity == "**Total**":
            file_total = parse_hours(stated.strip("*"))
            continue
        m = ACTIVITY.match(activity)
        if not m:
            problems.append(f"line {n}: can't read the activity cell")
            continue
        day, start, end, ended, task = m.groups()
        row = make_row(date.fromisoformat(day), start, end, task, "", record, "imported")
        _, end_day = block(date.fromisoformat(day), start, end)
        computed_ended = end_day.isoformat() if end_day.isoformat() != day else None
        if ended != computed_ended:
            problems.append(f"line {n}: file says ended {ended}, times give {computed_ended}")
        if parse_hours(stated) != parse_hours(row["hours"]):
            problems.append(f"line {n}: file says {stated} h, {start}-{end} gives {row['hours']} h")
        rows.append((row, parse_hours(stated)))
    row_sum = sum(s for _, s in rows)
    if file_total is None:
        problems.append("no **Total** row")
    elif row_sum != file_total:
        problems.append(f"rows add up to {fmt_hours(row_sum)}, file total is {fmt_hours(file_total)}")
    return rows, problems, file_total


def cmd_import(args):
    all_rows, any_problem = [], False
    for path in args.files:
        rows, problems, file_total = parse_week_file(path)
        row_sum = sum(s for _, s in rows)
        total = fmt_hours(file_total) if file_total is not None else "missing"
        print(f"{Path(path).name}: {len(rows)} rows, rows sum {fmt_hours(row_sum)}, "
              f"file total {total}: {'OK' if not problems else 'MISMATCH'}")
        for p in problems:
            print(f"  - {p}")
        any_problem = any_problem or bool(problems)
        all_rows += [r for r, _ in rows]
    if not args.write:
        print("Dry run. Nothing written. Add --write to import.")
        return
    if any_problem:
        sys.exit("error: not importing while there are mismatches")
    log = read_rows()
    have = {(r["date"], r["start"]) for r in log}
    for row in all_rows:
        if (row["date"], row["start"]) in have:
            print(f"skip (already in log): {row['date']} {row['start']}")
            continue
        while row["category"] not in CATEGORIES:
            row["category"] = input(f"{row['date']} {row['start']}-{row['end']} {row['task'][:70]}\n"
                                    f"  category ({'/'.join(CATEGORIES)}): ").strip()
        log.append(row)
    write_rows(log)
    print(f"Log now has {len(log)} rows.")


# ---------- command line ----------

def hm(text):
    parse_hm(text)  # validates; raises ValueError -> argparse shows an error
    return text


def build_parser():
    p = argparse.ArgumentParser(prog="hours", description="Local fellowship hours log.")
    sub = p.add_subparsers(dest="command", required=True)

    s = sub.add_parser("start", help="start a block")
    s.add_argument("task")
    s.add_argument("-c", "--category", choices=CATEGORIES, default="research")
    s.add_argument("--at", type=hm, help="start time HH:MM (default: now)")
    s.set_defaults(func=cmd_start)

    s = sub.add_parser("stop", help="stop the running block")
    s.add_argument("--at", type=hm, help="end time HH:MM (default: now)")
    s.add_argument("--record", help="commit/PR refs")
    s.set_defaults(func=cmd_stop)

    s = sub.add_parser("status", help="show the running block")
    s.set_defaults(func=cmd_status)

    s = sub.add_parser("add", help="add a finished block after the fact")
    s.add_argument("date", type=date.fromisoformat)
    s.add_argument("start", type=hm)
    s.add_argument("end", type=hm)
    s.add_argument("task")
    s.add_argument("-c", "--category", choices=CATEGORIES, default="research")
    s.add_argument("--record")
    s.set_defaults(func=cmd_add)

    s = sub.add_parser("today", help="today's totals by category")
    s.set_defaults(func=cmd_today)

    s = sub.add_parser("week", help="Mon-Sun totals by category")
    s.add_argument("date", nargs="?", type=date.fromisoformat, help="any day in the week")
    s.set_defaults(func=cmd_week)

    s = sub.add_parser("import", help="import rows from weekly-hours .md files")
    s.add_argument("files", nargs="+")
    s.add_argument("--write", action="store_true", help="actually write (default: dry run)")
    s.set_defaults(func=cmd_import)
    return p


def main(argv=None):
    args = build_parser().parse_args(argv)
    args.func(args)


if __name__ == "__main__":
    main()
