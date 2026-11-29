import unittest
from datetime import date
from powerball_research import *

class PowerballResearchTests(unittest.TestCase):
    def test_eras(self):
        self.assertEqual(era(date(2012,1,17)),"59/39")
        self.assertEqual(era(date(2012,1,18)),"59/35")
        self.assertEqual(era(date(2015,10,6)),"59/35")
        self.assertEqual(era(date(2015,10,7)),"69/26")

    def test_odds(self):
        self.assertAlmostEqual(match_probability(5),1/292201338,places=17)
        for rules in ERAS:
            self.assertAlmostEqual(sum(match_probability(k,c,rules)
                for k in range(6) for c in ("yes","no")),1)
        self.assertAlmostEqual(repeated_probability(.1,2),.19)
        self.assertEqual(repeated_probability(1,10),1)

    def test_import(self):
        raw=dict(draw_date="2026-11-25",n1="23",n2="43",n3="57",n4="58",n5="68",n6="12")
        rows=parse_rows([raw])
        self.assertEqual(rows[0][1],(23,43,57,58,68))
        with self.assertRaises(ValueError): parse_rows([raw,raw])
        with self.assertRaises(ValueError): parse_rows([dict(raw,n6="27")])
        with self.assertRaises(ValueError): parse_rows([dict(raw,n1="43")])
        w,r=frequencies(rows,"69/26")
        self.assertEqual(sum(w.values()),5)
        self.assertEqual(sum(r.values()),1)
        self.assertEqual(audit_ticket(rows,[23,43,57,58,68],12,"69/26")[5,True],1)
        self.assertEqual(sum(patterns(rows)[1].values()),10)
        a=goodness_of_fit(rows,"69/26","white",20,42)
        self.assertEqual(a,goodness_of_fit(rows,"69/26","white",20,42))
        self.assertTrue(0<a[1]<=1)

if __name__=="__main__":
    unittest.main()
