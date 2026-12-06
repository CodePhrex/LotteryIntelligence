"""Read-only command line interface for jackpot archive auditing."""
import argparse
import csv
import json
import sys
from historical_rule_audit import RuleWindow
from jackpot_csv_audit import audit_jackpot_csv


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive")
    parser.add_argument("--game", required=True, choices=("powerball", "mega_millions"))
    parser.add_argument("--rules", required=True, help="JSON array of sourced rule windows")
    args = parser.parse_args(argv)
    try:
        with open(args.rules, encoding="utf-8") as stream:
            raw = json.load(stream)
        if not isinstance(raw, list):
            raise ValueError("Rules must be a JSON array")
        windows = [RuleWindow(**item) for item in raw]
        with open(args.archive, encoding="utf-8-sig", newline="") as stream:
            report = audit_jackpot_csv(stream, args.game, windows)
    except (OSError, ValueError, TypeError, csv.Error, AttributeError) as exc:
        print(str(exc), file=sys.stderr)
        return 2
    print(json.dumps(report, sort_keys=True))
    counts = report["counts"]
    return int(not counts["valid"] or any(counts[k] for k in ("invalid", "unverified", "malformed", "duplicate")))


if __name__ == "__main__":
    sys.exit(main())
