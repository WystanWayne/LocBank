# LocBank: Online Banking Management System
## Technical Documentation – CS 26 Exam 3 (Weeks 6–7)

## 1. Project Information

| Field | Details |
|---|---|
| Project title | LocBank: Online Banking Management System |
| Student | Wystan Wayne Desabille |
| Course | CS 26 – Software Development Fundamentals |
| Examination | Exam 3 – Technical Documentation |
| Development tools | Python 3, VS Code, SQLite (`sqlite3`), PyQt6 |
| Submission date | December 4, 2026 |

## 2. System Overview, Objectives, and Requirements

### 2.1 Problem Description

Managing bank accounts and transactions manually can be slow and error-prone. Handwritten or separately stored records can contain calculation mistakes, become misplaced, and make previous transactions difficult to trace. In Exam 2, LocBank stored its records using Python lists and dictionaries saved in a JSON file. This approach made it harder to search records, maintain related information, and manage transactions consistently.

LocBank is redesigned as a desktop banking application that uses object-oriented programming, an SQLite database, and a PyQt6 graphical user interface. It allows users to manage bank accounts and perform simulated banking transactions through a desktop application.

### 2.2 Intended Users

- **Customer:** View account information, check balances, deposit, withdraw, transfer funds, and review transaction history.
- **Bank Staff:** Manage customer accounts and assist with banking transactions.
- **Administrator:** Manage system users and oversee account and transaction records.

### 2.3 Objectives

1. Provide a desktop application for managing customer accounts and banking transactions.
2. Store user, account, and transaction records in an SQLite database.
3. Apply object-oriented programming to organize the system into classes.
4. Provide different access and functions for customers, bank staff, and administrators.
5. Validate transactions to prevent invalid amounts and insufficient balances.
6. Display transaction history and provide clear messages for successful and unsuccessful operations.

### 2.4 Functional Requirements

| ID | Requirement | Intended implementation |
|---|---|---|
| FR-01 | User login | Authenticate users using their stored credentials and assigned roles |
| FR-02 | Account management | Register, view, update, and manage customer accounts |
| FR-03 | Balance inquiry | Retrieve and display the current account balance |
| FR-04 | Deposit | Add funds to an account and save the transaction |
| FR-05 | Withdrawal | Deduct funds after checking the available balance |
| FR-06 | Internal transfer | Transfer funds between LocBank accounts |
| FR-07 | External transfer | Simulate transfers to other banks, GCash, PayPal, and linked cards |
| FR-08 | Transaction history | Display previous deposits, withdrawals, and transfers |
| FR-09 | Incoming deposits | Simulate deposits coming from external banks or e-wallets |
| FR-10 | Savings interest | Calculate and record savings interest based on the configured rate |
| FR-11 | Role-based access | Display functions based on the user's assigned role |

**System limitation:** External transfers, incoming deposits, and cash-outs are simulations. The application does not connect to actual banks, GCash, PayPal, ATMs, or payment networks. It does not move real money.

### 2.5 Input–Process–Output

| Input | Process | Output |
|---|---|---|
| Username and password | Check credentials and user role | Appropriate dashboard |
| Account information | Validate and save account details | Registered or updated account |
| Account number | Retrieve account information | Account details and current balance |
| Deposit amount | Validate amount and add it to the balance | Updated balance and transaction record |
| Withdrawal amount | Check balance and deduct the amount | Updated balance and withdrawal record |
| Sender, receiver, and amount | Validate accounts and process transfer | Updated balances and transfer record |
| External destination and amount | Validate and simulate external transaction | Transaction confirmation |
| Account number | Retrieve previous transactions | Transaction history |
| Savings account balance | Calculate applicable interest | Interest transaction and updated balance |

## 3. OOP Design

### 3.1 Class Structure

```text
User (base class)
├── Customer
├── Staff
└── Administrator

BankAccount
    └── AccountType

Transaction
    └── TransactionManager

DatabaseManager
    ├── UserManager
    ├── AccountManager
    └── TransactionManager

LoginWindow (PyQt6 QWidget)
MainWindow (PyQt6 QWidget)
├── CustomerDashboard
├── StaffDashboard
└── AdministratorDashboard
```

