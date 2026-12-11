import unittest
from archive_integrity import audit_daily

class ExpectedDailyKeysTests(unittest.TestCase):
    def test_invalid_keys(self):
        for key in [("20260101", "midday"), ("2026-02-30", "midday"),
                    ("2026-01-01", "night"), ("2026-01-01",), "bad"]:
            with self.subTest(key=key), self.assertRaises(ValueError):
                audit_daily([], 3, [key])

    def test_generator_and_duplicate_keys(self):
        key = ("2026-01-01", "midday")
        self.assertEqual(audit_daily([], 3, (k for k in [key, key]))["missing_keys"], [key])

    def test_valid_present_key(self):
        row = {"date": "2026-01-01", "session": "midday", "number": "007"}
        self.assertEqual(audit_daily([row], 3, [("2026-01-01", "midday")])["missing_keys"], [])
