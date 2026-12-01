from contextlib import closing
import pathlib
import sqlite3
import tempfile
import unittest
from unittest.mock import patch
import lottery

class SessionTests(unittest.TestCase):
    def test_jackpot_midday_rejected(self):
        for game in ('powerball', 'mega_millions'):
            with self.subTest(game=game), tempfile.TemporaryDirectory() as tmp:
                with patch.object(lottery, 'DATA', pathlib.Path(tmp)):
                    with self.assertRaisesRegex(ValueError, 'Invalid jackpot session'):
                        lottery.save([(game, '2020-01-01', 'midday', '1 2 3 4 5', '6', '', 'synthetic fixture')])

    def test_daily_sessions_preserve_digits(self):
        with tempfile.TemporaryDirectory() as tmp:
            with patch.object(lottery, 'DATA', pathlib.Path(tmp)):
                lottery.save([('michigan_daily_3', '2020-01-01', session, '007', '', '', 'synthetic fixture') for session in ('midday', 'evening')])
                with closing(sqlite3.connect(pathlib.Path(tmp) / 'draws.sqlite')) as db:
                    self.assertEqual(db.execute('SELECT session, numbers FROM draws ORDER BY session').fetchall(), [('evening', '007'), ('midday', '007')])

    def test_storage_releases_connection_on_success_and_error(self):
        with tempfile.TemporaryDirectory() as tmp:
            with patch.object(lottery, 'DATA', pathlib.Path(tmp)):
                lottery.save([('michigan_daily_3', '2020-01-01', 'evening', '007', '', '', 'synthetic fixture')])
                with self.assertRaises(ValueError):
                    lottery.save([('powerball', '2020-01-01', 'midday', '1 2 3 4 5', '6', '', 'synthetic fixture')])
                (pathlib.Path(tmp) / 'draws.sqlite').unlink()
