import pathlib
import sqlite3
import tempfile
import unittest
from archive_backup import backup

class SnapshotTests(unittest.TestCase):
    def test_preservation_and_no_overwrite(self):
        with tempfile.TemporaryDirectory() as directory:
            src = pathlib.Path(directory) / "source.sqlite"
            dst = pathlib.Path(directory) / "backup.sqlite"
            db = sqlite3.connect(src)
            db.execute("CREATE TABLE draws(game TEXT, draw_date TEXT, session TEXT, numbers TEXT, bonus TEXT, multiplier TEXT, source TEXT)")
            db.execute("INSERT INTO draws VALUES(?,?,?,?,?,?,?)", ("michigan_daily_3","2000-01-01","midday","007","","","synthetic test"))
            db.commit()
            db.close()
            backup(src, dst)
            db = sqlite3.connect(dst)
            self.assertEqual(db.execute("SELECT numbers FROM draws").fetchone(), ("007",))
            db.close()
            with self.assertRaises(FileExistsError):
                backup(src, dst)
