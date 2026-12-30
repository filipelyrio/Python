# WIN scalper

Historical study of five-minute candles, breakout signals and pending orders for an expired futures contract. The original loop reads order state before repeated submissions, so it can act on stale data. The module blocks execution before connecting to a terminal. No account, backtest or performance claim is included.

## Reading the original design

The [English source](win_scalper.py) retains the five-minute data request, the three-bar window, the long and short branches, the midpoint calculation and the four functions for creating and modifying pending orders. The [2022 source revision](https://github.com/filipelyrio/Python/tree/fdaaa23/Projeto_Day_Trader_Automatizado) records the earlier implementation.

The logic looks at the last completed close relative to the preceding high and low. Touching a boundary does not count as a breakout. The third, still-forming candle was used later in price selection. The historical loop does not refresh the position count, compares a price with an order-state code and uses string slicing to round prices. Its request dictionaries also use the nonstandard key `double price`. These details are retained for study. The script remains disabled.

## Offline extension

[replay.py](replay.py) isolates the original signal condition. It uses illustrative candles, has no broker dependency and produces no orders. From this directory run the following.

```sh
python replay.py
python -m unittest -v test_replay
```

The tests cover both directions, equality at each boundary and invalid prices. They do not assess profitability or execution quality.
