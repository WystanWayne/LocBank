# LocBank: Online Banking Management System
## CS 26 – Exam 2 Technical Documentation

**Document type:** Program technical documentation  
**Course coverage:** Weeks 4–5 Python concepts  
**Program type:** Online banking management system

## 1. Program Title and Overview

LocBank is an Online Banking Management System that allows users to manage their money through a digital platform. It does not require users to visit a physical branch, use an ATM, or handle cash. Customers sign in to a desktop application, view their account, deposit money from their connected bank accounts, and send money online. The administrator monitors customers, accounts, and transactions from a separate dashboard.

The system supports customer registration, secure sign-in with password recovery and password change, account management, digital deposits from connected accounts, transfers to other LocBank accounts, transfers to the customer's own connected accounts (banks, GCash, PayPal, and cards), transaction history with search, filters, and downloadable receipts, and a monthly savings interest feature. Because LocBank is an online banking system, there is no physical deposit or withdrawal. The available balance is shown directly on the customer dashboard, so separate balance-inquiry, withdrawal, and incoming-deposit screens are not used.

LocBank's signature feature is its **monthly savings interest**. The administrator sets one monthly interest rate for the Savings account type, and the administrator credits the interest to a selected account or to all active accounts. For the project demonstration, the rate used is **1.25% per month**, which is equivalent to the original 15% annual idea divided by 12. For example, a savings balance of ₱10,000 earns ₱125 for one month, assuming the balance stays unchanged for the entire month.

The final application is written in Python with **PyQt6** for the graphical interface and **SQLite** (`sqlite3`) for permanent storage. The program is divided into several modules so that the interface, banking logic, and database code are separate and easy to read.

## 2. Problem Description

Managing money across different banking and e-wallet applications can make it difficult to monitor balances and transaction records in one place. Users may also want their savings to earn interest while keeping the ability to move money digitally.

LocBank addresses this by providing one application for account management, digital money movement, transaction monitoring, and savings growth. Its monthly interest feature gives the project a distinct savings benefit. The program uses Python collections (lists, dictionaries, and tuples) to organize account and transaction information while it is being processed, and it saves all records to an SQLite database file so they can be loaded again when the application is reopened.

**Input:** Login information (username, email address, or contact number, and password), registration details, connected account details, transaction amount, receiver account number or connected account, notes, profile changes, and the monthly interest rate set by the administrator.

**Processing:** Validate user and account information, check available balances, process deposits from connected accounts, transfer funds between LocBank accounts, transfer funds to connected accounts, calculate monthly savings interest, update account balances, send requests (reactivation and information changes) to the administrator, and record all transactions.

**Output:** Account information, updated balances, interest earned, transaction confirmations and receipts, notifications for the administrator, and transaction history.

## 3. Program Objectives

1. Manage LocBank user and bank account information.
2. Show the customer's available balance and account details on the dashboard.
3. Process deposits from connected accounts and validate the amount before updating the balance.
4. Transfer money between two existing LocBank accounts and show the receiver's name before sending.
5. Transfer money from LocBank to the customer's connected accounts such as GCash, PayPal, banks, or personal cards.
6. Allow customers to link, view, and disconnect their outside (connected) bank accounts and review the transactions made with each one, without any physical cash deposit or withdrawal.
7. Record and display transaction history, including search, filtering, sorting, and receipts that can be saved as images.
8. Calculate and credit monthly interest to Savings accounts using the monthly rate set by the administrator.
9. Let the administrator activate or deactivate accounts and review customer requests, and let customers recover or change their passwords.
10. Save account information, requests, interest records, and transaction history in an SQLite database so the information remains available between program sessions.

## 4. Program Requirements and Features

LocBank is a graphical online banking application using Python. The interface provides account, savings, and transaction options based on the user's role. Python collections organize account balances, connected accounts, interest details, and transaction records while they are processed, while SQLite file handling saves the information.

### Main Features

