from enum import Enum

class TransactionType(Enum):
    INCOME = 'income'
    EXPENSE = 'expense'

    
class Transaction:
    def __init__(self, amount, transaction_type, date, description=None, counterparty=None, ):
        self.amount = amount
        self.transaction_type = transaction_type
        self.date = date
        self.description = description
        self.counterparty = counterparty

