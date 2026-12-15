"""Tests for the conversion maths. No network needed.

    python -m unittest -v test_gold
"""

import unittest

from gold import OUNCE_IN_GRAMS, gram_price_egp, premium


class GramPriceTests(unittest.TestCase):
    def test_pure_gram_with_a_known_spot(self):
        # a spot price of exactly one ounce worth of dollars makes a pure gram
        # worth exactly one dollar, so the rate is the only variable left
        self.assertAlmostEqual(gram_price_egp(OUNCE_IN_GRAMS, 50), 50.0)

    def test_21_karat_is_seven_eighths_of_pure(self):
        self.assertAlmostEqual(gram_price_egp(OUNCE_IN_GRAMS, 50, 21), 43.75)

    def test_18_karat(self):
        self.assertAlmostEqual(gram_price_egp(OUNCE_IN_GRAMS, 50, 18), 37.5)

    def test_karat_out_of_range(self):
        for karat in (0, 25, -3):
            with self.assertRaises(ValueError):
                gram_price_egp(OUNCE_IN_GRAMS, 50, karat)

    def test_higher_rate_raises_the_price(self):
        low = gram_price_egp(3000, 48)
        high = gram_price_egp(3000, 54)
        self.assertGreater(high, low)


class PremiumTests(unittest.TestCase):
    def test_shop_above_fair(self):
        difference, percent = premium(6000, 5000)
        self.assertAlmostEqual(difference, 1000)
        self.assertAlmostEqual(percent, 20.0)

    def test_shop_at_fair(self):
        difference, percent = premium(5000, 5000)
        self.assertAlmostEqual(difference, 0)
        self.assertAlmostEqual(percent, 0)

    def test_shop_below_fair(self):
        difference, _ = premium(4500, 5000)
        self.assertLess(difference, 0)

    def test_zero_fair_price_is_rejected(self):
        with self.assertRaises(ValueError):
            premium(5000, 0)


if __name__ == "__main__":
    unittest.main()
