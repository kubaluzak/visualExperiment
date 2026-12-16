# The Warehouse Challenge

You are in Group 2A (Visual Testing).

## Getting started

Open the terminal in GitHub Codespaces and run:

```bash
cd 2A
python warehouse.py
```

Open the **Ports** tab, find port **8000** and click **Open in Browser**. Keep the port private and leave the server running. Open `solution.py` in the editor.

## Your task

Implement the three functions in `solution.py`. Create your own test cases, run them, identify errors and improve your implementation. Do not modify the provided data class, constants, function signatures or testing infrastructure.

| Function | Return value |
|---|---|
| `calculate_weight(order)` | Total weight in kg (`int`) |
| `pack_boxes(order)` | Tuple of boxes; each box is a tuple of product IDs |
| `calculate_shipping(total_weight, boxes)` | Shipping cost in PLN (`float`) |

An `Order` has a `name` and `products` (a tuple of product IDs). All input data is valid. Product IDs are known and the list may be empty. Products may repeat; each occurrence is a separate item. No input validation is required. Each order is independent.

## Warehouse rules

This is a simplified warehouse simulation, not a realistic packing optimization problem. Pack products sequentially, exactly as described below.

| Product ID | Weight (kg) | Fragile |
|---|---:|---|
| `book` | 1 | No |
| `laptop` | 3 | Yes |
| `monitor` | 5 | Yes |
| `chair` | 8 | No |
| `printer` | 6 | No |
| `phone` | 1 | Yes |

1. **Total weight:** Add the weight of every item in the order, including repeated products.

2. **Box capacity:** Each box may weigh at most 10 kg (exactly 10 kg is allowed).

3. **Fragile items:** Each box may contain at most one fragile item. All other items may share a box with a fragile item if the weight limit allows it.

4. **Sequential packing:** Process the order from first to last. Put the next item into the current box if both limits allow it. If either limit would be exceeded, close the current box and start a new one with that item. Never return to a closed box, reorder products, skip items or create empty boxes. All items must be packed exactly once. The result preserves the order of the boxes and the order of the items inside them.

5. **Shipping:** The total price is 5 PLN per box plus 2 PLN per kilogram. Use the `total_weight` and `boxes` passed to the function.

6. **Discount:** If the total weight is at least 20 kg, apply a 10% discount to the entire shipping price. Return the final price in PLN, rounded to two decimal places.

7. **Empty order:** Weight is 0, there are no boxes (`()`), and the shipping cost is 0.0 PLN.

The testing system calls the weight and packing functions, then passes their actual outputs to the shipping function. Determine all expected results yourself. A passing test only means that actual and expected match.

## Testing

**IMPORTANT: THE VISUALIZATION REFLECTS THE ACTUAL BEHAVIOUR OF YOUR CODE, EVEN IF YOUR IMPLEMENTATION IS INCORRECT.**

1. Click **+ Add**, name the order and add products in the desired order.
2. Enter the expected weight, expected boxes (add each box and its products yourself) and expected shipping price.
3. Click **Save test** and save changes to `solution.py`.
4. Select an order and click **Run & animate**, or use **Run all tests** without animation. **Skip animation** stops the replay.
5. Compare expected and actual results, improve your code and repeat. Tests are saved in `my_tests.json`.

Work independently and use only your assigned testing method.