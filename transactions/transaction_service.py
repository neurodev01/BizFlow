from repository import (add_transaction as add_transactions_repo, 
                        view_all_transactions as view_all_transactions_repo, 
                        view_transactions_by_month as view_transactions_by_month_repo,
                        get_statistics_by_month as get_statistics_by_month_repo)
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



def view_all_transactions(to_save):
    return view_all_transactions_repo(to_save)


def view_transaction_by_month(month, to_save: bool, year='2026'):
    if month not in [1,2,3,4,5,6,7,8,9,10,11,12]:
        raise ValueError('Give a real month')
    # mapping = {'Y':True, 'n':False}
    # to_save = mapping.get(to_save, None)
    # if to_save is None:
    #     raise ValueError('Invalid input for to_save. Use "Y" or "n".')

    return view_transactions_by_month_repo(month=month, to_save=to_save, year=year)


def get_statistics_by_month(month, year='2026'):
    if month not in [1,2,3,4,5,6,7,8,9,10,11,12]:
        raise ValueError('Give a real month')
    return get_statistics_by_month_repo(month, year)

