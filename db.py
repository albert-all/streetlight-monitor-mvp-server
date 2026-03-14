import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).with_name("events.db")


def get_conn() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    conn = get_conn()
    try:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS events (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                created_at_ms INTEGER NOT NULL,
                lat REAL NOT NULL,
                lon REAL NOT NULL,
                probability REAL NOT NULL,
                frame_id INTEGER NOT NULL
            );
            """
        )
        conn.execute("CREATE INDEX IF NOT EXISTS idx_events_time ON events(created_at_ms);")
        conn.execute("CREATE INDEX IF NOT EXISTS idx_events_prob ON events(probability);")
        conn.commit()
    finally:
        conn.close()