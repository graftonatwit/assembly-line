import re

FIELD = re.compile(r'("(?:[^"]|"")*"|[^",]*)(,|$)')


def parse_line(line):
    fields, pos = [], 0
    while True:
        m = FIELD.match(line, pos)
        if not m:
            raise ValueError("bad quoting")
        raw = m.group(1)
        fields.append(raw[1:-1].replace('""', '"') if raw.startswith('"') else raw)
        if not m.group(2):
            return fields
        pos = m.end()
