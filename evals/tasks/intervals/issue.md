# Add interval merging

Add `merge(intervals)` to a new module `app/intervals.py`. It takes a list of `(start, end)`
pairs of numbers in any order and returns a list of tuples, sorted by start, with overlapping
intervals combined. Intervals that only touch, like (1, 2) and (2, 3), are combined too.
Do not modify the input. Raise `ValueError` if any interval has start greater than end.
An empty list returns an empty list. Add tests.
