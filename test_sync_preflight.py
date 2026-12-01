import unittest
from lottery import preflight

class SyncPreflightTests(unittest.TestCase):
    def test_conflict(self):
        row = ('powerball', '2020-01-01', 'evening', '1 2 3 4 5', '6', '', 'fixture')
        other = row[:4] + ('7',) + row[5:]
        with self.assertRaisesRegex(ValueError, 'Conflicting source draw'):
            preflight([row, other])

    def test_identical_duplicates(self):
        row = ('powerball', '2020-01-01', 'evening', '1 2 3 4 5', '6', '', 'fixture')
        preflight([row, row])

if __name__ == '__main__':
    unittest.main()
