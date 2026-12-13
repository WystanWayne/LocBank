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

Managing bank accounts and transactions manually can be slow and error-prone. Handwritten or separately stored records can contain calculation mistakes, become misplaced, and make previous transactions difficult to trace. LocBank uses a structured SQLite database to keep user profiles, bank accounts, connected accounts, requests, and transaction records organized and connected. LocBank is an online banking system, so money moves only digitally: there is no physical deposit or withdrawal.

### 2.2 Intended Users

- **Customer:** Create a personal LocBank account through registration, sign in, recover or change the password, view account information and the available balance, deposit money from connected bank accounts, transfer funds to other LocBank accounts or to connected accounts, review and filter the transaction history, save receipts as images, edit personal information (with administrator approval), and change the profile photo.
- **Administrator:** Monitor customers, accounts, and all transactions; search and sort the customer table; view the full details of a customer; activate or deactivate accounts; set the monthly interest rate and apply interest to selected accounts; and review customer requests (account reactivation and information changes).

### 2.3 Objectives

1. Provide a desktop application for customer registration, account management, and online banking transactions.
2. Store user, account, connected account, request, and transaction records in an SQLite database.
3. Apply object-oriented programming to organize the system into classes.
4. Provide separate access and functions for customers and the administrator.
5. Validate transactions to prevent invalid amounts and insufficient balances.
6. Display transaction history and provide clear messages for successful and unsuccessful operations.
7. Keep the administrator and customer windows up to date with each other while the program is running.

### 2.4 Functional Requirements

| ID | Requirement | Implementation |
|---|---|---|
| FR-01 | User login | Customers sign in using their username, email address, or contact number with their password; the administrator signs in through the separate Admin Login view |
| FR-02 | Customer registration | A new customer creates a customer login and linked Savings account through the registration form; the Customer role is assigned automatically and the customer is taken directly to the dashboard |
| FR-03 | Administrator login access | An Admin Login icon button (shield icon) in the top-right corner opens a separate administrator sign-in view; there is no public administrator registration |
| FR-04 | Account management | Customers register and edit their own information (changes are approved by the administrator); the administrator views customers, opens full details, and activates or deactivates accounts |
| FR-05 | Account balance | The available balance, account number, and status are displayed on the customer dashboard; a separate balance inquiry feature is not needed |
| FR-06 | Deposit | Add funds from one of the customer's connected accounts and save the transaction |
| FR-07 | Online-only banking | There is no physical withdrawal or cash deposit; money is moved only by online deposits and transfers |
| FR-08 | Internal transfer | Transfer funds between LocBank accounts; the receiver is found with a search drop-down and the account holder's name is shown before sending |
| FR-09 | Transfer to connected accounts | Send money to the customer's connected Bank, GCash, PayPal, or Card accounts |
| FR-10 | Transaction history | Display previous deposits, transfers, and interest with search, type, period, amount, and sort options, and a receipt that can be saved as an image |
| FR-11 | Connected bank accounts | Link, view, and disconnect outside accounts; double-click an account to see its transaction summary |
| FR-12 | Savings interest | The administrator sets a monthly interest rate and applies interest to a selected account or to all accounts; the credit is recorded |
| FR-13 | Role-based access | Display functions based on the user's assigned role |
| FR-14 | Password strength validation | Require passwords to contain at least 8 characters, an uppercase letter, a lowercase letter, a number, and a special character |
| FR-15 | Password recovery and change | A customer who forgot the password confirms the account with the registered email address and contact number and chooses a new one; a signed-in customer changes the password after entering the current one |
| FR-16 | Deactivated accounts and requests | A deactivated customer is told at login and can send a reactivation request; the administrator is notified through a bell icon with a counter |
| FR-17 | Live updates | Changes made in one running window appear in the other running windows within about two seconds |

**System limitation:** Transfers to connected accounts and deposits from connected accounts are recorded only inside LocBank. The application does not connect to actual banks, GCash, PayPal, ATMs, or payment networks. It does not move real money.

### 2.5 Input–Process–Output

| Input | Process | Output |
|---|---|---|
| Registration details and credentials | Validate fields, create a Customer user, customer profile, and linked Savings account | New customer account, confirmation, and the customer dashboard |
| Username/email/contact number and password | Check the customer's login identifier and password; use the separate administrator login for the Administrator role | Customer dashboard or administrator dashboard |
| Admin Login icon | Open the separate administrator sign-in view | Administrator login form |
| Registered email, contact number, and new password | Verify the account details and save the new password | Password changed confirmation |
| Connected account type, name, and details | Validate and link the account | Connected Bank Accounts list |
| Connected account and deposit amount | Validate amount and add it to the balance | Updated balance, transaction record, and receipt |
| Receiver account number, amount, and note | Validate accounts and process transfer | Updated balances, transfer records, and receipt |
| Connected account and amount | Validate and record the transfer to the connected account | Updated balance, transaction record, and receipt |
| Filters, search text, and sort choice | Filter and sort the saved transactions | Transaction history and summary |
| Changed profile information | Save a request for the administrator | Pending request, then approved or declined |
| Monthly rate and selected account | Calculate balance × monthly rate and credit it | Interest transaction and updated balance |

## 3. OOP Design

### 3.1 Class Structure

```text
User (base class)
├── Customer
└── Administrator

Result
└── TransactionResult

DatabaseManager
AuthenticationManager
AccountManagement
RequestManager
Transactions

GradientBackground (PyQt6 QWidget)
├── LoginWindow
├── RegistrationWindow
└── AdminLoginWindow

CustomerDashboard (PyQt6 QWidget)
├── OverviewPage
├── TransactionsPage
└── AccountPage

AdministratorDashboard (PyQt6 QWidget)

Dialogs (PyQt6 QDialog)
├── ForgotPasswordDialog, DeactivatedDialog, TermsAndConditions
├── DepositDialog, TransferDialog, AddConnectedAccountDialog
├── ConnectedAccountDialog, EditProfileDialog, ChangePasswordDialog
├── ReceiptDialog
└── CustomerDetailsDialog, InterestRateDialog, RequestsDialog

MainWindow (connects the windows and opens the dashboards)
```

**Explanation:** The classes represent the main parts of LocBank. The `User` class contains common user information, while `Customer` and `Administrator` represent the two user roles. The manager classes (`AuthenticationManager`, `AccountManagement`, `RequestManager`, and `Transactions`) handle the banking operations, and `DatabaseManager` handles the SQLite connection. Every operation returns a `Result` object, and banking operations return a `TransactionResult` that also carries the receipt. The PyQt6 classes handle the graphical interface, and `MainWindow` in `Main.py` creates the windows and connects their signals.

### 3.2 Class Responsibilities

