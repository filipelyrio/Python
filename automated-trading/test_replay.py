from unittest import TestCase

from replay import Candle, breakout


class ReplayTests(TestCase):
    def test_both_directions_and_strict_boundaries(self):
        previous = Candle(105, 95, 100)
        for close, expected in [
            (106, "Long"),
            (94, "Short"),
            (105, "Flat"),
            (95, "Flat"),
        ]:
            with self.subTest(close=close):
                self.assertEqual(breakout(previous, Candle(110, 90, close)), expected)

    def test_invalid_prices(self):
        for close in [float("nan"), 111]:
            with self.assertRaises(ValueError):
                Candle(110, 90, close)
