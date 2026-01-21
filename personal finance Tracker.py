from datetime import date as dt
from datetime import datetime
from collections import defaultdict
import csv
import os

budgets = {}

def show_menu():
    print("\n" + "="*40)
    print("💰 EXPENSE TRACKER")
    print("="*40)
    print("1. Add Expense")
    print("2. View All Expenses")
    print("3. Delete Expense")
    print("4. Search by Category")
    print("5. View by Date Range")
    print("6. Show Summary Report")
    print("7. Set Budget")
    print("8. View Budgets")
    print("9. Show Trends")
    print("10. Save & Exit")
    print("="*40)


def add_expense(expenses):
    print("\n--- Add New Expense ---")

    # Date validation
    date_input = input("Enter date (YYYY-MM-DD) ").strip()
    if not date_input:
        date = str(dt.today())
    else:
        try:
            datetime.strptime(date_input, "%Y-%m-%d")
            date = date_input
        except ValueError:
            print("❌ Invalid date format! Use YYYY-MM-DD (e.g., 2026-01-15)")
            return

    # Category validation
    valid_categories = ['Food', 'Transport', 'Shopping', 'Bills', 'Other']
    category = input("Enter category (Food/Transport/Shopping/Bills/Other): ").strip()

    if not category:
        print("❌ Category cannot be empty!")
        return

    category = category.capitalize()
    if category not in valid_categories:
        print(f"⚠️  '{category}' is not a standard category.")
        confirm = input("Continue anyway? (yes/no): ").strip().lower()
        if confirm != 'yes':
            return

    # Amount validation
    try:
        amount = float(input("Enter amount: "))

        if amount <= 0:
            print("❌ Amount must be greater than zero!")
            return

        if amount > 100000:
            print(f"⚠️  Large amount: ₹{amount}")
            confirm = input("Is this correct? (yes/no): ").strip().lower()
            if confirm != 'yes':
                return

    except ValueError:
        print("❌ Invalid amount! Enter a number (e.g., 500 or 123.50)")
        return

    # Description validation
    description = input("Enter description: ").strip()

    if not description:
        print("❌ Description cannot be empty!")
        return

    if len(description) > 50:
        print("⚠️  Description too long (max 50 chars)")
        description = description[:50]
        print(f"Truncated to: {description}")

    # Create expense
    expense = {
        "date": date,
        "category": category,
        "amount": amount,
        "description": description
    }

    expenses.append(expense)

    # Budget alerts
    if category in budgets:
        category_total = sum(e['amount'] for e in expenses if e['category'] == category)
        budget = budgets[category]
        remaining = budget - category_total

        if remaining < 0:
            print(f"⚠️  WARNING: Over budget by ₹{abs(remaining):.2f}!")
        elif remaining < budget * 0.2:
            print(f"⚠️  Budget Alert: Only ₹{remaining:.2f} remaining in {category}!")


def view_expenses(expenses):
    if not expenses:
        print("\n📭 No expenses recorded yet!")
        return

    print("\n" + "="*80)
    print(f"{'Date':<12} {'Category':<15} {'Amount':>10} {'Description':<30}")
    print("="*80)

    total = 0
    for expense in expenses:
        print(f"{expense['date']:<12} {expense['category']:<15} ₹{expense['amount']:>9.2f} {expense['description']:<30}")
        total += expense['amount']

    print("="*80)
    print(f"{'TOTAL':>27} ₹{total:>9.2f}")
    print("="*80)


def delete_expense(expenses):
    if not expenses:
        print("\n📭 No expenses to delete!")
        return
    print("\n--- Current Expenses ---")
    for i, expense in enumerate(expenses, start=1):
        print(f"{i}. {expense['date']} - {expense['category']} - ₹{expense['amount']:.2f} - {expense['description']}")
    try:
        choice = int(input("\nEnter expense number to delete  "))

        if choice == 0:
            print("Cancelled.")
            return

        if 1 <= choice <= len(expenses):
            deleted = expenses.pop(choice - 1)
            print(f"✅ Deleted: {deleted['category']} - ₹{deleted['amount']:.2f}")
        else:
            print("❌ Invalid number!")

    except ValueError:
        print("❌ Please enter a valid number!")


