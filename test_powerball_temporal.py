import unittest
from datetime import date
from powerball_temporal import scheduled,next_draw,temporal_summary,recurrence,overlap_test

class TemporalTests(unittest.TestCase):
    def setUp(self):
        self.rows=[(date(2021,8,18),(1,2,3,4,5),1),
                   (date(2021,8,21),(1,2,6,7,8),1),
                   (date(2021,8,23),(1,9,10,11,12),2),
                   (date(2021,8,28),(1,13,14,15,16),2)]

    def test_schedule_change(self):
        self.assertFalse(scheduled(date(2021,8,16)))
        self.assertTrue(scheduled(date(2021,8,23)))
        self.assertEqual(next_draw(date(2021,8,21)),date(2021,8,23))

    def test_missing_and_overlap(self):
        s=temporal_summary(self.rows,"69/26")
        self.assertEqual(s["missing"],1)
        self.assertEqual(s["transitions"],2)
        self.assertEqual(s["overlap"],[0,1,1,0,0,0])
        self.assertEqual(s["red_repeats"],1)
        self.assertAlmostEqual(sum(s["expected"]),2)
        self.assertEqual(s["off_schedule"],0)

    def test_recurrence(self):
        g=recurrence(self.rows,"69/26","white",1)
        self.assertEqual(g["gaps"],[1,1])
        self.assertAlmostEqual(g["expected_mean"],69/5)
        self.assertEqual(recurrence(self.rows,"69/26","red",1)["gaps"],[1])

    def test_simulation(self):
        a=overlap_test(self.rows,"69/26",20,42)
        self.assertEqual(a,overlap_test(self.rows,"69/26",20,42))
        self.assertTrue(0<a[1]<=1)
        with self.assertRaises(ValueError): overlap_test(self.rows[:1],"69/26")

    def test_off_schedule(self):
        s=temporal_summary(self.rows+[(date(2021,8,22),(1,2,3,4,5),1)],"69/26")
        self.assertEqual(s["off_schedule"],1)
        self.assertEqual(s["transitions"],1)
