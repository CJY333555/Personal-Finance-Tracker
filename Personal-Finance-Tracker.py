import sqlite3
import os
from datetime import datetime, date

# ──────────────────────────────────────────────────────────
#  DATABASE SETUP
# ──────────────────────────────────────────────────────────
DB_FILE = "finance_tracker.db"

def get_connection():
    """Return a SQLite connection."""
    return sqlite3.connect(DB_FILE)

def initialize_db():
    """Create tables if they don't exist yet."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS transactions (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            type        TEXT    NOT NULL CHECK(type IN ('Income', 'Expense')),
            category    TEXT    NOT NULL,
            amount      REAL    NOT NULL CHECK(amount > 0),
            description TEXT,
            date        TEXT    NOT NULL
        )
    """)
    conn.commit()
    conn.close()

# ──────────────────────────────────────────────────────────
#  COLOUR HELPERS  (works on most terminals)
# ──────────────────────────────────────────────────────────
GREEN  = "\033[92m"
RED    = "\033[91m"
CYAN   = "\033[96m"
YELLOW = "\033[93m"
BOLD   = "\033[1m"
RESET  = "\033[0m"

def green(t):  return f"{GREEN}{t}{RESET}"
def red(t):    return f"{RED}{t}{RESET}"
def cyan(t):   return f"{CYAN}{t}{RESET}"
def yellow(t): return f"{YELLOW}{t}{RESET}"
def bold(t):   return f"{BOLD}{t}{RESET}"

# ──────────────────────────────────────────────────────────
#  UI HELPERS
# ──────────────────────────────────────────────────────────
CATEGORIES = {
    "Income":  ["Salary", "Freelance", "Business", "Investment", "Gift", "Other Income"],
    "Expense": ["Food", "Transport", "Shopping", "Entertainment", "Bills",
                "Healthcare", "Education", "Rent", "Other Expense"],
}

def clear():
    os.system("cls" if os.name == "nt" else "clear")

def divider(char="─", length=58):
    print(cyan(char * length))

def header(title):
    clear()
    divider("═")
    print(bold(cyan(f" Personal Finance Tracker  |  {title}")))
    divider("═")
    print()

def pause():
    input(f"\n  {yellow('Press Enter to continue...')}")

def fmt_amount(amount, tx_type):
    """Colour-format an amount based on type."""
    s = f"RM {amount:,.2f}"
    return green(s) if tx_type == "Income" else red(s)

def input_prompt(label):
    return input(f"  {bold(label)}: ").strip()

def pick_from_list(title, options):
    """Show a numbered list and return the chosen item (1-indexed)."""
    print(f"\n  {bold(title)}")
    for i, opt in enumerate(options, 1):
        print(f"    {cyan(str(i))}. {opt}")
    while True:
        raw = input_prompt("Choose number")
        if raw.isdigit() and 1 <= int(raw) <= len(options):
            return options[int(raw) - 1]
        print(red(" Invalid choice. Try again."))

def input_date(label="Date (YYYY-MM-DD, or press Enter for today)"):
    while True:
        raw = input_prompt(label)
        if raw == "":
            return str(date.today())
        try:
            datetime.strptime(raw, "%Y-%m-%d")
            return raw
        except ValueError:
            print(red(" Invalid date format. Use YYYY-MM-DD."))

def input_amount():
    while True:
        raw = input_prompt("Amount (RM)")
        try:
            val = float(raw)
            if val <= 0:
                raise ValueError
            return val
        except ValueError:
            print(red(" Amount must be a positive number."))

# ──────────────────────────────────────────────────────────
#  C — CREATE
# ──────────────────────────────────────────────────────────
def add_transaction():
    header("Add Transaction")

    tx_type  = pick_from_list("Transaction Type:", ["Income", "Expense"])
    category = pick_from_list("Category:", CATEGORIES[tx_type])
    print()
    amount      = input_amount()
    description = input_prompt("Description (optional)")
    tx_date     = input_date()

    conn = get_connection()
    conn.execute("""
        INSERT INTO transactions (type, category, amount, description, date)
        VALUES (?, ?, ?, ?, ?)
    """, (tx_type, category, amount, description or "—", tx_date))
    conn.commit()
    conn.close()

    print(f"\n  {green('Transaction added successfully!')}")
    print(f"     {tx_type} | {category} | RM {amount:,.2f} | {tx_date}")
    pause()

