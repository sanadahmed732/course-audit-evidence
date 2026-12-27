def read_price(text):
    price = float(text)
    if price <= 0:
        raise ValueError(f"price must be more than 0, not {price}")
    return price
def add_prices(texts):
    total = 0
    skipped = 0
    for text in texts:
        try:
            total += read_price(text)
        except Exception:
            skipped += 1
    return total, skipped
