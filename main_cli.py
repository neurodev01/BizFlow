from repository import delete_all, delete_where
from transactions.transaction_service import add_transaction_manually
from CLI import show_cli
from transactions.transaction_service import view_all_transactions, view_transaction_by_month, get_statistics_by_month, add_transactions_automatically
from importers.import_service import choose_importer


def main():
    show_cli()

    while True:
        print("------------------------------")
        print('-Please select an option(1-7)-')
        print("------------------------------")
        print("1.         Import transactions")
        print('2.       View all transactions')
        print('3.  View transactions by month')
        print('4.     Get statistics by month')
        print("5.    Delete transaction by ID")
        print("6.     Delete all transactions")
        print('7.                        Exit')

        choice = input("Enter your choice: ")
        match choice:
            # case '1':
            #     amount = input('Enter the amount: ')
            #     transaction_type = input('Enter the transaction type (income/expense): ')
            #     date = input('Enter the date (DD.MM.YYYY): ')
            #     description = input('Enter the description (optional): ')
            #     counterparty = input('Enter the counterparty (optional): ')
            #     try:
            #         result = add_transaction_manually(amount, transaction_type, date, description, counterparty)
            #         print(result)
            #     except ValueError as e:
            #         print(f"Error: {e}")
            case '1':
                file_path = 'test_data/test_csv.csv'
                try:
                    parser = choose_importer(file_path=file_path)
                    transactions = parser(file_path)
                    added, duplicates = add_transactions_automatically(transactions=transactions)
                    print(f'Added: {added}, Duplicates: {duplicates}')
                except ValueError as e:
                    print(f'Error: {e}')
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
                id = int(input('Enter the ID to delete'))
                delete_where(id = id)
            case '6':
                confirmation = input('Are you sure you want to delete all transactions? This action cannot be undone. (Y/n): ')
                if confirmation.lower() == 'y':
                    delete_all()
                    print('All transactions have been deleted.')
                else:
                    print('Operation cancelled.')
            case '7':
                break
            case _:
                try:
                    raise ValueError('Invalid choice. Please select a valid option.')
                except ValueError as e:
                    print(f'Error: {e}')


if __name__ == "__main__":
    main()