"""Shared scenario runner. Contains no reference answers or store rules."""
import json
import sys
import unittest
from pathlib import Path

PRODUCTS = ('promo_milk', 'bread', 'milk', 'wine', 'apple', 'water')
FIELDS = ('entry', 'basket', 'checkout')


def validate_case(case):
    c = case['customer']
    assert isinstance(c['name'], str) and c['name'].strip(), 'Customer name is required'
    assert type(c['age']) is int and 0 <= c['age'] <= 120, 'Age must be 0–120'
    assert type(c['arrival_minute']) is int and 0 <= c['arrival_minute'] < 1440, 'Invalid arrival time'
    for items in (c['shopping_list'], case['available_products']):
        assert isinstance(items, (list, tuple)) and all(p in PRODUCTS for p in items), 'Invalid products'
    assert set(case) == {'customer', 'available_products'}, 'Unexpected scenario fields'


def normalize_expected(expected):
    assert set(expected) == set(FIELDS), 'Specify all three expected outputs'
    assert type(expected['entry']) is bool, 'Expected entry must be Boolean'
    assert isinstance(expected['basket'], (list, tuple)) and all(p in PRODUCTS for p in expected['basket']), 'Invalid expected basket'
    n = expected['checkout']
    assert n is None or (type(n) is int and n in (1, 2, 3)), 'Invalid expected selection'
    return {'entry': expected['entry'], 'basket': list(expected['basket']), 'checkout': n}


def run_case(case, module=None):
    if module is None:
        import solution as module
    validate_case(case)
    data = case['customer']
    customer = module.Customer(**{**data, 'shopping_list': tuple(data['shopping_list'])})
    entry = module.can_enter(customer)
    if type(entry) is not bool:
        raise TypeError('can_enter must return a Boolean')
    if not entry:
        return {'entry': False, 'basket': [], 'checkout': None}
    basket = module.build_basket(customer, tuple(case['available_products']))
    if not isinstance(basket, (tuple, list)) or any(p not in PRODUCTS for p in basket):
        raise TypeError('build_basket must return a sequence of product IDs')
    basket = tuple(basket)
    selected = module.choose_checkout(customer, basket)
    if selected is not None and (type(selected) is not int or selected not in (1, 2, 3)):
        raise TypeError('choose_checkout must return a checkout number or None')
    return {'entry': entry, 'basket': list(basket), 'checkout': selected}


def assert_case(test, case, expected):
    test.assertEqual(run_case(case), normalize_expected(expected))


def json_suite(path='my_tests.json'):
    records = json.loads(Path(path).read_text(encoding='utf-8'))
    class CustomerTests(unittest.TestCase):
        pass
    def make(record):
        def test(self):
            assert_case(self, record['case'], record['expected'])
        return test
    for i, record in enumerate(records):
        setattr(CustomerTests, f'test_{i:04d}', make(record))
    return unittest.defaultTestLoader.loadTestsFromTestCase(CustomerTests)


if __name__ == '__main__':
    # A separate process loads the latest saved solution for each visual test.
    import contextlib
    try:
        case = json.load(sys.stdin)
        with contextlib.redirect_stdout(sys.stderr):
            actual = run_case(case)
        print(json.dumps({'actual': actual}))
    except Exception as exc:
        print(json.dumps({'error': f'{type(exc).__name__}: {exc}'}))
