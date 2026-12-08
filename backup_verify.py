"""Read-only verification of an existing archive backup."""
from contextlib import closing
from pathlib import Path
import sqlite3


def verify_backup(path):
    """Return row counts by game; reject corrupt or incompatible snapshots.

    Counts describe stored rows, not verified historical completeness.
    """
    path = Path(path).resolve(strict=True)
    if not path.is_file():
        raise ValueError("Backup must be a regular file")
    with closing(sqlite3.connect(path.as_uri() + "?mode=ro", uri=True)) as db:
        db.execute("PRAGMA query_only=ON")
        if db.execute("PRAGMA integrity_check").fetchall() != [("ok",)]:
            raise ValueError("Backup integrity check failed")
        db.execute("SELECT game, draw_date, session, numbers, bonus, multiplier, source FROM draws LIMIT 0")
        return dict(db.execute("SELECT game, COUNT(*) FROM draws GROUP BY game ORDER BY game"))
