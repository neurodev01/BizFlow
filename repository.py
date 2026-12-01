import pandas as pd
from decimal import Decimal
from transactions.transaction import Transaction
from database import get_connection


def add_transaction_manually(transaction: Transaction):
    with get_connection() as conn:
        conn.execute('''INSERT INTO transactions(amount, transaction_type, date, description, counterparty) 
                        VALUES (?,?,?,?,?)''', 
                        (transaction.amount, transaction.transaction_type, transaction.date, transaction.description, transaction.counterparty))


def add_transaction_automatically():
    pass


def view_all_transactions(to_save):
    with get_connection() as conn:
        cursor = conn.execute('SELECT * FROM transactions')
        rows = cursor.fetchall()
        data = pd.DataFrame(rows, columns=['id', 'amount', 'transaction_type', 'date', 'description', 'counterparty'])
        data.to_excel('data/all_transactions.xlsx', index=False)
        return data


def view_transactions_by_month(month, to_save, year='2026'):
    with get_connection() as conn:
        cursor = conn.execute('''SELECT * FROM transactions
                                 WHERE strftime('%Y', date) = ? AND strftime('%m', date) = ?''',
                                 (str(year), f'{month:02d}'))
        rows = cursor.fetchall()
        data = pd.DataFrame(rows, columns=['id', 'amount', 'transaction_type', 'date', 'description', 'counterparty'])
        months = {
            1: 'January',
            2: 'February',
            3: 'March',
            4: 'April',
            5: 'May',
            6: 'June',
            7: 'July',
            8: 'August',
            9: 'September',
            10: 'October',
            11: 'November',
            12: 'December'
        }
        if to_save:
            data.to_excel(f'data/transactions_by_{months[month]}_{year}.xlsx', index=False)
        return data


def get_statistics_by_month(month, year='2026'):
    with get_connection() as conn:
        cursor = conn.execute('''SELECT SUM(amount) FROM transactions
                            WHERE transaction_type = 'income'
                            AND strftime('%Y', date) = ?
                            AND strftime('%m', date) = ?''',
                        (str(year), f'{month:02d}'))
        stats = cursor.fetchone()
        if stats and stats[0] is not None:
            return (Decimal(stats[0]) / Decimal('100')).quantize(Decimal('0.01'))
        return Decimal('0.00')