class Job:
    def __init__(self, name, every):
        self.name = name
        self.every = every

    def due(self, last_run, now):
        return now - last_run >= self.every
