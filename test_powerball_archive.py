import sqlite3
from contextlib import closing
import tempfile
import unittest
from pathlib import Path
from datetime import date
from powerball_archive import load_powerball_archive

class ArchiveTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.path=Path(self.tmp.name)/"draws.sqlite"

    def seed(self, rows):
        with closing(sqlite3.connect(self.path)) as db, db:
            db.execute("CREATE TABLE draws(game TEXT, draw_date TEXT, session TEXT, numbers TEXT, bonus TEXT)")
            db.executemany("INSERT INTO draws VALUES(?,?,?,?,?)",rows)

    def test_missing_does_not_create(self):
        self.assertEqual(load_powerball_archive(self.path),[])
        self.assertFalse(self.path.exists())

    def test_filter_and_order(self):
        self.seed([
            ("powerball","2026-11-25","evening","68 43 57 58 23","12"),
            ("powerball","2008-01-01","evening","1 2 3 4 5","1"),
            ("mega_millions","2026-11-24","evening","1 2 3 4 5","1"),
            ("powerball","2012-01-18","evening","1 2 3 4 59","35")])
        before=self.path.read_bytes()
        self.assertEqual(load_powerball_archive(self.path),[
            (date(2012,1,18),(1,2,3,4,59),35),
            (date(2026,11,25),(23,43,57,58,68),12)])
        self.assertEqual(self.path.read_bytes(),before)

    def test_bad_values(self):
        self.seed([("powerball","2026-11-25","evening","1 2 3 4 5","27")])
        with self.assertRaises(ValueError): load_powerball_archive(self.path)

    def test_duplicate_date(self):
        row=("powerball","2026-11-25","evening","1 2 3 4 5","12")
        self.seed([row,row])
        with self.assertRaises(ValueError): load_powerball_archive(self.path)

if __name__ == "__main__":
    unittest.main()
