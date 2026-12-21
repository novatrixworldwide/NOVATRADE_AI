def generate_signal(df):
    if len(df) < 250:
        return {
            "signal": "WAIT",
            "reason": "Insufficient market data"
        }

    latest = df.iloc[-1]
    previous = df.iloc[-2]
    buy_score = 0
    sell_score = 0

    # 1. EMA trend analysis
    if latest["EMA_50"] > latest["EMA_200"]:
        buy_score += 1
    elif latest["EMA_50"] < latest["EMA_200"]:
        sell_score += 1

    # 2. RSI analysis
    if 50 < latest["RSI"] < 70:
        buy_score += 1
    elif 30 < latest["RSI"] < 50:
        sell_score += 1

    # 3. MACD analysis
    if (
        latest["MACD"] > latest["MACD_SIGNAL"]
        and previous["MACD"] <= previous["MACD_SIGNAL"]
    ):
        buy_score += 2
    elif (
        latest["MACD"] < latest["MACD_SIGNAL"]
        and previous["MACD"] >= previous["MACD_SIGNAL"]
    ):
        sell_score += 2

    # 4. Price position
    if latest["close"] > latest["EMA_50"]:
        buy_score += 1
    elif latest["close"] < latest["EMA_50"]:
        sell_score += 1

    # Final decision
    if buy_score >= 3 and buy_score > sell_score:
        signal = "BUY"
    elif sell_score >= 3 and sell_score > buy_score:
        signal = "SELL"
    else:
        signal = "WAIT"

    return {
        "signal": signal,
        "buy_score": buy_score,
        "sell_score": sell_score,
        "rsi": round(latest["RSI"], 2),
        "ema_50": round(latest["EMA_50"], 5),
        "ema_200": round(latest["EMA_200"], 5),
        "atr": round(latest["ATR"], 5)
    }