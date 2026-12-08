import unittest
from historical_rule_audit import RuleWindow, validate_jackpot

class RuleAuditTests(unittest.TestCase):
    def setUp(self):
        # Synthetic rule metadata, not historical lottery claims.
        self.rules = [RuleWindow("powerball", "2000-01-01", "2000-12-31", 10, 3, "synthetic fixture")]
    def check(self, day="2000-01-01", numbers="1 2 3 4 10", bonus="3", rules=None):
        return validate_jackpot("powerball", day, numbers, bonus, self.rules if rules is None else rules)
    def test_inclusive_bounds(self):
        self.assertEqual(self.check(), "valid")
        self.assertEqual(self.check(day="2000-12-31"), "valid")
    def test_unknown_coverage(self):
        self.assertEqual(self.check(day="2001-01-01"), "unverified")
    def test_invalid_balls(self):
        for numbers, bonus in [("1 2 3 4 11", "3"), ("1 01 3 4 5", "3"), ("0 2 3 4 5", "3"), ("1 2 3 4 5", "4"), ("1 2 3 4 ５", "3")]:
            with self.subTest(numbers=numbers, bonus=bonus):
                self.assertEqual(self.check(numbers=numbers, bonus=bonus), "invalid")
    def test_overlap(self):
        with self.assertRaises(ValueError):
            self.check(rules=self.rules * 2)
    def test_noncanonical_date(self):
        with self.assertRaises(ValueError):
            self.check(day="20000101")
    def test_overlap_outside_draw_date(self):
        later = RuleWindow("powerball", "2000-12-31", "2001-12-31", 10, 3, "synthetic fixture")
        for rules in ([later, *self.rules], [*self.rules, later]):
            with self.assertRaises(ValueError):
                self.check(day="1999-01-01", rules=rules)
    def test_adjacent_nonoverlapping_windows(self):
        later = RuleWindow("powerball", "2001-01-01", "2001-12-31", 10, 3, "synthetic fixture")
        self.assertEqual(self.check(day="2001-01-01", rules=[later, *self.rules]), "valid")
