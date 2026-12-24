import sqlite3

DB = 'entrepreneurship.db'

def get_connection():
    return sqlite3.connect(DB)

def init_database():
    with get_connection() as conn:
        conn.execute('''
        CREATE TABLE IF NOT EXISTS transactions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            amount INTEGER NOT NULL,           -- копійки
            transaction_type TEXT NOT NULL,    -- 'income' / 'expense'
            date TEXT NOT NULL,                -- 'YYYY-MM-DD HH:MM:SS'
            description TEXT,
            counterparty TEXT,
            balance INTEGER,                   -- копійки
            source TEXT NOT NULL,
            external_id TEXT NOT NULL,
            to_exclude INTEGER NOT NULL DEFAULT 0,  -- 0 враховувати, 1 ні
            note TEXT NOT NULL DEFAULT '',
            UNIQUE(source, external_id)
        )
        ''')