# ──────────────────────────────────────────────────────────
#  R — READ  (View all / Filter)
# ──────────────────────────────────────────────────────────
def print_table(rows):
    """Print transactions in a formatted table."""
    if not rows:
        print(yellow("  No transactions found."))
        return

    print(f"\n  {bold(cyan('ID')):>6}  {bold('Date'):>12}  {bold('Type'):>9}  "
          f"{bold('Category'):>18}  {bold('Amount'):>14}  {bold('Description')}")
    divider()
    for row in rows:
        rid, tx_type, cat, amt, desc, dt = row
        type_str = green("Income ▲") if tx_type == "Income" else red("Expense ▼")
        print(f"  {cyan(str(rid)):>6}  {dt:>12}  {type_str:>9}  "
              f"{cat:>18}  {fmt_amount(amt, tx_type):>14}  {desc}")
    divider()
    print(f"  Total records: {bold(str(len(rows)))}")

def view_all_transactions():
    header("All Transactions")
    conn = get_connection()
    rows = conn.execute("""
        SELECT id, type, category, amount, description, date
        FROM transactions ORDER BY date DESC
    """).fetchall()
    conn.close()
    print_table(rows)
    pause()

def view_filtered():
    header("Filter Transactions")
    mode = pick_from_list("Filter by:", ["Type (Income / Expense)", "Category", "Date Range", "Month"])
    conn = get_connection()

    if mode == "Type (Income / Expense)":
        tx_type = pick_from_list("Select type:", ["Income", "Expense"])
        rows = conn.execute("""
            SELECT id, type, category, amount, description, date
            FROM transactions WHERE type = ? ORDER BY date DESC
        """, (tx_type,)).fetchall()

    elif mode == "Category":
        all_cats = CATEGORIES["Income"] + CATEGORIES["Expense"]
        cat = pick_from_list("Select category:", all_cats)
        rows = conn.execute("""
            SELECT id, type, category, amount, description, date
            FROM transactions WHERE category = ? ORDER BY date DESC
        """, (cat,)).fetchall()

    elif mode == "Date Range":
        print()
        start = input_date("Start date (YYYY-MM-DD)")
        end   = input_date("End date   (YYYY-MM-DD)")
        rows = conn.execute("""
            SELECT id, type, category, amount, description, date
            FROM transactions WHERE date BETWEEN ? AND ? ORDER BY date DESC
        """, (start, end)).fetchall()

    else:  # Month
        month = input_prompt("Enter month (YYYY-MM, e.g. 2024-03)")
        rows = conn.execute("""
            SELECT id, type, category, amount, description, date
            FROM transactions WHERE date LIKE ? ORDER BY date DESC
        """, (f"{month}%",)).fetchall()

    conn.close()
    print()
    print_table(rows)
    pause()