def search_by_category(expenses):
    if not expenses:
        print("\n📭 No expenses recorded!")
        return
    categories = set(expense['category'] for expense in expenses)
    print(f"\nAvailable categories: {', '.join(categories)}")

    search_cat = input("Enter category to search: ").strip().capitalize()

    filtered = [e for e in expenses if e['category'] == search_cat]

    if not filtered:
        print(f"\n❌ No expenses found in category '{search_cat}'")
        return

    print(f"\n--- Expenses in '{search_cat}' ---")
    print("="*80)
    print(f"{'Date':<12} {'Amount':>10} {'Description':<30}")
    print("="*80)

    total = 0
    for expense in filtered:
        print(f"{expense['date']:<12} ₹{expense['amount']:>9.2f} {expense['description']:<30}")
        total += expense['amount']

    print("="*80)
    print(f"Category Total: ₹{total:.2f}")
    print("="*80)


def view_by_date_range(expenses):
    if not expenses:
        print("\n📭 No expenses recorded!")
        return

    try:
        start_input = input("Enter start date (YYYY-MM-DD): ").strip()
        start_date = datetime.strptime(start_input, "%Y-%m-%d").date()

        end_input = input("Enter end date (YYYY-MM-DD): ").strip()
        end_date = datetime.strptime(end_input, "%Y-%m-%d").date()

        if start_date > end_date:
            print("❌ Start date must be before end date!")
            return

        filtered = []
        for expense in expenses:
            expense_date = datetime.strptime(expense['date'], "%Y-%m-%d").date()
            if start_date <= expense_date <= end_date:
                filtered.append(expense)

        if not filtered:
            print(f"\n❌ No expenses found between {start_date} and {end_date}")
            return

        print(f"\n--- Expenses from {start_date} to {end_date} ---")
        print("="*80)
        print(f"{'Date':<12} {'Category':<15} {'Amount':>10} {'Description':<30}")
        print("="*80)

        total = 0
        for expense in filtered:
            print(f"{expense['date']:<12} {expense['category']:<15} ₹{expense['amount']:>9.2f} {expense['description']:<30}")
            total += expense['amount']

        print("="*80)
        print(f"Period Total: ₹{total:.2f}")
        print("="*80)

    except ValueError:
        print("❌ Invalid date format! Use YYYY-MM-DD")


def save_to_file(expenses, filename="expenses.csv"):
    print("Save function called!")

    if not expenses:
        print("⚠️ No expenses to save!")
        return

    try:
        with open(filename, 'w', newline='') as file:
            field_names = expenses[0].keys()
            writer = csv.DictWriter(file, fieldnames=field_names)
            writer.writeheader()
            writer.writerows(expenses)

        print(f"✅ {len(expenses)} expense(s) saved to {filename}")

    except PermissionError:
        print("❌ Error: No permission to write file!")

    except Exception as e:
        print(f"❌ Error saving file: {e}")


def load_from_file(filename="expenses.csv"):
    expenses = []

    if not os.path.exists(filename):
        print("📝 No saved data found. Starting fresh!")
        return expenses

    try:
        with open(filename, 'r') as file:
            reader = csv.DictReader(file)
            for row in reader:
                row['amount'] = float(row['amount'])
                expenses.append(row)

        print(f"✅ Loaded {len(expenses)} expense(s) from {filename}")
        return expenses

    except FileNotFoundError:
        print("❌ File not found!")
        return []

    except ValueError:
        print("❌ Error: File data is corrupted!")
        return []

    except KeyError as e:
        print(f"❌ Error: Missing column {e} in file!")
        return []

    except Exception as e:
        print(f"❌ Error loading file: {e}")
        return []


