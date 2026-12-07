import unittest
from draw_analytics import frequencies

class AnalyticsValidationTests(unittest.TestCase):
    def test_unknown_empty_game(self):
        with self.assertRaises(ValueError):
            frequencies("unknown", [])

    def test_invalid_jackpot_numbers(self):
        for numbers, bonus in [("0 2 3 4 5", "1"), ("1 2 3 4 5", "-1"), ("1 2 3 4 5", "０")]:
            with self.subTest(numbers=numbers, bonus=bonus):
                with self.assertRaises(ValueError):
                    frequencies("powerball", [{"game": "powerball", "numbers": numbers, "bonus": bonus}])

    def test_daily_digits_must_be_text(self):
        with self.assertRaises(ValueError):
            frequencies("michigan_daily_3", [{"game": "michigan_daily_3", "numbers": 123}])
        result = frequencies("michigan_daily_3", [{"game": "michigan_daily_3", "numbers": "001"}])
        self.assertEqual(result["positions"][1], {"0": 1})
        self.assertEqual(result["main"]["0"], 2)
