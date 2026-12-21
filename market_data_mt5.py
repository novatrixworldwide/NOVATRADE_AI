import MetaTrader5 as mt5
import pandas as pd
from indicators import calculate_indicators

TIMEFRAMES = {
    "M15": mt5.TIMEFRAME_M15,
    "H1": mt5.TIMEFRAME_H1,
    "H4": mt5.TIMEFRAME_H4
}

def connect_mt5():
    if not mt5.initialize():
        print("MT5 connection failed:", mt5.last_error())
        return False
    print("Connected to MetaTrader 5 successfully.")
    return True

def get_timeframe_data(symbol, timeframe, bars=350):
    rates = mt5.copy_rates_from_pos(
        symbol,
        timeframe,
        1,
        bars
    )
    if rates is None or len(rates) < 210:
        print(f"Insufficient data for {symbol}")
        return None
    df = pd.DataFrame(rates)
    df["time"] = pd.to_datetime(df["time"], unit="s")
    df = calculate_indicators(df)
    return df

def get_symbol_data(symbol):
    if not mt5.symbol_select(symbol, True):
        print(f"Could not select {symbol}")
        return None
    market_data = {}
    for name, timeframe in TIMEFRAMES.items():
        df = get_timeframe_data(symbol, timeframe)
        if df is None:
            return None
        market_data[name] = df
    return market_data

def close_mt5():
    mt5.shutdown()
    print("MT5 connection closed.")