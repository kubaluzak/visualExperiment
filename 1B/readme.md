# The Checkout Challenge

Implement the four function bodies in `solution.py`. Use Python 3.10 or later. Do not edit the data classes or function signatures. Create your own tests, run them and improve your implementation. No completed tests are supplied. Each scenario is independent: stock and queues reset for every customer.

## Store rules

1. From 12:00 inclusive until 14:00 exclusive, only customers aged 65 or older may enter. Outside this interval everyone may enter.
2. Skip unavailable products, preserving the original order and duplicates of the remaining products. Availability is a yes/no flag per product type, not a stock count. There are no substitutions.
3. Wine may be purchased from age 18 inclusive.
4. Promotional milk (`promo_milk`) is available only to customers aged 65 or older, with a maximum of two units per customer. Regular milk (`milk`) has no age or quantity limit.
5. Closed checkouts are never eligible. An empty basket has no eligible checkout. A regular checkout accepts any customer with a nonempty basket.
6. An express checkout accepts a nonempty final basket with at most three items AND no wine.
7. A priority checkout accepts customers aged 65 or older with a nonempty basket. Seniors may also use any other eligible checkout.
8. Choose the eligible checkout with the smallest sum of remaining items in its queue. Break ties with the lower checkout number, regardless of input order. Return `None` if the eligible list is empty.

## Data contracts

- `Customer(name, age, arrival_minute, shopping_list)`: time in minutes since midnight, shopping list is a tuple of product IDs.
- `Checkout(number, kind, is_open, queue)`: kind is `regular`, `express` or `priority`. Queue `(4, 2)` means two waiting customers with six items in total. `()` is an empty queue. Numbers are unique positive integers.
- Product IDs: `promo_milk`, `bread`, `milk`, `wine`, `apple`, `water`.
- `can_enter(customer)` returns a Boolean.
- `build_basket(customer, available_products)` returns a tuple of product IDs in order. Entry permission is handled separately by the runner.
- `eligible_checkouts(customer, basket, checkouts)` returns a tuple of original checkout objects. Their order does not affect correctness.
- `choose_checkout(checkouts)` receives only eligible checkouts and returns one checkout number or `None`.

## Your tests

Create independent customer scenarios. Define the inputs and expected results yourself. One test is one scenario with four expected outputs: entry (Boolean), basket (ordered sequence), eligible checkout numbers (order irrelevant), selected checkout number (or none). When entry is denied, shopping does not run; the runner reports an empty basket, no eligible checkouts and no selection. When creating a test, specify all four outputs. The shared `testing.py` runner connects the four functions in this order; it does not calculate the correct answer for you.

Each scenario may have three checkouts (numbers 1, 2, 3), with kinds, open status and queue configurable. Product availability and shopping lists are configurable, including empty lists. You may create as many tests as you need. Do not change the supplied testing infrastructure. Use only your assigned testing tool. Do not open the other group's folder or the final evaluator before time is up. At the end, stop editing when the instructor tells you and follow the final evaluation instructions.