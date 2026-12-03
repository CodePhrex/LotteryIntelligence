import unittest
from archive_integrity import audit_daily

class DailyScheduleAuditTests(unittest.TestCase):
    def test_schedule_difference(self):
        rows = [{"date": "2020-01-01", "session": "midday", "number": "007"}]
        result = audit_daily(rows, 3, iter([("2020-01-01", "evening")]))
        self.assertEqual(result["missing_keys"], [("2020-01-01", "evening")])
        self.assertEqual(result["unexpected_keys"], [("2020-01-01", "midday")])

    def test_absent_vs_empty_schedule(self):
        rows = [{"date": "2020-01-01", "session": "midday", "number": "0007"}]
        self.assertEqual(audit_daily(rows, 4)["unexpected_keys"], [])
        self.assertEqual(audit_daily(rows, 4, [])["unexpected_keys"], [("2020-01-01", "midday")])
