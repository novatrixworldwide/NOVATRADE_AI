import os
import hmac

from flask import Flask, request, jsonify
from database import (
    initialize_database,
    save_signal,
    get_latest_signals
)

app = Flask(__name__)

API_KEY = os.getenv("NOVATRADE_API_KEY")

# ==========================================
# DATABASE INITIALIZATION
# ==========================================

@app.before_request
def setup_database():
    if not getattr(app, "db_initialized", False):
        initialize_database()
        app.db_initialized = True

# ==========================================
# MAIN DASHBOARD
# ==========================================

@app.route("/", methods=["GET"])
def home():
    try:
        signals = get_latest_signals()
        rows = ""

        for r in signals:
            signal = r.get("signal", "WAIT")

            color = (
                "green" if signal == "BUY"
                else "red" if signal == "SELL"
                else "orange"
            )

            rows += f"""
            <tr>
                <td>{r.get('symbol', '-')}</td>
                <td style="color:{color};font-weight:bold">
                    {signal}
                </td>
                <td>{r.get('entry') or r.get('price') or '-'}</td>
                <td>{r.get('rsi') or '-'}</td>
                <td>
                    {r.get('buy_score', 0)} /
                    {r.get('sell_score', 0)}
                </td>
                <td>{r.get('reason') or '-'}</td>
            </tr>
            """

        return f"""
        <html>
        <head>
            <title>NOVATRADE AI</title>
            <meta http-equiv="refresh" content="30">

            <style>
                body {{
                    font-family: Arial;
                    background: #0f172a;
                    color: white;
                    text-align: center;
                }}

                table {{
                    margin: auto;
                    background: white;
                    color: black;
                    border-collapse: collapse;
                }}

                td, th {{
                    padding: 10px;
                    border: 1px solid #ddd;
                }}

                h1 {{
                    color: #22c55e;
                }}
            </style>
        </head>

        <body>
            <h1>NOVATRADE AI - MT5 SIGNALS</h1>

            <p>
                Connected to PostgreSQL |
                Auto-refresh: 30 seconds
            </p>

            <table>
                <tr>
                    <th>Pair</th>
                    <th>Signal</th>
                    <th>Price</th>
                    <th>RSI</th>
                    <th>Buy / Sell Score</th>
                    <th>Information</th>
                </tr>

                {rows}

            </table>

            <p>
                Analysis only. Demo signals.
                No automatic trade execution.
            </p>
        </body>
        </html>
        """

    except Exception:
        app.logger.exception("Dashboard loading failed")
        return "Dashboard database error. Check server logs.", 500

# ==========================================
# RECEIVE SIGNALS FROM LOCAL MT5 SCANNER
# ==========================================

@app.route("/api/signals", methods=["POST"])
def receive_signal():

    if not API_KEY:
        return jsonify({
            "error": "Server API key is not configured"
        }), 500

    supplied_key = request.headers.get("X-API-Key", "")

    if not hmac.compare_digest(supplied_key, API_KEY):
        return jsonify({
            "error": "Unauthorized"
        }), 401

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({
            "error": "Invalid JSON"
        }), 400

    required = ["symbol", "signal", "signal_time"]

    if any(not data.get(field) for field in required):
        return jsonify({
            "error": "Missing required fields"
        }), 400

    if data["signal"] not in ["BUY", "SELL", "WAIT"]:
        return jsonify({
            "error": "Invalid signal"
        }), 400

    allowed_symbols = [
        "EURUSD",
        "GBPUSD",
        "USDJPY",
        "USDCAD",
        "AUDUSD",
        "USDCHF",
        "XAUUSD"
    ]

    if data["symbol"] not in allowed_symbols:
        return jsonify({
            "error": "Invalid symbol"
        }), 400

    try:
        signal_id = save_signal(data)

        return jsonify({
            "success": True,
            "signal_id": signal_id,
            "message": "Signal received"
        }), 201

    except Exception:
        app.logger.exception(
            "Could not save incoming signal"
        )

        return jsonify({
            "error": "Database save failed"
        }), 500

# ==========================================
# START APPLICATION
# ==========================================

if __name__ == "__main__":
    app.run(
        host="0.0.0.0",
        port=5001
    )