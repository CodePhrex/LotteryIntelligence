"""Read-only jackpot validation against caller-supplied verified rule windows.

No historical rule dates or draw records are bundled or inferred.
"""
from datetime import date
from dataclasses import dataclass

def canonical_date(value):
    parsed = date.fromisoformat(value)
    if parsed.isoformat() != value:
        raise ValueError("Noncanonical date")
    return parsed

@dataclass(frozen=True)
class RuleWindow:
    game: str
    start: str
    end: str
    main_max: int
    bonus_max: int
    source: str

def validate_jackpot(game, draw_date, numbers, bonus, windows):
    """Return valid, invalid, or unverified; reject ambiguous rule metadata."""
    if game not in ("powerball", "mega_millions"):
        raise ValueError("Unsupported jackpot game")
    day = canonical_date(draw_date)
    intervals = []
    matches = []
    for rule in windows:
        if rule.game != game:
            continue
        start, end = canonical_date(rule.start), canonical_date(rule.end)
        if start > end or type(rule.main_max) is not int or type(rule.bonus_max) is not int or rule.main_max < 5 or rule.bonus_max < 1 or not rule.source.strip():
            raise ValueError("Invalid rule metadata")
        intervals.append((start, end))
        if start <= day <= end:
            matches.append(rule)
    intervals.sort()
    for previous, current in zip(intervals, intervals[1:]):
        if current[0] <= previous[1]:
            raise ValueError("Overlapping rule windows")
    if not matches:
        return "unverified"
    rule = matches[0]
    if not isinstance(numbers, str) or not isinstance(bonus, str):
        return "invalid"
    tokens = numbers.split()
    if len(tokens) != 5 or any(not t.isascii() or not t.isdigit() for t in tokens + [bonus]):
        return "invalid"
    try:
        balls = [int(t) for t in tokens]
        extra = int(bonus)
    except ValueError:
        return "invalid"
    return "valid" if len(set(balls)) == 5 and all(1 <= n <= rule.main_max for n in balls) and 1 <= extra <= rule.bonus_max else "invalid"
