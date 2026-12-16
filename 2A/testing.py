"""Shared scenario runner. No reference answers or packing rules."""
import json
import math
import sys
import unittest
from pathlib import Path

PRODUCTS = ('book', 'laptop', 'monitor', 'chair', 'printer', 'phone')
FIELDS = ('weight', 'boxes', 'shipping')


def require(condition, message):
    if not condition:
        raise ValueError(message)


def valid_products(items):
    return isinstance(items, (list, tuple)) and all(p in PRODUCTS for p in items)


def validate_case(case):
    require(isinstance(case, dict) and set(case) == {'order'}, 'Specify order')
    order = case['order']
    require(isinstance(order, dict) and set(order) == {'name', 'products'}, 'Invalid order fields')
    require(isinstance(order['name'], str) and order['name'].strip(), 'Order name is required')
    require(valid_products(order['products']), 'Invalid products')


def normalize_expected(expected):
    require(isinstance(expected, dict) and set(expected) == set(FIELDS), 'Specify all three expected outputs')
    weight, boxes, shipping = (expected[k] for k in FIELDS)
    require(type(weight) is int and weight >= 0, 'Weight must be a nonnegative integer')
    require(isinstance(boxes, (list, tuple)) and all(valid_products(b) for b in boxes), 'Boxes must contain product sequences')
    require(type(shipping) in (int, float) and math.isfinite(shipping) and shipping >= 0, 'Shipping must be a nonnegative finite number')
    # Normalize insignificant binary floating point noise, not incorrect cents.
    return {'weight': weight, 'boxes': [list(b) for b in boxes], 'shipping': round(float(shipping), 9)}


def run_case(case, module=None):
    if module is None:
        import solution as module
    validate_case(case)
    data = case['order']
    order = module.Order(data['name'], tuple(data['products']))
    weight = module.calculate_weight(order)
    boxes = module.pack_boxes(order)
    if type(weight) is not int or weight < 0:
        raise TypeError('calculate_weight must return a nonnegative integer')
    if not isinstance(boxes, (list, tuple)) or not all(valid_products(b) for b in boxes):
        raise TypeError('pack_boxes must return nested product sequences')
    boxes = tuple(tuple(b) for b in boxes)
    shipping = module.calculate_shipping(weight, boxes)
    return normalize_expected({'weight': weight, 'boxes': boxes, 'shipping': shipping})


def assert_case(test, case, expected):
    test.assertEqual(run_case(case), normalize_expected(expected))


def json_suite(path='my_tests.json'):
    records = json.loads(Path(path).read_text(encoding='utf-8'))
    class OrderTests(unittest.TestCase):
        pass
    def make(record):
        def test(self):
            assert_case(self, record['case'], record['expected'])
        return test
    for i, record in enumerate(records):
        setattr(OrderTests, f'test_{i:04d}', make(record))
    return unittest.defaultTestLoader.loadTestsFromTestCase(OrderTests)


if __name__ == '__main__':
    import contextlib
    try:
        case = json.load(sys.stdin)
        with contextlib.redirect_stdout(sys.stderr):
            actual = run_case(case)
        print(json.dumps({'actual': actual}))
    except Exception as exc:
        print(json.dumps({'error': f'{type(exc).__name__}: {exc}'}))
