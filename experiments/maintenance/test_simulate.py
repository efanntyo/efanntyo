import unittest
import json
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

    def test_nonfinite_minutes_are_rejected_before_queue_processing(self):
        for value in (float('nan'), float('inf'), -float('inf')):
            for jobs in ([(value, 10)], [(0, value)], [(480, value)]):
                with self.subTest(value=value, jobs=jobs), self.assertRaises(ValueError):
                    simulate(iter(jobs), 1)
            with self.subTest(horizon=value), self.assertRaises(ValueError):
                simulate([], 1, value)

    def test_boolean_text_and_unrepresentable_minutes_are_not_numbers(self):
        for value in (True, False, '10', None, 10 ** 1000):
            for args in [([(value, 10)], 1), ([(0, value)], 1), ([], 1, value)]:
                with self.subTest(kind=type(value).__name__), self.assertRaises(ValueError):
                    simulate(*args)

    def test_finite_operands_cannot_overflow_schedule_or_capacity(self):
        cases = [([(1e308, 1e308)], 1, 1.5e308),
                 ([(0, 1e308), (0, 1e308)], 1, 1.5e308),
                 ([], 2, 1e308), ([], 10 ** 1000, 480.0)]
        for args in cases:
            with self.subTest(technicians=args[1]), self.assertRaises(ValueError):
                simulate(*args)

    def test_finite_fractional_generator_and_strict_json_round_trip(self):
        result = simulate(iter([(0.25, 0.5), (0.25, 0.5), (1.25, 100)]), 1, 1.25)
        self.assertEqual(result['arrivals'], 2)
        self.assertEqual(result['completed_in_shift'], 2)
        self.assertEqual(result['mean_wait_minutes_all_arrivals'], 0.25)
        self.assertEqual(result['utilization_in_shift'], 0.8)
        self.assertEqual(json.loads(json.dumps(result, allow_nan=False)), result)

if __name__ == '__main__':
    unittest.main()