**Explanation:** The classes represent the main parts of LocBank. The `User` class contains common user information, while `Customer`, `Staff`, and `Administrator` represent different user roles. `BankAccount` handles account information, and `Transaction` represents banking activities. The manager classes handle system operations and database communication, while the PyQt6 classes handle the graphical interface.

### 3.2 Class Responsibilities

| Class | Key attributes | Important methods | Responsibility |
|---|---|---|---|
| `User` | user_id, username, password, role | `login()`, `get_details()` | Stores common user information |
| `Customer` | customer_id, full_name, contact_number | `get_details()` | Represents a bank customer |
| `Staff` | staff_id, full_name | `get_details()` | Represents bank staff |
| `Administrator` | admin_id, full_name | `get_details()` | Represents a system administrator |
| `BankAccount` | account_number, account_type, balance, status | `deposit()`, `withdraw()`, `get_balance()` | Represents a bank account |
| `Transaction` | transaction_id, transaction_type, amount, date | `get_details()` | Represents a banking transaction |
| `DatabaseManager` | database_path, connection | `connect()`, `close()` | Handles SQLite connections |
| `AccountManager` | database | `add_account()`, `update_account()`, `get_account()` | Handles account operations |
| `TransactionManager` | database | `deposit()`, `withdraw()`, `transfer()` | Handles banking transactions |
| `LoginWindow` | input fields, buttons | `authenticate()` | Handles user login |
| `MainWindow` | current_user, dashboard | `open_dashboard()` | Displays the appropriate user interface |

### 3.3 Classes, Constructors, and Objects

A class defines the structure and behavior of an object. The `__init__()` method initializes the attributes of an object when it is created.

The following example demonstrates the `BankAccount` class:

```python
class BankAccount:
    def __init__(self, account_number, account_name, account_type, balance):
        self.account_number = account_number
        self.account_name = account_name
        self.account_type = account_type
        self.__balance = balance

    def get_balance(self):
        return self.__balance

    def deposit(self, amount):
        if amount <= 0:
            raise ValueError("Amount must be greater than zero")

        self.__balance += amount

    def withdraw(self, amount):
        if amount <= 0:
            raise ValueError("Amount must be greater than zero")

        if amount > self.__balance:
            raise ValueError("Insufficient balance")

        self.__balance -= amount


account = BankAccount("1001", "Juan Dela Cruz", "Savings", 5000.00)
```

The `account` variable is an object created from the `BankAccount` class. It contains the account information and can use the methods defined in the class.

### 3.4 Encapsulation

Encapsulation keeps important data and its operations inside a class. In the `BankAccount` class, the `__balance` attribute is intended to prevent direct changes to the account balance.

The balance is accessed through `get_balance()`, while deposits and withdrawals are performed through methods that validate the amount.

```python
def get_balance(self):
    return self.__balance

def deposit(self, amount):
    if amount <= 0:
        raise ValueError("Invalid deposit amount")

    self.__balance += amount
```

This helps ensure that balance changes follow the rules of the banking system.

### 3.5 Inheritance

Inheritance allows a class to use attributes and methods from another class. LocBank uses a common `User` class for information shared by customers, staff, and administrators.

```python
class User:
    def __init__(self, user_id, username, role):
        self.user_id = user_id
        self.username = username
        self.role = role


class Customer(User):
    def __init__(self, user_id, username, customer_id):
        super().__init__(user_id, username, "Customer")
        self.customer_id = customer_id


class Staff(User):
    def __init__(self, user_id, username, staff_id):
        super().__init__(user_id, username, "Staff")
        self.staff_id = staff_id


class Administrator(User):
    def __init__(self, user_id, username, admin_id):
        super().__init__(user_id, username, "Administrator")
        self.admin_id = admin_id
```

