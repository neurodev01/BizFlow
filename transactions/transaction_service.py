from repository import (add_transaction as add_transactions_repo, 
                        view_transactions as view_transactions_repo,
                        get_statistics as get_statistics_repo,
                        set_transaction_exclusion as set_transaction_exclusion_repo,
                        transaction_exists)
from decimal import Decimal, InvalidOperation
from .transaction import TransactionType, Transaction
from datetime import datetime
from database import get_connection

def add_transactions_automatically(transactions: list):
    added_count = 0
    duplicate_count = 0
    with get_connection() as conn:
        for transaction in transactions:
            if add_transactions_repo(conn, transaction):
                added_count += 1
            else:
                duplicate_count += 1
    return added_count, duplicate_count

def add_transaction_manually(amount, transaction_type, date, description=None, counterparty=None, balance=None):
    try:
        amount = Decimal(amount)
    except InvalidOperation:
        raise ValueError('Invalid amount')
    if not amount.is_finite():
        raise ValueError('Amount must be a finite number')
    if amount <= Decimal('0') or amount > Decimal('100000'):
        raise ValueError('Amount must be greater than 0 and not exceed 1,000,000')   #1
                                                        


    try:
        transaction_type = TransactionType(transaction_type.lower())            #2
    except ValueError:
        raise ValueError('Invalid transaction type')

    try:
        date = datetime.strptime(date, '%d.%m.%Y')      #3
    except ValueError:
        raise ValueError('Invalid date. Expected format: DD.MM.YYYY')
                                   

    transaction = Transaction(amount, TransactionType(transaction_type).value, date, balance, description, counterparty)

    add_transactions_repo(transaction)
    return 'Transaction added successfully'

def view_transactions(month=None, year=None, transaction_type=None):
    if month is not None and month not in [1,2,3,4,5,6,7,8,9,10,11,12]:
        raise ValueError('Month must be between 1 and 12')

    if month is not None and year is None:
        raise ValueError('Give a year if you give a month')
    
    if year is not None and (year < 1900 or year > datetime.now().year):
        raise ValueError('Give a real year')

    if transaction_type and transaction_type not in ('income','expense'):
        raise ValueError('Transaction type must be income or expense')

    return view_transactions_repo(month=month, year=year, transaction_type=transaction_type)


def get_statistics(month=None, year=None):
    if month is not None and month not in [1,2,3,4,5,6,7,8,9,10,11,12]:
        raise ValueError('Month must be between 1 and 12')
    
    if month is not None and year is None:
            raise ValueError('Give a year if you give a month')
    
    if year is not None and (year < 1900 or year > datetime.now().year):
        raise ValueError('Give a real year')
    return get_statistics_repo(month=month, year=year)

def set_transaction_exclusion(transaction_id: int, note: str, to_exclude: bool):
    if not isinstance(to_exclude, bool):
        raise TypeError("Value of exclusion marker must be a boolean")
    if not transaction_exists(transaction_id=transaction_id):
        raise LookupError(f"There is no transaction with this id: {transaction_id}")
    return set_transaction_exclusion_repo(transaction_id=transaction_id, note=note, to_exclude=to_exclude)