1. **User login:** Customers sign in with their username, email address, or contact number and password. The administrator signs in through a separate Admin Login view opened by an icon button on the login screen. Customers can recover a forgotten password by confirming their registered email address and contact number, and can change their password from the My Account page.
2. **Account management:** Customers register themselves through the registration form. Registration creates the login, the customer profile, and one Savings account with a unique 12-digit account number and a starting balance of ₱0.00, then opens the customer dashboard directly. Every account is automatically a Savings account, so users do not select an account type. The administrator views all customers, opens a customer's full details by double-clicking the row, sorts and searches the table, and activates or deactivates accounts. Customers edit their own information; the change is sent to the administrator for approval.
3. **Account balance:** The available balance, account number, status, and monthly activity chart are shown on the customer dashboard. A separate balance-inquiry screen is not needed.
4. **Digital deposit:** Moves money from one of the customer's connected accounts (Bank, GCash, PayPal, or Card) into the LocBank balance. The customer chooses the source account, enters the amount, sees the new balance, and confirms. No physical cash is accepted. The deposit is recorded.
5. **LocBank-to-LocBank transfer:** Moves money from one LocBank account to another. The receiver is found by typing a username or account number in a search drop-down, and the account holder's name is displayed before sending. The sender's balance decreases and the receiver's balance increases by the same amount.
6. **Transfer to a connected account:** Sends money from LocBank to one of the customer's own connected accounts. The LocBank balance is reduced and the transaction is recorded if validation checks pass.
7. **Connected Bank Accounts:** Customers link banks, GCash, PayPal, and cards to LocBank. Double-clicking a connected account opens a summary of the money deposited from it, the money sent to it, and its transactions. Card numbers are stored masked (only the last four digits are kept). This replaces the old cash-out and withdrawal feature.
8. **Monthly savings interest:** Savings accounts earn interest at the monthly rate set by the administrator. The system calculates it with the formula `Monthly Interest = Savings Balance × Monthly Rate`. The administrator selects an account and chooses Apply Interest, or applies interest to all accounts. The earned amount is credited to the savings balance and recorded in the transaction history. For example, ₱10,000 at 1.25% per month earns ₱125.
9. **Transaction history and receipts:** Records digital deposits, transfers, and interest credits. Customers can search, filter by type, period, or amount (above or below), sort by recent, oldest, highest, or lowest amount, and open a receipt. A receipt shows the sender and receiver names and account numbers, the reference number, and the balance after the transaction, and it can be saved as an image.
10. **Requests and notifications:** A customer whose account was deactivated can send a reactivation request from the login notice. The administrator receives reactivation requests and information-change requests through the notification bell, compares the current and requested information, and approves or declines.
11. **Saving and loading data:** Account information, connected accounts, requests, interest details, and transaction records are saved in `Data/locbank.db` and loaded when the program starts. When two copies of the program are running (for example, the administrator and a customer), a change made in one window appears in the other within about two seconds.

### Simulated External Transactions

LocBank works with its own database only. For example, when a user sends ₱500 to a connected GCash account, LocBank checks the available balance, subtracts ₱500, and saves the transaction details. The application does not contact GCash or confirm that the money arrived in a real GCash wallet. A deposit works in the opposite direction: the LocBank balance increases after the customer chooses a connected source and amount.

For this project, connected account details should be sample or masked information, such as a test mobile number or a partially hidden card number. Do not store real card security codes, passwords, or other sensitive payment credentials. The system keeps only the last four digits of a card number.

### Monthly Savings Interest Calculation

LocBank uses one **monthly interest rate** for the Savings account type. The administrator sets the rate in percent per month (for example, 1.25), and the system stores it as a fraction (0.0125). Interest is calculated monthly:

`Monthly Interest = Savings Balance × Monthly Rate`

Example:

- Savings balance: ₱10,000.00
- Monthly rate: 1.25% (equal to 15% per year ÷ 12)
- Monthly interest earned: ₱10,000 × 0.0125 = **₱125.00**
- New balance after the interest credit: **₱10,125.00**

The example assumes the balance stays at ₱10,000 for the full month. The administrator credits interest to a selected account or to all active accounts, and the credit is recorded as an `Interest` transaction. If interest was already credited to the account in the current month, the confirmation message warns the administrator before the credit is repeated. The rate and calculation are project rules, not a promise of real financial returns.

### Rules and Limitations

- LocBank supports only one account type: **Savings**. Every account is automatically treated as a Savings account; users do not choose an account type during registration.
- Every LocBank account number must be unique. The system generates it, and the database also enforces it.
- Username, email address, and contact number must each be unique.
- Required registration, connected account, and profile fields cannot be blank.
- Every transaction amount must be greater than zero and not greater than ₱1,000,000.00 per transaction.
- A transfer cannot be greater than the available LocBank balance.
- A deposit must use one of the customer's connected accounts.
- A deactivated account cannot deposit or transfer, and the customer is told at login.
- Monthly interest is calculated using `balance × monthly rate`. It is credited by the administrator and is not credited when the amount is zero.
- A LocBank transfer must use two different existing LocBank accounts, and the receiver account must be active.
- A transfer to a connected account must use an account that belongs to the customer.
- The amount deducted from a LocBank account must match the amount recorded in the transaction history.
- Rejected transactions must not change the account balance.
- Changes to a customer's personal information take effect only after the administrator approves them.
- All amounts use one currency (Philippine peso, ₱).

