import unittest

from app.calc import (
    absolute,
    add,
    average,
    clamp,
    divide,
    double,
    is_even,
    is_negative,
    is_positive,
    modulo,
    multiply,
    negate,
    percent,
    power,
    round_to,
    subtract,
)


class CalcTest(unittest.TestCase):
    def test_add(self):
        self.assertEqual(add(2, 3), 5)

    def test_divide(self):
        self.assertEqual(divide(6, 3), 2)

    def test_divide_by_zero(self):
        with self.assertRaises(ValueError):
            divide(1, 0)

    def test_modulo(self):
        self.assertEqual(modulo(7, 3), 1)
        self.assertEqual(modulo(6, 3), 0)

    def test_modulo_by_zero(self):
        for a in (0, 1):
            with self.assertRaises(ValueError) as ctx:
                modulo(a, 0)
            self.assertEqual(str(ctx.exception), "modulo by zero")

    def test_multiply(self):
        self.assertEqual(multiply(2, 3), 6)
        self.assertEqual(multiply(5, 0), 0)
        self.assertEqual(multiply(-2, 3), -6)

    def test_subtract(self):
        self.assertEqual(subtract(5, 3), 2)
        self.assertEqual(subtract(3, 5), -2)
        self.assertEqual(subtract(4, 0), 4)

    def test_negate(self):
        self.assertEqual(negate(3), -3)
        self.assertEqual(negate(-2), 2)

    def test_double(self):
        self.assertEqual(double(3), 6)
        self.assertEqual(double(0), 0)
        self.assertEqual(double(-1.5), -3.0)

    def test_power(self):
        self.assertEqual(power(2, 3), 8)
        self.assertEqual(power(5, 0), 1)
        self.assertEqual(power(2, -1), 0.5)

    def test_percent(self):
        self.assertEqual(percent(1, 4), 25.0)
        self.assertEqual(percent(50, 200), 25)

    def test_percent_whole_zero(self):
        for part in (0, 1):
            with self.assertRaises(ValueError) as ctx:
                percent(part, 0)
            self.assertEqual(str(ctx.exception), "whole is zero")

    def test_round_to_typical(self):
        self.assertEqual(round_to(3.14159, 2), 3.14)
        self.assertEqual(round_to(3.7), 4)
        self.assertIsInstance(round_to(3.7), int)
        self.assertIsInstance(round_to(3.14159, 2), float)

    def test_round_to_ties(self):
        self.assertEqual(round_to(0.5), 1)
        self.assertEqual(round_to(1.5), 2)
        self.assertEqual(round_to(2.5), 3)
        self.assertEqual(round_to(2.675, 2), 2.68)

    def test_round_to_negative(self):
        self.assertEqual(round_to(-2.5), -3)
        self.assertEqual(round_to(-1.234, 1), -1.2)

    def test_round_to_negative_places(self):
        self.assertEqual(round_to(1250, -2), 1300)

    def test_round_to_invalid(self):
        for bad in (float("nan"), float("inf"), "1", None, True):
            with self.assertRaises(ValueError):
                round_to(bad)
        with self.assertRaises(ValueError):
            round_to(1.5, 1.5)

    def test_clamp_inside(self):
        self.assertEqual(clamp(5, 0, 10), 5)
        self.assertEqual(clamp(0, 0, 10), 0)
        self.assertEqual(clamp(10, 0, 10), 10)

    def test_clamp_below(self):
        self.assertEqual(clamp(-1, 0, 10), 0)

    def test_clamp_above(self):
        self.assertEqual(clamp(11, 0, 10), 10)

    def test_clamp_low_above_high(self):
        with self.assertRaises(ValueError) as ctx:
            clamp(1, 5, 0)
        self.assertEqual(str(ctx.exception), "low above high")

    def test_average(self):
        self.assertEqual(average([1, 2, 3, 4]), 2.5)
        self.assertEqual(average([5]), 5)

    def test_average_empty(self):
        with self.assertRaises(ValueError) as ctx:
            average([])
        self.assertEqual(str(ctx.exception), "empty")

    def test_absolute(self):
        self.assertEqual(absolute(5), 5)
        self.assertEqual(absolute(-5), 5)
        self.assertEqual(absolute(0), 0)

    def test_is_even(self):
        self.assertIs(is_even(0), True)
        self.assertIs(is_even(2), True)
        self.assertIs(is_even(3), False)
        self.assertIs(is_even(-4), True)

    def test_is_positive(self):
        self.assertIs(is_positive(1), True)
        self.assertIs(is_positive(0), False)
        self.assertIs(is_positive(-1), False)

    def test_is_negative(self):
        self.assertIs(is_negative(-1), True)
        self.assertIs(is_negative(0), False)
        self.assertIs(is_negative(1), False)


if __name__ == "__main__":
    unittest.main()
