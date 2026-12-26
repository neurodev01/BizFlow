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
    

def view_transactions(month=None, year=None, transaction_type=None):
    conditions = []
    params = []

    if year is not None:
        conditions.append("strftime('%Y', date) = ?")
        params.append(str(year))
    if month is not None:
        conditions.append("strftime('%m', date) = ?")
        params.append(f'{month:02d}')
    if transaction_type is not None:
        conditions.append("transaction_type = ?")
        params.append(transaction_type)

    where = f"WHERE {' AND '.join(conditions)}" if conditions else ""

    with get_connection() as conn:
        cursor = conn.execute(
            f'SELECT {", ".join(COLUMNS)} FROM transactions {where} ORDER BY date DESC',
            params,
        )
    rows = cursor.fetchall()
    data = _to_dataframe(rows)
    return data


def get_statistics(month=None, year=None):
    if not year and not month:
            with get_connection() as conn:
                cursor = conn.execute('''
                SELECT transaction_type, SUM(amount)
                FROM transactions 
                WHERE to_exclude = 0
                GROUP BY transaction_type''')
    else:
        with get_connection() as conn:
            if month is not None:
                        cursor = conn.execute('''SELECT transaction_type, SUM(amount)
                                                FROM transactions
                                                WHERE strftime('%Y', date) = ?
                                                AND strftime('%m', date) = ?
                                                AND to_exclude = 0
                                                GROUP BY transaction_type''',
                                                (str(year), f'{month:02d}'))
            else:
                cursor = conn.execute('''SELECT transaction_type, SUM(amount)
                                        FROM transactions
                                        WHERE strftime('%Y', date) = ?
                                        AND to_exclude = 0
                                        GROUP BY transaction_type''',
                                        (str(year),))
    
    totals = dict(cursor.fetchall())

    def to_uah(kop):
        return (Decimal(kop or 0) / Decimal('100')).quantize(Decimal('0.01'))

    return to_uah(totals.get('income')), to_uah(totals.get('expense'))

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