| Class | Key attributes | Important methods | Responsibility |
|---|---|---|---|
| `User` | user_id, username, role | `get_dashboard()`, `get_details()` | Stores common user information and assigned role |
| `Customer` | customer_id, full_name, account_status | `get_dashboard()`, `get_details()` | Represents a bank customer |
| `Administrator` | admin_id, full_name | `get_dashboard()`, `get_details()` | Represents a system administrator |
| `AuthenticationManager` | database | `authenticate_customer()`, `authenticate_admin()`, `find_user_for_reset()`, `reset_password()`, `change_customer_password()` | Verifies credentials and handles password recovery and change |
| `AccountManagement` | database | `register_customer()`, `get_account()`, `get_customer_details()`, `update_customer()`, `set_account_status()`, `set_interest_rate()`, `add_connected_account()` | Handles registration, account, profile, connected account, and interest-rate operations |
| `RequestManager` | database, accounts | `create_reactivation_request()`, `create_profile_update_request()`, `approve()`, `reject()` | Handles requests sent to the administrator |
| `Transactions` | database | `deposit()`, `transfer()`, `transfer_to_connected()`, `apply_interest()`, `get_transaction_history()`, `get_receipt()` | Handles banking transactions, history, and receipts |
| `Result` / `TransactionResult` | success, message, data | `receipt` | Carries the outcome of an operation |
| `DatabaseManager` | database_path, connection | `connect()`, `initialize_database()`, `changed_by_others()`, `close()` | Handles SQLite connections, tables, and upgrades |
| `LoginWindow` | input fields, buttons | `login()`, `show_login_error()` | Handles customer login |
| `RegistrationWindow` | form fields, requirement checklist | `validate_registration()`, `register_customer()` | Handles customer registration |
| `CustomerDashboard` | context, pages | `refresh_dashboard()`, `check_for_changes()` | Displays the customer sidebar and pages |
| `AdministratorDashboard` | tables, notification bell | `refresh_dashboard()`, `toggle_status()`, `apply_interest()` | Displays the administrator tools |
| `MainWindow` | current_user, dashboard | `customer_login()`, `admin_login()`, `open_dashboard()`, `logout()` | Connects the windows and displays the appropriate user interface |

### 3.3 Classes, Constructors, and Objects

A class defines the structure and behavior of an object. The `__init__()` method initializes the attributes of an object when it is created.

The following example demonstrates the `Customer` class and the `AuthenticationManager` class:

```python
class Customer(User):

    def __init__(self, user_id, username, customer_id, full_name,
                 account_status="Active"):
        super().__init__(user_id, username, "Customer")
        self.customer_id = customer_id
        self.full_name = full_name
        self.account_status = account_status


class AuthenticationManager:

    def __init__(self, database):
        self.database = database

    def authenticate_customer(self, identifier, password):
        ...  # returns a Customer object, or None

authentication = AuthenticationManager(database)
customer = authentication.authenticate_customer("alex", "Passw0rd!")
```

The `authentication` variable is an object created from the `AuthenticationManager` class. It receives the `DatabaseManager` object when it is created, and `customer` is a `Customer` object that contains the logged-in customer's information.

### 3.4 Encapsulation

Encapsulation keeps important data and its operations inside a class. In LocBank, the account balance is stored in the database and can be changed only through methods of the `Transactions` class, which validate the amount and the account first. The helper methods that do the checking begin with an underscore to show they are internal.

```python
def _check_amount(self, amount):
    if amount <= 0:
        return "Amount must be greater than zero."

    if amount > MAX_AMOUNT:
        return f"The maximum amount per transaction is ₱{MAX_AMOUNT:,.2f}."

    return None

def _single_entry(self, account, transaction_type, direction, amount, ...):
    if direction == "out" and account["balance"] < amount:
        return self._fail("Insufficient balance.")
    ...
```

The `DatabaseManager` class also hides the connection details: other classes call `database.connect()` and never create their own connections. The `PasswordField` class keeps the show/hide behavior of the password box inside the class. This helps ensure that balance changes follow the rules of the banking system.

### 3.5 Inheritance

Inheritance allows a class to use attributes and methods from another class. LocBank uses a common `User` class for information shared by customers and the administrator.

```python
class User:
    def __init__(self, user_id, username, role):
        self.user_id = user_id
        self.username = username
        self.role = role


class Customer(User):
    def __init__(self, user_id, username, customer_id, full_name,
                 account_status="Active"):
        super().__init__(user_id, username, "Customer")
        ...


class Administrator(User):
    def __init__(self, user_id, username):
        super().__init__(user_id, username, "Administrator")
        self.admin_id = user_id
        self.full_name = "Administrator"
```

The `Customer` and `Administrator` classes inherit the common information from `User`. The `super()` function calls the parent class constructor. `TransactionResult` also inherits from `Result` and adds a `receipt` property, and the windows inherit from PyQt6 classes (`LoginWindow` extends `GradientBackground`, which extends `QWidget`).

### 3.6 Polymorphism and Abstraction

Polymorphism allows different classes to use the same method name while providing their own behavior.

```python
class User:
    def get_dashboard(self):
        return "General Dashboard"


class Customer(User):
    def get_dashboard(self):
        return "Customer Dashboard"


class Administrator(User):
    def get_dashboard(self):
        return "Administrator Dashboard"
```

The same `get_dashboard()` method produces a different result depending on the user's class.

```python
users = [
    Customer(1, "customer1", 101, "Juan Dela Cruz"),
    Administrator(2, "admin1")
]

for user in users:
    print(user.get_dashboard())
```

`MainWindow.open_dashboard()` uses the user's role to open the matching dashboard. Abstraction is also used when a window calls a manager method such as `transactions.transfer(...)` without knowing the SQL inside it. The final implementation does not use an abstract base class.

## 4. SQLite Database Design

### 4.1 Database Overview

**Database file:** `locbank.db` (stored in the `Data` folder)  
**Tables:** `users`, `customers`, `account_types`, `accounts`, `transactions`, `external_destinations` (shown to the customer as Connected Bank Accounts), `requests`

Customer registration creates related records in `users`, `customers`, and `accounts`. The public registration form can create Customer accounts only. The Administrator account is provisioned separately during initial system setup and is not created through the customer registration form.

SQLite is used to store LocBank's user, account, request, and transaction records permanently.

The database uses primary keys to identify records and foreign keys to connect related information.

```text
users (1) ───────── (1) customers
                         |
                         |── (many) requests
                         |
                         (1)
                          |
                          (many)
                        accounts
                          |
                          |── (many) transactions
                          |
                          └── (many) external_destinations

account_types (1) ─── (many) accounts
```

A user is associated with one customer record. A customer has a Savings account, and each account can have multiple transaction records and connected accounts. A customer can also have several requests. Account types are connected to the accounts that use them.

### 4.2 Data Dictionary

**Table: `users`**

| Column | SQLite type | Constraint | Purpose |
|---|---|---|---|
| user_id | INTEGER | PRIMARY KEY AUTOINCREMENT | Unique user identifier |
| username | TEXT | UNIQUE, NOT NULL | User login name |
| password | TEXT | NOT NULL | Plain-text password for this classroom simulation only |
| role | TEXT | NOT NULL | Customer or Administrator; public registration assigns Customer only |

**Table: `customers`**

| Column | SQLite type | Constraint | Purpose |
|---|---|---|---|
| customer_id | INTEGER | PRIMARY KEY AUTOINCREMENT | Unique customer identifier |
| user_id | INTEGER | FOREIGN KEY, UNIQUE | Connected user account |
| full_name | TEXT | NOT NULL | Customer's complete name |
| contact_number | TEXT | UNIQUE, NOT NULL | Customer contact information; also accepted as a customer login identifier |
| email | TEXT | UNIQUE, NOT NULL | Customer email address; also accepted as a customer login identifier |
| address | TEXT | NOT NULL | Customer address |
| created_at | TEXT | Optional | Date and time the customer registered |
| profile_image | TEXT | Optional | File name of the customer's profile photo |

**Registration data and account creation rules**