The `Customer`, `Staff`, and `Administrator` classes inherit the common information from `User`. The `super()` function calls the parent class constructor.

### 3.6 Polymorphism and Abstraction

Polymorphism allows different classes to use the same method name while providing their own behavior.

```python
class User:
    def get_dashboard(self):
        return "General Dashboard"


class Customer(User):
    def get_dashboard(self):
        return "Customer Dashboard"


class Staff(User):
    def get_dashboard(self):
        return "Staff Dashboard"


class Administrator(User):
    def get_dashboard(self):
        return "Administrator Dashboard"
```

The same `get_dashboard()` method produces a different result depending on the user's class.

```python
users = [
    Customer(1, "customer1", 101),
    Staff(2, "staff1", 201),
    Administrator(3, "admin1", 301)
]

for user in users:
    print(user.get_dashboard())
```

Abstraction can also be used to define common methods that subclasses must implement. If an abstract base class is used in the final implementation, its abstract methods and subclasses should be documented using the actual source code.

## 4. SQLite Database Design

### 4.1 Database Overview

**Database file:** `locbank.db`  
**Tables:** `users`, `customers`, `account_types`, `accounts`, `transactions`, `external_destinations`

SQLite is used to store LocBank's records permanently. It replaces the JSON file storage used in the earlier version.

The database uses primary keys to identify records and foreign keys to connect related information.

```text
users (1) ───────── (1) customers
                         |
                         |
                         (1)
                          |
                          (many)
                        accounts
                          |
                          |
                          (many)
                      transactions

account_types (1) ─── (many) accounts

accounts (1) ──────── (many) external_destinations
```

A user can be associated with a customer record. A customer can have one or more bank accounts, and each account can have multiple transaction records. Account types are connected to the accounts that use them.

### 4.2 Data Dictionary

**Table: `users`**

| Column | SQLite type | Constraint | Purpose |
|---|---|---|---|
| user_id | INTEGER | PRIMARY KEY AUTOINCREMENT | Unique user identifier |
| username | TEXT | UNIQUE, NOT NULL | User login name |
| password_hash | TEXT | NOT NULL | Stored password hash |
| role | TEXT | NOT NULL | Customer, Staff, or Administrator |

**Table: `customers`**

| Column | SQLite type | Constraint | Purpose |
|---|---|---|---|
| customer_id | INTEGER | PRIMARY KEY AUTOINCREMENT | Unique customer identifier |
| user_id | INTEGER | FOREIGN KEY, UNIQUE | Connected user account |
| full_name | TEXT | NOT NULL | Customer's complete name |
| contact_number | TEXT | NOT NULL | Customer contact information |
| address | TEXT | NOT NULL | Customer address |

**Table: `account_types`**

| Column | SQLite type | Constraint | Purpose |
|---|---|---|---|
| account_type_id | INTEGER | PRIMARY KEY AUTOINCREMENT | Unique account type identifier |
| type_name | TEXT | UNIQUE, NOT NULL | Savings or other supported account type |
| interest_rate | REAL | NOT NULL, CHECK >= 0 | Configured annual interest rate |

**Table: `accounts`**

| Column | SQLite type | Constraint | Purpose |
|---|---|---|---|
| account_id | INTEGER | PRIMARY KEY AUTOINCREMENT | Unique account record |
| customer_id | INTEGER | FOREIGN KEY, NOT NULL | Account owner |
| account_number | TEXT | UNIQUE, NOT NULL | Bank account number |
| account_type_id | INTEGER | FOREIGN KEY, NOT NULL | Account type |
| balance | REAL | NOT NULL, CHECK >= 0 | Current account balance |
| status | TEXT | NOT NULL | Account status |

**Table: `transactions`**

