"""Create your own customer tests. One method = one complete scenario."""
import unittest
from testing import assert_case


class MyTests(unittest.TestCase):
    # Copy this structure and fill in your own inputs and expected outputs.
    # Rename each method with a unique descriptive name starting with test_.
    #
    # def test_my_scenario(self):
    #     case = {
    #         'customer': {'name': ..., 'age': ..., 'arrival_minute': ...,
    #                      'shopping_list': (...)},
    #         'available_products': (...),
    #         'checkouts': (
    #             {'number': 1, 'kind': ..., 'is_open': ..., 'queue': (...)},
    #             {'number': 2, 'kind': ..., 'is_open': ..., 'queue': (...)},
    #             {'number': 3, 'kind': ..., 'is_open': ..., 'queue': (...)},
    #         ),
    #     }
    #     expected = {'entry': ..., 'basket': [...],
    #                 'eligible': [...], 'checkout': ...}
    #     assert_case(self, case, expected)
    pass


if __name__ == '__main__':
    unittest.main(verbosity=2)