- The registration form collects the customer's full name, username, contact number, email address, address, password, and password confirmation.
- All required fields must be completed. The username, email address, and contact number must each be unique. The email address and contact number must have a valid format. The password and confirmation must match.
- **Password strength requirements:** the password must contain at least 8 characters, at least one uppercase letter (A–Z), at least one lowercase letter (a–z), at least one number (0–9), and at least one special character (for example, `!`, `@`, `#`, `$`, or `%`). A password that fails any requirement must be rejected.
- The registration screen shows the password requirements and provides visible feedback indicating which requirements are satisfied as the customer types. Problems appear in red text under the related box.
- For this classroom version, the password is stored as plain text in `users.password`. This is a simplified approach for the project and is not safe for a real banking application. A real application must use secure password hashing instead.
- The application assigns the `Customer` role automatically. The registrant cannot select or request the `Administrator` role.
- After validation and the customer's confirmation of the data privacy notice, the system creates one `users` record, one linked `customers` record, and one Savings `accounts` record. The new account starts with a balance of ₱0.00; any later top-up is processed as a separate transaction.
- The account number is generated by the application and checked for uniqueness before insertion.
- These related records must be inserted in one database transaction. If any insert fails, all registration changes are rolled back.

The administrator already has a separate account provisioned during authorized first-time setup. The administrator uses the **Admin Login icon button** (a shield icon) in the top-right corner of the login screen. No public administrator sign-up option is provided. The customer login identifier options do not change the separate administrator sign-in flow.

**Table: `account_types`**

| Column | SQLite type | Constraint | Purpose |
|---|---|---|---|
| account_type_id | INTEGER | PRIMARY KEY AUTOINCREMENT | Unique account type identifier |
| type_name | TEXT | UNIQUE, NOT NULL | Savings (the only account type) |
| interest_rate | REAL | NOT NULL, CHECK >= 0 | Monthly interest rate as a fraction (0.0125 = 1.25% per month), set by the administrator |

**Table: `accounts`**

| Column | SQLite type | Constraint | Purpose |
|---|---|---|---|
| account_id | INTEGER | PRIMARY KEY AUTOINCREMENT | Unique account record |
| customer_id | INTEGER | FOREIGN KEY, NOT NULL | Account owner |
| account_number | TEXT | UNIQUE, NOT NULL | 12-digit bank account number |
| account_type_id | INTEGER | FOREIGN KEY, NOT NULL | Account type |
| balance | REAL | NOT NULL, CHECK >= 0 | Current account balance |
| status | TEXT | NOT NULL | Active or Inactive |

**Table: `transactions`**

| Column | SQLite type | Constraint | Purpose |
|---|---|---|---|
| transaction_id | INTEGER | PRIMARY KEY AUTOINCREMENT | Unique transaction identifier |
| account_id | INTEGER | FOREIGN KEY, NOT NULL | Account involved in transaction |
| transaction_type | TEXT | NOT NULL | Deposit, Transfer, or Interest |
| direction | TEXT | Optional | `in` when money is added, `out` when money is removed |
| amount | REAL | NOT NULL, CHECK > 0 | Transaction amount |
| description | TEXT | Optional | Transaction details |
| transaction_date | TEXT | NOT NULL | Date and time of transaction |
| related_account | TEXT | Optional | Other account or destination involved |
| counterparty_name | TEXT | Optional | Name of the sender, receiver, or connected account shown on the receipt |
| balance_after | REAL | Optional | Balance after the transaction |
| destination_id | INTEGER | Optional | Connected account used by the transaction |
| note | TEXT | Optional | Note typed by the customer |
| reference | TEXT | Optional | Reference number shown on the receipt (both sides of a transfer share one) |

**Table: `external_destinations`** (Connected Bank Accounts)

| Column | SQLite type | Constraint | Purpose |
|---|---|---|---|
| destination_id | INTEGER | PRIMARY KEY AUTOINCREMENT | Unique destination identifier |
| account_id | INTEGER | FOREIGN KEY, NOT NULL | LocBank account owner |
| destination_name | TEXT | NOT NULL | Bank or service name |
| destination_type | TEXT | NOT NULL | Bank, GCash, PayPal, or Card |
| destination_account | TEXT | NOT NULL | External account or destination reference (card numbers are stored masked) |

**Table: `requests`**

| Column | SQLite type | Constraint | Purpose |
|---|---|---|---|
| request_id | INTEGER | PRIMARY KEY AUTOINCREMENT | Unique request identifier |
| customer_id | INTEGER | FOREIGN KEY, NOT NULL | Customer who sent the request |
| request_type | TEXT | NOT NULL | Reactivation or Profile Update |
| details | TEXT | Optional | New profile values saved as JSON text |
| status | TEXT | NOT NULL | Pending, Approved, or Rejected |
| created_at | TEXT | NOT NULL | Date and time the request was sent |
| resolved_at | TEXT | Optional | Date and time the administrator answered |
| customer_notified | INTEGER | NOT NULL, DEFAULT 1 | 0 until the customer has been told the answer |

> **Design note:** `REAL` is used here for an introductory database example, and amounts are rounded to two decimal places before they are saved. A production banking application should use an exact monetary representation, such as integer minor units, to avoid floating-point rounding problems. The final implementation uses one consistent approach for storing and calculating money.

### 4.3 Creating Tables

```python
import sqlite3

conn = sqlite3.connect("locbank.db", timeout=10)
conn.execute("PRAGMA journal_mode = WAL")
conn.execute("PRAGMA foreign_keys = ON")

conn.executescript("""
CREATE TABLE IF NOT EXISTS users (
    user_id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT UNIQUE NOT NULL,
    password TEXT NOT NULL,
    role TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS customers (
    customer_id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER UNIQUE NOT NULL,
    full_name TEXT NOT NULL,
    contact_number TEXT UNIQUE NOT NULL,
    email TEXT UNIQUE NOT NULL,
    address TEXT NOT NULL,
    created_at TEXT,
    profile_image TEXT,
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
    direction TEXT,
    amount REAL NOT NULL CHECK (amount > 0),
    description TEXT,
    transaction_date TEXT NOT NULL,
    related_account TEXT,
    counterparty_name TEXT,
    balance_after REAL,
    destination_id INTEGER,
    note TEXT,
    reference TEXT,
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

CREATE TABLE IF NOT EXISTS requests (
    request_id INTEGER PRIMARY KEY AUTOINCREMENT,
    customer_id INTEGER NOT NULL,
    request_type TEXT NOT NULL,
    details TEXT,
    status TEXT NOT NULL,
    created_at TEXT NOT NULL,
    resolved_at TEXT,
    customer_notified INTEGER NOT NULL DEFAULT 1,
    FOREIGN KEY (customer_id) REFERENCES customers(customer_id)
);
""")

conn.commit()
conn.close()
```

The `CREATE TABLE IF NOT EXISTS` statement prevents errors when the database setup is executed again and the tables already exist. Foreign-key enforcement is enabled to help maintain relationships between records. Write-ahead logging (`journal_mode = WAL`) allows one running copy of LocBank to read while another one writes, and the connection waits up to ten seconds when the database is busy.

During first-time setup, the application ensures that the default `Savings` row exists in `account_types` and shows a one-time setup window that provisions the authorized Administrator user if one has not already been created. This initialization does not expose administrator credentials in the customer interface. For this classroom version, the administrator password is stored as plain text in the `password` column, matching the simplified customer login implementation. This is not suitable for a real banking application; real systems must store securely generated password hashes. Re-running initialization does not create duplicate administrator records.

### 4.4 CRUD Operations

CRUD stands for Create, Read, Update, and Delete. These operations allow the application to manage stored records.

| Operation | Example SQL | Application feature |
|---|---|---|
| Create | `INSERT INTO accounts ...` | Register a customer's Savings account |
| Read | `SELECT ... FROM accounts` | View account information |
| Update | `UPDATE accounts SET status = ? WHERE account_id = ?` | Activate or deactivate an account |
| Delete | `DELETE FROM external_destinations WHERE destination_id = ?` | Disconnect a connected account |