| Column | SQLite type | Constraint | Purpose |
|---|---|---|---|
| transaction_id | INTEGER | PRIMARY KEY AUTOINCREMENT | Unique transaction identifier |
| account_id | INTEGER | FOREIGN KEY, NOT NULL | Account involved in transaction |
| transaction_type | TEXT | NOT NULL | Deposit, Withdrawal, Transfer, or Interest |
| amount | REAL | NOT NULL, CHECK > 0 | Transaction amount |
| description | TEXT | Optional | Transaction details |
| transaction_date | TEXT | NOT NULL | Date and time of transaction |
| related_account | TEXT | Optional | Other account or destination involved |

**Table: `external_destinations`**

| Column | SQLite type | Constraint | Purpose |
|---|---|---|---|
| destination_id | INTEGER | PRIMARY KEY AUTOINCREMENT | Unique destination identifier |
| account_id | INTEGER | FOREIGN KEY, NOT NULL | LocBank account owner |
| destination_name | TEXT | NOT NULL | Bank or service name |
| destination_type | TEXT | NOT NULL | Bank, GCash, PayPal, or Card |
| destination_account | TEXT | NOT NULL | External account or destination reference |

> **Design note:** `REAL` is used here for an introductory database example. A production banking application should use an exact monetary representation, such as integer minor units, to avoid floating-point rounding problems. The final implementation must use one consistent approach for storing and calculating money.

### 4.3 Creating Tables

```python
import sqlite3

conn = sqlite3.connect("locbank.db")
conn.execute("PRAGMA foreign_keys = ON")

conn.executescript("""
CREATE TABLE IF NOT EXISTS users (
    user_id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT UNIQUE NOT NULL,
    password_hash TEXT NOT NULL,
    role TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS customers (
    customer_id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER UNIQUE NOT NULL,
    full_name TEXT NOT NULL,
    contact_number TEXT NOT NULL,
    address TEXT NOT NULL,
    FOREIGN KEY (user_id) REFERENCES users(user_id)
);

CREATE TABLE IF NOT EXISTS account_types (
    account_type_id INTEGER PRIMARY KEY AUTOINCREMENT,
    type_name TEXT UNIQUE NOT NULL,
    interest_rate REAL NOT NULL CHECK (interest_rate >= 0)
);

CREATE TABLE IF NOT EXISTS accounts (
    account_id INTEGER PRIMARY KEY AUTOINCREMENT,
    customer_id INTEGER NOT NULL,
    account_number TEXT UNIQUE NOT NULL,
    account_type_id INTEGER NOT NULL,
    balance REAL NOT NULL CHECK (balance >= 0),
    status TEXT NOT NULL,
    FOREIGN KEY (customer_id) REFERENCES customers(customer_id),
    FOREIGN KEY (account_type_id) REFERENCES account_types(account_type_id)
);

CREATE TABLE IF NOT EXISTS transactions (
    transaction_id INTEGER PRIMARY KEY AUTOINCREMENT,
    account_id INTEGER NOT NULL,
    transaction_type TEXT NOT NULL,
    amount REAL NOT NULL CHECK (amount > 0),
    description TEXT,
    transaction_date TEXT NOT NULL,
    related_account TEXT,
    FOREIGN KEY (account_id) REFERENCES accounts(account_id)
);

CREATE TABLE IF NOT EXISTS external_destinations (
    destination_id INTEGER PRIMARY KEY AUTOINCREMENT,
    account_id INTEGER NOT NULL,
    destination_name TEXT NOT NULL,
    destination_type TEXT NOT NULL,
    destination_account TEXT NOT NULL,
    FOREIGN KEY (account_id) REFERENCES accounts(account_id)
);
""")

conn.commit()
conn.close()
```

The `CREATE TABLE IF NOT EXISTS` statement prevents errors when the database setup is executed again and the tables already exist. Foreign-key enforcement is enabled to help maintain relationships between records.

### 4.4 CRUD Operations

CRUD stands for Create, Read, Update, and Delete. These operations allow the application to manage stored records.

| Operation | Example SQL | Application feature |
|---|---|---|
| Create | `INSERT INTO accounts ...` | Register a bank account |
| Read | `SELECT ... FROM accounts` | View account information |
| Update | `UPDATE accounts SET ... WHERE account_id = ?` | Update account details |
| Delete | `DELETE FROM accounts WHERE account_id = ?` | Remove an eligible account |

