import unittest

from factory.cli import parse_spec

SPEC = """# Spec
Do a thing.

## Predicted files
- `app/calc.py`
- tests/test_calc.py

## Open questions
%s
"""


class ParseSpecTest(unittest.TestCase):
    def test_paths_and_no_questions(self):
        for none in ("None", "none.", "- None"):
            with self.subTest(none):
                paths, oq = parse_spec(SPEC % none)
                self.assertEqual(paths, ["app/calc.py", "tests/test_calc.py"])
                self.assertFalse(oq)

    def test_questions_detected(self):
        self.assertTrue(parse_spec(SPEC % "- Which rounding mode?")[1])

    def test_missing_questions_section_is_no_questions(self):
        self.assertFalse(parse_spec("## Predicted files\n- a.py\n")[1])


if __name__ == "__main__":
    unittest.main()
