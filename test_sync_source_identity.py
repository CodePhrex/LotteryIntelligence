import unittest
from lottery import parse


class SourceIdentityTests(unittest.TestCase):
    def test_matching_source(self):
        rows = list(parse('powerball', 'Powerball,1,1,2020,1,2,3,4,5,6,2', 'fixture'))
        self.assertEqual(rows[0][:3], ('powerball', '2020-01-01', 'evening'))

    def test_wrong_game(self):
        with self.assertRaisesRegex(ValueError, 'Source game'):
            list(parse('powerball', 'Mega Millions,1,1,2020,1,2,3,4,5,6,2', 'fixture'))

    def test_unsupported_game(self):
        with self.assertRaisesRegex(ValueError, 'Unsupported'):
            list(parse('michigan_daily_3', '', 'fixture'))

    def test_megamillions_label(self):
        self.assertEqual(len(list(parse('mega_millions', 'Mega Millions,1,1,2020,1,2,3,4,5,6', 'fixture'))), 1)
