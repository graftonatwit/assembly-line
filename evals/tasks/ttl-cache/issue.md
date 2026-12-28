# Add an LRU cache with expiry

Add `Cache(capacity, ttl, clock)` to a new module `app/cache.py`. `clock` is a function that
returns the current time in seconds. Methods: `set(key, value)`, `get(key)` (returns None for
a missing or expired key) and `len(cache)` (live entries only).

An entry expires once `ttl` seconds have passed since it was last set; reading it does not
extend that. Both `get` and `set` make a key the most recently used. When a `set` would exceed
capacity, expired entries are dropped first, then the least recently used one.
Raise `ValueError` if capacity is less than 1. Add tests.
