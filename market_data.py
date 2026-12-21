import MetaTrader5 as mt5
import pandas as pd

def get_candles(symbol="EURUSD", timeframe=mt5.TIMEFRAME_M15, n=500):
    # Initialize MT5 if not already
    if not mt5.initialize():
        print("MT5 initialize failed")
        return None

    rates = mt5.copy_rates_from_pos(symbol, timeframe, 0, n)
    if rates is None:
        print(f"Failed to get rates for {symbol}")
        return None

    df = pd.DataFrame(rates)
    df['time'] = pd.to_datetime(df['time'], unit='s')
    return df

def get_live_price(symbol="EURUSD"):
    if not mt5.initialize():
        return None
    tick = mt5.symbol_info_tick(symbol)
    if tick is None:
        return None
    return {
        "symbol": symbol,
        "bid": tick.bid,
        "ask": tick.ask,
        "spread": round(tick.ask - tick.bid, 5)
    }