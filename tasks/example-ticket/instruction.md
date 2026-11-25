# Ticket: order total is wrong

Customers report wrong totals in `/app/pricing.py`:

- Ordering 3 × 10.00 shows 10.00 instead of 30.00.
- A 10 % discount on 100.00 shows -900.00 instead of 90.00.

Fix `total_price` so it multiplies by `qty` and treats `discount_percent` as a percentage.
Keep the function signature. Add tests to `/app/test_pricing.py`.