LocBank does not accept physical cash deposits or perform physical cash withdrawals or ATM withdrawals. It does not make real payments to or receive real funds from GCash, PayPal, personal cards, or other banks. The application does not connect to actual financial institutions or payment service APIs.

**Implementation status:** All of the features listed above are completed in the final Python program. The test results in Section 10 were produced by running these features.

## 5. Program Structure and Modules

The following is the module structure of the final LocBank project files.

```text
LocBank/
│
├── Main.py                  # starts the program and connects the windows
├── Database.py              # SQLite connection, tables, and database upgrade
│
├── Account_management.py    # users, login, registration, accounts, connected accounts
├── Transactions.py          # deposits, transfers, interest, history, receipts
├── Requests.py              # reactivation and information-change requests
├── Validation.py            # password, email, and contact checks; formatting
├── Result.py                # result object returned by operations
│
├── LogIn_GUI.py             # customer login window
├── ForgotPassword_GUI.py    # forgot password dialog
├── Registration_GUI.py      # create an account window
├── Deactivated_GUI.py       # deactivated account notice
├── Users_GUI.py             # customer dashboard (sidebar)
├── Customer_Pages.py        # Overview, Transactions, My Account pages
├── Customer_Dialogs.py      # deposit, transfer, link account, edit information, change password
├── Administrator_GUI.py     # administrator setup and administrator login
├── Admin_Dashboard.py       # administrator dashboard
├── Admin_Dialogs.py         # customer details, interest rate, requests
│
├── Theme.py                 # colors and shared stylesheet
├── Widgets.py               # reusable interface pieces
├── Feedback.py              # confirmation, success, and error messages
├── Receipt.py               # receipt window and save-as-image
├── Charts.py                # activity chart
├── Make_Icons.py            # creates the icons
│
├── Icons/                   # icons and logo
└── Data/
    ├── locbank.db           # saved account and transaction records
    └── profiles/            # customer profile photos
```

| File | Purpose |
|---|---|
| `Main.py` | Starts the program, initializes the database, creates the windows, and opens the login window. |
| `Database.py` | Creates the SQLite tables, upgrades an older database, and provides the connection. |
| `Account_management.py` | Contains the user classes, login, registration, account lookup, connected account, and profile functions. |
| `Transactions.py` | Contains deposit, transfer, connected account transfer, monthly interest, history, and receipt functions. |
| `Requests.py` | Contains the reactivation and information-change request functions. |
| `Validation.py` | Contains password-strength, email, contact number, and money-format functions. |
| `LogIn_GUI.py` | Displays the login window and opens the screen assigned to the user's role. |
| `Users_GUI.py`, `Customer_Pages.py`, `Customer_Dialogs.py` | Customer screens: dashboard, overview, transactions, My Account, and the deposit and transfer windows. |
| `Administrator_GUI.py`, `Admin_Dashboard.py`, `Admin_Dialogs.py` | Administrator screens: setup, login, customer table, interest, and requests. |
| `Theme.py`, `Widgets.py`, `Feedback.py`, `Receipt.py`, `Charts.py` | Shared look, reusable controls, messages, receipt, and chart. |
| `Data/locbank.db` | Stores the records between runs. |

The modules are connected using Python imports. For example, the customer screens import the account and transaction classes instead of duplicating the banking logic.

**Import example:**

```python
# In Customer_Pages.py
from Account_management import AccountManagement, AuthenticationManager
from Transactions import Transactions
from Requests import RequestManager
```

This modular structure separates the user interface, banking operations, and database handling. It makes the program easier to organize, maintain, and update.

## 6. Data Structures Used

### 6.1 List

A list can hold multiple account records and transaction records. It is useful because the number of records changes as the user performs more operations. The database query `fetchall()` returns a list of rows.

```python
history = connection.execute("""
    SELECT transaction_id, transaction_date, direction, amount
    FROM transactions
    WHERE account_id = ?
    ORDER BY transaction_id DESC
""", (account_id,)).fetchall()

for record in history:
    print(record["transaction_date"], record["amount"])
```

The `history` list can contain many records. The program iterates through the list to display, filter, or sort the transactions. The transaction page also builds a list of the records that match the selected filters:

