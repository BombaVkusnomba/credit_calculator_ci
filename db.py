import sqlite3

DB_NAME = "rates.db"


def init_db():
    try:
        with sqlite3.connect(DB_NAME) as conn:
            cur = conn.cursor()
            cur.execute("""
                CREATE TABLE IF NOT EXISTS rates (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    currency TEXT UNIQUE,
                    rate REAL,
                    fetched_at TEXT
                )
            """)
            conn.commit()
    except Exception as e:
        print("DB init error:", e)


def save_rate(id, target_currency, rate):
    try:
        with sqlite3.connect(DB_NAME) as conn:
            cur = conn.cursor()
            from datetime import datetime

            fetched_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            cur.execute(
                """
                INSERT INTO rates (id, currency, rate, fetched_at)
                VALUES (?, ?, ?, ?)
                ON CONFLICT(id) DO UPDATE SET
                    currency = excluded.currency,
                    rate = excluded.rate,
                    fetched_at = excluded.fetched_at
            """,
                (id, target_currency, rate, fetched_at),
            )
            conn.commit()
    except Exception as e:
        print("DB save error:", e)


def get_saved_rate(target_currency):
    try:
        with sqlite3.connect(DB_NAME) as conn:
            cur = conn.cursor()
            cur.execute("SELECT rate FROM rates WHERE currency = ?", (target_currency,))
            row = cur.fetchone()
            return row[0] if row else None
    except Exception as e:
        print("DB get error:", e)
        return None