**Create:**

```python
conn.execute(
    """INSERT INTO accounts
       (customer_id, account_number, account_type_id, balance, status)
       VALUES (?, ?, ?, ?, ?)""",
    (1, "1001", 1, 5000.00, "Active")
)
conn.commit()
```

**Read:**

```python
account = conn.execute(
    "SELECT * FROM accounts WHERE account_number = ?",
    ("1001",)
).fetchone()
```

**Update:**

```python
conn.execute(
    "UPDATE accounts SET status = ? WHERE account_number = ?",
    ("Active", "1001")
)
conn.commit()
```

**Delete:**

```python
conn.execute(
    "DELETE FROM accounts WHERE account_number = ?",
    ("1001",)
)
conn.commit()
```

The examples use parameterized queries with `?` placeholders. This helps prevent SQL injection through input values. A real application should also check whether an account has related transactions before allowing deletion. For financial records, deactivation is generally safer than deleting transaction-related data.

### 4.5 Transaction Handling

A banking transaction can involve more than one database operation. For example, an internal transfer must deduct money from the sender and add the same amount to the receiver.

Both balance changes and the transaction records should succeed together. If an operation fails, the database should roll back the incomplete changes.

```python
import sqlite3
from datetime import datetime

def transfer_money(db_path, sender, receiver, amount):
    if amount <= 0:
        raise ValueError("Amount must be greater than zero")

    with sqlite3.connect(db_path) as conn:
        conn.execute("PRAGMA foreign_keys = ON")

        sender_account = conn.execute(
            "SELECT account_id, balance FROM accounts WHERE account_number = ?",
            (sender,)
        ).fetchone()

        receiver_account = conn.execute(
            "SELECT account_id FROM accounts WHERE account_number = ?",
            (receiver,)
        ).fetchone()

        if sender_account is None:
            raise ValueError("Sender account not found")

        if receiver_account is None:
            raise ValueError("Receiver account not found")

        if sender == receiver:
            raise ValueError("Cannot transfer to the same account")

        if amount > sender_account[1]:
            raise ValueError("Insufficient balance")

        conn.execute(
            "UPDATE accounts SET balance = balance - ? WHERE account_number = ?",
            (amount, sender)
        )

        conn.execute(
            "UPDATE accounts SET balance = balance + ? WHERE account_number = ?",
            (amount, receiver)
        )

        current_date = datetime.now().isoformat(timespec="seconds")

        conn.execute(
            """INSERT INTO transactions
               (account_id, transaction_type, amount, description,
                transaction_date, related_account)
               VALUES (?, ?, ?, ?, ?, ?)""",
            (sender_account[0], "Transfer", amount,
             "Outgoing transfer", current_date, receiver)
        )

        conn.execute(
            """INSERT INTO transactions
               (account_id, transaction_type, amount, description,
                transaction_date, related_account)
               VALUES (?, ?, ?, ?, ?, ?)""",
            (receiver_account[0], "Deposit", amount,
             "Incoming transfer", current_date, sender)
        )
```

**Explanation:** The transfer function checks whether both accounts exist and whether the sender has enough money. It then updates both balances and records the transaction activities. The operations are performed in one database transaction. If an exception occurs before the transaction is committed, the connection context rolls back the uncommitted changes.

### 4.6 Database Error Handling

Possible database errors include:

- `sqlite3.IntegrityError` – Occurs when a database constraint is violated, such as inserting a duplicate account number.
- `sqlite3.OperationalError` – May occur when a database operation or SQL statement cannot be completed.
- `sqlite3.DatabaseError` – General database-related error.

The application should catch database errors and display understandable messages through PyQt message boxes. Technical error details can also be recorded during debugging.

## 5. PyQt GUI Design and Integration

### 5.1 Proposed Screen Layout

