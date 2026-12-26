from app.pricing import BULK_UNITS


def total(lines):
    """Total in cents for (sku, price_cents, quantity) lines."""
    skus = {}
    for sku, price, qty in lines:
        skus[sku] = (price, skus.get(sku, (price, 0))[1] + qty)
    result = 0
    for price, qty in skus.values():
        cents = price * qty
        result += (cents * 9 + 5) // 10 if qty >= BULK_UNITS else cents
    return result