```python
rows = []

for record in self.history:
    if mode == "Above" and not record["amount"] > limit:
        continue

    rows.append(record)

rows.sort(key=lambda r: r["amount"], reverse=True)
```

### 6.2 Dictionary

A dictionary stores the details of one item using key-value pairs. Each value can be accessed using a descriptive key. The receipt of a transaction is built as a dictionary.

```python
receipt = {
    "reference": "LB-20261213-000005",
    "date": "2026-12-13 10:15:00",
    "type": "Transfer",
    "title": "Transfer Sent",
    "amount": 1000.00,
    "direction": "out",
    "from_name": "Alex Santos",
    "to_name": "Bea Cruz",
    "balance_after": 5750.00,
    "status": "Successful"
}

print(receipt["to_name"])
```

A dictionary is also used to return the problems found in a form. The key is the field and the value is the message:

```python
errors = {}

if email.strip() == "":
    errors["email"] = "*Missing requirement, enter email address"

# errors = {"email": "*Missing requirement, enter email address"}
```

The account type is not stored by the user because all LocBank accounts are Savings accounts.

### 6.3 Tuple

A tuple stores fixed values that should not be changed while the program runs. LocBank uses tuples for the supported connected account types, the quick amount buttons, and the allowed account statuses.

```python
CONNECTED_TYPES = ("Bank", "GCash", "PayPal", "Card")
QUICK_AMOUNTS = (500, 1000, 5000, 10000)

if destination_type not in CONNECTED_TYPES:
    return Result(False, "*Choose a valid account type", "type")

if status not in ("Active", "Inactive"):
    return Result(False, "Invalid account status.")
```

The `CONNECTED_TYPES` tuple lists the account types a customer may link. The program uses `in` to check whether a value is included in the allowed values. The monthly chart also uses a list of tuples, where each tuple contains the month label, money in, and money out.

## 7. Functions and Responsibilities

| Function | Module | Parameters | Returns | Purpose |
|---|---|---|---|---|
| `register_customer` | `Account_management.py` | `full_name, contact, email, address, username, password` | `Result` (customer ID in `data`) | Validates and creates the login, customer profile, and Savings account in one database transaction. |
| `get_account` | `Account_management.py` | `customer_id` | Account row | Finds the customer's account and its type and interest rate. |
| `get_balance` | `Account_management.py` | `customer_id` | Balance | Returns the current balance. |
| `add_connected_account` | `Account_management.py` | `customer_id, destination_type, name, reference` | `Result` | Validates and links a Bank, GCash, PayPal, or Card account. |
| `deposit` | `Transactions.py` | `customer_id, destination_id, amount, note` | `TransactionResult` | Adds a deposit from one of the customer's connected accounts. |
| `transfer` | `Transactions.py` | `sender_customer_id, receiver_account_number, amount, note` | `TransactionResult` | Transfers money between two LocBank accounts. |
| `transfer_to_connected` | `Transactions.py` | `customer_id, destination_id, amount, note` | `TransactionResult` | Sends money to one of the customer's connected accounts. |
| `calculate_interest` | `Transactions.py` | `balance, monthly_rate` | Interest amount (`float`) | Calculates one month of interest, rounded to two decimal places. |
| `apply_interest` | `Transactions.py` | `account_id` | `TransactionResult` | Credits one month of interest to a selected account and records it. |
| `apply_interest_to_all` | `Transactions.py` | None | `TransactionResult` | Credits interest to every active account. |
| `create_profile_update_request` | `Requests.py` | `customer_id, full_name, contact, email, address` | `Result` | Sends changed information to the administrator for approval. |
| `approve` / `reject` | `Requests.py` | `request_id` | `Result` | Applies or declines a customer request. |
| `reset_password` | `Account_management.py` | `user_id, new_password` | `Result` | Saves a new password for a verified customer. |
| `change_customer_password` | `Account_management.py` | `customer_id, current_password, new_password` | `Result` | Changes the password of a signed-in customer after checking the current one. |
| `_record` | `Transactions.py` | `connection, account_id, ...` | Transaction ID and reference | Adds a transaction record to the history. |
| `initialize_database` | `Database.py` | None | None | Creates the tables and upgrades an older database. |

### 7.1 Example: Digital Deposit Function

