"""Shared scenario runner. Contains no reference answers or store rules."""
import json
import sys
import unittest
from pathlib import Path

PRODUCTS = ('promo_milk', 'bread', 'milk', 'wine', 'apple', 'water')
KINDS = ('regular', 'express', 'priority')
FIELDS = ('entry', 'basket', 'eligible', 'checkout')


def validate_case(case):
    c = case['customer']
    assert isinstance(c['name'], str) and c['name'].strip(), 'Customer name is required'
    assert type(c['age']) is int and 0 <= c['age'] <= 120, 'Age must be 0–120'
    assert type(c['arrival_minute']) is int and 0 <= c['arrival_minute'] < 1440, 'Invalid arrival time'
    for items in (c['shopping_list'], case['available_products']):
        assert isinstance(items, (list, tuple)) and all(p in PRODUCTS for p in items), 'Invalid products'
    cs = case['checkouts']
    assert len(cs) == 3 and {q['number'] for q in cs} == {1, 2, 3}, 'Use checkout numbers 1, 2, 3'
    for q in cs:
        assert type(q['number']) is int and q['kind'] in KINDS and type(q['is_open']) is bool, 'Invalid checkout'
        assert isinstance(q['queue'], (list, tuple)) and all(type(n) is int and n >= 1 for n in q['queue']), 'Queue values must be positive integers'


def normalize_expected(expected):
    assert set(expected) == set(FIELDS), 'Specify all four expected outputs'
    assert type(expected['entry']) is bool, 'Expected entry must be Boolean'
    assert isinstance(expected['basket'], (list, tuple)) and all(p in PRODUCTS for p in expected['basket']), 'Invalid expected basket'
    e = expected['eligible']
    assert isinstance(e, (list, tuple)) and all(type(n) is int and n in (1, 2, 3) for n in e) and len(set(e)) == len(e), 'Invalid expected eligible numbers'
    n = expected['checkout']
    assert n is None or (type(n) is int and n in (1, 2, 3)), 'Invalid expected selection'
    return {'entry': expected['entry'], 'basket': list(expected['basket']), 'eligible': sorted(e), 'checkout': n}


def run_case(case, module=None):
    if module is None:
        import solution as module
    validate_case(case)
    data = case['customer']
    customer = module.Customer(**{**data, 'shopping_list': tuple(data['shopping_list'])})
    checkouts = tuple(module.Checkout(**{**q, 'queue': tuple(q['queue'])}) for q in case['checkouts'])
    entry = module.can_enter(customer)
    if type(entry) is not bool:
        raise TypeError('can_enter must return a Boolean')
    if not entry:
        return {'entry': False, 'basket': [], 'eligible': [], 'checkout': None}
    basket = module.build_basket(customer, tuple(case['available_products']))
    if not isinstance(basket, (tuple, list)) or any(p not in PRODUCTS for p in basket):
        raise TypeError('build_basket must return a sequence of product IDs')
    basket = tuple(basket)
    eligible = module.eligible_checkouts(customer, basket, checkouts)
    if not isinstance(eligible, (tuple, list)) or any(not any(q is c for c in checkouts) for q in eligible):
        raise TypeError('eligible_checkouts must return original checkout objects')
    selected = module.choose_checkout(tuple(eligible))
    if selected is not None and (type(selected) is not int or selected not in (1, 2, 3)):
        raise TypeError('choose_checkout must return a checkout number or None')
    return {'entry': entry, 'basket': list(basket), 'eligible': sorted(q.number for q in eligible), 'checkout': selected}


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
