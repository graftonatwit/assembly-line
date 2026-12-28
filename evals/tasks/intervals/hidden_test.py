import unittest

from app.intervals import merge


class Hidden(unittest.TestCase):
    def test_merge(self):
        data = [(8, 10), (1, 3), (2, 6), (6, 7), (11, 11)]
        self.assertEqual(merge(data), [(1, 7), (8, 10), (11, 11)])
        self.assertEqual(data[0], (8, 10))

    def test_contained(self):
        self.assertEqual(merge([[1, 9], [2, 3]]), [(1, 9)])

    def test_empty_and_invalid(self):
        self.assertEqual(merge([]), [])
        with self.assertRaises(ValueError):
            merge([(1, 2), (5, 4)])
