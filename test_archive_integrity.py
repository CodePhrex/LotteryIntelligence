import unittest
from archive_integrity import audit_daily

class ArchiveIntegrityTests(unittest.TestCase):
    def test_preserves_zero_and_sessions(self):
        rows = [{"date":"2020-01-01","session":s,"number":"007"} for s in ("midday","evening")]
        self.assertEqual(audit_daily(rows,3), {"issues":[],"unique_keys":2,"missing_keys":[],"unexpected_keys":[]})
    def test_conflict_duplicate_and_gap(self):
        row = {"date":"2020-01-01","session":"midday","number":"0001"}
        result = audit_daily([row,row,dict(row,number="0002"),dict(row,number=1)],4,[("2020-01-01","evening")])
        self.assertEqual(result["issues"],[(2,"duplicate"),(3,"conflict"),(4,"invalid_number")])
        self.assertEqual(result["missing_keys"],[("2020-01-01","evening")])
    def test_invalid_date_and_session(self):
        self.assertEqual(audit_daily([{"date":"2020-02-30"},{"date":"2020-01-01","session":"unknown"}],3)["issues"],[(1,"invalid_date"),(2,"invalid_session")])

if __name__ == "__main__":
    unittest.main()
