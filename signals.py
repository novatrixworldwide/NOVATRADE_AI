from market_data import get_candles
from indicators import calculate_indicators
from strategy import generate_signal

def get_full_signal(symbol="EURUSD"):
    df = get_candles(symbol)
    if df is None or len(df) < 250:
        return {"symbol": symbol, "signal": "WAIT", "reason": "Not enough data"}

    df = calculate_indicators(df)
    result = generate_signal(df)
    result["symbol"] = symbol
    result["price"] = round(float(df.iloc[-1]["close"]), 5)
    return result