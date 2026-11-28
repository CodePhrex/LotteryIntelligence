import unittest
from coverage_report import report

class CoverageReportTests(unittest.TestCase):
    def test_missing_session(self):
        rows = [{"game": "michigan_daily_3", "draw_date": "2026-01-01", "session": "midday"}]
        result, csv = report(rows, "michigan_daily_3", "2026-01-01", "2026-01-01", [3], ["midday", "evening"])
        self.assertEqual(result["observed"], 1)
        self.assertIn("missing,2026-01-01,evening", csv)

    def test_empty(self):
        result, csv = report([], "powerball", "2026-01-01", "2026-01-01", [3], ["evening"])
        self.assertEqual(result["expected"], 1)
        self.assertEqual(result["observed"], 0)
        self.assertIn("missing,2026-01-01,evening", csv)
