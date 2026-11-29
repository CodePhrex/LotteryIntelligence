import unittest
from datetime import date
from powerball_associations import associations, binomial_pvalues, holm_adjust

class AssociationTests(unittest.TestCase):
    def setUp(self):
        self.rows=[(date(2026,1,1),(1,2,3,4,5),1),
                   (date(2026,1,3),(1,2,6,7,8),2)]

    def test_white_pairs(self):
        result=associations(self.rows,"69/26")
        self.assertEqual(len(result),69*68//2)
        self.assertEqual(sum(r["observed"] for r in result),20)
        first=result[0]
        self.assertEqual(first["observed"],2)
        self.assertAlmostEqual(first["expected"],2*20/(69*68))
        self.assertIsNone(first["phi"])
        self.assertTrue(all(r["p"]<=r["holm_p"]<=1 for r in result))

    def test_cross_pairs(self):
        result=associations(self.rows,"69/26","white-red")
        self.assertEqual(len(result),69*26)
        self.assertEqual(sum(r["observed"] for r in result),10)
        self.assertAlmostEqual(result[0]["expected"],2*5/(69*26))
        self.assertEqual(next(r for r in result if r["first"]==3 and r["second"]==1)["phi"],1)

    def test_exact_and_holm(self):
        for a,b in zip(binomial_pvalues(2,.5),[.5,1,.5]):
            self.assertAlmostEqual(a,b)
        for a,b in zip(holm_adjust([.01,.04,.03]),[.03,.06,.06]):
            self.assertAlmostEqual(a,b)

    def test_validation(self):
        with self.assertRaises(ValueError): associations([],"69/26")
        with self.assertRaises(ValueError): associations(self.rows,"59/35")
