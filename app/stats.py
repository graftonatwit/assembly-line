"""Basic descriptive statistics."""

import math
from collections import Counter


def _check(values):
    if not values:
        raise ValueError("empty")


def mean(values):
    """Return the arithmetic mean of a non-empty list."""
    _check(values)
    return sum(values) / len(values)


def median(values):
    """Return the median of a non-empty list without mutating it."""
    _check(values)
    s = sorted(values)
    n = len(s)
    mid = n // 2
    if n % 2:
        return s[mid]
    return (s[mid - 1] + s[mid]) / 2


def mode(values):
    """Return the most frequent value; the smallest one on a tie."""
    _check(values)
    counts = Counter(values)
    top = max(counts.values())
    return min(v for v, c in counts.items() if c == top)


def variance(values):
    """Return the population variance of a non-empty list."""
    m = mean(values)
    return sum((v - m) ** 2 for v in values) / len(values)


def stdev(values):
    """Return the population standard deviation of a non-empty list."""
    return math.sqrt(variance(values))


def spread(values):
    """Return the mean absolute deviation from the median of a non-empty list."""
    m = median(values)
    return sum(abs(v - m) for v in values) / len(values)
