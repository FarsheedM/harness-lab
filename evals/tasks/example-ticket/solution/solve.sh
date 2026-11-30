#!/bin/bash
# Reference fix. Check the task itself with:  uv run harbor run -p evals/tasks/example-ticket -a oracle
cat > /app/pricing.py <<'EOF'
def total_price(items, discount_percent=0):
    """Sum of price * qty, minus a percentage discount, rounded to 2 decimals."""
    subtotal = sum(i["price"] * i["qty"] for i in items)
    return round(subtotal * (1 - discount_percent / 100), 2)
EOF