```text
+--------------------------------------------------+
|                  LOCBANK                         |
|          ONLINE BANKING MANAGEMENT               |
+--------------------------------------------------+
| Username: [________________________]             |
| Password: [________________________]             |
|                                                  |
|                 [ LOG IN ]                       |
|                                                  |
|              Forgot Password?                    |
+--------------------------------------------------+
```

**Customer Dashboard:**

```text
+--------------------------------------------------+
| LOCBANK - CUSTOMER DASHBOARD                      |
+--------------------------------------------------+
| Welcome, Juan Dela Cruz                           |
|                                                  |
| Account Number: 1001                              |
| Account Type: Savings                             |
| Current Balance: PHP 5,000.00                     |
|                                                  |
| [Balance Inquiry] [Deposit] [Withdraw]            |
| [Transfer]       [Transaction History]           |
|                                                  |
| [Logout]                                         |
+--------------------------------------------------+
```

**Staff and Administrator dashboards** will display the functions available to their assigned roles. These may include customer account management, account monitoring, and transaction record management.

**Screenshot placeholders:**

- `![Login Window](screenshots/login_window.png)`
- `![Customer Dashboard](screenshots/customer_dashboard.png)`
- `![Staff Dashboard](screenshots/staff_dashboard.png)`
- `![Administrator Dashboard](screenshots/administrator_dashboard.png)`
- `![Transaction Window](screenshots/transaction_window.png)`

### 5.2 GUI Components

| PyQt component | Purpose |
|---|---|
| `QWidget` | Creates application windows |
| `QLabel` | Displays titles, labels, and account information |
| `QLineEdit` | Accepts usernames, passwords, account numbers, and amounts |
| `QPushButton` | Performs login and banking actions |
| `QTableWidget` | Displays account and transaction records |
| `QMessageBox` | Displays confirmations, errors, and success messages |
| `QComboBox` | Selects account types and transaction destinations |
| `QVBoxLayout` | Organizes widgets vertically |
| `QHBoxLayout` | Organizes widgets horizontally |
| `QFormLayout` | Organizes form labels and input fields |

### 5.3 Signals, Slots, and Event Handling

PyQt uses signals and slots to respond to user actions. For example, clicking a deposit button triggers a connected function that processes the deposit.

```python
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QPushButton, QMessageBox
)

class DepositWindow(QWidget):
    def __init__(self, transaction_manager):
        super().__init__()

        self.transaction_manager = transaction_manager

        self.setWindowTitle("LocBank - Deposit")

        layout = QVBoxLayout(self)

        self.deposit_button = QPushButton("Submit Deposit")
        layout.addWidget(self.deposit_button)

        self.deposit_button.clicked.connect(self.on_deposit_clicked)

    def on_deposit_clicked(self):
        QMessageBox.information(
            self,
            "Deposit",
            "Deposit button was clicked."
        )
```

**Explanation:** The `clicked` signal is emitted when the user presses the button. PyQt then calls the connected `on_deposit_clicked()` method. In the completed workflow, this method should read and validate the amount, call the transaction manager, refresh the displayed balance, and show the result.

### 5.4 Integration Workflow

1. The user opens LocBank and enters their login information.
2. The login window sends the entered credentials for authentication.
3. The system checks the user record and identifies the user's role.
4. The appropriate dashboard is displayed.
5. The user selects a banking operation.
6. The GUI validates the input and calls the corresponding manager class.
7. The manager performs the required database operations.
8. SQLite saves the changes.
9. The GUI refreshes the displayed information and shows a success or error message.

**Example – Deposit workflow:**

1. The customer enters the deposit amount.
2. The customer clicks the deposit button.
3. The GUI checks that the amount is valid.
4. `TransactionManager` processes the deposit.
5. The account balance is updated in SQLite.
6. A transaction record is inserted.
7. The updated balance is displayed with a confirmation message.

## 6. Implemented System Functions

The following table describes the main functions planned for the LocBank application. The function names should be adjusted to match the final source code.

