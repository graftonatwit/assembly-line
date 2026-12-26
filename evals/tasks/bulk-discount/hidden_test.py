import unittest

from app.cart import total


class Hidden(unittest.TestCase):
    def test_split_lines(self):
        self.assertEqual(total([("a", 100, 6), ("b", 50, 1), ("a", 100, 4)]), 950)

    def test_below_threshold(self):
        self.assertEqual(total([("a", 100, 9)]), 900)

    def test_half_rounds_up(self):
        self.assertEqual(total([("a", 25, 11)]), 248)
        self.assertEqual(total([("a", 5, 5), ("a", 5, 8)]), 59)

    def test_empty(self):
        self.assertEqual(total([]), 0)
