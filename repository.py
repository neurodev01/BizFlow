import pandas as pd
from decimal import Decimal
from transactions.transaction import Transaction
from database import get_connection

COLUMNS = ['id', 'amount', 'transaction_type', 'date', 'description', 'counterparty', 'balance', 'source']

def _to_dataframe(rows):
    data = pd.DataFrame(rows, columns=COLUMNS)
    for col in ('amount', 'balance'):
        data[col] = pd.to_numeric(data[col]) / 100
    return data

def add_transaction(transaction: Transaction):
    transaction.amount = int(transaction.amount * Decimal('100'))
    transaction.date = transaction.date.isoformat(sep=' ')
    transaction.balance = int(transaction.balance * Decimal('100')) if transaction.balance is not None else None
    with get_connection() as conn:
        conn.execute('''INSERT INTO transactions(amount, transaction_type, date, description, counterparty, balance, source, external_id) 
                        VALUES (?,?,?,?,?,?,?,?)
                        ON CONFLICT(source, external_id) DO NOTHING''',
                        (transaction.amount, transaction.transaction_type, transaction.date, transaction.description, 
                         transaction.counterparty, transaction.balance, transaction.source, transaction.external_id))


def view_all_transactions(to_save):
    with get_connection() as conn:
        cursor = conn.execute(f'SELECT {", ".join(COLUMNS)} FROM transactions')
        rows = cursor.fetchall()
        data = _to_dataframe(rows)
        if to_save:
            data.to_excel('data/all_transactions.xlsx', index=False)
        return data


def view_transactions_by_month(month, to_save, year='2026'):
    with get_connection() as conn:
        cursor = conn.execute(f'''SELECT {", ".join(COLUMNS)} FROM transactions
                                 WHERE strftime('%Y', date) = ? AND strftime('%m', date) = ?''',
                                 (str(year), f'{month:02d}'))
        rows = cursor.fetchall()
        data = _to_dataframe(rows)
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

def delete_all():
    with get_connection() as conn:
        conn.execute('DELETE FROM transactions')

def add_new_column(name, data_type, is_not_null=False):
    with get_connection() as conn:
        not_null_clause = 'NOT NULL' if is_not_null else ''
        conn.execute(f'ALTER TABLE transactions ADD COLUMN {name} {data_type} {not_null_clause}')

def delete_where(id):
    with get_connection() as conn:
        conn.execute('DELETE FROM transactions WHERE id = ?', (id,))