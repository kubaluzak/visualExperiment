# The Checkout Challenge

## Your task

Implement the three functions in `solution.py`.
Create your own tests, run them and improve your implementation.

Do not change the supplied data classes, function signatures
or testing infrastructure.

## Store rules

1. From 12:00 inclusive until 14:00 exclusive, only customers
   aged 65 or older may enter.
   Everyone may enter outside this period.

2. Skip unavailable products. Keep the order and duplicates
   of the remaining products.
   Availability is a yes/no flag per product type,
   not a stock count. No substitutions.

3. Customers must be at least 18 to buy wine.

4. Promotional milk (`promo_milk`) is only for customers
   aged 65 or older, maximum two units per customer.
   Regular milk (`milk`) has no age or quantity limit.

5. There are exactly three fixed checkouts.
   All three checkouts are always open.

   | Checkout | Name | Customer age |
   |---|---|---|
   | 1 | Children | 0-17 |
   | 2 | Adults | 18-64 |
   | 3 | Seniors | 65 or older |

   Customers must use the checkout assigned to their age group.
   There are no queues or other checkout restrictions.

6. If the final basket is empty, return `None`
   instead of a checkout number.

## Data and functions

### Customer

```python
Customer(name, age, arrival_minute, shopping_list)
```

- `name`: customer name.
- `age`: age from 0 to 120.
- `arrival_minute`: minutes since midnight.
- `shopping_list`: tuple of product IDs.

For example, 14:00 is represented as 840 minutes.

### Products

| Product | ID |
|---|---|
| Promotional milk | `promo_milk` |
| Regular milk | `milk` |
| Bread | `bread` |
| Wine | `wine` |
| Apple | `apple` |
| Water | `water` |

### Functions to implement

| Function | Return value |
|---|---|
| `can_enter(customer)` | Boolean |
| `build_basket(customer, available_products)` | Tuple of product IDs, in order |
| `choose_checkout(customer, basket)` | Checkout number or `None` |

The runner calls the three functions in order.

When entry is denied, shopping does not run.
The reported basket is empty and the selected checkout is None.

The choose_checkout function receives the customer
and their final basket.

Every scenario is independent.
Product availability resets for every customer.

Determine all three expected outputs yourself.
The testing tool does not calculate the correct answer for you.

Create as many tests as you need.

## Getting started in Codespaces

Open the terminal at the repository root:

```bash
cd 1A
python supermarket.py
```

Open the Ports tab in Codespaces.

Find port 8000 and select **Open in Browser**.

Keep the port private and the server running.

Open `solution.py` in the editor.

## Create and run tests

1. Click **+ Add** in the application.

2. Enter the customer name, age, arrival time,
   shopping list and available products.

3. Define your expected results:
   - Whether the customer can enter.
   - Expected final basket.
   - Expected selected checkout.

4. Click **Save test**.

5. Save your changes to `solution.py`.

6. Select a customer and click **Run & animate**.

7. Inspect the expected and actual outputs.

8. Improve your implementation and rerun your tests.

Your tests are saved automatically in `my_tests.json`.

## Running options

### Run & animate

Runs the selected customer test and visually demonstrates
the behaviour produced by your implementation.

### Skip animation

Stops the current animation.

### Run all tests

Runs every saved customer test without animation.

## Understanding test results

- Green check mark: expected and actual results match.
- Red cross: expected and actual results differ.
- Exclamation mark: execution error.
- Grey circle: the test has not been run.

A passing test only shows agreement with your expectations.
It does not necessarily mean your expectations are correct.

## End of experiment

Work independently using only your assigned testing tool.
Follow the instructor's time limit.

Do not access the other group or the final evaluator
before instructed.

When time ends:

1. Save your code and tests.
2. Stop editing.
3. Obtain `finish.py` from the instructor.
4. Place it in your group folder.
5. Run:

```bash
python finish.py
```

Show the results to the instructor.

Do not change your submission after evaluation.