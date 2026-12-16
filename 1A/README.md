# The Checkout Challenge

## Your task

Implement the four functions in `solution.py`. Create your own tests,
run them and improve your implementation.

Do not change the supplied data classes, function signatures
or testing infrastructure.

## Store rules

1. From 12:00 inclusive until 14:00 exclusive, only customers
   aged 65 or older may enter.
   Everyone may enter outside this period.

2. Skip unavailable products. Keep the order and duplicates
   of the remaining products.
   Availability is a yes/no flag per product type, not a stock count.
   No substitutions.

3. Customers must be at least 18 to buy wine.

4. Promotional milk (`promo_milk`) is only for customers aged 65
   or older, maximum two units per customer.
   Regular milk (`milk`) has no age or quantity limit.

5. There are exactly three fixed checkouts:

   | Checkout | Name | Eligible customers |
   |---|---|---|
   | 1 | Children | Ages 0–17 and seniors |
   | 2 | Adults | Ages 18–64 and seniors |
   | 3 | Seniors | Ages 65 and older |

   Customers aged 65 or older can use any of the three checkouts.
   All three checkouts are always open.
   There are no basket-size or product-type restrictions at checkouts.

6. A customer with an empty basket cannot use any checkout.

7. Choose the eligible checkout with the fewest total items waiting
   to be scanned, not the fewest waiting people.
   If tied, choose the lower checkout number.
   If there are no eligible checkouts, return `None`.

## Data and functions

### Customer

`Customer(name, age, arrival_minute, shopping_list)`

- `name`: customer name.
- `age`: age from 0 to 120.
- `arrival_minute`: minutes since midnight (14:00 = 840).
- `shopping_list`: tuple of product IDs.

### Checkout

`Checkout(number, queue)`

- `number`: 1, 2 or 3.
- `queue`: tuple of remaining item counts.

A queue of `(4, 2)` means two waiting people with six items in total.
An empty tuple `()` means nobody is waiting.

All scenarios supply checkouts 1, 2, 3 in that order.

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
| `eligible_checkouts(customer, basket, checkouts)` | Tuple of original eligible checkout objects |
| `choose_checkout(checkouts)` | Checkout number or `None` |

The order of eligible checkouts does not matter.

The runner calls the four functions in order.
When entry is denied, shopping does not run.
The reported basket and eligible checkouts are empty,
and selection is `None`.

`choose_checkout` receives only eligible checkouts.

Every scenario is independent: products and queues reset.

Determine all four expected outputs yourself.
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

Edit `solution.py` in the editor.

## Create and run tests

1. Click **+ Add** in the application.

2. Enter the customer name, age, arrival time,
   shopping list and available products.

3. Set the queues for the three fixed checkouts.
   Enter positive counts separated by commas.
   Leave the queue blank if nobody is waiting.

4. Define your expected results:
   - Whether the customer can enter.
   - Final basket, preserving product order.
   - Eligible checkout numbers.
   - Selected checkout number or None.

5. Click **Save test**.

6. Save `solution.py`, select a customer
   and click **Run & animate**.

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