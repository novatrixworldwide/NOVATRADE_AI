from flask import Flask
from signals import get_full_signal

app = Flask(__name__)

symbols = ["EURUSD", "GBPUSD", "USDJPY", "AUDUSD", "XAUUSD", "USDCAD"]

@app.route("/")
def home():
    rows = ""
    for s in symbols:
        try:
            r = get_full_signal(s)
            color = "green" if r["signal"] == "BUY" else "red" if r["signal"] == "SELL" else "orange"
            rows += f"<tr><td>{s}</td><td style='color:{color};font-weight:bold'>{r['signal']}</td><td>{r.get('price','-')}</td><td>{r.get('rsi','-')}</td><td>{r.get('buy_score',0)} / {r.get('sell_score',0)}</td><td>{r.get('reason','')}</td></tr>"
        except Exception as e:
            rows += f"<tr><td>{s}</td><td>ERROR</td><td colspan='4'>{e}</td></tr>"

    return f"""
    <html><head><title>NOVATRADE AI</title>
    <meta http-equiv="refresh" content="30">
    <style>body{{font-family:Arial;background:#0f172a;color:white;text-align:center}}table{{margin:auto;background:white;color:black;border-collapse:collapse}}td,th{{padding:10px;border:1px solid #ddd}}h1{{color:#22c55e}}</style>
    </head><body><h1>🚀 NOVATRADE AI - LIVE SIGNALS</h1><p>Auto-refresh every 30s | MT5 Live</p>
    <table><tr><th>Pair</th><th>Signal</th><th>Price</th><th>RSI</th><th>Buy / Sell Score</th><th>Info</th></tr>{rows}</table>
    <p>Not financial advice. Demo signals only.</p></body></html>
    """

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5001)