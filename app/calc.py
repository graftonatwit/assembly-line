"""Tiny sandbox app the factory builds against."""

import math
from decimal import ROUND_HALF_UP, Decimal


def add(a: float, b: float) -> float:
    return a + b


def divide(a: float, b: float) -> float:
    if b == 0:
        raise ValueError("division by zero")
    return a / b


def modulo(a: float, b: float) -> float:
    if b == 0:
        raise ValueError("modulo by zero")
    return a % b


def multiply(a: float, b: float) -> float:
    return a * b


def subtract(a: float, b: float) -> float:
    return a - b


def negate(a: float) -> float:
    return -a


def double(a: float) -> float:
    return a * 2


def absolute(a: float) -> float:
    return abs(a)


def is_even(n: int) -> bool:
    return n % 2 == 0


def is_positive(a: float) -> bool:
    return a > 0


def is_negative(a: float) -> bool:
    return a < 0


def power(a: float, b: float) -> float:
    return a**b


def clamp(value: float, low: float, high: float) -> float:
    if low > high:
        raise ValueError("low above high")
    if value < low:
        return low
    if value > high:
        return high
    return value


def average(values: list[float]) -> float:
    if not values:
        raise ValueError("empty")
    return sum(values) / len(values)


def percent(part: float, whole: float) -> float:
    if whole == 0:
        raise ValueError("whole is zero")
    return part / whole * 100


def round_to(x: float, places: int = 0) -> float:
    """Round x to `places` decimal places, ties away from zero.

    Uses the decimal repr of x, so round_to(2.675, 2) == 2.68. Returns an int
    when places == 0, otherwise a float. Raises ValueError for non-numeric,
    nan or infinite input.
    """
    if isinstance(x, bool) or not isinstance(x, (int, float)):
        raise ValueError("x must be a number")
    if isinstance(places, bool) or not isinstance(places, int):
        raise ValueError("places must be an int")
    if isinstance(x, float) and not math.isfinite(x):
        raise ValueError("x must be finite")
    quantum = Decimal(1).scaleb(-places)
    result = Decimal(repr(x)).quantize(quantum, rounding=ROUND_HALF_UP)
    return int(result) if places == 0 else float(result)