```python
def deposit(self, customer_id, destination_id, amount, note=""):
    amount = round(amount, 2)
    problem = self._check_amount(amount)

    if problem:
        return self._fail(problem)

    account, error = self._get_active_account(customer_id)

    if error:
        return self._fail(error)

    source = self.database.connect().execute("""
        SELECT destination_name, destination_type, destination_account
        FROM external_destinations
        WHERE destination_id = ? AND account_id = ?
    """, (destination_id, account["account_id"])).fetchone()

    if source is None:
        return self._fail("Please choose a connected account to deposit from.")

    return self._single_entry(
        account, "Deposit", "in", amount,
        f"Deposit from {source['destination_type']} - {source['destination_name']}",
        source["destination_account"], source["destination_name"],
        "Deposit successful.", destination_id, note.strip() or None
    )
```

The function checks that the amount is greater than zero and within the limit, that the customer's account is active, and that the selected connected account belongs to the customer. If a check fails, it returns a failed result and does not update the balance. In LocBank, this represents a digital deposit from a connected account, not a physical cash deposit.

### 7.2 Example: Monthly Savings Interest Function

```python
def calculate_interest(self, balance, monthly_rate):
    return round(balance * monthly_rate, 2)


def apply_interest(self, account_id):
    account = self.get_interest_account(account_id)

    if account is None:
        return self._fail("Savings account not found.")

    if account["status"] != "Active":
        return self._fail("Interest cannot be applied to a deactivated account.")

    interest = self.calculate_interest(
        account["balance"], account["interest_rate"]
    )

    if interest <= 0:
        return self._fail("There is no interest to apply.")

    return self._single_entry(
        account, "Interest", "in", interest,
        "Monthly savings interest", None, "LocBank",
        f"Interest of ₱{interest:,.2f} was credited to {account['full_name']}."
    )
```

Because every LocBank account is automatically a Savings account, the function applies the monthly rate stored for the Savings account type. It rounds the interest to two decimal places, adds it to the account balance, and records an `Interest` transaction. For example, a balance of ₱10,000 at 1.25% per month earns ₱125. A separate function, `interest_applied_this_month()`, checks the transaction history so the administrator can be warned when interest was already credited for the current month.

### 7.3 Example: LocBank Transfer Function

```python
def transfer(self, sender_customer_id, receiver_account_number, amount, note=""):
    amount = round(amount, 2)
    problem = self._check_amount(amount)

    if problem:
        return self._fail(problem)

    sender, error = self._get_active_account(sender_customer_id)

    if error:
        return self._fail(error)

    receiver_name, error = self.find_receiver(
        sender_customer_id, receiver_account_number
    )

    if error:
        return self._fail(error)

    if sender["balance"] < amount:
        return self._fail("Insufficient balance.")

    # (shortened) both balances and both history records are saved
    # together inside one "with connection:" block.
```

The function checks the amount, the sender's account, the receiver (which must exist, be active, and be different from the sender), and the sender's balance. If the checks pass, the sender is deducted and the receiver is credited by the same amount, and both history records share one reference number.

### 7.4 Example: Transfer to a Connected Account

```python
def transfer_to_connected(self, customer_id, destination_id, amount, note=""):
    amount = round(amount, 2)
    problem = self._check_amount(amount)

    if problem:
        return self._fail(problem)

    account, error = self._get_active_account(customer_id)

    if error:
        return self._fail(error)

    target = self.database.connect().execute("""
        SELECT destination_name, destination_type, destination_account
        FROM external_destinations
        WHERE destination_id = ? AND account_id = ?
    """, (destination_id, account["account_id"])).fetchone()

    if target is None:
        return self._fail("Please choose a connected account.")

    return self._single_entry(
        account, "Transfer", "out", amount,
        f"Transfer to {target['destination_type']} - {target['destination_name']}",
        target["destination_account"], target["destination_name"],
        "Transfer successful.", destination_id, note.strip() or None
    )
```

This example validates the amount and the connected account before deducting the LocBank balance. `_single_entry()` also rejects the transaction with "Insufficient balance." when the amount is greater than the balance. It does not connect to or send money to the selected service.

### 7.5 Example: Approving a Customer Request

```python
def approve(self, request_id):
    request = self._get_pending_request(request_id)

    if request is None:
        return Result(False, "This request was already answered.")

    if request["request_type"] == REACTIVATION:
        account = self.accounts.get_account(request["customer_id"])
        self.accounts.set_account_status(account["account_id"], "Active")
        message = "The account has been reactivated."

    else:
        new = json.loads(request["details"])
        result = self.accounts.update_customer(
            request["customer_id"], new["full_name"], new["contact"],
            new["email"], new["address"]
        )

        if not result.success:
            return Result(False, result.message)

        message = "The customer information has been updated."

    self._close(request_id, APPROVED)
    return Result(True, message)
```

