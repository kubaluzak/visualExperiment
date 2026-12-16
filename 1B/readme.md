# The Checkout Challenge

You are in Group 1B (Python Testing).

## Getting started

Open the terminal in GitHub Codespaces and run:

```bash
cd 1B
```

Open `solution.py` and `test_solution.py` in the editor.

No additional packages are required.

## Your task

Implement the three functions in `solution.py`.

Create your own test cases in `test_solution.py`.
Run your tests, identify errors and improve your implementation.

Do not modify the provided data class, function signatures or testing infrastructure.

| Function | Return value |
|---|---|
| `can_enter(customer)` | Boolean |
| `build_basket(customer, available_products)` | Tuple of product IDs |
| `choose_checkout(customer, basket)` | Checkout number or `None` |

### Input data

Each customer has:

- `name`: customer name.
- `age`: customer age.
- `arrival_minute`: minutes since midnight (14:00 = 840).
- `shopping_list`: tuple of requested product IDs.

Available product IDs:

| Product | ID |
|---|---|
| Promotional milk | `promo_milk` |
| Regular milk | `milk` |
| Bread | `bread` |
| Wine | `wine` |
| Apple | `apple` |
| Water | `water` |

All input data is valid. Customer age is between 0 and 120, arrival time is between 0 and 1439, and all product IDs are known.

Shopping lists and available product lists may be empty.

No input validation is required.

## Store rules

1. **Entry restrictions**

   From 12:00 inclusive until 14:00 exclusive, only customers aged 65 or older may enter the supermarket.

   Everyone may enter outside this period.

2. **Product availability**

   Process the shopping list from first to last.

   Skip unavailable products individually. Preserve the original order and all permitted duplicates in the final basket.

   Product availability is a yes/no flag, not a stock count. No substitutions are allowed.

3. **Wine**

   Customers must be at least 18 years old to buy wine.

   If a customer is younger than 18, skip each wine item and continue shopping.

4. **Promotional milk**

   Only customers aged 65 or older may buy promotional milk (`promo_milk`).

   A customer may buy a maximum of two units of promotional milk.

   Skip any prohibited or excess units and continue shopping.

   Regular milk (`milk`) has no age or quantity restrictions.

5. **Checkout selection**

   There are three checkouts. All are always open.

   | Checkout | Customer type | Age |
   |---|---|---|
   | 1 | Children | 0-17 |
   | 2 | Adults | 18-64 |
   | 3 | Seniors | 65 or older |

   Customers must use the checkout assigned to their age group.

   There are no queues or other checkout restrictions.

6. **Empty basket**

   If the final basket is empty, return `None` instead of a checkout number.

   Skipping a prohibited product does not prevent checkout if other products remain in the basket.

### Additional information

Each customer scenario is independent.

If entry is denied, the testing system skips shopping and checkout selection. The reported basket is empty and the checkout is `None`.

## Testing

1. Open `test_solution.py`.
2. Copy the provided commented test skeleton into a new method starting with `test_`.
3. Enter the customer details, shopping list and available products.
4. Define the expected entry, final basket and checkout.
5. Keep the `assert_case(self, case, expected)` call.
6. Save your changes to both files.
7. Run your tests.
8. Compare the expected and actual results, improve your implementation and repeat.

### Run all tests

```bash
python -m unittest -v
```

### Run a single test

```bash
python -m unittest -v test_solution.MyTests.test_name
```

Replace `test_name` with the name of your test method.

Keep all your tests in `test_solution.py`.

A passing test means that the actual result matches your expected result. It does not guarantee that your expectations are correct.

Determine the expected results yourself.

Work independently and use only your assigned testing method.