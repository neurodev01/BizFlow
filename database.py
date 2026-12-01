import sqlite3

db = 'entrepreneurship.db'

def get_connection():
    return sqlite3.connect(db)

def init_database():
    with get_connection() as conn:
        conn.execute('''
        CREATE TABLE IF NOT EXISTS transactions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            amount INTEGER NOT NULL,
            transaction_type TEXT NOT NULL,
            date TEXT NOT NULL,              -- 'YYYY-MM-DD'
            description TEXT,
            counterparty TEXT
        )
        ''')