**Create:**

```python
connection.execute(
    """INSERT INTO accounts
       (customer_id, account_number, account_type_id, balance, status)
       VALUES (?, ?, ?, ?, ?)""",
    (customer_id, account_number, account_type_id, 0.00, "Active")
)
```

**Read:**

```python
account = connection.execute(
    "SELECT * FROM accounts WHERE customer_id = ?",
    (customer_id,)
).fetchone()
```

**Update:**

```python
with connection:
    connection.execute(
        "UPDATE accounts SET status = ? WHERE account_id = ?",
        ("Inactive", account_id)
    )
```

**Delete:**

```python
with connection:
    connection.execute(
        "DELETE FROM external_destinations WHERE destination_id = ?",
        (destination_id,)
    )
```

The examples use parameterized queries with `?` placeholders. This helps prevent SQL injection through input values. Customer accounts and transaction records are never deleted: the administrator deactivates an account instead, because deactivation is safer than deleting transaction-related data. Only a connected account can be deleted, and the transactions already made with it are kept.

### 4.5 Transaction Handling

A banking transaction can involve more than one database operation. For example, an internal transfer must deduct money from the sender and add the same amount to the receiver.

Both balance changes and the transaction records should succeed together. If an operation fails, the database should roll back the incomplete changes.

```python
sender_balance = round(sender["balance"] - amount, 2)
receiver_balance = round(receiver["balance"] + amount, 2)
date = current_timestamp()

try:
    # Both balances and both history records change together.
    with connection:
        connection.execute(
            "UPDATE accounts SET balance = ? WHERE account_id = ?",
            (sender_balance, sender["account_id"])
        )
        connection.execute(
            "UPDATE accounts SET balance = ? WHERE account_id = ?",
            (receiver_balance, receiver["account_id"])
        )

        transaction_id, reference = self._record(
            connection, sender["account_id"], "Transfer", "out", amount,
            f"Transfer to {receiver_name}", date,
            receiver["account_number"], receiver_name, sender_balance
        )

        # The receiver's record shares the same reference number.
        self._record(
            connection, receiver["account_id"], "Transfer", "in", amount,
            f"Transfer from {sender['full_name']}", date,
            sender["account_number"], sender["full_name"],
            receiver_balance, reference=reference
        )

except sqlite3.Error as error:
    return self._fail(f"Database error: {error}")
```

**Explanation:** Before this code runs, the transfer function checks that the amount is valid, that the sender's account is active, that the receiver exists, is active, and is a different account, and that the sender has enough money. It then updates both balances and records the two transaction activities inside one `with connection:` block. The operations are performed in one database transaction. If an exception occurs before the transaction is committed, the `with` block rolls back the uncommitted changes and the function returns a failed result.

### 4.6 Database Error Handling

Possible database errors include:

- `sqlite3.IntegrityError` – Occurs when a database constraint is violated, such as inserting a duplicate account number, username, email address, or contact number.
- `sqlite3.OperationalError` – May occur when a database operation or SQL statement cannot be completed, for example when the database stays busy.
- `sqlite3.DatabaseError` – General database-related error.

The application catches database errors where a save can fail and displays understandable messages through PyQt message boxes. For example, `register_customer()` catches `sqlite3.IntegrityError` and returns a failed `Result` after the rollback. An error that is not caught elsewhere is handled by a program-wide handler that saves the technical details to `Data/error_log.txt` and shows a message, so the program keeps running.

### 4.7 Database Version and Upgrade

The database stores its layout version in SQLite's `user_version` setting. When the program starts, `initialize_database()` creates any missing table and, if it finds a database made by an older version of LocBank (version 0), it runs an upgrade that:

- adds the new columns (`created_at`, `profile_image`, and the new `transactions` columns) to the existing tables;
- fills the new transaction columns for older records (direction, running balance, counterparty name, and reference number);
- converts the previous yearly interest rate to the monthly rate by dividing it by 12;
- removes the word "simulated" from older transaction descriptions.

After the upgrade, the version is saved so the upgrade is never repeated.

## 5. PyQt GUI Design and Integration

### 5.1 Screen Layout

```text
+--------------------------------------------------+
|                                        [Admin 🛡] |
|        +--------------------------------+        |
|        |            [ LOGO ]            |        |
|        |          Welcome Back          |        |
|        |  Sign in to continue to your   |        |
|        |           account              |        |
|        |                                |        |
|        | Username / Email / Contact No. |        |
|        | [____________________________] |        |
|        | *Missing requirement, ...      |        |
|        | Password                       |        |
|        | [______________________ (eye)] |        |
|        |            Forgot password?    |        |
|        |                                |        |
|        |         [ LOGIN ]              |        |
|        |        New to LocBank?         |        |
|        |     [ Create an Account ]      |        |
|        +--------------------------------+        |
+--------------------------------------------------+
```

The login window has a blue gradient background with a white card in the middle. The **Create an Account** button opens the customer registration form. During registration, the password field must be validated against all five password-strength rules: at least 8 characters, one uppercase letter, one lowercase letter, one number, and one special character. A checklist shows which rules are satisfied. The **Admin Login icon button** (a shield icon) is positioned in the top-right corner, separate from the main customer login controls. Selecting it opens a dedicated administrator login view. The administrator account is already provisioned; users cannot create an administrator account through registration. Customer login accepts a username, email address, or contact number in the same identifier field. **Forgot password?** opens the password recovery window. Missing or incorrect input is shown as red text directly under the related box.

**Customer Registration Form:**

```text
+----------------------+---------------------------+
|     [ LOGO ]         |   CREATE YOUR ACCOUNT     |
|                      |                           |
|  Join LocBank today  | Full Name      Username   |
|  - Send money in     | [__________]  [_________] |
|    seconds           | Contact No.    Email      |
|  - Connect bank,     | [__________]  [_________] |
|    GCash, PayPal     | Address                   |
|  - Earn monthly      | [_______________________] |
|    interest          | Password   Confirm Pass.  |
|  - Track every       | [_____(eye)] [_____(eye)] |
|    transaction       |                           |
|                      | [ ] At least 8 characters |
|                      | [ ] One uppercase letter  |
|                      | [ ] One lowercase letter  |
|                      | [ ] One number            |
|                      | [ ] One special character |
|                      | [ ] Passwords match       |
|                      |                           |
|                      | [CREATE ACCOUNT] [Back]   |
+----------------------+---------------------------+
```

After the customer accepts the data privacy notice and confirms, the system creates a customer login and a linked Savings account with an initial balance of ₱0.00. The application displays a success message with the new account number and opens the customer dashboard directly.

**Customer Dashboard:**

```text
+------------+-------------------------------------+
| [ LOGO ]   | Good morning, Juan                  |
|            |                                     |
| Overview   | +-----------------+ +------+ +-----+ |
| Transac-   | | AVAILABLE       | |Money | |Money| |
|  tions     | | BALANCE         | |in    | |out  | |
| My Account | | ₱5,000.00       | +------+ +-----+ |
|            | | Account No. ... | |Intr. | |Total| |
|            | +-----------------+ +------+ +-----+ |
|            | [   Deposit   ] [ Transfer Money ]  |
|            |                                     |
|            | Activity chart     Recent transact. |
| (avatar)   | [ bars per month ] [ table        ] |
| Juan D.    |                                     |
| [Logout]   |                                     |
+------------+-------------------------------------+
```

