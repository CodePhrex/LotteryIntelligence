"""Audit normalized jackpot CSV against supplied rule windows, without writes."""
import csv
from historical_rule_audit import canonical_date, validate_jackpot


def audit_jackpot_csv(stream, game, windows):
    if game not in ("powerball", "mega_millions"):
        raise ValueError("Unsupported jackpot game")
    windows = tuple(windows)
    reader = csv.DictReader(stream, strict=True)
    fields = reader.fieldnames or []
    required = {"game", "draw_date", "numbers", "bonus"}
    if not required.issubset(fields) or len(fields) != len(set(fields)):
        raise ValueError("Missing or duplicate archive columns")
    counts = dict(valid=0, invalid=0, unverified=0, malformed=0, duplicate=0)
    issues = []
    seen = set()
    for row in reader:
        if None in row or any(value is None for value in row.values()):
            status = "malformed"
        elif row["game"] != game:
            continue
        else:
            try:
                day = canonical_date(row["draw_date"])
            except (ValueError, TypeError):
                status = "malformed"
            else:
                # Metadata errors propagate rather than misclassifying draws.
                status = validate_jackpot(game, row["draw_date"], row["numbers"],
                                          row["bonus"], windows)
                if day in seen:
                    counts["duplicate"] += 1
                    issues.append({"line": reader.line_num, "status": "duplicate"})
                seen.add(day)
        counts[status] += 1
        if status != "valid":
            issues.append({"line": reader.line_num, "status": status})
    return {"game": game, "counts": counts, "issues": issues,
            "unique_dates": len(seen)}
