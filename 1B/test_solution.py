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
    #     }
    #     expected = {'entry': ..., 'basket': [...],
    #                 'checkout': ...}
    #     assert_case(self, case, expected)
    pass

    def test_my_scenario(self):
        case = {
            'customer': {'name': ..., 'age': ..., 'arrival_minute': ...,
                         'shopping_list': (...)},
            'available_products': (...),
        }
        expected = {'entry': ..., 'basket': [...],
                    'checkout': ...}
        assert_case(self, case, expected)


if __name__ == '__main__':
    unittest.main(verbosity=2)
