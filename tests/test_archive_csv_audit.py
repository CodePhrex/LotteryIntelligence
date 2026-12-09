import io
import unittest
from archive_csv_audit import audit_csv

class ArchiveCsvAuditTests(unittest.TestCase):
    def test_mixed_archive_and_gap(self):
        stream = io.StringIO("game,draw_date,session,numbers\nmichigan_daily_3,2020-01-01,midday,007\nmichigan_daily_4,2020-01-01,midday,0007\n")
        result = audit_csv(stream, "michigan_daily_3", [("2020-01-01", "evening")])
        self.assertEqual(result["unique_keys"], 1)
        self.assertEqual(result["issues"], [])
        self.assertEqual(result["missing_keys"], [("2020-01-01", "evening")])

    def test_bad_schema(self):
        with self.assertRaises(ValueError):
            audit_csv(io.StringIO("game,numbers\n"), "michigan_daily_4")

    def test_invalid_number(self):
        stream = io.StringIO("game,draw_date,session,numbers\nmichigan_daily_4,2020-01-01,evening,7\n")
        self.assertEqual(audit_csv(stream, "michigan_daily_4")["issues"], [(1, "invalid_number")])

    def test_duplicate_headers_rejected(self):
        stream = io.StringIO("game,draw_date,session,numbers,numbers\nmichigan_daily_3,2020-01-01,midday,007,999\n")
        with self.assertRaisesRegex(ValueError, "Duplicate archive columns"):
            audit_csv(stream, "michigan_daily_3")
