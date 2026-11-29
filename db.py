import sqlite3
import pandas as pd

db = 'entrepreneurship.db'

def get_connection():
    return sqlite3.connect(db)

def init_db():
    with get_connection() as conn:
        conn.execute('''
        CREATE TABLE IF NOT EXISTS transactions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            date TEXT NOT NULL,              -- 'YYYY-MM-DD'
            payment_description TEXT,
            amount INTEGER NOT NULL          -- в копійках (1 грн = 100 копійок)
        )
        ''')

def add_transaction(date, payment_description, amount):
    with get_connection() as conn:
        conn.execute('''
            INSERT INTO transactions (date, payment_description, amount) VALUES (?, ?, ?)''', 
            (date, payment_description, amount)
        )

def view_transactions():
    with get_connection() as conn:
        cursor = conn.execute('SELECT * FROM transactions')
        rows = cursor.fetchall()
        return pd.DataFrame(rows, columns=['id', 'date', 'payment_description', 'amount'])


def get_transactions_by_month(year, month):
    with get_connection() as conn:
        cursor = conn.execute('''
            SELECT * FROM transactions
            WHERE strftime('%Y', date) = ? AND strftime('%m', date) = ?''',
            (str(year), f"{month:02d}"))
        rows = cursor.fetchall()
        return pd.DataFrame(rows, columns=['id', 'date', 'payment_description', 'amount'])

def get_balance():
    with get_connection() as conn:
        cursor = conn.execute('SELECT SUM(amount) FROM transactions')
        return cursor.fetchall()