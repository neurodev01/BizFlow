from db import add_transaction, view_transactions, get_transactions_by_month, get_balance
import pyfiglet 

print()
ascii_banner = pyfiglet.figlet_format("BizFlow", font = "rowancap")
print(ascii_banner)

while True:
    print("----------------------------------------------")
    print("Welcome to BizFlow! Please select an option:")
    print("1. Add a transaction")
    print("2. View all transactions")
    print("3. View transactions by month")
    print("4. Balance")
    print("5. Exit")

    choice = input("Enter your choice (1, 2, 3, or 4): ")
    match choice:
        case '1':
            date = input("Enter the date (YYYY-MM-DD): ")
            description = input("Enter the description: ")
            amount = float(input("Enter the amount: "))
            add_transaction(date, description, amount)
            print("Transaction added successfully!")
        case '2':
            print(view_transactions())
        case '3':
            year = int(input("Enter year (YYYY): "))
            month = int(input("Enter month (MM): "))
            print(get_transactions_by_month(year, month))
        case '4':
            print(*get_balance())
        case '5':
            break
        case _:
            print("Invalid choice. Please select 1, 2, 3, 4 or 5.")
