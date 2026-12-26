import unittest

from app.cache import Cache


class Hidden(unittest.TestCase):
    def setUp(self):
        self.now = 0
        self.cache = Cache(2, 10, lambda: self.now)

    def test_read_does_not_extend(self):
        self.cache.set("a", 1)
        self.now = 9
        self.assertEqual(self.cache.get("a"), 1)
        self.now = 10
        self.assertIsNone(self.cache.get("a"))
        self.assertEqual(len(self.cache), 0)

    def test_get_refreshes_use(self):
        self.cache.set("a", 1)
        self.cache.set("b", 2)
        self.cache.get("a")
        self.cache.set("c", 3)
        self.assertIsNone(self.cache.get("b"))
        self.assertEqual(self.cache.get("a"), 1)

    def test_expired_goes_first(self):
        self.cache.set("a", 1)
        self.now = 5
        self.cache.set("b", 2)
        self.cache.get("a")
        self.now = 11
        self.cache.set("c", 3)
        self.assertEqual(self.cache.get("b"), 2)

    def test_overwrite_and_capacity(self):
        self.cache.set("a", 1)
        self.cache.set("b", 2)
        self.cache.set("a", 3)
        self.assertEqual((len(self.cache), self.cache.get("b")), (2, 2))
        with self.assertRaises(ValueError):
            Cache(0, 1, lambda: 0)