The Overview page shows the balance card, monthly statistics, the **Deposit** and **Transfer Money** buttons, a six-month activity chart, and the recent transactions. The **Transactions** page has the search, filter, and sort controls above the history table. The **My Account** page shows the profile photo, account details, the **Edit Information**, **Change Password**, and photo buttons, and the **Connected Bank Accounts** table.

**Administrator Dashboard:**

```text
+--------------------------------------------------+
| [LOGO] Administrator Dashboard   (bell) admin [Logout] |
+--------------------------------------------------+
| [Customers] [Active] [Inactive] [Balances] [Pending] |
| [Customers and Accounts] [All Transactions]       |
| [ Search ...................... ] [All Statuses v] |
| Name | Username | Contact | Email | Acct | Balance |
| ...  | ...      | ...     | ...   | ...  | ...     |
| [Deactivate Account]   [Set Rate] [Apply to All] [Apply Interest] |
+--------------------------------------------------+
```

**The Customer and Administrator dashboards** display the functions available to their assigned roles. The Administrator dashboard includes the customer table (sortable, searchable, and filterable by status), the full-details window opened by double-clicking a customer, the activate/deactivate and interest buttons, the all-transactions tab, and a notification bell with a red counter that opens the requests window.

**Screenshot placeholders:**

`[LocBank Screenshots](screenshots/LocBank_Screenshots.pdf)`

### 5.2 GUI Components

| PyQt component | Purpose |
|---|---|
| `QWidget` | Creates application windows and pages |
| `QDialog` | Creates the deposit, transfer, receipt, request, and other pop-up windows |
| `QLabel` | Displays titles, labels, the logo, and account information |
| `QLineEdit` | Accepts usernames, passwords, account numbers, and profile information; the password box holds the show/hide eye icon |
| `QDoubleSpinBox` | Accepts amounts and the interest rate |
| `QPushButton` | Performs login, registration, and banking actions; also displays the Admin Login icon |
| `QTableWidget` | Displays customers, connected accounts, and transaction records |
| `QMessageBox` | Displays confirmations, errors, and success messages |
| `QComboBox` | Selects connected accounts, filters, and sort options |
| `QCompleter` | Shows the receiver search drop-down in the transfer window |
| `QTabWidget` / `QStackedWidget` | Switches between the administrator tabs and the customer pages |
| `QFileDialog` | Chooses a profile photo and the file name of a saved receipt |
| `QTimer` | Checks every two seconds whether another running window changed the data |
| `QVBoxLayout`, `QHBoxLayout`, `QGridLayout` | Organize widgets vertically, horizontally, and in grids |

### 5.3 Visual Theme and Login Controls

The LocBank interface uses **Segoe UI** as its preferred font (with Helvetica and Arial as fallbacks) and a **navy-blue, white, and blue-accent** color palette taken from the LocBank logo. Active accounts are shown in green and inactive accounts in red. These are the selected design choices for a clean banking-style interface; they are not fixed requirements imposed by PyQt6. The shared colors and the application-wide stylesheet are written in `Theme.py`, reusable controls are in `Widgets.py`, and the icons are saved in the `Icons` folder. The icons were drawn by `Make_Icons.py`. Every window and message box has the title "LocBank".

The customer login form has one identifier field that accepts a username, email address, or contact number. The password field uses `QLineEdit.EchoMode.Password` to hide the entered characters. An eye icon inside the box changes the echo mode: a closed-eye icon with the tooltip "Show password" is displayed while the password is hidden, and an open-eye icon with the tooltip "Hide password" is displayed while it is visible. The same password box is used in the administrator login, registration, password recovery, and change password windows. The Admin Login icon button (shield) is placed in the top-right corner and opens the separate administrator login view.

### 5.4 Signals, Slots, and Event Handling

PyQt uses signals and slots to respond to user actions. For example, clicking the login button triggers a connected method that checks the fields, and the window then emits its own signal that `MainWindow` receives.

```python
from PyQt6.QtCore import pyqtSignal

class LoginWindow(GradientBackground):

    admin_login_requested = pyqtSignal()
    register_requested = pyqtSignal()
    forgot_password_requested = pyqtSignal()
    login_requested = pyqtSignal(str, str)

    def create_layout(self):
        ...
        self.login_button.clicked.connect(self.login)
        self.identifier_field.input.returnPressed.connect(self.login)

    def login(self):
        identifier = self.identifier_field.text()
        password = self.password_field.input.text()

        if identifier == "":
            self.identifier_field.set_error(MISSING_IDENTIFIER)
            return

        self.login_requested.emit(identifier, password)
```

```python
# In Main.py
self.login_window.login_requested.connect(self.customer_login)
```

**Explanation:** The `clicked` signal is emitted when the user presses the button. PyQt then calls the connected `login()` method. The method validates the fields, shows red error text under an empty box, and otherwise emits `login_requested`, which calls `MainWindow.customer_login()`. In the same way, the dashboards use a `QTimer` signal every two seconds to check for changes made by another running window and refresh the screen.

### 5.5 Integration Workflow

1. A new customer selects **Create an Account** and completes the registration form, including an email address. An existing customer enters a username, email address, or contact number and password on the customer login screen.
2. The registration process validates required fields, checks that the username, email address, and contact number are each available, checks all five password-strength requirements, and confirms that the password fields match. The GUI displays which password rules are satisfied and shows each problem under its box.
3. For this classroom version, the system stores the entered password as plain text in `users.password`.
4. After the customer accepts the data privacy notice and confirms, the system creates the Customer user record, customer profile, and linked Savings account in one SQLite transaction. The new account starts at ₱0.00.
5. The customer receives a success message and is signed in to the dashboard directly.
6. During customer login, the system searches the username, email address, or contact number and compares the entered password with the stored password. If the credentials are valid and the account is active, it opens the Customer dashboard. If the account is deactivated, a notice with a **Request Reactivation** button is shown instead.
7. The administrator selects the **Admin Login icon button** in the top-right corner. The separate administrator login view authenticates the already-provisioned administrator account and opens the Administrator dashboard.
8. After login, the user selects an operation. The GUI validates the input, asks for confirmation, and calls the corresponding manager class.
9. The manager performs the required database operations, and SQLite saves the changes.
10. The GUI refreshes the displayed information, shows a success or error message, and, for a transaction, shows the receipt.
11. Every two seconds, each open dashboard checks whether another running window changed the database and reloads its data if so.

The public registration workflow always assigns the Customer role. Administrator credentials and account creation are handled through authorized setup, not through the customer-facing registration form. Closing a dashboard with the window's exit (X) button asks for confirmation before logging out and closing the program.

**Example – Deposit workflow:**

1. The customer clicks **Deposit** and chooses a connected account.
2. The customer enters the deposit amount (or uses a quick amount button) and sees the new balance.
3. The customer clicks **Review Deposit** and confirms.
4. The GUI checks that the amount is valid.
5. `Transactions.deposit()` processes the deposit.
6. The account balance is updated in SQLite.
7. A transaction record is inserted.
8. A success message is shown, and the receipt with the updated balance is displayed.

## 6. Implemented System Functions

The following table describes the main functions of the final LocBank application.