| Function | Responsibility | Layer |
|---|---|---|
| `authenticate_user()` | Checks login credentials | Authentication |
| `add_account()` | Registers a new bank account | Account manager |
| `get_account()` | Retrieves account information | Account manager |
| `update_account()` | Updates account information | Account manager |
| `get_balance()` | Retrieves the current account balance | Account manager |
| `deposit()` | Adds funds and records a deposit | Transaction manager |
| `withdraw()` | Deducts funds after validation | Transaction manager |
| `transfer()` | Transfers funds between LocBank accounts | Transaction manager |
| `external_transfer()` | Simulates sending funds to an external destination | Transaction manager |
| `incoming_deposit()` | Simulates receiving funds from an external source | Transaction manager |
| `get_transaction_history()` | Retrieves previous transactions | Transaction manager |
| `calculate_interest()` | Calculates applicable savings interest | Account or transaction manager |
| `refresh_dashboard()` | Updates displayed account information | PyQt GUI |

### 6.1 Account Management

Account management allows authorized users to register, view, and update bank account information. Each account has a unique account number, an assigned customer, an account type, a balance, and an account status.

### 6.2 Deposits and Withdrawals

A deposit increases the account balance, while a withdrawal decreases it. The system checks that the amount is greater than zero before processing either transaction.

For withdrawals, the system also checks whether the account has enough available balance. If the amount is greater than the balance, the transaction is rejected.

### 6.3 Internal Transfers

Internal transfers allow customers to send money from one LocBank account to another. The system checks the sender and receiver account numbers, validates the amount, and checks the sender's balance before updating both accounts.

### 6.4 External Transactions

External transactions simulate sending and receiving money through other banks, GCash, PayPal, and linked cards. These operations are recorded in LocBank, but they do not connect to actual external payment services.

### 6.5 Transaction History

Transaction history allows users to review their previous banking activities. The system retrieves records from the `transactions` table and displays details such as the transaction type, amount, date, and description.

### 6.6 Savings Interest

The savings interest function calculates interest based on the configured annual interest rate of the account type. The rate and calculation period must be confirmed in the final implementation.

If the previously proposed annual interest rate of 15% is retained, it must be clearly identified as a simulated project setting, not a real bank interest offer. The actual calculation should specify whether interest is calculated daily, monthly, or annually.

## 7. Testing, Debugging, and Results

### 7.1 Test Environment

- Python version: [Record installed version]
- PyQt version: [Record installed version]
- Operating system: [Record actual system]
- Database: `locbank.db`
- Test date: [Record actual date]

### 7.2 Test Matrix

The following test cases describe the expected behavior of LocBank. The actual result and status must be updated after running each test.

| Test ID | Feature / Scenario | Input or precondition | Expected result | Actual result | Status |
|---|---|---|---|---|---|
| T01 | Valid login | Correct username and password | User is logged in and directed to the correct dashboard | [Record result] | Not tested |
| T02 | Invalid login | Incorrect password | Login is rejected and an error message appears | [Record result] | Not tested |
| T03 | Account registration | Valid customer and account information | Account is saved in SQLite | [Record result] | Not tested |
| T04 | Duplicate account number | Register an existing account number | Duplicate account number is rejected | [Record result] | Not tested |
| T05 | Balance inquiry | Enter an existing account number | Correct account balance is displayed | [Record result] | Not tested |
| T06 | Valid deposit | Deposit a positive amount | Balance increases and transaction is saved | [Record result] | Not tested |
| T07 | Invalid deposit | Enter zero or a negative amount | Deposit is rejected | [Record result] | Not tested |
| T08 | Valid withdrawal | Withdraw an amount within the balance | Balance decreases and transaction is saved | [Record result] | Not tested |
| T09 | Insufficient balance | Withdraw more than the available balance | Withdrawal is rejected and balance remains unchanged | [Record result] | Not tested |
| T10 | Internal transfer | Transfer to another existing LocBank account | Sender and receiver balances are updated | [Record result] | Not tested |
| T11 | Same-account transfer | Use the same account as sender and receiver | Transfer is rejected | [Record result] | Not tested |
| T12 | External transfer | Enter a valid simulated destination and amount | External transaction is recorded | [Record result] | Not tested |
| T13 | Transaction history | Open an account's transaction history | Previous transactions are displayed | [Record result] | Not tested |
| T14 | Role-based access | Log in using different user roles | Each user sees the appropriate dashboard | [Record result] | Not tested |
| T15 | Database persistence | Close and reopen the application | Previously saved records remain available | [Record result] | Not tested |

