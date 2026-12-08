import pathlib
import sqlite3
import tempfile
import unittest
from contextlib import closing
from backup_verify import verify_backup


class BackupVerificationTests(unittest.TestCase):
    def test_counts_and_readonly(self):
        with tempfile.TemporaryDirectory() as directory:
            path = pathlib.Path(directory) / "backup.sqlite"
            with closing(sqlite3.connect(path)) as db:
                db.execute("CREATE TABLE draws(game TEXT, draw_date TEXT, session TEXT, numbers TEXT, bonus TEXT, multiplier TEXT, source TEXT)")
                db.execute("INSERT INTO draws VALUES(?,?,?,?,?,?,?)", ("michigan_daily_3", "2000-01-01", "midday", "007", "", "", "synthetic test"))
                db.commit()
            before = path.read_bytes()
            self.assertEqual(verify_backup(path), {"michigan_daily_3": 1})
            self.assertEqual(path.read_bytes(), before)

    def test_missing_and_incompatible(self):
        with tempfile.TemporaryDirectory() as directory:
            path = pathlib.Path(directory) / "missing.sqlite"
            with self.assertRaises(FileNotFoundError):
                verify_backup(path)
            self.assertFalse(path.exists())
            with closing(sqlite3.connect(path)) as db:
                db.execute("CREATE TABLE unrelated(id INTEGER)")
            with self.assertRaises(sqlite3.DatabaseError):
                verify_backup(path)

    def test_corrupt(self):
        with tempfile.TemporaryDirectory() as directory:
            path = pathlib.Path(directory) / "bad.sqlite"
            path.write_bytes(b"not a database")
            with self.assertRaises(sqlite3.DatabaseError):
                verify_backup(path)
