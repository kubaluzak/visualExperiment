# The Checkout Challenge

## Your task

Implement four functions in `solution.py` that determine whether a customer
can enter the supermarket, what products they can buy, which checkouts they
can use, and which checkout they should choose.

Create your own test cases using the provided Python testing framework.
Use your tests to find bugs and improve your implementation.

## 1. Getting started

Open the project in GitHub Codespaces.

Open a terminal and navigate to your assigned folder:

```bash
cd 1B
```

Open the following files in the editor:

- `solution.py`: your implementation.
- `test_solution.py`: your own test cases.
- `testing.py`: the provided testing infrastructure.

You will implement your solution in `solution.py` and create
your tests in `test_solution.py`.

Do not modify `testing.py`.

No additional Python packages are required.

## 2. Store rules

### Rule 1: Reserved shopping hours

From 12:00 until 14:00, only customers aged 65 or older may enter
the supermarket.

Exactly 12:00 is inside the restricted period.
Exactly 14:00 is outside the restricted period.

Everyone may enter outside this period.

### Rule 2: Product availability

Customers may only take products that are available.

Skip unavailable products and preserve the original order of the
remaining products.

Each occurrence of a product represents one item.
Do not replace unavailable products with other products.

Availability is a yes/no flag for each product type.

### Rule 3: Wine

Customers must be at least 18 years old to purchase wine.

### Rule 4: Promotional milk

Only customers aged 65 or older may purchase promotional milk
(`promo_milk`).

Each eligible customer may purchase a maximum of two units.

Regular milk (`milk`) is available to everyone and has no quantity limit.

### Rule 5: Regular checkouts

Closed checkouts cannot be used.

Customers with an empty basket cannot use any checkout.

An open regular checkout accepts any customer with a nonempty basket.

### Rule 6: Express checkouts

An open express checkout accepts customers whose final basket:

- Contains no more than three items.
- Contains no wine.
- Is not empty.

All conditions must be satisfied.

### Rule 7: Priority checkouts

An open priority checkout accepts customers aged 65 or older
with a nonempty basket.

These customers may also use other checkouts if they meet
their requirements.

### Rule 8: Shortest waiting time

Choose the eligible checkout with the smallest total number
of items remaining in its queue.

A queue of `(4, 2)` contains six remaining items.

If two or more eligible checkouts have the same total,
choose the checkout with the lowest number.

The input order of checkouts must not affect the result.

If no eligible checkout exists, return `None`.

## 3. Data structures

### Customer

```python
Customer(
    name,
    age,
    arrival_minute,
    shopping_list
)
```

- `name`: customer name.
- `age`: customer age.
- `arrival_minute`: minutes since midnight.
- `shopping_list`: tuple of product IDs.

### Checkout

```python
Checkout(
    number,
    kind,
    is_open,
    queue
)
```

- `number`: checkout number.
- `kind`: regular, express or priority.
- `is_open`: Boolean indicating whether the checkout is open.
- `queue`: tuple containing remaining item counts.

An empty tuple `()` represents an empty queue.

### Available products

The supermarket contains the following product IDs:

| Product | ID |
|---|---|
| Promotional milk | `promo_milk` |
| Regular milk | `milk` |
| Bread | `bread` |
| Wine | `wine` |
| Apple | `apple` |
| Water | `water` |

## 4. Functions to implement

Complete the following functions in `solution.py`.

| Function | Expected return value |
|---|---|
| `can_enter(customer)` | Boolean |
| `build_basket(customer, available_products)` | Tuple of product IDs in their original order |
| `eligible_checkouts(customer, basket, checkouts)` | Tuple of original eligible Checkout objects |
| `choose_checkout(checkouts)` | Checkout number or None |

The order of eligible checkouts does not affect correctness.

The `choose_checkout` function receives only eligible checkouts.

Do not change function signatures or data classes.

## 5. Creating your own tests

Open `test_solution.py`.

A test skeleton is provided to help you create your own
customer scenarios.

For each test, configure the following input data:

- Customer name.
- Customer age.
- Arrival time.
- Shopping list.
- Available products.
- Checkout types.
- Open or closed checkouts.
- Checkout queues.
- Checkout input order.

Next, specify your expected results:

- Whether the customer should enter.
- Expected final basket.
- Expected eligible checkouts.
- Expected selected checkout.

You must determine the expected results yourself based on
the store rules.

The testing framework does not calculate the correct answer for you.

If entry is denied, the remaining expected results should be
an empty basket, no eligible checkouts and no selected checkout.

### Test structure

Each test should be a separate method whose name begins with `test_`.

Use the provided `assert_case` helper to compare the actual
results with your expected results.

Follow this structure:

```python
def test_my_scenario(self):
    case = {
        # Define customer data, available products and checkouts.
    }

    expected = {
        # Define entry, basket, eligible and checkout.
    }

    assert_case(self, case, expected)
```

This is a structural example, not a completed test.

The `case` dictionary must contain:

- `customer`
- `available_products`
- `checkouts`

The `customer` dictionary must contain:

- `name`
- `age`
- `arrival_minute`
- `shopping_list`

Each checkout dictionary must contain:

- `number`
- `kind`
- `is_open`
- `queue`

Use three checkouts numbered 1, 2 and 3.
You may configure their types and input order.

The `expected` dictionary must contain:

- `entry`: True or False.
- `basket`: ordered sequence of product IDs.
- `eligible`: sequence of eligible checkout numbers.
- `checkout`: selected checkout number or None.

Each customer represents one independent test case.
Product availability and queues reset for every customer.

You may create as many tests as you need.

## 6. Running your tests

Save your changes to `solution.py` and `test_solution.py`
before running tests.

### Run all tests

Execute the following command in the terminal:

```bash
python -m unittest -v
```

All test methods in your test suite will be executed.

### Run a single test

Use the following command, replacing `ClassName` and `test_name`
with the actual class and method names from your test file:

```bash
python -m unittest -v test_solution.ClassName.test_name
```

### Understanding results

- `ok`: actual results match expected results.
- `FAIL`: at least one actual result differs from the expected result.
- `ERROR`: an execution error occurred.

The terminal displays information about failed tests, including
differences between actual and expected results.

A passing test means that the program matches your expectations.
It does not necessarily mean that your expectations are correct.

You can edit your tests and run them again after changing your code.

## 7. Working on your solution

Use the following workflow:

1. Read the store rules.
2. Implement the functions in `solution.py`.
3. Create your own customer test cases.
4. Define the expected results.
5. Run your tests.
6. Investigate unexpected results.
7. Improve your implementation.
8. Repeat as needed.

Save all your test cases in `test_solution.py`.

## 8. Experiment restrictions

- Work independently.
- Use only your assigned testing tool.
- Follow the instructor's time limit.
- Do not modify the supplied testing infrastructure.
- Do not access the other group's folder.
- Do not access the final evaluation before instructed.

## 9. Final evaluation

When the instructor announces the end of the task:

1. Stop editing your implementation and test cases.
2. Save all your files.
3. Follow the instructor's final evaluation instructions.

The instructor will provide `finish.py`.

Place it in your assigned folder and run:

```bash
python finish.py
```

Show the final results to the instructor.

Do not modify your solution or tests after the final evaluation.

Your solution and your own test cases will be evaluated separately.