# market_data.py - Yahoo Finance only, works on Render / Linux
# No MetaTrader5 - MT5 only works on Windows

import yfinance as yf
import pandas as pd
from datetime import datetime

# Map your symbols to Yahoo symbols
SYMBOL_MAP = {
    "EURUSD": "EURUSD=X",
    "GBPUSD": "GBPUSD=X",
    "USDJPY": "USDJPY=X",
    "USDCHF": "USDCHF=X",
    "AUDUSD": "AUDUSD=X",
    "USDCAD": "USDCAD=X",
    "NZDUSD": "NZDUSD=X",
    "XAUUSD": "GC=F",      # Gold
    "XAGUSD": "SI=F",      # Silver
    "BTCUSD": "BTC-USD",
    "ETHUSD": "ETH-USD",
    "US30": "^DJI",
    "NAS100": "^IXIC",
    "SPX500": "^GSPC",
}

# Map timeframe to Yahoo interval
TIMEFRAME_MAP = {
    "M1": "1m",
    "M5": "5m",
    "M15": "15m",
    "M30": "30m",
    "H1": "60m",
    "H4": "1h",
    "D1": "1d",
    "W1": "1wk",
}

def _to_yahoo_symbol(symbol):
    s = symbol.upper().replace("/", "").replace("_", "")
    return SYMBOL_MAP.get(s, s)

def get_market_data(symbol="EURUSD", timeframe="M15", limit=500):
    """
    Returns DataFrame with: time, open, high, low, close, volume
    Works with dashboard.py
    """
    yahoo_symbol = _to_yahoo_symbol(symbol)
    interval = TIMEFRAME_MAP.get(timeframe.upper(), "15m")

    # How much history to ask for
    period_map = {"1m": "1d", "5m": "5d", "15m": "5d", "30m": "5d", "60m": "5d", "1h": "60d", "1d": "1y", "1wk": "5y"}
    period = period_map.get(interval, "60d")

    try:
        df = yf.download(yahoo_symbol, period=period, interval=interval, progress=False, auto_adjust=False)
        if df is None or df.empty:
            return None

        # yfinance sometimes returns MultiIndex columns
        if isinstance(df.columns, pd.MultiIndex):
            df.columns = [c[0] for c in df.columns]

        df = df.reset_index()
        # Rename to lowercase standard
        df.columns = [c.lower() for c in df.columns]
        # yfinance uses 'datetime' or 'date' as first col
        if "datetime" in df.columns:
            df = df.rename(columns={"datetime": "time"})
        elif "date" in df.columns:
            df = df.rename(columns={"date": "time"})

        df = df[["time", "open", "high", "low", "close", "volume"]]
        df = df.dropna()
        return df.tail(limit)

    except Exception as e:
        print(f"Error fetching {symbol}: {e}")
        return None

# Aliases - so old code still works whatever name it used
get_data = get_market_data
fetch_data = get_market_data
get_ohlc = get_market_data

def get_live_price(symbol="EURUSD"):
    """Get single live price"""
    df = get_market_data(symbol, timeframe="M1", limit=5)
    if df is not None and not df.empty:
        return float(df.iloc[-1]["close"])
    return None

if __name__ == "__main__":
    print(get_market_data("EURUSD", "M15", 5))