def show_summary(expenses):
    if not expenses:
        print("\n📭 No expenses to summarize!")
        return

    total = sum(expense['amount'] for expense in expenses)
    print(f"\n💰 Total Spending: ₹{total:.2f}")

    count = len(expenses)
    print(f"📊 Total Expenses: {count}")

    average = total / count if count > 0 else 0
    print(f"📈 Average Expense: ₹{average:.2f}")

    category_totals = defaultdict(float)
    for expense in expenses:
        category_totals[expense['category']] += expense['amount']

    print("\n📊 Category Breakdown:")
    print("="*40)
    for category, amount in category_totals.items():
        percentage = (amount / total) * 100
        print(f"{category:<15} ₹{amount:>10.2f} ({percentage:>5.1f}%)")
    print("="*40)

    max_category = max(category_totals.items(), key=lambda x: x[1])
    print(f"\n🔥 Highest Spending: {max_category[0]} (₹{max_category[1]:.2f})")

    sorted_expenses = sorted(expenses, key=lambda x: x['amount'], reverse=True)

    print("\n🏆 Top 5 Expenses:")
    print("="*80)
    for i, expense in enumerate(sorted_expenses[:5], 1):
        print(f"{i}. {expense['date']} - {expense['category']:<12} ₹{expense['amount']:>8.2f} - {expense['description']}")
    print("="*80)

    monthly_totals = defaultdict(float)
    for expense in expenses:
        month = expense['date'][:7]
        monthly_totals[month] += expense['amount']

    print("\n📅 Monthly Spending:")
    print("="*40)
    for month in sorted(monthly_totals.keys()):
        print(f"{month}: ₹{monthly_totals[month]:.2f}")
    print("="*40)

    monthly_avg = sum(monthly_totals.values()) / len(monthly_totals) if monthly_totals else 0
    print(f"\n📊 Average Monthly Spending: ₹{monthly_avg:.2f}")


def set_budget(budgets):
    category = input("Enter category: ").strip().capitalize()

    try:
        amount = float(input(f"Enter monthly budget for {category}: ₹"))

        if amount <= 0:
            print("❌ Budget must be positive!")
            return

        budgets[category] = amount
        print(f"✅ Budget set: {category} = ₹{amount:.2f}/month")

    except ValueError:
        print("❌ Invalid amount!")


def show_trends(expenses):
    if len(expenses) < 2:
        print("\n📭 Need more expenses to show trends!")
        return

    from datetime import timedelta, date

    today = date.today()
    last_week = today - timedelta(days=7)

    recent = [e for e in expenses if datetime.strptime(e['date'], "%Y-%m-%d").date() >= last_week]

    if not recent:
        print("\n📭 No expenses in last 7 days!")
        return

    total_recent = sum(e['amount'] for e in recent)
    daily_avg = total_recent / 7

    print(f"\n📊 Last 7 Days:")
    print(f"Total Spent: ₹{total_recent:.2f}")
    print(f"Daily Average: ₹{daily_avg:.2f}")

    # Optional: previous-week comparison here (see above)


def view_budgets(budgets, expenses):
    if not budgets:
        print("\n📭 No budgets set!")
        return

    category_spending = defaultdict(float)
    for expense in expenses:
        category_spending[expense['category']] += expense['amount']

    print("\n💰 Budget vs Actual:")
    print("="*60)
    print(f"{'Category':<15} {'Budget':>12} {'Spent':>12} {'Remaining':>12}")
    print("="*60)

    for category, budget in budgets.items():
        spent = category_spending.get(category, 0)
        remaining = budget - spent
        status = "✅" if remaining >= 0 else "⚠️"

        print(f"{status} {category:<13} ₹{budget:>10.2f} ₹{spent:>10.2f} ₹{remaining:>10.2f}")

    print("="*60)


def main():
    expenses = load_from_file()

    print("🎯 Welcome to Expense Tracker!")

    while True:
        try:
            show_menu()
            choice = input("Enter your choice:").strip()

            if choice == '1':
                add_expense(expenses)
            elif choice == '2':
                view_expenses(expenses)
            elif choice == '3':
                delete_expense(expenses)
            elif choice == '4':
                search_by_category(expenses)
            elif choice == '5':
                view_by_date_range(expenses)
            elif choice == '6':
                show_summary(expenses)
            elif choice == '7':
                set_budget(budgets)
            elif choice == '8':
                view_budgets(budgets, expenses)
            elif choice == '9':
                show_trends(expenses)
            elif choice == '10':
                save_to_file(expenses)
                print("\n👋 Goodbye! Thanks for using Expense Tracker!")
                break
            else:
                print("\n❌ Invalid choice!")

        except KeyboardInterrupt:
            print("\n\n⚠️  Program interrupted.")
            confirm = input("Exit? (yes/no): ").strip().lower()
            if confirm == 'yes':
                print("\n👋 Goodbye!")
                break

        except Exception as e:
            print(f"\n❌ Unexpected error: {e}")


if __name__ == "__main__":
    main()
