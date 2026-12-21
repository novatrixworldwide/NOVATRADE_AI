import numpy as np

def get_trend(df):
    row = df.iloc[-1]
    if row["EMA_50"] > row["EMA_200"] and row["close"] > row["EMA_50"]:
        return "BULLISH"
    elif row["EMA_50"] < row["EMA_200"] and row["close"] < row["EMA_50"]:
        return "BEARISH"
    return "NEUTRAL"

def generate_signal(m15, h1=None, h4=None):

    if h1 is None:
        h1 = m15
    if h4 is None:
        h4 = m15
    result = { 
        "signal": "WAIT",
        "reason": "Market confirmation pending"
    }
    # Check sufficient data
    for name, df in [("M15", m15), ("H1", h1), ("H4", h4)]:
        if df is None or len(df) < 210:
            result["reason"] = f"Insufficient {name} data"
            return result
    latest = m15.iloc[-1]
    required = [
        "close", "EMA_50", "EMA_200",
        "RSI", "MACD", "MACD_SIGNAL",
        "ATR", "ADX", "PLUS_DI", "MINUS_DI"
    ]
    if any(col not in m15.columns for col in required):
        result["reason"] = "Missing indicators"
        return result
    values = latest[required].to_numpy(dtype=float)
    if not np.isfinite(values).all():
        result["reason"] = "Invalid indicator values"
        return result
    # =================================
    # MULTI-TIMEFRAME CONFIRMATION
    # =================================
    h4_trend = get_trend(h4)
    h1_trend = get_trend(h1)
    m15_trend = get_trend(m15)
    # Higher timeframe disagreement
    if h4_trend != h1_trend:
        result["reason"] = "H4 and H1 trend disagreement"
        return result
    if h4_trend == "NEUTRAL":
        result["reason"] = "Higher timeframe trend unclear"
        return result
    # =================================
    # M15 MOMENTUM CONFIRMATION
    # =================================
    buy_score = 0
    sell_score = 0
    if h4_trend == "BULLISH":
        buy_score += 2
    elif h4_trend == "BEARISH":
        sell_score += 2
    if h1_trend == "BULLISH":
        buy_score += 2
    elif h1_trend == "BEARISH":
        sell_score += 2
    if m15_trend == "BULLISH":
        buy_score += 1
    elif m15_trend == "BEARISH":
        sell_score += 1
    # RSI
    if 50 < latest["RSI"] < 70:
        buy_score += 1
    elif 30 < latest["RSI"] < 50:
        sell_score += 1
    # MACD
    if latest["MACD"] > latest["MACD_SIGNAL"]:
        buy_score += 1
    elif latest["MACD"] < latest["MACD_SIGNAL"]:
        sell_score += 1
    # ADX and directional movement
    if latest["ADX"] >= 20:
        if latest["PLUS_DI"] > latest["MINUS_DI"]:
            buy_score += 1
        elif latest["MINUS_DI"] > latest["PLUS_DI"]:
            sell_score += 1
    # =================================
    # FINAL SIGNAL
    # =================================
    price = float(latest["close"])
    atr = float(latest["ATR"])
    if atr <= 0 or price <= 0:
        result["reason"] = "Invalid price or ATR"
        return result
    if (
        h4_trend == "BULLISH"
        and h1_trend == "BULLISH"
        and buy_score >= 6
        and buy_score > sell_score
    ):
        signal = "BUY"
    elif (
        h4_trend == "BEARISH"
        and h1_trend == "BEARISH"
        and sell_score >= 6
        and sell_score > buy_score
    ):
        signal = "SELL"
    else:
        result.update({
            "buy_score": buy_score,
            "sell_score": sell_score,
            "reason": "Insufficient market confirmation"
        })
        return result
    # =================================
    # ENTRY, STOP LOSS AND TAKE PROFIT
    # =================================
    if signal == "BUY":
        sl = price - (atr * 1.5)
        tp = price + (atr * 3.0)
    else:
        sl = price + (atr * 1.5)
        tp = price - (atr * 3.0)
    # =================================
    # FINAL RESULT
    # =================================
    return {
        "signal": signal,
        "entry": round(price, 5),
        "stop_loss": round(sl, 5),
        "take_profit": round(tp, 5),
        "risk_reward": "1:2",
        "buy_score": buy_score,
        "sell_score": sell_score,
        "h4_trend": h4_trend,
        "h1_trend": h1_trend,
        "m15_trend": m15_trend,
        "rsi": round(float(latest["RSI"]), 2),
        "adx": round(float(latest["ADX"]), 2),
        "atr": round(atr, 5),
        "signal_quality": f"{max(buy_score, sell_score)}/8"
    }