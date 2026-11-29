import unittest
from simulate import events, simulate

class SimulationTests(unittest.TestCase):
    def test_known_queue(self):
        result = simulate([(0, 10), (0, 10)], 1, 15)
        self.assertEqual(result['mean_wait_minutes_all_arrivals'], 5)
        self.assertEqual(result['completed_in_shift'], 1)
        self.assertEqual(result['unfinished_at_shift_end'], 1)
        self.assertEqual(result['utilization_in_shift'], 1)

    def test_parallel_service(self):
        result = simulate([(0, 10), (0, 10)], 2, 15)
        self.assertEqual(result['completed_in_shift'], 2)
        self.assertEqual(result['mean_wait_minutes_all_arrivals'], 0)

    def test_seeded_capacity_comparison(self):
        jobs = events()
        self.assertEqual(jobs, events())
        results = [simulate(jobs, n) for n in (1, 2, 3)]
        self.assertTrue(all(0 <= r['utilization_in_shift'] <= 1 for r in results))
        self.assertGreaterEqual(results[0]['mean_wait_minutes_all_arrivals'], results[-1]['mean_wait_minutes_all_arrivals'])

    def test_empty_and_outside_horizon(self):
        self.assertEqual(simulate([], 1)['arrivals'], 0)
        self.assertEqual(simulate([(480, 10)], 1)['arrivals'], 0)

    def test_invalid_input(self):
        for args in [([], 0), ([(0, -1)], 1), ([(-1, 1)], 1)]:
            with self.assertRaises(ValueError):
                simulate(*args)

if __name__ == '__main__':
    unittest.main()
