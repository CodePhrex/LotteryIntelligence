import io
import unittest
from historical_rule_audit import RuleWindow
from jackpot_csv_audit import audit_jackpot_csv


class JackpotCsvTests(unittest.TestCase):
    def audit(self, rows, windows=None):
        rules = [RuleWindow("powerball", "2000-01-01", "2000-12-31", 10, 3,
                            "synthetic fixture")] if windows is None else windows
        return audit_jackpot_csv(io.StringIO("game,draw_date,numbers,bonus\n" + rows),
                                 "powerball", rules)

    def test_mixed_statuses(self):
        report = self.audit("powerball,2000-01-01,1 2 3 4 5,3\n"
                            "powerball,2000-01-01,1 2 3 4 11,3\n"
                            "powerball,2001-01-01,1 2 3 4 5,3\n"
                            "powerball,20000101,1 2 3 4 5,3\n"
                            "powerball,2000-01-02,1 2 3 4 5\n"
                            "mega_millions,2000-01-01,1 2 3 4 5,3\n")
        self.assertEqual(report["counts"], dict(valid=1, invalid=1, unverified=1,
                                               malformed=2, duplicate=1))
        self.assertEqual(report["unique_dates"], 2)

    def test_missing_columns(self):
        with self.assertRaises(ValueError):
            audit_jackpot_csv(io.StringIO("game,draw_date\n"), "powerball", [])

    def test_empty_archive(self):
        self.assertEqual(self.audit("")["unique_dates"], 0)

    def test_generator_windows(self):
        rules = iter([RuleWindow("powerball", "2000-01-01", "2000-12-31", 10, 3,
                                 "synthetic fixture")])
        self.assertEqual(self.audit("powerball,2000-01-01,1 2 3 4 5,3\n"
                                    "powerball,2000-01-02,1 2 3 4 5,3\n",
                                    rules)["counts"]["valid"], 2)
