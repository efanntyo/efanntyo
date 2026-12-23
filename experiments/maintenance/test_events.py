"""Synthetic workload-generator contract, before scheduling or RNG draws."""
import unittest
from simulate import events


class EventGeneratorTests(unittest.TestCase):
    def test_invalid_horizon_rejected_even_for_zero_jobs(self):
        for horizon in [0,-1,float('nan'),float('inf'),-float('inf'),True,False,'480',None,10**1000]:
            for count in [0,2]:
                with self.subTest(kind=type(horizon).__name__,count=count):
                    with self.assertRaises(ValueError):events(horizon=horizon,count=count)

    def test_count_must_be_plain_nonnegative_integer(self):
        for count in [-1,True,False,1.0,1.5,'2',None]:
            with self.subTest(count=count):
                with self.assertRaises(ValueError):events(count=count)

    def test_zero_and_fractional_horizon_keep_deterministic_workload(self):
        self.assertEqual(events(count=0),[])
        expected=[(0.32383276483316237,14.525475217735057),
                  (0.5358820043066892,20.970667507377566),
                  (0.6509344730398537,12.173088600026283)]
        self.assertEqual(events(seed=7,horizon=1,count=3),expected)
        self.assertEqual(events(seed=7,horizon=1,count=3),events(seed=7,horizon=1,count=3))
        jobs=events(seed=7,horizon=0.5,count=3)
        self.assertEqual(len(jobs),3)
        self.assertTrue(all(0<=a<=0.5 and 10<=d<=40 for a,d in jobs))