# ──────────────────────────────────────────────────────────
#  U — UPDATE
# ──────────────────────────────────────────────────────────
def update_transaction():
    header("Update Transaction")

    # Show recent records first so user knows which ID to edit
    conn = get_connection()
    rows = conn.execute("""
        SELECT id, type, category, amount, description, date
        FROM transactions ORDER BY date DESC LIMIT 20
    """).fetchall()
    conn.close()

    print("  Recent transactions (up to 20):")
    print_table(rows)

    if not rows:
        pause()
        return

    print()
    raw = input_prompt("Enter ID to update")
    if not raw.isdigit():
        print(red(" Invalid ID.")); pause(); return

    record_id = int(raw)
    conn = get_connection()
    row = conn.execute("""
        SELECT id, type, category, amount, description, date
        FROM transactions WHERE id = ?
    """, (record_id,)).fetchone()

    if not row:
        print(red(f" No record with ID {record_id}.")); conn.close(); pause(); return

    rid, old_type, old_cat, old_amt, old_desc, old_date = row
    print(f"\n  Editing: [{old_type}] {old_cat} | RM {old_amt:,.2f} | {old_date}")
    print(yellow("  (Press Enter to keep current value)\n"))

    # Collect new values
    tx_type_choice = pick_from_list("Type:", ["Income", "Expense", "Keep current"])
    tx_type = old_type if tx_type_choice == "Keep current" else tx_type_choice

    cat_list = CATEGORIES[tx_type] + ["Keep current"]
    cat_choice = pick_from_list("Category:", cat_list)
    category = old_cat if cat_choice == "Keep current" else cat_choice

    print()
    raw_amt = input_prompt(f"Amount (RM) [current: {old_amt}]")
    amount  = float(raw_amt) if raw_amt else old_amt

    raw_desc = input_prompt(f"Description [current: {old_desc}]")
    description = raw_desc if raw_desc else old_desc

    raw_date = input_prompt(f"Date [current: {old_date}] (YYYY-MM-DD)")
    if raw_date:
        try:
            datetime.strptime(raw_date, "%Y-%m-%d")
            tx_date = raw_date
        except ValueError:
            print(red(" Invalid date, keeping original.")); tx_date = old_date
    else:
        tx_date = old_date

    conn.execute("""
        UPDATE transactions
        SET type=?, category=?, amount=?, description=?, date=?
        WHERE id=?
    """, (tx_type, category, amount, description, tx_date, record_id))
    conn.commit()
    conn.close()

    print(f"\n  {green('Record updated successfully!')}")
    pause()

# ──────────────────────────────────────────────────────────
#  D — DELETE
# ──────────────────────────────────────────────────────────
def delete_transaction():
    header("Delete Transaction")

    conn = get_connection()
    rows = conn.execute("""
        SELECT id, type, category, amount, description, date
        FROM transactions ORDER BY date DESC LIMIT 20
    """).fetchall()
    conn.close()

    print("  Recent transactions (up to 20):")
    print_table(rows)

    if not rows:
        pause(); return

    print()
    raw = input_prompt("Enter ID to delete")
    if not raw.isdigit():
        print(red(" Invalid ID.")); pause(); return

    record_id = int(raw)
    conn = get_connection()
    row = conn.execute("SELECT id, type, category, amount, date FROM transactions WHERE id=?",
                       (record_id,)).fetchone()

    if not row:
        print(red(f"  No record with ID {record_id}.")); conn.close(); pause(); return

    rid, tx_type, cat, amt, dt = row
    print(f"\n  {red('You are about to delete:')}")
    print(f"     ID {rid} | {tx_type} | {cat} | RM {amt:,.2f} | {dt}")
    confirm = input_prompt("Type 'yes' to confirm").lower()

    if confirm == "yes":
        conn.execute("DELETE FROM transactions WHERE id=?", (record_id,))
        conn.commit()
        print(f"\n  {green('Record deleted.')}")
    else:
        print(yellow("  Cancelled. Nothing was deleted."))

    conn.close()
    pause()

