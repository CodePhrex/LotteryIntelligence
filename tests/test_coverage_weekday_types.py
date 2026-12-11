import unittest
from coverage_audit import audit


class CoverageWeekdayTypes(unittest.TestCase):
    def test_reject_non_integer_weekdays(self):
        for weekdays in ([True], [1.0], [1, True], ['1']):
            with self.subTest(weekdays=weekdays), self.assertRaises(ValueError):
                audit([], 'michigan_daily_3', '2024-01-02', '2024-01-02', weekdays, ['midday'])

    def test_integer_generator(self):
        result = audit([], 'michigan_daily_3', '2024-01-02', '2024-01-02', iter([1]), ['midday'])
        self.assertEqual(result['missing'], [('2024-01-02', 'midday')])
