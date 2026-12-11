"""Read-only archive integrity checks; no inferred historical draws."""
from datetime import date
import re

def audit_daily(rows, digits, expected_keys=()):
    """Rows contain date (ISO), session (midday/evening), and number (text).
    Expected keys must be supplied from a verified schedule.
    """
    if digits not in (3, 4):
        raise ValueError("digits must be 3 or 4")
    validated_keys = set()
    for key in expected_keys:
        if not isinstance(key, (tuple, list)) or len(key) != 2:
            raise ValueError("expected key must contain date and session")
        day, session = key
        if not isinstance(day, str) or date.fromisoformat(day).isoformat() != day:
            raise ValueError("expected date must be canonical ISO")
        if session not in ("midday", "evening"):
            raise ValueError("invalid expected session")
        validated_keys.add((day, session))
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
            "missing_keys": sorted(validated_keys - seen.keys())}
