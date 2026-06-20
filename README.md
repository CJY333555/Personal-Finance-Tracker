# Personal-Finance-Tracker

A command-line application built with **Python** and **SQLite** to help users manage their personal income and expenses efficiently. This project demonstrates full **CRUD** (Create, Read, Update, Delete) operations with a clean, colour-coded terminal interface.

---

## 📋 Table of Contents

- [Features](#-features)
- [Tech Stack](#-tech-stack)
- [Getting Started](#-getting-started)
- [How to Use](#-how-to-use)
- [CRUD Operations](#-crud-operations)
- [Project Structure](#-project-structure)
- [Screenshots](#-screenshots)
- [Author](#-author)

---

## ✨ Features

- ➕ **Add** income and expense transactions with category, amount, description, and date
- 📋 **View** all transactions in a formatted, colour-coded table
- 🔍 **Filter** transactions by type, category, date range, or month
- ✏️ **Update** any existing transaction by ID
- 🗑️ **Delete** transactions with a confirmation prompt
- 📈 **Financial Summary** showing net balance, category breakdown, and monthly overview
- 💾 **Persistent storage** using SQLite — your data is saved between sessions
- ✅ **Input validation** on all fields (amount, date format, ID)

---

## 🛠 Tech Stack

| Technology | Purpose |
|---|---|
| Python 3 | Core programming language |
| SQLite3 | Local database (built-in, no installation needed) |
| OS / Datetime | Standard library modules for system and date handling |

> **No external libraries required.** Everything runs on Python's built-in modules.

---

## 🚀 Getting Started

### Prerequisites

- Python 3.x installed on your machine
- Check your Python version:
  ```bash
  python3 --version
  ```

### Installation

1. **Clone the repository**
   ```bash
   git clone https://github.com/yourgithubusername/personal-finance-tracker.git
   ```

2. **Navigate into the project folder**
   ```bash
   cd personal-finance-tracker
   ```

3. **Run the application**
   ```bash
   python3 finance_tracker.py
   ```

> ✅ No `pip install` needed. The database file (`finance_tracker.db`) is created automatically on first run.

---

## 📖 How to Use

When you run the program, you will see the **Main Menu**:

```
══════════════════════════════════════════════════════════
  Personal Finance Tracker  |  Main Menu
══════════════════════════════════════════════════════════

  Balance: RM 2,599.50  | In: RM 4,000.00  Out: RM 1,400.50  | Records: 7

──────────────────────────────────────────────────────────
  1. Add Transaction             [CREATE]
  2. View All Transactions       [READ]
  3. Filter Transactions         [READ]
  4. Update Transaction          [UPDATE]
  5. Delete Transaction          [DELETE]
  6. Financial Summary & Report
  0. Exit
──────────────────────────────────────────────────────────
```

Enter a number to navigate the menu.

---

## 🗂 CRUD Operations

### ➕ Create — Add Transaction
- Choose transaction type: **Income** or **Expense**
- Select a category (e.g. Salary, Food, Transport, Bills)
- Enter amount, description, and date
- Data is saved to the SQLite database instantly

### 📋 Read — View Transactions
- View **all** transactions sorted by date
- Or **filter** by:
  - Type (Income / Expense)
  - Category
  - Date Range (start date to end date)
  - Month (e.g. `2024-03`)

### ✏️ Update — Edit a Transaction
- View recent records and choose an ID to edit
- Update any field: type, category, amount, description, or date
- Press **Enter** to keep the existing value

### 🗑️ Delete — Remove a Transaction
- View recent records and choose an ID to delete
- Confirmation prompt before deletion to prevent accidents

### 📈 Report — Financial Summary
- **Overall balance** (Total Income − Total Expenses)
- **Category breakdown** — see where money goes
- **Monthly overview** — income vs expenses for the last 6 months

---

## 📁 Project Structure

```
personal-finance-tracker/
│
├── finance_tracker.py    # Main application file
├── finance_tracker.db    # SQLite database (auto-created on first run)
└── README.md             # Project documentation
```

### Database Schema

```sql
CREATE TABLE transactions (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    type        TEXT    NOT NULL CHECK(type IN ('Income', 'Expense')),
    category    TEXT    NOT NULL,
    amount      REAL    NOT NULL CHECK(amount > 0),
    description TEXT,
    date        TEXT    NOT NULL
);
