from enum import Enum
from decimal import Decimal
from datetime import datetime
from importers.dedup import make_external_id

class TransactionType(Enum):
    INCOME = 'income'
    EXPENSE = 'expense'

    
class Transaction:
    def __init__(self, amount: Decimal, transaction_type: TransactionType, date: datetime, source: str, balance=None, description=None, counterparty=None):
        self.amount = amount
        self.transaction_type = transaction_type
        self.date = date
        self.balance = balance
        self.description = description
        self.counterparty = counterparty
        self.source = source
        self.external_id = make_external_id(self)