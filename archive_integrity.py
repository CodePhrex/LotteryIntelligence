"""Read-only archive integrity checks; no inferred historical draws."""
from datetime import date
import re

def audit_daily(rows, digits, expected_keys=None):
    """Rows contain date (ISO), session (midday/evening), and number (text).
    Expected keys must be supplied from a verified schedule.
    """
    if digits not in (3, 4):
        raise ValueError("digits must be 3 or 4")
    expected = None if expected_keys is None else set(expected_keys)
    seen = {}
    issues = []
    for index, row in enumerate(rows, 1):
        day, session, number = (row.get(k) for k in ("date", "session", "number"))
        try:
            if not isinstance(day, str) or date.fromisoformat(day).isoformat() != day:
                raise ValueError()
        except ValueError:
            issues.append((index, "invalid_date"))
            continue
        if session not in ("midday", "evening"):
            issues.append((index, "invalid_session"))
            continue
        if not isinstance(number, str) or not re.fullmatch(r"[0-9]{%d}" % digits, number):
            issues.append((index, "invalid_number"))
            continue
        key = (day, session)
        if key in seen:
            issues.append((index, "duplicate" if seen[key] == number else "conflict"))
        else:
            seen[key] = number
    return {"issues": issues, "unique_keys": len(seen),
            "missing_keys": sorted(expected - seen.keys()) if expected is not None else [],
            "unexpected_keys": sorted(seen.keys() - expected) if expected is not None else []}
