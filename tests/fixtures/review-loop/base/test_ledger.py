import unittest

from ledger import MAX_QUANTITY, check_line


class CheckLineTest(unittest.TestCase):
    def test_accepts_a_normal_line(self):
        check_line(2, 250)

    def test_rejects_zero_quantity(self):
        with self.assertRaises(ValueError):
            check_line(0, 250)

    def test_rejects_too_many(self):
        with self.assertRaises(ValueError):
            check_line(MAX_QUANTITY + 1, 250)

    def test_rejects_negative_price(self):
        with self.assertRaises(ValueError):
            check_line(1, -1)


if __name__ == '__main__':
    unittest.main()