# ──────────────────────────────────────────────────────────
#  REPORTS & SUMMARY
# ──────────────────────────────────────────────────────────
def show_summary():
    header("Financial Summary")

    conn = get_connection()

    # Overall totals
    totals = conn.execute("""
        SELECT type, SUM(amount) FROM transactions GROUP BY type
    """).fetchall()

    income  = next((t[1] for t in totals if t[0] == "Income"),  0.0)
    expense = next((t[1] for t in totals if t[0] == "Expense"), 0.0)
    balance = income - expense

    print(f"  {bold('── Overall Summary ──────────────────────────────')}")
    print(f"  {'Total Income:':<22} {green(f'RM {income:>12,.2f}')}")
    print(f"  {'Total Expenses:':<22} {red(f'RM {expense:>12,.2f}')}")
    divider()
    bal_str = f"RM {abs(balance):>12,.2f}"
    bal_display = green("+ " + bal_str) if balance >= 0 else red("- " + bal_str)
    print(f"  {'Net Balance:':<22} {bold(bal_display)}")
    print()

    # Spending by category
    cat_rows = conn.execute("""
        SELECT category, type, SUM(amount) as total
        FROM transactions
        GROUP BY category, type
        ORDER BY total DESC
    """).fetchall()

    if cat_rows:
        print(f"  {bold('── Breakdown by Category ────────────────────────')}")
        print(f"  {'Category':<22} {'Type':<10} {'Total':>14}")
        divider()
        for cat, tx_type, total in cat_rows:
            print(f"  {cat:<22} {tx_type:<10} {fmt_amount(total, tx_type):>14}")
        print()

    # Monthly summary (last 6 months)
    monthly = conn.execute("""
        SELECT strftime('%Y-%m', date) as month,
               SUM(CASE WHEN type='Income' THEN amount ELSE 0 END) as income,
               SUM(CASE WHEN type='Expense' THEN amount ELSE 0 END) as expense
        FROM transactions
        GROUP BY month
        ORDER BY month DESC
        LIMIT 6
    """).fetchall()

    if monthly:
        print(f"  {bold('── Monthly Overview (last 6 months) ─────────────')}")
        print(f"  {'Month':<10} {'Income':>14} {'Expense':>14} {'Net':>14}")
        divider()
        for month, inc, exp in monthly:
            net = inc - exp
            net_str = green(f"RM {net:>9,.2f}") if net >= 0 else red(f"RM {net:>9,.2f}")
            print(f"  {month:<10} {green(f'RM {inc:>9,.2f}'):>14} {red(f'RM {exp:>9,.2f}'):>14} {net_str:>14}")

    conn.close()
    pause()

# ──────────────────────────────────────────────────────────
#  MAIN MENU
# ──────────────────────────────────────────────────────────
def main_menu():
    initialize_db()
    while True:
        header("Main Menu")

        # Quick balance bar
        conn = get_connection()
        totals = conn.execute("SELECT type, SUM(amount) FROM transactions GROUP BY type").fetchall()
        count  = conn.execute("SELECT COUNT(*) FROM transactions").fetchone()[0]
        conn.close()
        income  = next((t[1] for t in totals if t[0] == "Income"),  0.0)
        expense = next((t[1] for t in totals if t[0] == "Expense"), 0.0)
        balance = income - expense
        bal_col = green if balance >= 0 else red

        print(f" Balance: {bold(bal_col(f'RM {balance:,.2f}'))}   "
              f"| In: {green(f'RM {income:,.2f}')}  Out: {red(f'RM {expense:,.2f}')}  "
              f"| Records: {bold(str(count))}")
        print()
        divider()
        print(f"  {cyan('1')}. Add Transaction            {bold('[CREATE]')}")
        print(f"  {cyan('2')}. View All Transactions       {bold('[READ]')}")
        print(f"  {cyan('3')}. Filter Transactions         {bold('[READ]')}")
        print(f"  {cyan('4')}. Update Transaction          {bold('[UPDATE]')}")
        print(f"  {cyan('5')}. Delete Transaction          {bold('[DELETE]')}")
        print(f"  {cyan('6')}. Financial Summary & Report")
        print(f"  {cyan('0')}. Exit")
        divider()

        choice = input_prompt("Select option")

        if   choice == "1": add_transaction()
        elif choice == "2": view_all_transactions()
        elif choice == "3": view_filtered()
        elif choice == "4": update_transaction()
        elif choice == "5": delete_transaction()
        elif choice == "6": show_summary()
        elif choice == "0":
            clear()
            print(bold(cyan("\n  Thank you for using Personal Finance Tracker. Goodbye! 👋\n")))
            break
        else:
            print(red("  ✗ Invalid option. Please choose 0-6."))
            pause()

# ──────────────────────────────────────────────────────────
if __name__ == "__main__":
    main_menu()
