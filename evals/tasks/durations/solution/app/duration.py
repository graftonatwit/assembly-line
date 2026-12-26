import re

PATTERN = re.compile(r"(?:([0-9]+)h)?(?:([0-9]+)m)?(?:([0-9]+)s)?")


def parse_duration(text):
    m = PATTERN.fullmatch(text)
    if not text or not m:
        raise ValueError("bad duration")
    h, mins, s = (int(g or 0) for g in m.groups())
    return h * 3600 + mins * 60 + s
