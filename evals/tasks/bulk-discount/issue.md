# Bulk discount is missed when an item is on two lines

`total(lines)` in `app/cart.py` should give 10% off a SKU once the order holds 10 or more units
of it, counting all lines with that SKU together. Today each line is counted on its own.
Prices are whole cents and the result must be whole cents: round the discounted amount once
per SKU, halves up. Two lines with the same SKU always have the same price.
