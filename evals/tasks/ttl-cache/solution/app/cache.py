class Cache:
    def __init__(self, capacity, ttl, clock):
        if capacity < 1:
            raise ValueError("capacity below 1")
        self.capacity, self.ttl, self.clock = capacity, ttl, clock
        self.data = {}

    def _purge(self):
        now = self.clock()
        for key in [k for k, (_, end) in self.data.items() if now >= end]:
            del self.data[key]

    def set(self, key, value):
        self._purge()
        self.data.pop(key, None)
        if len(self.data) >= self.capacity:
            del self.data[next(iter(self.data))]
        self.data[key] = (value, self.clock() + self.ttl)

    def get(self, key):
        self._purge()
        if key not in self.data:
            return None
        self.data[key] = self.data.pop(key)
        return self.data[key][0]

    def __len__(self):
        self._purge()
        return len(self.data)
