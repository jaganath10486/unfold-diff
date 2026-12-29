import unittest

from shop.cart import total


class Total(unittest.TestCase):
    def test_a_small_order_pays_for_shipping(self):
        self.assertEqual(total({"tea": 1}), {"goods": 450, "shipping": 500, "total": 950})

    def test_a_large_order_ships_free(self):
        self.assertEqual(total({"kettle": 1, "mug": 1})["shipping"], 0)


if __name__ == "__main__":
    unittest.main()
