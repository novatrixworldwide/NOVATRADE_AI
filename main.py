import MetaTrader5 as mt5
import time
import pandas as pd

if not mt5.initialize():
    print("MT5 failed!")
    quit()

print("=== NOVATRADE AI - PRO SIGNALS ===")
print("With TP / SL / Confidence\n")

symbols = ["EURUSD", "GBPUSD", "USDJPY", "AUDUSD", "XAUUSD"]

def get_trade(symbol):
    rates = mt5.copy_rates_from_pos(symbol, mt5.TIMEFRAME_M1, 0, 50)
    if rates is None or len(rates) < 25:
        return None
    df = pd.DataFrame(rates)
    sma_fast = df['close'].rolling(10).mean().iloc[-1]
    sma_slow = df['close'].rolling(20).mean().iloc[-1]
    price = df['close'].iloc[-1]

    # Volatility (ATR style) - average candle size
    df['range'] = df['high'] - df['low']
    atr = df['range'].rolling(14).mean().iloc[-1]

    # Strength = distance between SMAs
    diff = abs(sma_fast - sma_slow)
    # Confidence: bigger gap = stronger trend
    confidence = 55 + (diff / price * 100000)
    if confidence > 92:
        confidence = 92
    if confidence < 52:
        confidence = 52

    if sma_fast > sma_slow and price > sma_fast:
        signal = "🟢 BUY"
        tp = price + (atr * 2)
        sl = price - atr
    elif sma_fast < sma_slow and price < sma_fast:
        signal = "🔴 SELL"
        tp = price - (atr * 2)
        sl = price + atr
    else:
        signal = "🟡 WAIT"
        tp = price
        sl = price
        confidence = 45

    return signal, price, tp, sl, confidence

while True:
    print("--- " + time.strftime("%H:%M:%S") + " ---")
    for sym in symbols:
        r = get_trade(sym)
        if r is None:
            print(f"{sym} : No data")
        else:
            sig, price, tp, sl, conf = r
            if sig == "🟡 WAIT":
                print(f"{sym} : {sig} | Price: {price:.5f} | Confidence: {conf:.0f}%")
            else:
                print(f"{sym} : {sig} | Price: {price:.5f} | TP: {tp:.5f} | SL: {sl:.5f} | Confidence: {conf:.0f}%")
    print("")
    time.sleep(5)