from enum import Enum
from decimal import Decimal
from datetime import datetime

class TransactionType(Enum):
    INCOME = 'income'
    EXPENSE = 'expense'

    
class Transaction:
    def __init__(self, amount: Decimal, transaction_type: TransactionType, date: datetime, balance=None, description=None, counterparty=None):
        self.amount = amount
        self.transaction_type = transaction_type
        self.date = date
        self.balance = balance
        self.description = description
        self.counterparty = counterparty