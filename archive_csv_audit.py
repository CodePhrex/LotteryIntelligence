"""Audit exported daily archives without modifying source data."""
import argparse
import csv
import json
from archive_integrity import audit_daily

def audit_csv(stream, game, expected_keys=()):
    if game not in ("michigan_daily_3", "michigan_daily_4"):
        raise ValueError("Unsupported daily game")
    reader = csv.DictReader(stream)
    if reader.fieldnames and len(set(reader.fieldnames)) != len(reader.fieldnames):
        raise ValueError("Duplicate archive columns")
    required = {"game", "draw_date", "session", "numbers"}
    if not required.issubset(reader.fieldnames or ()):
        raise ValueError("Missing archive columns")
    rows = ({"date": row["draw_date"], "session": row["session"],
             "number": row["numbers"]} for row in reader if row["game"] == game)
    return audit_daily(rows, int(game[-1]), expected_keys)

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive")
    parser.add_argument("game", choices=("michigan_daily_3", "michigan_daily_4"))
    parser.add_argument("--schedule", help="Verified CSV with date and session columns")
    args = parser.parse_args()
    expected = []
    if args.schedule:
        with open(args.schedule, encoding="utf-8-sig", newline="") as stream:
            expected = [(row["date"], row["session"]) for row in csv.DictReader(stream)]
    with open(args.archive, encoding="utf-8-sig", newline="") as stream:
        report = audit_csv(stream, args.game, expected)
    report["schedule_supplied"] = bool(args.schedule)
    print(json.dumps(report, indent=2))
    return int(bool(report["issues"] or report["missing_keys"] or not report["unique_keys"]))

if __name__ == "__main__":
    raise SystemExit(main())
