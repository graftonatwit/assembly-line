# Let jobs take durations like 1h30m

Add `parse_duration(text)` to a new module `app/duration.py`, returning seconds as an int.
The format is one or more number-and-unit parts with units h, m and s, each at most once and in
that order, for example `1h30m`, `45s` or `90m`. Anything else raises `ValueError`, including
an empty string, spaces, signs and decimals.

`Job` in `app/jobs.py` should accept `every` either as an int of seconds, as it does now, or as
such a string. Either way `job.every` is an int. A value of zero or less raises `ValueError`.
Add tests.
