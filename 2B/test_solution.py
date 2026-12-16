"""Create your own order tests. One method = one complete scenario."""
import unittest
from testing import assert_case


class MyTests(unittest.TestCase):
    # Copy this structure and fill in your own inputs and expected outputs.
    # Rename each method with a unique descriptive name starting with test_.
    #
    # def test_my_scenario(self):
    #     case = {'order': {'name': ..., 'products': (...)}}
    #     expected = {'weight': ..., 'boxes': [...], 'shipping': ...}
    #     assert_case(self, case, expected)
    pass

    def test_my_scenario(self):
        case = {'order': {'name': ..., 'products': (...)}}
        expected = {'weight': ..., 'boxes': [...], 'shipping': ...}
        assert_case(self, case, expected)

if __name__ == '__main__':
    unittest.main(verbosity=2)
