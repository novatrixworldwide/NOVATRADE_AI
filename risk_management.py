def check_risk(signal_data, spread, atr, max_spread=0.00030):
    # Block trade if spread is too high
    if spread > max_spread:
        return {"allowed": False, "reason": f"Spread too high: {spread}"}

    # Block if volatility (ATR) is too low - no movement
    if atr is None or atr <= 0:
        return {"allowed": False, "reason": "No volatility data"}

    # Only allow BUY/SELL, block WAIT
    if signal_data.get("signal") == "WAIT":
        return {"allowed": False, "reason": "Signal is WAIT"}

    return {"allowed": True, "reason": "Risk checks passed"}

def calculate_position_size(balance=1000, risk_percent=1, stop_loss_pips=20, pip_value=10):
    risk_amount = balance * (risk_percent / 100)
    if stop_loss_pips <= 0:
        return 0.01
    lot_size = risk_amount / (stop_loss_pips * pip_value)
    # Clamp between 0.01 and 1.0
    return round(max(0.01, min(lot_size, 1.0)), 2)