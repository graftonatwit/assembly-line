BULK_UNITS = 10


def line_total(price_cents, quantity):
    cents = price_cents * quantity
    if quantity >= BULK_UNITS:
        cents = round(cents * 0.9)
    return cents
