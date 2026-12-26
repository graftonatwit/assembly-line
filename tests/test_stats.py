import unittest

from app.stats import mean, median, mode, spread, stdev, variance

DATA = [2, 4, 4, 4, 5, 5, 7, 9]


class TestStats(unittest.TestCase):
    def test_mean(self):
        self.assertEqual(mean([1, 2, 3, 4]), 2.5)
        self.assertEqual(mean([5]), 5)

    def test_median(self):
        self.assertEqual(median([3, 1, 2]), 2)
        self.assertEqual(median([1, 2, 3, 4]), 2.5)
        self.assertEqual(median([7]), 7)

    def test_median_no_mutation(self):
        data = [3, 1, 2]
        median(data)
        self.assertEqual(data, [3, 1, 2])

    def test_mode(self):
        self.assertEqual(mode([1, 2, 2, 3]), 2)
        self.assertEqual(mode([4]), 4)

    def test_mode_tie(self):
        self.assertEqual(mode([3, 1, 3, 1, 2]), 1)

    def test_variance_stdev(self):
        self.assertEqual(variance(DATA), 4)
        self.assertEqual(stdev(DATA), 2)

    def test_single_item(self):
        self.assertEqual(variance([3]), 0)
        self.assertEqual(stdev([3]), 0)

    def test_spread(self):
        self.assertEqual(spread(DATA), 1.5)
        # Skewed data: deviating from the mean would give 3, not 2.
        self.assertEqual(spread([1, 1, 1, 9]), 2)

    def test_spread_single_item(self):
        self.assertEqual(spread([3]), 0)

    def test_spread_no_mutation(self):
        data = [3, 1, 2]
        spread(data)
        self.assertEqual(data, [3, 1, 2])

    def test_empty(self):
        for f in (mean, median, mode, variance, stdev, spread):
            with self.assertRaises(ValueError) as ctx:
                f([])
            self.assertEqual(str(ctx.exception), "empty")


if __name__ == "__main__":
    unittest.main()
