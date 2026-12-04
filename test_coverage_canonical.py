import unittest
from coverage_audit import audit

class CoverageCanonicalTests(unittest.TestCase):
    def test_canonical(self):
        report = audit([("g", "2026-01-01", "evening")], "g",
                       "2026-01-01", "2026-01-01", [3], ["evening"])
        self.assertEqual(report["observed"], 1)
        self.assertEqual(report["missing"], [])

    def test_noncanonical_row(self):
        with self.assertRaises(ValueError):
            audit([("g", "20260101", "evening")], "g",
                  "2026-01-01", "2026-01-01", [3], ["evening"])

    def test_noncanonical_window(self):
        with self.assertRaises(ValueError):
            audit([], "g", "20260101", "2026-01-01", [3], ["evening"])
