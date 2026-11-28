"""Adapt normalized archive dictionaries to explicit-window coverage audits."""
import csv
import io
from coverage_audit import audit

def report(rows, game, start, end, weekdays, sessions):
    result = audit(((r["game"], r["draw_date"], r["session"]) for r in rows),
                   game, start, end, weekdays, sessions)
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(("issue", "draw_date", "session"))
    for issue in ("missing", "unexpected", "duplicates"):
        for date, session in result[issue]:
            writer.writerow((issue, date, session))
    return result, output.getvalue()
