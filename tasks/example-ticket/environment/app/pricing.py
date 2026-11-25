def total_price(items, discount_percent=0):
    """Sum of price * qty, minus a percentage discount, rounded to 2 decimals."""
    subtotal = sum(i["price"] for i in items)  # BUG: ignores qty
    return round(subtotal - subtotal * discount_percent, 2)  # BUG: percent not divided by 100
