import yfinance as yf
import pandas as pd

YAHOO_MAP = {
    "EURUSD": "EURUSD=X",
    "GBPUSD": "GBPUSD=X",
    "USDJPY": "USDJPY=X",
    "USDCAD": "USDCAD=X",
    "AUDUSD": "AUDUSD=X",
    "USDCHF": "USDCHF=X",
}

TIMEFRAME_MAP = {
    "M15": "15m",
    "H1": "60m",
    "H4": "60m",
}

def get_candles(symbol, timeframe="M15", count=300):
    ticker = YAHOO_MAP.get(symbol, symbol)
    interval = TIMEFRAME_MAP.get(timeframe, "15m")
    # H4: fetch H1 and resample to H4
    if timeframe == "H4":
        df = yf.download(ticker, period="5d", interval="60m", progress=False, auto_adjust=True)
        if df is None or len(df) == 0:
            return None
        if isinstance(df.columns, pd.MultiIndex):
            df.columns = df.columns.get_level_values(0)
        df.columns = [c.lower() for c in df.columns]
        df = df.rename(columns={"close": "close", "open": "open", "high": "high", "low": "low", "volume": "tick_volume"})
        # resample to 4H
        df.index = pd.to_datetime(df.index)
        ohlc = {"open": "first", "high": "max", "low": "min", "close": "last", "tick_volume": "sum"}
        df = df.resample("4h").agg(ohlc).dropna()
        return df.tail(count)
    df = yf.download(ticker, period="5d" if interval == "15m" else "60d", interval=interval, progress=False, auto_adjust=True)
    if df is None or len(df) == 0:
        return None
    if isinstance(df.columns, pd.MultiIndex):
        df.columns = df.columns.get_level_values(0)
    df.columns = [c.lower() for c in df.columns]
    df = df.rename(columns={"volume": "tick_volume"})
    for col in ["open", "high", "low", "close", "tick_volume"]:
        if col not in df.columns:
            df[col] = 0
    return df.tail(count)

def connect_mt5():
    return True

def close_mt5():
    return True