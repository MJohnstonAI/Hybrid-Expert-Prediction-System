"""Independent probability and same-line PB coverage checks."""
import itertools
import math
import unittest
from collections import defaultdict
from run import SubsetModel, TOTAL, build_events, select, scenario_distribution, forecast, pb_forecast


class Checks(unittest.TestCase):
    def test_subset_probability_and_slot_enumeration(self):
        weights = [0.5, 1.0, 2.0, 3.0, 0.7, 1.5, 4.0, 0.8]
        model = SubsetModel(weights)
        universe = list(itertools.combinations(range(1, 9), 5))
        z = sum(math.prod(weights[n - 1] for n in s) for s in universe)
        self.assertAlmostEqual(z, model.z)
        self.assertAlmostEqual(sum(model.probability(s) for s in universe), 1)
        for j, slot in enumerate(model.slots()):
            for n, p in enumerate(slot, 1):
                self.assertAlmostEqual(p, sum(model.probability(s) for s in universe if s[j] == n))

    def test_joint_coverage_greedy_against_naive_enumeration(self):
        candidates = [(1, 2, 3, 4, 5), (1, 2, 3, 4, 6), (1, 2, 3, 7, 8), (10, 20, 30, 40, 50)]
        model = SubsetModel([1 + n / 100 for n in range(50)])
        pb = [0.4, 0.3] + [0.3 / 14] * 14
        events, incidence, masses = build_events(candidates, model)
        exact = [model.probability(s) for s in candidates]
        chosen = select(candidates, events, incidence, masses, pb, exact, budget=4)
        by_pb, all_main, left = defaultdict(set), set(), set(range(4))
        for row in chosen:
            def key(ib):
                i, b = ib
                new = events[i] - by_pb[b]
                return (round(pb[b] * math.fsum(masses[s] for s in sorted(new)), 14),
                        len(events[i] - all_main), round(exact[i] * pb[b], 14), -i, -b)
            i, b = max(itertools.product(sorted(left), range(16)), key=key)
            self.assertEqual(tuple(row['main']), candidates[i])
            self.assertEqual(row['powerball'], b + 1)
            by_pb[b].update(events[i])
            all_main.update(events[i])
            left.remove(i)
        self.assertGreater(sum(len(s) for s in by_pb.values()), 226)

    def test_hlr_dp_against_brute_force(self):
        model = SubsetModel([1.0] * 50)
        previous = [4, 8, 13, 37, 49]
        distribution = {r['HLR']: r['probability'] for r in scenario_distribution([model], [1], previous)}
        counts = defaultdict(int)
        for line in itertools.combinations(range(1, 51), 5):
            state = ''.join('L' if n < p else 'H' if n > p else 'R' for n, p in zip(line, previous))
            counts[state] += 1
        self.assertEqual(set(distribution), set(counts))
        for s, count in counts.items():
            self.assertAlmostEqual(distribution[s], count / TOTAL)

    def test_no_target_dependency_and_full_support(self):
        rows = [{'main_numbers': [1, 2, 3, 4, 5], 'powerball': 1},
                {'main_numbers': [10, 20, 30, 40, 50], 'powerball': 16}] * 3
        logs = [math.log(x) for x in (0.8, 0.1, 0.1)]
        _, first, _ = forecast(rows[:5], logs)
        _, pb_first, _ = pb_forecast(rows[:5], [math.log(.8), math.log(.2)])
        rows[5] = {'main_numbers': [6, 7, 8, 9, 10], 'powerball': 7}
        _, second, _ = forecast(rows[:5], logs)
        _, pb_second, _ = pb_forecast(rows[:5], [math.log(.8), math.log(.2)])
        self.assertEqual(first.marginals, second.marginals)
        self.assertEqual(pb_first, pb_second)
        self.assertAlmostEqual(sum(first.marginals), 5)
        self.assertAlmostEqual(sum(pb_first), 1)
        self.assertGreaterEqual(first.probability([6, 7, 8, 9, 10]), .5 / TOTAL)
        self.assertGreaterEqual(min(pb_first), .5 / 16)


if __name__ == '__main__':
    unittest.main()
