import unittest

from app.duration import parse_duration
from app.jobs import Job


class Hidden(unittest.TestCase):
    def test_parse(self):
        self.assertEqual(parse_duration("1h30m"), 5400)
        self.assertEqual(parse_duration("90m"), 5400)
        self.assertEqual(parse_duration("1h5s"), 3605)

    def test_bad(self):
        for bad in ["", "1m1h", "1h1h", "1.5h", "-1s", "1 h", "h", "5", "1h\n"]:
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                parse_duration(bad)

    def test_job(self):
        self.assertEqual(Job("a", "2m").every, 120)
        self.assertTrue(Job("a", 5).due(0, 5))
        for bad in [0, -1, "0s"]:
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                Job("a", bad)
