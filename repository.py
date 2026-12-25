import pandas as pd
from decimal import Decimal
from transactions.transaction import Transaction
from database import get_connection

COLUMNS = ['id', 'amount', 'transaction_type', 'date', 'description', 'counterparty', 'balance', 'source', 'to_exclude', 'note']

def _to_dataframe(rows):
    data = pd.DataFrame(rows, columns=COLUMNS)
    for col in ('amount', 'balance'):
        data[col] = pd.to_numeric(data[col]) / 100
    return data

def add_transaction(conn, transaction: Transaction):
    amount = int(transaction.amount * Decimal('100'))
    date = transaction.date.isoformat(sep=' ', timespec='seconds')
    balance = int(transaction.balance * Decimal('100')) if transaction.balance is not None else None
    cursor = conn.execute('''INSERT INTO transactions(amount, transaction_type, date, description, counterparty, balance, source, external_id) 
                    VALUES (?,?,?,?,?,?,?,?)
                    ON CONFLICT(source, external_id) DO NOTHING''',
                    (amount, transaction.transaction_type, date, transaction.description, 
                    transaction.counterparty, balance, transaction.source, transaction.external_id))
    return cursor.rowcount == 1
    

def view_transactions(month=None, year=None, with_expences=False):
    if not year and not month:
        without_expences_case = 'WHERE transaction_type = "income"' if not with_expences else ''
        with get_connection() as conn:
            cursor = conn.execute(f'SELECT {", ".join(COLUMNS)} FROM transactions {without_expences_case}')
    else:
        without_expences_case = 'AND transaction_type = "income"' if not with_expences else ''
        with get_connection() as conn:
            if month is not None:
                cursor = conn.execute(f'''SELECT {", ".join(COLUMNS)} FROM transactions
                                                WHERE strftime('%Y', date) = ? AND strftime('%m', date) = ?
                                                {without_expences_case}''',
                                                (str(year), f'{month:02d}'))
            else:
                cursor = conn.execute(f'''SELECT {", ".join(COLUMNS)} FROM transactions
                                        WHERE strftime('%Y', date) = ?
                                        {without_expences_case}''',
                                        (str(year),))

    rows = cursor.fetchall()
    data = _to_dataframe(rows)
    return data


def get_statistics(month=None, year=None):
    if not year and not month:
            with get_connection() as conn:
                cursor = conn.execute('''
                SELECT SUM(amount) FROM transactions 
                WHERE transaction_type = "income"
                AND to_exclude = 0''')
    else:
        with get_connection() as conn:
            if month is not None:
                        cursor = conn.execute('''SELECT SUM(amount) FROM transactions
                                                        WHERE transaction_type = 'income'
                                                        AND strftime('%Y', date) = ?
                                                        AND strftime('%m', date) = ?
                                                        AND to_exclude = 0''',
                                                    (str(year), f'{month:02d}'))
            else:
                cursor = conn.execute('''SELECT SUM(amount) FROM transactions
                                                WHERE transaction_type = 'income'
                                                AND strftime('%Y', date) = ?
                                                AND to_exclude = 0''',
                                            (str(year),))
    
    stats = cursor.fetchone()

    if stats and stats[0] is not None:
        return (Decimal(stats[0]) / Decimal('100')).quantize(Decimal('0.01'))
    return Decimal('0.00')

def set_transaction_exclusion(transaction_id: int, to_exclude: bool, note: str = ''):
    with get_connection() as conn:
         cursor = conn.execute('''UPDATE transactions
                         SET to_exclude = ?, note = COALESCE(?, note)
                         WHERE id = ?''',
                         (int(to_exclude), note, transaction_id))
    return cursor.rowcount > 0

def transaction_exists(transaction_id: int) -> bool:
    with get_connection() as conn:
        cursor = conn.execute(
            "SELECT EXISTS(SELECT 1 FROM transactions WHERE id = ?)",
            (transaction_id,),
        )
        return bool(cursor.fetchone()[0])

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