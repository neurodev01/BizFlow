from transactions.transaction_service import add_transaction_manually
from CLI import show_cli
from transactions.transaction_service import view_all_transactions, view_transaction_by_month, get_statistics_by_month

show_cli()

while True:
    print("----------------------------------------------")
    print('Please select an option:')
    print('1.          Add a transaction\n2.      View all transactions\n3. View transactions by month\n4.    Get statistics by month\n5.                       Exit')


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
        case _:
            break
