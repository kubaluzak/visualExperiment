# The Checkout Challenge: Group 1A

You are in Group 1A (visual testing). In Codespaces, start the application first:

```bash
cd 1A
python supermarket.py
```

Open port 8000 from the **Ports** tab using **Open in Browser**. Keep the port private and leave the server running. Open `solution.py` in the editor.

## Store rules

1. From 12:00 inclusive until 14:00 exclusive, only customers aged 65 or older may enter. Everyone may enter outside this period.

2. Process the shopping list from first to last. Skip unavailable products individually. Keep the original order and all permitted duplicates in the final basket. Availability is a yes/no flag per product type, not a stock count. No substitutions.

3. Customers must be at least 18 to buy wine. If a customer is younger than 18, skip each wine item and continue shopping.

4. Promotional milk (`promo_milk`) is only for customers aged 65 or older, maximum two units per customer. Skip each promotional milk item that is not allowed, including any units above the limit, and continue shopping. Regular milk (`milk`) has no age or quantity limit.

5. There are exactly three fixed checkouts, all always open. Customers aged 0-17 must use checkout 1 (Children), ages 18-64 must use checkout 2 (Adults), and ages 65 or older must use checkout 3 (Seniors). There are no queues or other checkout restrictions.

6. If the final basket is empty after applying all shopping rules, return `None` instead of a checkout number. Otherwise, select the checkout based on age. A skipped product does not prevent checkout when other products remain.

## Your task

Implement the three functions in `solution.py`. Do not change their signatures, the data class or the testing infrastructure.

| Function | Returns |
|---|---|
| `can_enter(customer)` | `bool` |
| `build_basket(customer, available_products)` | Tuple of product IDs in order |
| `choose_checkout(customer, basket)` | Checkout number or `None` |

- `Customer(name, age, arrival_minute, shopping_list)`: time in minutes since midnight (14:00 = 840); shopping list is a tuple of product IDs.
- Product IDs: `promo_milk`, `bread`, `milk`, `wine`, `apple`, `water`.
- All inputs are valid: age 0-120, time 0-1439, non-empty name and known product IDs. Lists may be empty. No input validation is required.
- Each scenario is independent. If entry is denied, the runner skips the other functions and reports an empty basket and `None` checkout.
- Determine all expected results yourself. A passing test only means actual and expected match.

## Testing

1. Click **+ Add**, enter a customer, shopping list and available products.
2. Set expected entry, basket and checkout; click **Save test**.
3. Save `solution.py`. Select a customer and click **Run & animate**, or use **Run all tests** without animation. **Skip animation** stops the replay.
4. Compare actual and expected values, improve your code and repeat. Tests are saved in `my_tests.json`.

## Finish

Work independently using only your assigned tool.

At the time limit, save your work and stop editing. The instructor will make `finish.py` available at the repository root.

From the `1A` folder, run:

```bash
python ../finish.py
```

Show the terminal results to the instructor.

A detailed report is saved locally as `results.json`; nothing is uploaded.

Do not edit your submission after evaluation.