This example represents the administrator's decision on a request. A reactivation request activates the account. An information-change request reads the saved new values, updates the customer profile, and then marks the request as approved. If the update fails (for example, the email is already registered), the request stays pending.

## 8. File Handling Procedures

LocBank saves its records in an SQLite database file named `Data/locbank.db`. The file stores customer information, accounts, connected accounts, requests, interest details, and transaction history. The `Data` folder is created automatically when the program starts. The program also uses other files: customer profile photos in `Data/profiles/`, receipt images chosen by the customer, and an error log.

```python
from pathlib import Path
import sqlite3

class DatabaseManager:

    def __init__(self):
        self.project_folder = Path(__file__).parent
        self.data_folder = self.project_folder / "Data"
        self.photo_folder = self.data_folder / "profiles"

        self.data_folder.mkdir(exist_ok=True)
        self.photo_folder.mkdir(exist_ok=True)

        self.database_path = self.data_folder / "locbank.db"
        self.connection = None

    def connect(self):
        if self.connection is None:
            self.connection = sqlite3.connect(self.database_path, timeout=10)
            self.connection.row_factory = sqlite3.Row

        return self.connection
```

JSON text is still used inside the database to store the new values of an information-change request until the administrator answers:

```python
import json

details = {"full_name": "Bea Cruz-Lim", "contact": "09171110002",
           "email": "bea@mail.com", "address": "Tagum City"}

connection.execute("INSERT INTO requests (..., details, ...) VALUES (..., ?, ...)",
                   (..., json.dumps(details), ...))

new_values = json.loads(request["details"])
```

Errors that are not handled elsewhere are saved by appending to a text file:

```python
with open(ERROR_LOG, "a", encoding="utf-8") as log:
    log.write(f"\n--- {datetime.now():%Y-%m-%d %H:%M:%S} ---\n{details}")
```

### File Modes

- **Write mode (`w`)** – Creates the file or replaces its existing contents; used when saving the cropped profile photo and the receipt image.
- **Read mode (`r`)** – Opens the file to retrieve saved records; the database file is read when the program starts, and profile photos are read when they are displayed.
- **Append mode (`a`)** – Adds text to the end of a file; used by `Data/error_log.txt`.
- **UTF-8 encoding** – Provides consistent text encoding when reading and writing text.
- **`with` statement** – Automatically saves and closes the database transaction (`with connection:`) or file (`with open(...)`) after the operation is completed.

The program saves the updated account balance and transaction history after every successful operation. If the database file does not exist, `initialize_database()` creates it with all the tables, the default Savings account type, and (after the first-time setup window) the administrator account. An older database is upgraded automatically, and the older yearly interest rate is converted to the monthly rate.

If the database cannot be written because another running copy is busy, SQLite waits up to ten seconds. The database also uses write-ahead logging so one copy can read while another one writes. If an unexpected error happens in the program, it is saved to `Data/error_log.txt` and a message is shown instead of closing the program.

**Implementation status:** The actual file name (`Data/locbank.db`), folder, and saving/loading behavior were confirmed in the completed program. Saved balances and transactions were verified after closing and reopening the database (test T12).

## 9. Error Handling

LocBank validates user input before changing account balances or recording transactions. Problems are shown in red text directly under the related text box (for example, `*Missing requirement, enter username/email/contact`), and confirmation and success messages use message boxes with the window title "LocBank".

Possible input-validation errors include:

- Empty required field in registration, login, connected account, or profile forms.
- Duplicate username, email address, or contact number.
- Invalid email address or contact number.
- A password that does not meet all five requirements, or a password confirmation that does not match.
- Receiver account number that does not exist, is inactive, or is the sender's own account.
- Zero or negative transaction amount, or an amount above the per-transaction limit.
- Transfer amount greater than the available balance.
- Deposit without a selected connected account.
- Connected account details that do not match the selected type (for example, a card number that is too short).
- A connected account that is already linked.
- A deactivated account trying to deposit or transfer.
- Interest requested when the monthly rate or balance is zero.
- A second information-change request while one is still pending.
- Wrong verification details or wrong current password.
- Unexpected program or database errors.

**Example:**

