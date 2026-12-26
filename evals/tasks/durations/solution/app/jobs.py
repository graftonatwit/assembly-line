from app.duration import parse_duration


class Job:
    def __init__(self, name, every):
        self.name = name
        self.every = parse_duration(every) if isinstance(every, str) else every
        if self.every <= 0:
            raise ValueError("every must be positive")

    def due(self, last_run, now):
        return now - last_run >= self.every
