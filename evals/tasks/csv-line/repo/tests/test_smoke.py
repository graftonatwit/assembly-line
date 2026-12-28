import unittest


class TestSmoke(unittest.TestCase):
    def test_import(self):
        import app  # noqa: F401