```python
amount = round(self.amount_input.value(), 2)

if amount <= 0:
    self.amount_field.set_error("*Missing requirement, enter an amount")
    return

result = self.transactions.deposit(
    self.customer_id, source["destination_id"], amount, self.note_field.text()
)

if not result.success:
    self.amount_field.set_error("*" + result.message.rstrip("."))
    return

Feedback.show_success(
    self, f"{money(amount)} was added to your LocBank account.",
    "Deposit Successful"
)
```

The amount box accepts only numbers, so letters cannot be typed. The `deposit()` function returns a failed `Result` when the amount is zero, negative, or too large, and the message is shown under the box. Database operations use `try`/`except sqlite3.Error` where a save can fail, and an error that is not caught elsewhere is handled by a program-wide handler (`sys.excepthook`) that saves the details and keeps the program running.

Rejected transactions leave the account balance unchanged. Programming errors, such as a misspelled variable name, should be found and corrected during testing instead of being hidden by a broad `except:` block.

## 10. Testing, Debugging, and Results

### 10.1 Test Cases

| Test ID | Type | Scenario | Input | Expected Result | Actual Result | Status |
|---|---|---|---|---|---|---|
| T01 | Normal | Create a valid LocBank account | Alex Santos, alex, 09171110001, alex@mail.com, valid password | A Savings account is created automatically with a unique account number and a starting balance of ₱0.00. | Account number 129549952539 was created as a Savings account with a balance of ₱0.00. | Pass |
| T02 | Normal | Digital deposit from a connected account | Deposit 1000.00 from a sample GCash account to Alex's account (balance 5000.00). | Balance increases from 5000.00 to 6000.00 and the deposit is recorded. | The balance increased to ₱6,000.00, and the deposit "Deposit from GCash - My GCash" was recorded. | Pass |
| T03 | Normal | LocBank-to-LocBank transfer | Send 1000.00 from Alex (6000.00) to Bea (2000.00). | Sender becomes 5000.00 and receiver becomes 3000.00. | The sender's balance became ₱5,000.00, and the receiver's balance became ₱3,000.00. | Pass |
| T04 | Normal | Transfer to a connected GCash account | Send 500.00 from Alex to the connected GCash account. | LocBank balance decreases by 500.00 and the transfer is recorded. | The balance decreased to ₱4,500.00, and "Transfer to GCash - My GCash" was recorded. | Pass |
| T05 | Normal | Transfer to a connected bank account | Send 300.00 from Alex to the connected BDO account. | LocBank balance decreases by 300.00 and the transfer is recorded. | The balance decreased to ₱4,200.00, and "Transfer to Bank - BDO Savings" was recorded. | Pass |
| T06 | Boundary | Deposit zero | Alex's account, amount 0 | Transaction is rejected and balance remains unchanged. | The system rejected the zero deposit with "Amount must be greater than zero.", and the balance remained unchanged. | Pass |
| T07 | Invalid | Negative transaction amount | Alex's account, amount -100.00 | Transaction is rejected and balance remains unchanged. | The system rejected the negative amount, and the account balance remained unchanged. | Pass |
| T08 | Invalid | Transfer more than available balance | Balance 500.00, transfer 1000.00 | Transaction is rejected and balance remains 500.00. | The system rejected the transfer with "Insufficient balance." The balance remained ₱500.00. | Pass |
| T09 | Invalid | Missing connected account details | Link a GCash account with empty details. | The account is not linked and an error is shown. | The system rejected it with "*Missing requirement, enter the account details". | Pass |
| T10 | Invalid | Duplicate username | Register with the username `alex` again. | Duplicate account is rejected. | The system reported "*This username is already taken" and did not create another account. | Pass |
| T11 | Invalid | Text in amount field | Amount: `abc` | The text is not accepted, an error message appears, and the application continues running. | The amount box ignored the letters (value stayed ₱0.00), the message "*Missing requirement, enter an amount" appeared, and the balance was unchanged. | Pass |
| T12 | File | Data persistence | Save transactions, close the database, and reopen it. | Account balance and transaction history are still available. | The saved balance of ₱4,200.00 and all 5 transactions were loaded after reopening. | Pass |
| T13 | Normal | Monthly savings interest | Savings balance ₱10,000.00; monthly rate 1.25%; apply one monthly interest credit. | Interest earned is ₱125.00 and the new balance is ₱10,125.00. | The system credited ₱125.00 as an Interest Credit, bringing the savings balance to ₱10,125.00. | Pass |
| T14 | Boundary | Duplicate monthly interest credit | Check the account after interest was credited this month. | The system detects the earlier credit so the administrator is warned before repeating it. | `interest_applied_this_month()` returned True, so the confirmation message warns the administrator. | Pass |
| T15 | Normal | Deposit from a PayPal source | Deposit ₱750.00 from a sample PayPal account. | LocBank balance increases by ₱750.00 and the deposit record is saved. | The deposit was saved as "Deposit from PayPal - PayPal" and the balance increased by ₱750.00. | Pass |

