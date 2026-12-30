"""Reproduce the historical breakout condition without a terminal or order API."""

from dataclasses import dataclass
from math import isfinite
from typing import Literal


@dataclass(frozen=True)
class Candle:
    high: float
    low: float
    close: float

    def __post_init__(self) -> None:
        if not all(isfinite(x) for x in (self.high, self.low, self.close)):
            raise ValueError("Prices must be finite.")
        if not self.low <= self.close <= self.high:
            raise ValueError("The closing price must be inside the candle.")


def breakout(previous: Candle, completed: Candle) -> Literal["Long", "Short", "Flat"]:
    """Use the two completed candles before the current bar."""
    if completed.close > previous.high:
        return "Long"
    if completed.close < previous.low:
        return "Short"
    return "Flat"


if __name__ == "__main__":
    example = [Candle(105, 95, 100), Candle(110, 98, 107), Candle(108, 91, 92)]
    for earlier, later in zip(example, example[1:]):
        print(breakout(earlier, later))
