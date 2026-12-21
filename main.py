import time

from market_data_mt5 import connect_mt5, get_symbol_data, close_mt5
from strategy import generate_signal

SYMBOLS = [
    "EURUSD",
    "GBPUSD",
    "USDJPY",
    "AUDUSD",
    "XAUUSD",
    "USDCAD"
]

SCAN_INTERVAL = 60

def analyse_market(symbol):
    data = get_symbol_data(symbol)
    if data is None:
        print(f"{symbol}: Market data unavailable")
        return
    result = generate_signal(
        data["M15"],
        data["H1"],
        data["H4"]
    )
    print("\n" + "=" * 40)
    print(f"NOVATRADE AI | {symbol}")
    print("=" * 40)
    print("SIGNAL:", result.get("signal"))
    print("REASON:", result.get("reason"))
    if result.get("signal") in ["BUY", "SELL"]:
        print("ENTRY:", result.get("entry"))
        print("STOP LOSS:", result.get("stop_loss"))
        print("TAKE PROFIT:", result.get("take_profit"))
        print("RISK/REWARD:", result.get("risk_reward"))
    print("BUY SCORE:", result.get("buy_score", 0))
    print("SELL SCORE:", result.get("sell_score", 0))

def main():
    if not connect_mt5():
        return
    try:
        print("NOVATRADE AI V2 STARTED")
        while True:
            print("\nScanning markets...")
            for symbol in SYMBOLS:
                analyse_market(symbol)
            print("\nNext scan in 60 seconds.")
            time.sleep(SCAN_INTERVAL)
    except KeyboardInterrupt:
        print("\nNOVATRADE AI stopped.")
    finally:
        close_mt5()

if __name__ == "__main__":
    main()