| Function | Responsibility | Layer |
|---|---|---|
| `register_customer()` | Validates registration data and creates a Customer login, profile, and Savings account | Account management |
| `authenticate_customer()` / `authenticate_admin()` | Verifies credentials and retrieves the assigned role and account status | Authentication |
| `create_initial_admin()` | Provisions the administrator account during authorized first-time setup when one does not already exist | Database initialization |
| `find_user_for_reset()` / `reset_password()` | Verifies the registered details and saves a new password for a forgotten password | Authentication |
| `change_customer_password()` | Changes a signed-in customer's password after the current password is checked | Authentication |
| `get_account()` / `get_balance()` | Retrieves account information and the current balance | Account management |
| `get_all_customers()` / `get_customer_details()` | Retrieves the customer table and the full details of one customer (never the password) | Account management |
| `update_customer()` / `validate_profile()` | Validates and saves profile information | Account management |
| `set_account_status()` | Activates or deactivates an account | Account management |
| `add_connected_account()` / `remove_connected_account()` | Links or disconnects a Bank, GCash, PayPal, or Card account | Account management |
| `deposit()` | Adds funds from a connected account and records a deposit | Transactions |
| `find_receiver()` / `get_receiver_choices()` | Looks up a receiver's name and lists accounts for the search drop-down | Transactions |
| `transfer()` | Transfers funds between LocBank accounts | Transactions |
| `transfer_to_connected()` | Sends funds to one of the customer's connected accounts | Transactions |
| `get_transaction_history()` / `get_receipt()` | Retrieves previous transactions and builds a receipt | Transactions |
| `get_connected_account_activity()` | Retrieves the totals and transactions of one connected account | Transactions |
| `set_interest_rate()` | Saves the monthly interest rate | Account management |
| `calculate_interest()` / `apply_interest()` | Calculates and credits monthly interest to an account | Transactions |
| `create_reactivation_request()` / `create_profile_update_request()` | Sends a request to the administrator | Requests |
| `approve()` / `reject()` | Applies or declines a request | Requests |
| `changed_by_others()` | Detects changes made by another running window | Database |
| `refresh_dashboard()` | Updates displayed account information | PyQt GUI |

### 6.1 Account Management

Account management allows customers to register themselves and edit their own information, and it allows the administrator to manage existing customer account records. During customer registration, LocBank validates the submitted profile and login details, creates a user with the Customer role, creates the linked customer profile, and generates a unique 12-digit Savings account number. The account begins with a ₱0.00 balance. The registration inserts are grouped in one database transaction so an incomplete registration does not leave orphaned records.

The Administrator account is created separately through an authorized initialization process. The login screen provides an **Admin Login icon button** in the top-right corner that opens a separate administrator sign-in view. The customer registration form never offers an Administrator role or administrator account creation.

**Customer registration process:**

1. Collect the full name, username, contact number, email address, address, password, and password confirmation.
2. Reject missing fields, an already-used username, email address, or contact number, an invalid email address or contact number, passwords that do not meet every strength requirement, or passwords that do not match their confirmation. Each problem is shown in red under its box.
3. Check that the password is at least 8 characters long and contains at least one uppercase letter, one lowercase letter, one number, and one special character. Display the status of each requirement in the registration form.
4. Show the data privacy notice and ask for confirmation.
5. Store the password in the `users.password` column as plain text for this classroom simulation only. Do not use this storage method in a real application.
6. Assign the `Customer` role in the application code; do not accept a role value from the registration form.
7. Generate a unique account number and identify the configured Savings account type.
8. Insert the user, customer profile, and bank account records in one SQLite transaction.
9. Set the initial account balance to ₱0.00, the account status to `Active`, and save the registration date.
10. Commit the transaction only after all records are inserted successfully. If an operation fails, roll back the transaction and show an error message.
11. Display a success message with the account number and open the customer dashboard.

The password confirmation is used only to validate the form and is not stored. Email addresses and contact numbers are stored in the customer profile and must be unique so either can identify one customer during login. The administrator account is provisioned separately during authorized setup; its credentials are not displayed in the public registration interface or embedded as visible default credentials.

**Administrator account tools:** The administrator opens a customer's full details (including the registered date, but never the password) by double-clicking the row in the customer table, sorts the table by clicking a column, searches by name, username, contact, email, or account number, and filters by status. The administrator activates or deactivates an account after a confirmation, and a message confirms the result.

### 6.2 Deposits

A deposit increases the account balance. Because LocBank is an online bank, a deposit always comes from one of the customer's connected accounts, which is chosen in the deposit window. The system checks that the amount is greater than zero and within the per-transaction limit, that the account is active, and that the connected account belongs to the customer. The window also shows the balance the customer will have after the deposit, and a confirmation is asked before the money is added. A physical cash deposit and a withdrawal feature are not part of the system.

### 6.3 Internal Transfers

Internal transfers allow customers to send money from one LocBank account to another. The customer types a username or account number in the receiver box, and a drop-down lists the matching accounts as `username • account number`. Selecting one fills in the account number, and the receiver's name is displayed for confirmation. The system checks the receiver account (it must exist, be active, and not be the sender's own account), validates the amount, and checks the sender's balance before updating both accounts. The transfer receipt shows the sender's and receiver's names and account numbers and has the same reference number for both customers.

### 6.4 Connected Accounts and External Transactions

Customers link banks, GCash, PayPal, and cards under **Connected Bank Accounts** in My Account. Each type has its own detail check (for example, a bank account number of 6–20 digits, a GCash mobile number, a PayPal email address, or a card number of 12–19 digits), and card numbers are stored masked. A customer can deposit from a connected account and transfer to a connected account. These operations are recorded in LocBank, but they do not connect to actual external payment services. Double-clicking a connected account shows the money deposited from it, the money sent to it, the number of transactions, and the list of transactions, and each transaction opens its receipt.

### 6.5 Transaction History

Transaction history allows users to review their previous banking activities. The system retrieves records from the `transactions` table and displays the reference number, date, type, amount, description, and balance after the transaction. Customers can search by reference, description, name, or note, filter by type (deposits, transfers sent, transfers received, or interest), by period (today, last 7 days, last 30 days, this month, this year), or by amount above or below a value, and sort by most recent, oldest, highest amount, or lowest amount. The page also totals the money in and money out of the filtered records. A receipt opens by double-clicking a record, and it can be saved as a PNG or JPEG image.

### 6.6 Savings Interest

The savings interest function calculates interest based on the **monthly** interest rate of the Savings account type, using `balance × monthly rate`. The administrator sets the rate in percent per month with the **Set Monthly Interest Rate** button (the project demonstration uses 1.25%, which equals the earlier idea of 15% per year divided by 12). The administrator then selects a customer and clicks **Apply Interest**, or clicks **Apply to All Accounts**. A confirmation shows the balance, the rate, and the amount, and warns the administrator if interest was already credited to the account in the current month. The credit is saved as an `Interest` transaction. The interest is a project setting, not a real bank interest offer.

### 6.7 Requests and Notifications

A customer's information changes are not saved directly. The **Edit Information** button sends the new values to the administrator as a `Profile Update` request, and the customer sees a notice that the request is waiting. The administrator receives a count on the notification bell, compares the current and requested information side by side, and approves or declines. The customer is told the decision the next time the dashboard checks for updates. A customer whose account was deactivated is told at login and can send a `Reactivation` request, and a customer can have only one pending request of each type.

### 6.8 Live Updates

Each dashboard checks the database every two seconds using SQLite's `data_version` value, which changes when another connection saves a change. When it changes, the dashboard reloads its data. For example, when the administrator deactivates an account, the status in the customer's window changes to Inactive, the Deposit and Transfer buttons are disabled, and a message is shown; when the administrator reactivates the account, the status changes back to Active.

## 7. Testing, Debugging, and Results

### 7.1 Test Environment

- Python version: 3.12.3
- PyQt version: PyQt6 6.12.1 (Qt 6.12.0)
- Operating system: Ubuntu Linux 24.04 (automated tests with the PyQt6 offscreen display)
- Database: `locbank.db`
- Test date: December 13, 2026

The tests were run with scripts that call the manager classes and the PyQt6 windows directly with test data.