All 15 test cases passed.

### 10.2 Debugging and Verification

During post-testing, the system was checked to make sure that transactions were processed correctly and that account balances and transaction history were updated.

- **Issue or behavior checked:** The transfer to a connected account was checked to verify that the correct amount was deducted from the LocBank account and that the transaction was saved in the transaction history.

- **Investigation:** A test account with a balance of ₱2,000.00 was used. A transfer of ₱500.00 was made to a sample GCash account. The account balance and transaction history were inspected after the operation.

- **Correction or verification:** The transaction process was verified to ensure that the transfer amount was deducted from the account balance and that the transaction details were recorded with the correct transaction type, direction, and connected account name.

- **Retest result:** The account balance became ₱1,500.00 after the transfer. The transaction history also showed a Transfer record for ₱500.00 to "GCash - My GCash" and a receipt with the correct sender and receiver. The test was successful.

- **Additional verification – deposit from another bank:** A test account with a balance of ₱2,000.00 was used. A deposit of ₱750.00 from a sample connected bank was performed. The account balance became ₱2,750.00, and the transaction history showed a Deposit record. The test verified that the incoming deposit was added to the LocBank account and recorded successfully.

- **Additional verification – unexpected errors:** An unexpected error was raised on purpose to check the program-wide error handler. The error details were saved to the error log and the program kept running instead of closing.

- **Additional verification – two running windows:** The administrator dashboard and a customer dashboard were run at the same time with separate database connections. When the administrator deactivated the account, the customer window changed from Active to Inactive and disabled the deposit and transfer buttons within about two seconds, and it returned to Active when the administrator reactivated the account.

These tests verify LocBank's internal account balances and transaction records only. They do not confirm that money was actually sent to or received from GCash, PayPal, or another bank.

## 11. Conclusion

LocBank is an Online Banking Management System focused on digital account management, online money movement, and savings growth. Customers can view their balance, deposit money from connected accounts, transfer money to other LocBank accounts, send money to their own connected GCash, PayPal, bank, or card accounts, and download receipts. Administrators manage accounts, review customer requests, and credit monthly savings interest. Its signature feature is a monthly savings interest rate set by the administrator and credited to Savings accounts.

The project uses Python lists, dictionaries, and tuples to organize account and transaction information, functions and classes to handle banking and interest calculations, separate modules to organize the program, and SQLite and file handling to save records between sessions.

LocBank does not accept physical cash, dispense physical cash, or connect to real financial services. Connected accounts and interest credits are recorded only inside LocBank.

**Limitations:**

- Deposits and transfers involving connected accounts do not move actual money.
- The monthly interest rate is a project setting and does not represent a real financial product or guaranteed return.
- The application does not connect to GCash, PayPal, card networks, or other banks.
- The project uses one currency (Philippine peso).
- Passwords are stored as plain text in this classroom version, and password recovery uses the registered email address and contact number instead of a message sent by email.
- Monthly interest is credited manually by the administrator; there is no automatic monthly scheduler.
- The system is an educational project and must not be used to store or process real user funds.

**Possible improvements:**

1. Store passwords as secure hashes and add email or SMS verification for password recovery.
2. Add printable or downloadable account statements.
3. Add data backup and recovery.
4. Add more detailed validation for connected accounts.
5. Add an automatic monthly interest scheduler with safeguards against duplicate interest payments.
6. Add notifications for customers when they receive money.
7. If the project is expanded beyond a prototype, investigate secure and authorized payment-service integrations.

## 12. References

- Python Software Foundation. *Python 3 Documentation*. https://docs.python.org/3/
- Python Software Foundation. *The Python Tutorial – Data Structures*. https://docs.python.org/3/tutorial/datastructures.html
- Python Software Foundation. *The Python Tutorial – Input and Output*. https://docs.python.org/3/tutorial/inputoutput.html
- Python Software Foundation. *`json` module documentation*. https://docs.python.org/3/library/json.html
- Python Software Foundation. *`sqlite3` — DB-API 2.0 interface for SQLite databases*. https://docs.python.org/3/library/sqlite3.html
- Riverbank Computing. *PyQt6 Documentation*. https://www.riverbankcomputing.com/static/Docs/PyQt6/