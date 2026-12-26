# Add a CSV line parser

Add `parse_line(line)` to a new module `app/csvline.py`, returning the list of fields. Do not
use the `csv` module. Fields are separated by commas and spaces are kept. A field wrapped in
double quotes may contain commas, and `""` inside it means one quote. An empty line is one
empty field. Raise `ValueError` for an unclosed quote, for text after a closing quote, or for a
quote inside a field that did not start with one. Add tests.