### 7.2 Post-Test Results

After completing the testing process, the LocBank system was evaluated using different test cases to verify its functionality, reliability, and database operations. The test results below show that the system performed as expected.

| Test ID | Feature / Scenario | Actual Result | Status |
|---|---|---|---|
| T01 | Valid customer login by username | Customer successfully logged in and was directed to the Customer dashboard. | Passed |
| T01A | Valid customer login by email | Customer successfully logged in using their registered email address (not case-sensitive). | Passed |
| T01B | Valid customer login by contact number | Customer successfully logged in using their registered contact number; spaces and dashes were ignored. | Passed |
| T02 | Customer registration | Customer account, profile, and Savings account were successfully created with an initial balance of ₱0.00 and status Active. | Passed |
| T03 | Duplicate username | System rejected the registration and showed "*This username is already taken" under the box. | Passed |
| T03A | Duplicate email address | System rejected the registration because the email address was already registered. | Passed |
| T03B | Duplicate contact number | System rejected the registration because the contact number was already in use. | Passed |
| T03C | Duplicate rejected by the database | The database uniqueness constraints rejected the duplicate and no incomplete records were created. | Passed |
| T04 | Password mismatch | Registration was rejected and "*Passwords do not match" was shown under the confirmation box. | Passed |
| T04A | Password shorter than 8 characters | System rejected the password and marked "At least 8 characters" as unmet in the checklist. | Passed |
| T04B | Missing uppercase letter | System identified the missing uppercase requirement and prevented registration. | Passed |
| T04C | Missing lowercase letter | System identified the missing lowercase requirement and prevented registration. | Passed |
| T04D | Missing number | System rejected the password because it did not contain a number. | Passed |
| T04E | Missing special character | System rejected the password because it did not contain a special character. | Passed |
| T04F | Password meets all requirements | System accepted the password after all requirements were satisfied and confirmation matched. | Passed |
| T04G | Empty registration form | Every empty box showed "*Missing requirement, enter ..." and nothing was saved. | Passed |
| T05 | Public administrator registration attempt | Registration always assigned the Customer role; only one administrator exists and the form has no role option. | Passed |
| T05A | Duplicate administrator provisioning | Running the setup again did not create a second administrator. | Passed |
| T06 | Administrator login icon | Selecting the Admin Login icon opened the separate administrator login view and hid the customer login. | Passed |
| T06A | Password show/hide | The eye icon changed the password between hidden and visible, and the tooltip changed between "Show password" and "Hide password". | Passed |
| T06B | Administrator login | Valid administrator credentials opened the Administrator dashboard. | Passed |
| T07 | Invalid login | System rejected incorrect credentials and an unknown username. | Passed |
| T07A | Login error message | "*Incorrect username/email/contact or password" was shown in red under the password box. | Passed |
| T07B | Empty login fields | Both boxes showed "*Missing requirement, ..." in red and no login was attempted. | Passed |
| T08 | Unique account numbers | The generated account numbers were all different. | Passed |
| T08A | Duplicate account number | The database rejected a duplicate account number (UNIQUE constraint). | Passed |
| T08B | Link connected accounts | Bank, GCash, and PayPal accounts were linked and listed. | Passed |
| T08C | Duplicate connected account | System rejected linking the same account twice with "*This account is already connected". | Passed |
| T09 | Account balance display | The dashboard showed ₱2,750.00, equal to the database balance, together with the account number and Active status. | Passed |
| T09A | Invalid connected account details | System rejected a missing account name and a card number that was too short. | Passed |
| T09B | Card number masked | Only the last four digits of the card number were stored. | Passed |
| T10 | Valid deposit from a connected account | Balance increased from ₱0.00 to ₱5,000.00 and the deposit was recorded with a receipt showing the source and the customer. | Passed |
| T10A | Deposit from a GCash account | Balance increased by ₱1,000.00 and the deposit was recorded. | Passed |
| T10B | Deposit from a PayPal account | Balance increased by ₱750.00 and the deposit was recorded. | Passed |
| T11 | Invalid deposit | System rejected zero, negative, and above-limit amounts and a missing connected account; the balance was unchanged. | Passed |
| T12 | Transfer to a connected account | Balance decreased by ₱500.00 and the transfer was recorded with the connected account as receiver. | Passed |
| T13 | Insufficient balance | System rejected the transfer with "Insufficient balance." and kept the original balance unchanged. | Passed |
| T14 | Internal transfer | Sender's balance decreased by ₱1,000.00 and the receiver's balance increased by ₱1,000.00; both records were saved. | Passed |
| T14A | Transfer receipt names | The receipt showed the sender and receiver names, and both customers' receipts had the same reference number. | Passed |
| T14B | Receiver name lookup | The account holder's name was displayed after the account number was entered. | Passed |
| T14C | Receiver search list | The drop-down list contained the other customers and not the sender's own account. | Passed |
| T15 | Same-account transfer | System rejected the transfer to the sender's own account. | Passed |
| T15A | Unknown receiver and zero amount | System rejected an account number that does not exist and a zero amount. | Passed |
| T16 | Connected account summary | The summary showed the money deposited, the money sent, and the number of transactions of the connected account. | Passed |
| T17 | Transaction history | Previous transactions were successfully retrieved and displayed, newest first. | Passed |
| T17A | History search, filters, and sorting | Type, amount (above/below), period, search, and sort options returned the expected records. | Passed |
| T18 | Role-based access | Customers and administrators were directed to their respective dashboards. | Passed |
| T18A | Login after reactivation | A reactivated customer reached the Customer dashboard. | Passed |
| T19 | Database persistence | Previously saved balances and transactions remained available after closing and reopening the database. | Passed |
| T20 | Registration rollback | A forced registration failure did not leave incomplete user, customer, or account records. | Passed |
| T22 | Receipt saved as image | The receipt was saved as a PNG image file. | Passed |
| T23 | Monthly savings interest | With a monthly rate of 1.25%, ₱10,000.00 earned ₱125.00 and the new balance was ₱10,125.00. | Passed |
| T23A | Administrator sets the monthly rate | The rate entered as 1.25% was saved as 0.0125. | Passed |
| T23B | Interest with a zero balance | System refused to apply interest because there was nothing to credit. | Passed |
| T24 | Interest already credited this month | The system detected the earlier credit so the administrator is warned before repeating it. | Passed |
| T26 | Deactivated account | Login reported the Inactive status, and deposits and transfers were refused. | Passed |
| T27 | Reactivation approved | The account became Active and the pending count returned to zero. | Passed |
| T28 | Reactivation request | The request was sent once; a second request while one was pending was refused. | Passed |
| T29 | Information change request | The request was saved and the customer's profile stayed unchanged until approval. | Passed |
| T29A | Second pending information request | System refused a second pending information-change request. | Passed |
| T30 | Information change approved | The customer's name and address were updated after approval. | Passed |
| T31 | Information change declined | The customer's profile stayed unchanged after the request was declined. | Passed |
| T31A | Information change with a registered contact number | The request was rejected because the contact number belongs to another customer. | Passed |
| T31B | Information change without changes | System refused a request that had no changes. | Passed |
| T32 | Forgot password with wrong details | System refused to continue when the email address did not match. | Passed |
| T33 | Forgot password reset | A weak or unchanged password was rejected; the new password worked and the old one stopped working. | Passed |
| T34 | Change password with a wrong current password | System refused with "*Current password is incorrect". | Passed |
| T35 | Change password | A weak or unchanged password was rejected; a valid new password was saved and could be used to log in. | Passed |
| T36 | Profile photo | A picture was cropped, saved, shown, and removed; a file that is not a picture was rejected. | Passed |
| T37 | Live update between two running windows | The customer window changed from Active to Inactive (buttons disabled) and back to Active after the administrator's changes. | Passed |
| T38 | Exit (X) confirmation | Cancel kept the dashboard open; confirming closed it. | Passed |
| T39 | Unexpected error | The error was saved to the log and a message was shown while the program kept running. | Passed |
| T40 | Upgrade of an older database | Older records were kept, the yearly rate was converted to a monthly rate, the new columns were filled, and a second upgrade changed nothing. | Passed |

