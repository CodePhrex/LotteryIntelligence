import pathlib
import tempfile
import unittest
from unittest.mock import patch
import lottery

class CanonicalDateTests(unittest.TestCase):
    def test_noncanonical_dates_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            with patch.object(lottery, "DATA", pathlib.Path(directory)):
                for date in ("20261201", "2026-W49-2"):
                    with self.subTest(date=date), self.assertRaises(ValueError):
                        lottery.save([("michigan_daily_3", date, "midday", "007", "", "", "synthetic test")])
                lottery.save([("michigan_daily_3", "2026-12-01", "midday", "007", "", "", "synthetic test")])
                self.assertIn("007", (pathlib.Path(directory)/"master.csv").read_text())

if __name__ == "__main__":
    unittest.main()
