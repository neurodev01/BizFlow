from repository import delete_all, delete_where
from transactions.transaction_service import add_transaction_manually
from CLI import show_cli
from transactions.transaction_service import view_all_transactions, view_transaction_by_month, get_statistics_by_month, add_transactions_automatically
from importers.import_service import choose_importer

show_cli()

while True:
    print("----------------------------------------------")
    print('Please select an option:')
    print('1.           Add a transaction\n2.       View all transactions\n3.  View transactions by month\n4.     Get statistics by month\n5.                        Exit')
    print("6.Import transactions from CSV")
    print("7.Delete transaction by ID")
    print("8. Delete all transactions")

    choice = input("Enter your choice: ")
    match choice:
        case '1':
            amount = input('Enter the amount: ')
            transaction_type = input('Enter the transaction type (income/expense): ')
            date = input('Enter the date (DD.MM.YYYY): ')
            description = input('Enter the description (optional): ')
            counterparty = input('Enter the counterparty (optional): ')
            try:
                result = add_transaction_manually(amount, transaction_type, date, description, counterparty)
                print(result)
            except ValueError as e:
                print(f"Error: {e}")
        case '2':
            to_save = input('Do you want to save the data to an Excel file? (Y/n): ')
            print(view_all_transactions(to_save))
        case '3':
            month = int(input('Enter the month (1-12): '))
            to_save = input('Do you want to save the data to an Excel file? (Y/n): ')
            try:
                data = view_transaction_by_month(month, to_save)
                print(data)
            except ValueError as e:
                print(f'Error: {e}')
        case '4':
            month = int(input('Enter the month (1-12): '))
            try:
                print(get_statistics_by_month(month))
            except ValueError as e:
                print(f'Error: {e}')
        case '5':
            break
        case '6':
            file_path = 'test_data/test_csv.csv'
            try:
                parser = choose_importer(file_path=file_path)
                transactions = parser(file_path)
                add_transactions_automatically(transactions=transactions)
            except ValueError as e:
                print(f'Error: {e}')
        case '7':
            id = int(input('Enter the ID to delete'))
            delete_where(id = id)
        case '8':
            confirmation = input('Are you sure you want to delete all transactions? This action cannot be undone. (Y/n): ')
            if confirmation.lower() == 'y':
                delete_all()
                print('All transactions have been deleted.')
            else:
                print('Operation cancelled.')
        case _:
            break