Based on the test results, all 73 listed test cases passed. The system successfully performed the expected operations and rejected invalid inputs.

### 7.3 Screenshot Evidence

**Screenshot File:**

`[LocBank Screenshots](screenshots/LocBank_Test_Screenshots.pdf)`

### 7.4 Debugging and Verification

During the development and testing of LocBank, several issues were identified and corrected to improve the system's functionality and reliability.

**Issue 1: Insufficient Balance Validation**

**Problem:** During transaction testing, transfers could attempt to deduct an amount greater than the available account balance.

**Investigation:** The transaction process was reviewed to check whether the account balance was validated before performing the deduction.

**Correction:** A balance validation condition was added before processing transfers. The system now checks whether the available balance is sufficient, and the transfer window also shows the message under the amount box.

**Verification:** The transfer functions were tested using amounts greater than the available balance. The system rejected the transactions and kept the account balance unchanged.

**Issue 2: Incomplete Internal Transfer**

**Problem:** During internal transfer testing, there was a possibility that the sender's balance could be updated without successfully updating the receiver's balance.

**Investigation:** The database operations for transferring money were reviewed to determine whether both account updates and transaction records were handled together.

**Correction:** The sender's balance update, receiver's balance update, and both transaction records were placed inside a single SQLite transaction (`with connection:`). This ensures that the operations are completed together or rolled back if an error occurs.

**Verification:** The transfer process was tested, including a forced database failure during registration (the same transaction pattern). The system prevented incomplete records and partial balance updates.

**Issue 3: Duplicate Registration Information**

**Problem:** Registering an account using an existing username, email address, or contact number could result in duplicate information.

**Investigation:** The registration validation and database table constraints were checked to identify whether existing user information was properly verified.

**Correction:** Validation checks and database uniqueness constraints were applied to the username, email address, and contact number fields, and the registration form shows which detail is already registered.

**Verification:** Registration was tested using existing usernames, email addresses, and contact numbers. The system rejected duplicate information and prevented incomplete registration records.

**Issue 4: Password Visibility and Validation**

**Problem:** The password input needed to remain hidden while typing, and users needed to know whether their passwords met the required conditions.

**Investigation:** The password input field and registration validation conditions were reviewed to verify the visibility control and password requirements.

**Correction:** The password field was configured to hide entered characters by default. An eye icon inside the box (with the tooltips "Show password" and "Hide password") was added, along with password requirements for minimum length, uppercase letter, lowercase letter, number, and special character.

**Verification:** The password visibility control was tested, and different passwords were entered to check each requirement. The system correctly identified unmet requirements and accepted passwords that satisfied all conditions.

**Issue 5: Window Layout Problems**

**Problem:** On a screen with larger text, the Decline and Approve buttons in the requests window covered part of the table, and some confirmation buttons cut off their text (for example, "Create Account").

**Investigation:** The window had a fixed height that was too small for the table, and the message box buttons were not wide enough for their text.

**Correction:** The requests window was changed to a resizable window with a minimum size, the confirmation button for registration was shortened to "Confirm", and every confirmation button now measures its text to set a minimum width.

**Verification:** The windows were displayed again, and the buttons no longer overlapped the table or cut off their text.

**Issue 6: Program Closing After an Unexpected Error**

**Problem:** An unexpected error inside a button or timer method could close the whole program.

**Investigation:** In PyQt6, an exception that is not handled inside a slot can terminate the application. The windows were reviewed for places where this could happen, and a test was run with many button, filter, and sort actions together with the live-update timers.

**Correction:** A program-wide error handler was added to `Main.py`. It saves the error details to `Data/error_log.txt` and shows a message so the program keeps running. The database was also changed to write-ahead logging, a ten-second wait for a busy database, and the logout order was changed so a login window is always visible. The timer that checks for answered requests now stops with its window.

**Verification:** An error was raised on purpose and was written to the log without closing the program, and three separate programs writing to the same database at the same time produced no database errors.

**Overall Debugging Result**

After the identified issues were corrected, the affected features were tested again. The system produced the expected results, and the completed tests confirmed that the corrections worked as intended.

## 8. Conclusion and Limitations

LocBank is a desktop online banking application that uses object-oriented programming, SQLite database storage, and a PyQt6 graphical user interface. Customers can register for their own accounts, deposit money from their connected accounts, transfer money online, review and download receipts, and manage their own profile and password, while the administrator uses a separately provisioned account and a dedicated Admin Login entry point to manage accounts, review requests, and credit monthly interest. The design separates the system into classes that handle users, accounts, requests, transactions, database operations, and GUI interactions.

SQLite provides a more organized way to store account and transaction records, while PyQt6 allows users to perform banking operations through a desktop application. The system also uses validation, confirmation messages, and database transactions to help prevent invalid operations and incomplete transfers, and the administrator and customer windows stay up to date with each other while the program is running.

**Limitations:** LocBank does not connect to real banks or payment services. Deposits from and transfers to connected accounts are recorded only inside LocBank. The system also does not provide actual ATM services, real-money processing, or production-level banking security. In particular, this classroom version stores passwords as plain text, recovers forgotten passwords by checking the registered email address and contact number instead of sending a code, and must never be used for real accounts or real financial information. Live updates work for programs that use the same database file. Additional improvements may include stronger authentication, password hashing, email or SMS verification, automatic monthly interest, detailed reports, and integration with legitimate financial services if the system is ever developed.

## 9. References

- Python Software Foundation. *Python Documentation*. https://docs.python.org/3/
- Python Software Foundation. *sqlite3 — DB-API 2.0 interface for SQLite databases*. https://docs.python.org/3/library/sqlite3.html
- Riverbank Computing. *PyQt6 Documentation*. https://www.riverbankcomputing.com/static/Docs/PyQt6/
- SQLite. *SQLite Documentation*. https://www.sqlite.org/docs.html
- SQLite. *Write-Ahead Logging*. https://www.sqlite.org/wal.html

## Appendix A. Project Layout

```text
LocBank/
│
├── Main.py
├── Database.py
├── Account_management.py
├── Transactions.py
├── Requests.py
├── Validation.py
├── Result.py
├── LogIn_GUI.py
├── ForgotPassword_GUI.py
├── Registration_GUI.py
├── Deactivated_GUI.py
├── Users_GUI.py
├── Customer_Pages.py
├── Customer_Dialogs.py
├── Administrator_GUI.py
├── Admin_Dashboard.py
├── Admin_Dialogs.py
├── Theme.py
├── Widgets.py
├── Feedback.py
├── Receipt.py
├── Charts.py
├── Make_Icons.py
│
├── Icons/
│   └── (logo and icon images)
│
├── Data/
│   ├── locbank.db
│   ├── error_log.txt
│   └── profiles/
│
├── screenshots/
│   ├── LocBank_Screenshots.pdf
│   └── LocBank_Test_Screenshots.pdf
│
└── readme/
    ├── CS26_Exam2_Desabille_WystanWayne.md
    └── CS26_Exam3_Technical_Documentation.md
```