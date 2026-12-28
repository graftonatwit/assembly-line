import unittest

from app.csvline import parse_line


class Hidden(unittest.TestCase):
    def test_fields(self):
        self.assertEqual(parse_line('a, b ,,"c,d"'), ["a", " b ", "", "c,d"])
        self.assertEqual(parse_line('"say ""hi""",x'), ['say "hi"', "x"])
        self.assertEqual(parse_line(""), [""])
        self.assertEqual(parse_line('a,'), ["a", ""])
        self.assertEqual(parse_line('""'), [""])

    def test_errors(self):
        for bad in ['"abc', '"a"b', 'a"b', 'a,"']:
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                parse_line(bad)
