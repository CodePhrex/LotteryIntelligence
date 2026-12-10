"""Synthetic header-only regression fixtures; no historical draws."""
import io
import unittest

from jackpot_csv_audit import audit_jackpot_csv


class JackpotHeaderTests(unittest.TestCase):
    def test_duplicate_required_or_optional_header_rejected(self):
        for game in ('powerball', 'mega_millions'):
            for duplicate in ('game', 'draw_date', 'numbers', 'bonus', 'source'):
                with self.subTest(game=game, duplicate=duplicate):
                    header = 'game,draw_date,numbers,bonus,source,' + duplicate
                    with self.assertRaisesRegex(ValueError, 'duplicate archive columns'):
                        audit_jackpot_csv(io.StringIO(header + '\n'), game, [])

    def test_unique_optional_header_accepted(self):
        for game in ('powerball', 'mega_millions'):
            report = audit_jackpot_csv(
                io.StringIO('game,draw_date,numbers,bonus,source\n'), game, [])
            self.assertEqual(report['unique_dates'], 0)
            self.assertEqual(sum(report['counts'].values()), 0)
