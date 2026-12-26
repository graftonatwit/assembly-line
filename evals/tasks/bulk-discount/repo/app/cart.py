from app.pricing import line_total


def total(lines):
    """Total in cents for (sku, price_cents, quantity) lines."""
    return sum(line_total(price, qty) for _, price, qty in lines)
