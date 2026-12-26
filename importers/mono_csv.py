import pandas as pd
from transactions.transaction import Transaction
from decimal import Decimal
from datetime import datetime


def parse_statement(data):
    df = pd.read_csv(data, na_values=["—"],
                 dtype={"Сума операції": str, "Залишок після операції": str})
    REQUIRED = ['Дата операції', 'Деталі операції', 'Контрагент',
            'Сума операції', 'Залишок після операції']

    missing = [c for c in REQUIRED if c not in df.columns]
    if missing:
        raise ValueError(f"Це не виписка monobank: немає колонок {', '.join(missing)}")
    df = df[['Дата операції','Деталі операції', 'Контрагент', "Сума операції", "Залишок після операції"]].copy()
    to_dec = lambda x: Decimal(x) if pd.notna(x) else None
    df['Сума операції'] = df['Сума операції'].map(to_dec)
    df['Залишок після операції'] = df['Залишок після операції'].map(to_dec)

    df['Тип операції'] = df['Сума операції'].apply(lambda x: 'income' if x > 0 else 'expense')
    df['Сума операції'] = df['Сума операції'].apply(abs)

    df = df.rename(columns={
    "Дата операції": "date",
    "Деталі операції": "description",
    "Контрагент": "counterparty",
    "Сума операції": "amount",
    "Залишок після операції": "balance",
    "Тип операції":"transaction_type"
    })

    

    transactions_list = list()

    df = df.astype(object).where(df.notna(), None)
    for row in df.to_dict("records"):
        transaction = Transaction(amount=row["amount"],
                                  transaction_type=row['transaction_type'],
                                  date=datetime.strptime(row["date"], '%d.%m.%Y %H:%M:%S'),    #01.12.2026 23:23:26
                                  balance=row["balance"],
                                  description=row['description'],
                                  counterparty=row['counterparty'],
                                  source='mono_csv'
                                  )

        transactions_list.append(transaction)
      
    return transactions_list