import unittest
from archive_integrity import audit_daily


class MalformedDailyRowsTests(unittest.TestCase):
    def test_audit_continues_after_non_mapping_rows(self):
        rows = [None, 'bad', [], {'date': '2020-01-01', 'session': 'midday', 'number': '007'}]
        result = audit_daily(iter(rows), 3, [('2020-01-01', 'midday')])
        self.assertEqual(result['issues'], [(1, 'invalid_row'), (2, 'invalid_row'), (3, 'invalid_row')])
        self.assertEqual(result['unique_keys'], 1)
        self.assertEqual(result['missing_keys'], [])

    def test_mapping_with_missing_fields_retains_date_diagnostic(self):
        self.assertEqual(audit_daily([{}], 4)['issues'], [(1, 'invalid_date')])
