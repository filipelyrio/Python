"""Historical WIN scalper exercise."""

import MetaTrader5 as mt5
import pandas as pd
import time
import pytz
from datetime import datetime

pd.set_option("display.max_columns", 500)
pd.set_option("display.width", 1500)

timezone = pytz.timezone("ETC/UTC")


market_open = pd.Timestamp(datetime.today().strftime("%Y-%m-%d") + "-09:05:00")
market_close = pd.Timestamp(datetime.today().strftime("%Y-%m-%d") + "-17:30:00")

raise RuntimeError("Historical example. Broker connection disabled.")

instrument = "WINM22"
quantity = 1
stop_loss = 250
take_profit = 50


def buy_order(instrument, quantity, price):
    print("ORDER BUY SENT")
    lot = float(quantity)
    symbol = instrument
    point = mt5.symbol_info(symbol).point

    deviation = 0

    request = {
        "action": mt5.TRADE_ACTION_PENDING,
        "symbol": symbol,
        "volume": lot,
        "type": mt5.ORDER_TYPE_BUY_LIMIT,
        "double price": price,
        "sl": price - stop_loss * point,
        "tp": price + take_profit * point,
        "deviation": deviation,
        "magic": 42,
        "comment": "Order Buy Sent",
        "type_time": mt5.ORDER_TIME_GTC,
        "type_filling": mt5.ORDER_FILLING_RETURN,
    }

    result = mt5.order_send(request)
    return result


def sell_order(instrument, quantity, price):
    print("ORDER SELL SENT")
    lot = float(quantity)
    symbol = instrument
    point = mt5.symbol_info(symbol).point

    deviation = 0

    request = {
        "action": mt5.TRADE_ACTION_PENDING,
        "symbol": symbol,
        "volume": lot,
        "type": mt5.ORDER_TYPE_SELL_LIMIT,
        "double price": price,
        "sl": price + stop_loss * point,
        "tp": price - take_profit * point,
        "deviation": deviation,
        "magic": 42,
        "comment": "Order Sell Sent",
        "type_time": mt5.ORDER_TIME_GTC,
        "type_filling": mt5.ORDER_FILLING_RETURN,
    }

    result = mt5.order_send(request)
    return result


def modify_buy(instrument, magic_number, quantity, price):

    print("CHANGE ORDER SENT")
    lot = float(quantity)
    symbol = instrument
    point = mt5.symbol_info(symbol).point

    deviation = 0

    request = {
        "action": mt5.TRADE_ACTION_MODIFY,
        "symbol": symbol,
        "volume": lot,
        "type": mt5.ORDER_TYPE_BUY_LIMIT,
        "double price": price,
        "sl": price - stop_loss * point,
        "tp": price + take_profit * point,
        "deviation": deviation,
        "magic": magic_number,
        "comment": "Order Buy Modified",
        "type_time": mt5.ORDER_TIME_GTC,
        "type_filling": mt5.ORDER_FILLING_RETURN,
    }

    result = mt5.order_send(request)
    return


def modify_sell(instrument, magic_number, quantity, price):

    print("CHANGE ORDER SENT")
    lot = float(quantity)
    symbol = instrument
    point = mt5.symbol_info(symbol).point

    deviation = 0

    request = {
        "action": mt5.TRADE_ACTION_MODIFY,
        "symbol": symbol,
        "volume": lot,
        "type": mt5.ORDER_TYPE_SELL_LIMIT,
        "double price": price,
        "sl": price + stop_loss * point,
        "tp": price - take_profit * point,
        "deviation": deviation,
        "magic": magic_number,
        "comment": "Order Buy Modified",
        "type_time": mt5.ORDER_TIME_GTC,
        "type_filling": mt5.ORDER_FILLING_RETURN,
    }

    result = mt5.order_send(request)
    return


current_time = pd.Timestamp(datetime.today().strftime("%H:%M"))
if current_time >= market_open and current_time <= market_close:
    minutes = 5
    bar_count = 3
    bars = mt5.copy_rates_from(
        instrument, mt5.TIMEFRAME_M5, datetime.today(), bar_count
    )
    bars_frame = pd.DataFrame(bars)
    bars_frame["time"] = pd.to_datetime(bars_frame["time"], unit="s")

    data = bars_frame[["time", "open", "high", "low", "close"]]
    data.dropna(inplace=True)
    data = data.assign(signal="")
    data.reset_index(inplace=True)
    data.drop(columns="index", inplace=True)

    for n in range(2, len(data)):
        if data.close[n - 1] > data.high[n - 2]:
            data.signal[n] = "Long"
        elif data.close[n - 1] < data.low[n - 2]:
            data.signal[n] = "Short"
        open_orders = mt5.orders_total()
        open_positions = mt5.positions_total()
        order_state = mt5.ORDER_STATE_PLACED  # review
        magic_number = 42

    while open_positions == 0:
        while data.signal[n] == "Long":
            if open_orders == 0:
                if data.close[n] >= ((data.high[n - 1] + data.low[n - 1]) / 2):
                    midpoint = (data.high[n - 1] + data.low[n - 1]) / 2
                    price = float(str(midpoint)[:-3] + "0")
                    buy_order(instrument, quantity, price)
                    print(f"Order BUY at {price}")
                elif data.close[n] < ((data.high[n - 1] + data.low[n - 1]) / 2):
                    price = data.close[n]
                    buy_order(instrument, quantity, price)
                    print(f"Order BUY at {price}")
            else:
                if data.close[n] > order_state:
                    midpoint = (data.high[n - 1] + data.low[n - 1]) / 2
                    price = float(str(midpoint)[:-3] + "0")
                    side = "Buy"
                    magic_number = magic_number
                    modify_buy(instrument, magic_number, quantity, price)
                    print(f"Order BUY at {price}")
                    time.sleep(1)

        while data.signal[n] == "Short":
            if open_orders == 0:
                if data.close[n] <= ((data.high[n - 1] + data.low[n - 1]) / 2):
                    midpoint = (data.high[n - 1] + data.low[n - 1]) / 2
                    price = float(str(midpoint)[:-3] + "0")
                    sell_order(instrument, quantity, price)
                    print(f"Order SELL at {price}")
                elif data.close[n] > ((data.high[n - 1] + data.low[n - 1]) / 2):
                    price = data.close[n]
                    sell_order(instrument, quantity, price)
                    print(f"Order SELL at {price}")
            else:
                if data.close[n] < order_state:
                    midpoint = (data.high[n - 1] + data.low[n - 1]) / 2
                    price = float(str(midpoint)[:-3] + "0")
                    side = "Sell"
                    magic_number = magic_number
                    modify_sell(instrument, magic_number, quantity, price)
                    print(f"Order SELL  at {price}")
                    time.sleep(1)

    time.sleep(1)

    print(data)
