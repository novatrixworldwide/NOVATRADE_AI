import os
import psycopg2
from psycopg2.extras import RealDictCursor
from dotenv import load_dotenv

load_dotenv()

def get_connection():
    database_url = os.getenv("DATABASE_URL")
    if not database_url:
        raise RuntimeError("DATABASE_URL environment variable is missing.")
    return psycopg2.connect(database_url)

def initialize_database():
    query = """
    CREATE TABLE IF NOT EXISTS signals (
    id SERIAL PRIMARY KEY,
    symbol VARCHAR(20) NOT NULL,
    signal VARCHAR(10) NOT NULL,
    signal_time TIMESTAMPTZ,
    received_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP,
    entry DOUBLE PRECISION,
    stop_loss DOUBLE PRECISION,
    take_profit DOUBLE PRECISION,
    risk_reward VARCHAR(20),
    signal_quality VARCHAR(20),
    h4_trend VARCHAR(20),
    h1_trend VARCHAR(20),
    m15_trend VARCHAR(20),
    buy_score INTEGER,
    sell_score INTEGER,
    rsi DOUBLE PRECISION,
    adx DOUBLE PRECISION,
    price DOUBLE PRECISION,
    reason TEXT
    );
    """
    connection = get_connection()
    try:
        with connection:
            with connection.cursor() as cursor:
                cursor.execute(query)
    finally:
        connection.close()

def save_signal(data):
    query = """
    INSERT INTO signals (
    symbol, signal, signal_time, entry, stop_loss,
    take_profit, risk_reward, signal_quality,
    h4_trend, h1_trend, m15_trend,
    buy_score, sell_score, rsi, adx, price, reason
    )
    VALUES (
    %(symbol)s, %(signal)s, %(signal_time)s, %(entry)s,
    %(stop_loss)s, %(take_profit)s, %(risk_reward)s,
    %(signal_quality)s, %(h4_trend)s, %(h1_trend)s,
    %(m15_trend)s, %(buy_score)s, %(sell_score)s,
    %(rsi)s, %(adx)s, %(price)s, %(reason)s
    )
    ON CONFLICT DO NOTHING
    RETURNING id;
    """
    fields = [
        "symbol", "signal", "signal_time", "entry", "stop_loss",
        "take_profit", "risk_reward", "signal_quality",
        "h4_trend", "h1_trend", "m15_trend",
        "buy_score", "sell_score", "rsi", "adx", "price", "reason"
    ]
    values = {field: data.get(field) for field in fields}
    connection = get_connection()
    try:
        with connection:
            with connection.cursor() as cursor:
                cursor.execute(query, values)
                row = cursor.fetchone()
                return row[0] if row else None
    finally:
        connection.close()

def get_latest_signals(limit=100):
    connection = get_connection()
    try:
        with connection.cursor(cursor_factory=RealDictCursor) as cursor:
            cursor.execute(
                """
                SELECT DISTINCT ON (symbol) *
                FROM signals
                ORDER BY symbol, received_at DESC, id DESC
                """
            )
            return cursor.fetchall()
    finally:
        connection.close()