import pathlib
import sqlite3
import tempfile
import unittest
from archive_backup import backup


class BackupTests(unittest.TestCase):
    def test_snapshot_and_no_overwrite(self):
        with tempfile.TemporaryDirectory() as directory:
            root = pathlib.Path(directory)
            source, target = root / "source.sqlite", root / "backup.sqlite"
            db = sqlite3.connect(source)
            try:
                db.execute("CREATE TABLE draws(game, draw_date, session, numbers, bonus, multiplier, source)")
                db.execute("INSERT INTO draws VALUES(?,?,?,?,?,?,?)", ("test", "2000-01-01", "midday", "001", "", "", "synthetic test"))
                db.commit()
                backup(source, target)
                db.execute("DELETE FROM draws")
                db.commit()
                copy = sqlite3.connect(target)
                try:
                    self.assertEqual(copy.execute("SELECT numbers FROM draws").fetchone(), ("001",))
                finally:
                    copy.close()
                with self.assertRaises(FileExistsError):
                    backup(source, target)
            finally:
                db.close()

    def test_missing_source(self):
        with tempfile.TemporaryDirectory() as directory:
            root = pathlib.Path(directory)
            with self.assertRaises(FileNotFoundError):
                backup(root / "missing.sqlite", root / "backup.sqlite")
            self.assertFalse((root / "backup.sqlite").exists())

    def test_invalid_schema_cleanup(self):
        with tempfile.TemporaryDirectory() as directory:
            root = pathlib.Path(directory)
            source, target = root / "source.sqlite", root / "backup.sqlite"
            db = sqlite3.connect(source)
            db.close()
            with self.assertRaises(sqlite3.OperationalError):
                backup(source, target)
            self.assertEqual(list(root.iterdir()), [source])
            source.unlink()

    def test_dangling_destination_symlink_is_not_followed(self):
        with tempfile.TemporaryDirectory() as directory:
            root = pathlib.Path(directory)
            source = root / "source.sqlite"
            target = root / "backup.sqlite"
            missing = root / "unexpected.sqlite"
            with sqlite3.connect(source) as db:
                db.execute("CREATE TABLE draws(game, draw_date, session, numbers, bonus, multiplier, source)")
            db.close()
            try:
                target.symlink_to(missing)
            except (OSError, NotImplementedError) as exc:
                self.skipTest(f"Symlink creation unavailable: {exc}")
            original = source.read_bytes()
            with self.assertRaises(FileExistsError):
                backup(source, target)
            self.assertTrue(target.is_symlink())
            self.assertFalse(missing.exists())
            self.assertEqual(source.read_bytes(), original)
            self.assertEqual(set(root.iterdir()), {source, target})