### 7.3 Screenshot Evidence

The following screenshots should be captured during actual testing:

- `screenshots/login_success.png` — successful login
- `screenshots/login_error.png` — invalid login
- `screenshots/account_registration.png` — account registration
- `screenshots/deposit_success.png` — successful deposit
- `screenshots/withdrawal_success.png` — successful withdrawal
- `screenshots/insufficient_balance.png` — rejected withdrawal
- `screenshots/transfer_success.png` — successful internal transfer
- `screenshots/transaction_history.png` — displayed transaction records
- `screenshots/database_records.png` — saved SQLite records

### 7.4 Debugging and Verification

**Issue 1: Insufficient Balance**

**Problem:** A withdrawal or transfer may attempt to deduct more money than the account currently has.

**Investigation:** Check the account balance before performing the database update. Test the transaction using an amount greater than the available balance.

**Correction:** Add a balance validation condition before processing the transaction.

**Verification:** Run the withdrawal or transfer again using an amount greater than the available balance. Confirm that the transaction is rejected and the account balance remains unchanged.

**Issue 2: Incomplete Internal Transfer**

**Problem:** A transfer could update the sender's balance without successfully updating the receiver's balance if the database operations are handled separately.

**Investigation:** Review the order of the database updates and test what happens when one operation fails.

**Correction:** Execute both balance updates and their transaction records inside one SQLite transaction.

**Verification:** Simulate a database failure during a transfer. Check that neither account has a partial balance change and that incomplete transaction records are not saved.

> These are possible debugging scenarios for LocBank. They should only be reported as actual issues encountered if they occur during development and testing.

## 8. Conclusion and Limitations

LocBank is designed to improve the earlier banking management system by using object-oriented programming, SQLite database storage, and a PyQt6 graphical user interface. The new design separates the system into classes that handle users, accounts, transactions, database operations, and GUI interactions.

SQLite provides a more organized way to store account and transaction records, while PyQt6 allows users to perform banking operations through a desktop application. The system also uses validation and database transactions to help prevent invalid operations and incomplete transfers.

**Limitations:** LocBank is an academic simulation and does not connect to real banks or payment services. External transfers, incoming deposits, and cash-outs are simulated. The system also does not provide actual ATM services, real-money processing, or production-level banking security. Additional improvements may include stronger authentication, more advanced security measures, detailed reports, and integration with legitimate financial services if the system is ever developed beyond an academic project.

## 9. References

- Python Software Foundation. *Python Documentation*. https://docs.python.org/3/
- Python Software Foundation. *sqlite3 — DB-API 2.0 interface for SQLite databases*. https://docs.python.org/3/library/sqlite3.html
- Riverbank Computing. *PyQt6 Documentation*. https://www.riverbankcomputing.com/static/Docs/PyQt6/
- SQLite. *SQLite Documentation*. https://www.sqlite.org/docs.html
- [Add other references actually used during development.]

## Appendix A. Example Project Layout

```text
LocBank/
├── Main.py
├── Database.py
├── Models.py
├── Authentication.py
├── Account_management.py
├── Transactions.py
├── LogIn_GUI.py
├── Users_GUI.py
├── Staff_GUI.py
├── Administrator_GUI.py
├── data/
│   └── locbank.db
└── screenshots/
    ├── login_window.png
    ├── customer_dashboard.png
    ├── staff_dashboard.png
    ├── administrator_dashboard.png
    ├── deposit_success.png
    ├── withdrawal_success.png
    └── transaction_history.png
```