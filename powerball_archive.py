"""Read-only adapter for the existing Lottery Intelligence SQLite archive."""
import sqlite3
from contextlib import closing
from pathlib import Path
from powerball_research import parse_rows

MIN_DATE = "2010-01-01"

def load_powerball_archive(path):
    """Return validated research rows; never create or modify the database.

    Restrict to 2010 onward, where the research engine's three rule eras apply.
    Earlier archived records are preserved but excluded from this laboratory.
    """
    path = Path(path)
    if not path.is_file():
        return []
    with closing(sqlite3.connect(path.resolve().as_uri() + "?mode=ro", uri=True, timeout=10)) as db:
        records = db.execute(
            "SELECT draw_date, session, numbers, bonus FROM draws "
            "WHERE game=? AND draw_date>=? ORDER BY draw_date, session",
            ("powerball", MIN_DATE),
        ).fetchall()
    converted = []
    for day, session, numbers, bonus in records:
        if session != "evening":
            raise ValueError(f"Unexpected Powerball session on {day}: {session}")
        balls = str(numbers).split()
        if len(balls) != 5:
            raise ValueError(f"Invalid white ball count on {day}")
        converted.append(dict(draw_date=day, **{f"n{i}": b for i,b in enumerate(balls+[bonus],1)}))
    return parse_rows(converted) if converted else []
