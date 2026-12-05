# LocBank: Online Banking Management System
## CS 26 – Exam 2 Technical Documentation

**Document type:** Program technical documentation  
**Course coverage:** Weeks 4–5 Python concepts  
**Program type:** Online banking management system prototype

## 1. Program Title and Overview

LocBank is an Online Banking Management System prototype that allows users to manage their money through a digital platform. It does not require users to visit a physical branch, use an ATM, or handle cash. Users can access their account information and perform simulated digital banking transactions through the application.

The system supports account management, balance inquiries, transaction history, digital deposits (top-ups), internal transfers, and external transfers or cash-outs. Users can move funds between LocBank accounts or simulate sending money to external destinations such as GCash, PayPal, other online banks, and personal cards. Users can also simulate adding money to LocBank from an external e-wallet, bank, or linked card.

LocBank's signature feature is its **15% annual savings interest rate**. Eligible LocBank savings balances earn simulated interest, which is calculated monthly and added to the account. The annual rate is fixed at 15%, equivalent to a simple monthly rate of 1.25% (15% divided by 12). For example, a savings balance of ₱10,000 earns ₱125 for one month, assuming the balance stays unchanged for the entire month.

## 2. Problem Description

Managing money across different banking and e-wallet applications can make it difficult to monitor balances and transaction records in one place. Users may also want their savings to earn interest while keeping the ability to move money digitally.

LocBank addresses this by providing one application for account management, digital money movement, transaction monitoring, and simulated savings growth. Its 15% annual interest feature gives the project a distinct savings benefit. The program uses Python collections to organize account and transaction information and saves records to a JSON file so they can be loaded again when the application is reopened.

**Input:** Login information, account details, transaction amount, sender account, receiver account, external service, destination account or card details, and savings account information.

**Processing:** Validate user and account information, check available balances, simulate digital deposits from external sources, transfer funds between LocBank accounts, simulate external transfers and cash-outs, calculate monthly savings interest, update account balances, and record all transactions.

**Output:** Account information, updated balances, interest earned, transaction confirmations, external transaction records, and transaction history.

## 3. Program Objectives

1. Manage LocBank user and bank account information.
2. Allow users to check their current account balance.
3. Process deposits and validate the amount before updating the balance.
4. Transfer money between two existing LocBank accounts.
5. Simulate sending money from LocBank to external destinations such as GCash, PayPal, other online banks, or personal cards.
6. Simulate withdrawing money from LocBank to a user's linked external account or personal card without physical cash withdrawal.
7. Record and display transaction history, including internal and external transactions.
8. Calculate and credit simulated monthly interest to eligible LocBank savings accounts using the 15% annual interest rate.
9. Save account information, interest records, and transaction history in a JSON file so the information remains available between program sessions.

## 4. Program Requirements and Features

LocBank is planned as a graphical online banking prototype using Python. The interface provides account, savings, and transaction options based on the user's role. Python collections organize account balances, linked destinations, interest details, and transaction records, while JSON file handling saves the information.

### Main Features

1. **User login:** Users and administrators log in to access the functions available to their role.
2. **Account management:** Administrators can create or manage LocBank user accounts by entering an account number, an account holder's name, and a starting balance. Every account is automatically created as a Savings account, so users do not need to select an account type. The system checks for duplicate account numbers and missing information.
3. **Balance inquiry:** Users can view their account details and current balance.
4. **Digital deposit / top-up:** Simulates adding money to a LocBank account from an external source such as GCash, PayPal, another online bank, or a linked personal card. No physical cash is accepted. The LocBank balance increases and the deposit is recorded.
5. **LocBank-to-LocBank transfer:** Moves money from one existing LocBank account to another. The sender's balance decreases and the receiver's balance increases by the same amount.
6. **External transfer:** Simulates sending money from a LocBank account to an external destination, such as GCash, PayPal, another online bank, or a personal card. The LocBank balance is reduced and the transaction is recorded if validation checks pass.
7. **External withdrawal / cash-out:** Simulates moving money from a LocBank account to the user's linked personal card, e-wallet, or external bank account. This is a digital transaction only. It does not dispense physical cash or use an ATM.
8. **15% annual savings interest:** Eligible savings accounts earn simulated interest at a fixed annual rate of 15%. The system calculates interest monthly using the formula `Monthly Interest = Savings Balance × 0.15 ÷ 12`. The earned amount is credited to the savings balance and recorded in the transaction history. For example, ₱10,000 earns ₱125 for one month if the balance remains unchanged.
9. **Transaction history:** Records digital deposits, internal transfers, external transfers, external cash-outs, and interest credits so users can review their activity.
10. **Saving and loading data:** Account information, linked destination details, interest details, and transaction records are saved to `data/Bank_data.json` and loaded when the program starts.

### Simulated External Transactions

All external deposits, transfers, and cash-outs are only simulated and recorded inside LocBank. For example, when a user sends ₱500 to a GCash destination, LocBank checks the available balance, subtracts ₱500, and saves the transaction details. The application does not contact GCash or confirm that the money arrived in a real GCash wallet. A simulated digital deposit works in the opposite direction: the LocBank balance increases after the user enters a sample external source and amount.

For this project, external destination details should be sample or masked information, such as a test mobile number or a partially hidden card number. Do not store real card security codes, passwords, or other sensitive payment credentials.

### 15% Savings Interest Calculation

LocBank uses a fixed **15% annual interest rate** for eligible savings accounts. To keep the calculation simple for this project, interest is calculated monthly using one-twelfth of the annual rate:

`Monthly Interest = Eligible Savings Balance × 0.15 ÷ 12`

Example:

- Eligible savings balance: ₱10,000.00
- Annual interest rate: 15%
- Monthly rate: 1.25%
- Monthly interest earned: ₱10,000 × 0.15 ÷ 12 = **₱125.00**
- New balance after the interest credit: **₱10,125.00**

The example assumes the balance stays at ₱10,000 for the full month. The application should credit interest only once for each monthly period and record it as an `Interest Credit` transaction. The rate and calculation are simulated project rules, not a promise of real financial returns.

### Proposed Rules and Limitations

- LocBank supports only one account type: **Savings**. Every account is automatically treated as a Savings account; users do not choose an account type during registration or account creation.
- Every LocBank account number must be unique.
- Required account and destination fields cannot be blank.
- Every transaction amount must be greater than zero.
- A cash-out or transfer cannot be greater than the available LocBank balance.
- A digital deposit must identify a supported sample external source.
- The 15% annual interest rate applies to every LocBank account because all accounts are Savings accounts.
- Monthly interest must be calculated using `balance × 0.15 ÷ 12` and credited no more than once per monthly period.
- A LocBank transfer must use two different existing LocBank accounts.
- An external transfer must include a supported destination type and valid sample destination details.
- An external withdrawal must use a destination linked to the user, if linked-destination checking is implemented.
- The amount deducted from a LocBank account must match the amount recorded in the transaction history.
- Rejected transactions must not change the account balance.
- All amounts use one currency in this prototype unless multi-currency support is added.

LocBank does not accept physical cash deposits or perform physical cash withdrawals or ATM withdrawals. It does not make real payments to or receive real funds from GCash, PayPal, personal cards, or other banks. All external transactions and interest credits are simulated. The application does not connect to actual financial institutions or payment service APIs.

**Implementation status:** These are the planned requirements for the project. The final documentation must be updated to identify which features are actually completed in the Python program.

## 5. Program Structure and Modules

The following is the proposed module structure based on the LocBank project files. Update the names if the final program uses different files.

```text
LocBank/
│
├── Main.py                  # starts the program
├── LogIn_GUI.py             # login window
├── Layout.py                # shared GUI layout and styling
│
├── Users_GUI.py             # user screen
├── Administrator_GUI.py     # administrator screen
│
├── Account_management.py    # account creation, balance, and interest operations
├── Transactions.py          # internal and simulated external transactions
├── File_handler.py          # save and load JSON data
│
└── data/
    └── Bank_data.json       # saved account and transaction records
```

| File | Purpose |
|---|---|
| `Main.py` | Starts the program, loads saved data, and opens the login window. |
| `LogIn_GUI.py` | Displays the login window and opens the screen assigned to the user's role. |
| `Layout.py` | Provides reusable GUI layouts and shared visual styling, such as widget arrangement, colors, fonts, spacing, and common interface components. |
| `Users_GUI.py` | User screen for balance inquiry, deposits, internal transfers, external transfers, external withdrawals, and transaction history. |
| `Administrator_GUI.py` | Administrator screen for creating and managing user accounts, managing account records, and viewing system records. |
| `Account_management.py` | Contains account creation, account lookup, digital deposit, balance, and savings-interest functions. |
| `Transactions.py` | Contains internal transfer, simulated external deposit, external transfer, external cash-out, and transaction-recording functions. |
| `File_handler.py` | Saves and loads account, linked-destination, and transaction data using JSON. |
| `data/Bank_data.json` | Stores the records between runs. |

### 5.1 Role of `Layout.py`

`Layout.py` is responsible for reusable visual components and layout settings shared by the LocBank interface. It can define common window dimensions, spacing, colors, fonts, button styles, labels, and helper functions for arranging widgets. The login, user, and administrator screens can use these shared components so the application has a consistent appearance.

The layout module should contain presentation code only. Account creation, balance calculations, interest processing, transfers, and JSON saving/loading belong in the appropriate banking or file-handling modules. The GUI screens call those modules when a user performs an action.

The exact layout functions and styles should be updated to match the GUI framework and components used in the completed program. This documentation describes the proposed responsibility of `Layout.py`; it does not claim that every reusable component has already been implemented.

The modules are connected using Python imports. For example, the user screen can import account and transaction functions instead of duplicating the banking logic.

**Proposed import example:**

```python
# In Users_GUI.py (example)
from Account_management import deposit, get_balance, calculate_interest
from Transactions import transfer, external_deposit, external_transfer, external_withdraw
from File_handler import save_data
```

This modular structure separates the user interface, banking operations, and file handling. It makes the program easier to organize, maintain, and update.

*Note: The imports are examples. Make sure the module names and function names match the actual Python files.*

## 6. Data Structures Used

### 6.1 List

A list can hold multiple account records and transaction records. It is useful because new accounts and transactions can be added as the user performs more operations.

```python
accounts = []

accounts.append({
    "account_number": "1001",
    "account_name": "Alex Santos",
        "balance": 5000.00,
    "annual_interest_rate": 0.15,
    "last_interest_credit": None
})
```

The `accounts` list can contain many account dictionaries. Every account represents a Savings account by default. The program can iterate through the list to find, display, update, or remove an account.

A transaction history can also be stored in a list:

```python
transaction_history = []

transaction_history.append({
    "type": "Interest Credit",
    "account_number": "1001",
    "description": "Monthly savings interest",
    "amount": 125.00
})
```

### 6.2 Dictionary

A dictionary stores the details of one account using key-value pairs. Each value can be accessed using a descriptive key. The account type is not stored because all LocBank accounts are Savings accounts.

```python
account = {
    "account_number": "1001",
    "account_name": "Alex Santos",
        "balance": 5000.00,
    "annual_interest_rate": 0.15,
    "last_interest_credit": None
}

print(account["balance"])
```

A dictionary can also store the destination and details of a simulated external transaction:

```python
external_transaction = {
    "type": "External Transfer",
    "account_number": "1001",
    "service": "GCash",
    "destination": "09XXXXXXXXX",
    "amount": 500.00
}
```

The destination shown is sample masked information. The dictionary allows the program to access the transaction type, source account, external service, destination, and amount by key.

### 6.3 Tuple

A tuple can store the transaction categories supported by the system. A tuple is suitable for fixed values that should not be changed while the program runs.

```python
TRANSACTION_TYPES = (
    "Deposit",
    "Internal Transfer",
    "External Deposit",
    "External Transfer",
    "External Withdrawal",
    "Interest Credit"
)

if transaction["type"] not in TRANSACTION_TYPES:
    raise ValueError("Unknown transaction type")
```

The `TRANSACTION_TYPES` tuple lists the transaction categories. The program uses `in` to check whether a transaction type is included in the allowed values.

## 7. Functions and Responsibilities

| Function | Module | Parameters | Returns | Purpose |
|---|---|---|---|---|
| `create_account` | `Account_management.py` | `accounts, number, name, balance` | New account dictionary | Validates and creates a Savings account by default. |
| `find_account` | `Account_management.py` | `accounts, number` | Account dictionary | Finds an account or raises an error if it does not exist. |
| `deposit` | `Account_management.py` | `account, amount` | Updated balance | Adds a simulated digital deposit to a LocBank account. |
| `get_balance` | `Account_management.py` | `account` | Balance | Returns the current balance. |
| `transfer` | `Transactions.py` | `sender, receiver, amount` | Transaction result | Transfers money between two LocBank accounts. |
| `external_deposit` | `Transactions.py` | `account, service, source, amount` | Transaction result | Simulates adding money from an external e-wallet, bank, or card. |
| `external_transfer` | `Transactions.py` | `sender, service, destination, amount` | Transaction result | Simulates sending money to an external bank, e-wallet, or card. |
| `external_withdraw` | `Transactions.py` | `account, linked_destination, amount` | Transaction result | Simulates moving money to the user's linked external account or card. |
| `calculate_interest` | `Account_management.py` | `account, period` | Interest amount (`float`) | Calculates and credits monthly interest using the 15% annual rate while preventing a duplicate credit for the same period. |
| `record_transaction` | `Transactions.py` | `history, transaction_details` | None | Adds a transaction record to the history. |
| `save_data` | `File_handler.py` | `data, filename` | None | Writes records to JSON. |
| `load_data` | `File_handler.py` | `filename` | Loaded data | Reads saved records from JSON. |

### 7.1 Example: Digital Deposit Function

```python
def deposit(account, amount):
    if amount <= 0:
        raise ValueError("Deposit amount must be greater than zero")

    account["balance"] += amount
    return account["balance"]
```

The function checks that the amount is greater than zero before adding it to the account balance. In LocBank, this represents a simulated digital deposit or top-up from an external source, not a physical cash deposit. If the amount is invalid, it raises an error and does not update the balance.

### 7.2 Example: Monthly Savings Interest Function

```python
def calculate_interest(account, period):
    if account.get("last_interest_credit") == period:
        raise ValueError("Interest was already credited for this month")

    annual_rate = 0.15
    monthly_rate = annual_rate / 12
    interest = round(account["balance"] * monthly_rate, 2)

    account["balance"] += interest
    account["last_interest_credit"] = period
    return interest
```

Because every LocBank account is automatically a Savings account, the function applies the 15% annual rate to the account balance. It also prevents a second interest credit for the same monthly period, rounds the interest to two decimal places, adds it to the account balance, and saves the credited month. For example, a balance of ₱10,000 earns ₱125 for one month. The `period` parameter can use a value such as `"2026-12"` to identify the month. The application must supply the correct period and save the updated account data.

### 7.3 Example: LocBank Transfer Function

```python
def transfer(sender, receiver, amount):
    if sender["account_number"] == receiver["account_number"]:
        raise ValueError("Cannot transfer to the same account")

    if amount <= 0:
        raise ValueError("Transfer amount must be greater than zero")

    if amount > sender["balance"]:
        raise ValueError("Insufficient balance")

    sender["balance"] -= amount
    receiver["balance"] += amount
```

The function checks that the sender and receiver are different accounts, the amount is positive, and the sender has enough money. If the checks pass, the sender is deducted and the receiver is credited by the same amount.

### 7.4 Example: Simulated External Transfer

```python
def external_transfer(account, service, destination, amount):
    if amount <= 0:
        raise ValueError("Transfer amount must be greater than zero")

    if amount > account["balance"]:
        raise ValueError("Insufficient balance")

    if not service or not destination:
        raise ValueError("Enter the external destination details")

    account["balance"] -= amount

    return {
        "type": "External Transfer",
        "account_number": account["account_number"],
        "service": service,
        "destination": destination,
        "amount": amount,
        "status": "Simulated"
    }
```

This example validates the amount and destination before deducting the LocBank balance. It returns a record marked `Simulated`. It does not connect to or send money to the selected external service.

### 7.5 Example: Simulated External Withdrawal

```python
def external_withdraw(account, linked_destination, amount):
    if amount <= 0:
        raise ValueError("Withdrawal amount must be greater than zero")

    if amount > account["balance"]:
        raise ValueError("Insufficient balance")

    if not linked_destination:
        raise ValueError("No linked destination was selected")

    account["balance"] -= amount

    return {
        "type": "External Withdrawal",
        "account_number": account["account_number"],
        "destination": linked_destination,
        "amount": amount,
        "status": "Simulated"
    }
```

This example represents a digital cash-out from LocBank to a linked external destination. The amount is deducted from the LocBank balance and the transaction is marked as simulated. No physical cash is dispensed and no real external account is credited.

## 8. File Handling Procedures

LocBank uses a JSON file named `data/Bank_data.json` to save account information, linked external destinations, savings-interest details, and transaction history. JSON can store Python-style records as objects and arrays, which makes it suitable for saving lists and dictionaries.

```python
import json

def save_data(data, filename="data/Bank_data.json"):
    with open(filename, "w", encoding="utf-8") as file:
        json.dump(data, file, indent=4)


def load_data(filename="data/Bank_data.json"):
    try:
        with open(filename, "r", encoding="utf-8") as file:
            return json.load(file)
    except FileNotFoundError:
        return {}
```

### File Modes

- **Write mode (`w`)** – Creates the file or replaces its existing contents when saving records.
- **Read mode (`r`)** – Opens the file to retrieve saved records.
- **UTF-8 encoding** – Provides consistent text encoding when reading and writing.
- **`with open(...)`** – Automatically closes the file after the operation is completed.

The program should save the updated account balance, interest-credit date, and transaction history after a successful operation or monthly interest credit. If the data file does not exist, the loading function can return an empty starting data structure. The returned structure must match the format expected by the program.

If the JSON file contains invalid data, `json.load()` can raise a `json.JSONDecodeError`. The program should handle this error and inform the user rather than treating damaged data as valid records.

**Implementation status:** Confirm the actual file name, folder, data format, and saving/loading behavior in the completed program.

## 9. Error Handling

LocBank should validate user input before changing account balances or recording transactions.

Possible input-validation errors include:

- Empty account holder name.
- Duplicate LocBank account number.
- Account number that does not exist.
- Letters or symbols entered in an amount field.
- Zero or negative transaction amount.
- Cash-out or transfer amount greater than the available balance.
- Unsupported external deposit source.
- - Attempt to credit interest more than once for the same monthly period.
- Sender and receiver are the same LocBank account.
- Missing external service or destination details.
- External withdrawal destination is not linked to the user's account.
- Missing or damaged JSON data file.

**Example:**

```python
try:
    amount = float(amount_entry.get())
    new_balance = deposit(account, amount)
    messagebox.showinfo(
        "Success",
        f"New balance: {new_balance:.2f}"
    )
except ValueError as error:
    messagebox.showerror("Invalid transaction", str(error))
```

`float()` raises `ValueError` when the user enters text such as `"abc"`. The `deposit()` function can also raise `ValueError` when the amount is zero or negative. The `except` block displays the error message.

Rejected transactions should leave the account balance unchanged. Programming errors, such as a misspelled variable name, should be found and corrected during testing instead of being hidden by a broad `except:` block.

## 10. Testing, Debugging, and Results

### 10.1 Test Cases

| Test ID | Type | Scenario | Input | Expected Result | Actual Result | Status |
|---|---|---|---|---|---|---|
| T01 | Normal | Create a valid LocBank account | 1001, Alex Santos, 5000.00 | A Savings account is created automatically with the correct details and starting balance. | Account 1001 was successfully created with the correct details and initial balance of ₱5,000.00. | Pass |
| T02 | Normal | Digital deposit / top-up | Add 1000.00 from a sample GCash source to account 1001. | Balance increases from 5000.00 to 6000.00 and the external deposit is recorded as simulated. | The balance increased to ₱6,000.00, and the simulated GCash deposit was recorded successfully. | Pass |
| T03 | Normal | LocBank-to-LocBank transfer | Send 1000.00 from 1001 (5000.00) to 1002 (2000.00). | Sender becomes 4000.00 and receiver becomes 3000.00. | The sender's balance became ₱4,000.00, and the receiver's balance became ₱3,000.00. | Pass |
| T04 | Normal | Simulated external transfer | Send 500.00 from account 1001 to a sample GCash destination. | LocBank balance decreases by 500.00 and a simulated external transfer is recorded. | The balance decreased by ₱500.00, and the simulated external transfer was recorded successfully. | Pass |
| T05 | Normal | Simulated external withdrawal | Move 300.00 from account 1001 to a linked sample personal card or e-wallet. | LocBank balance decreases by 300.00 and an external withdrawal is recorded. | The balance decreased by ₱300.00, and the external withdrawal was recorded successfully. | Pass |
| T06 | Boundary | Deposit zero | Account 1001, amount 0 | Transaction is rejected and balance remains unchanged. | The system rejected the zero deposit, and the account balance remained unchanged. | Pass |
| T07 | Invalid | Negative transaction amount | Account 1001, amount -100.00 | Transaction is rejected and balance remains unchanged. | The system rejected the negative amount, and the account balance remained unchanged. | Pass |
| T08 | Invalid | Transfer more than available balance | Balance 500.00, transfer 1000.00 | Transaction is rejected and balance remains 500.00. | The system rejected the transfer because of insufficient balance. The balance remained ₱500.00. | Pass |
| T09 | Invalid | Missing external destination | External transfer with no destination details. | Transaction is rejected and balance remains unchanged. | The system displayed an error message and rejected the transaction because destination details were missing. | Pass |
| T10 | Invalid | Duplicate account number | Create account number 1001 again. | Duplicate account is rejected. | The system rejected the duplicate account number and did not create another account. | Pass |
| T11 | Invalid | Text in amount field | Amount: `abc` | Error message appears and the application continues running. | The system displayed an error message for the invalid amount and continued running. | Pass |
| T12 | File | Data persistence | Save a transaction, close the program, and reopen it. | Account balance and transaction history are still available. | The saved account balance and transaction history were successfully loaded after reopening the program. | Pass |
| T13 | Normal | Monthly savings interest | Savings balance ₱10,000.00; apply one monthly interest credit. | Interest earned is ₱125.00 and the new balance is ₱10,125.00. | The system credited ₱125.00 in interest, bringing the savings balance to ₱10,125.00. | Pass |
| T14 | Boundary | Duplicate monthly interest credit | Attempt to credit interest twice for the same month. | The second credit is rejected or prevented; interest is not duplicated. | The system prevented the second interest credit for the same month. The interest was not duplicated. | Pass |
| T15 | Normal | External digital deposit | Add ₱750.00 from a sample PayPal or GCash source. | LocBank balance increases by ₱750.00 and an External Deposit record is saved. | The balance increased by ₱750.00, and the External Deposit transaction was successfully saved. | Pass |

All 15 test cases passed.

### 10.2 Debugging and Verification

During post-testing, the system was checked to make sure that transactions were processed correctly and that account balances and transaction history were updated.

- **Issue or behavior checked:** The external transfer feature was checked to verify that the correct amount was deducted from the LocBank account and that the transaction was saved in the transaction history.

- **Investigation:** A test account with a balance of ₱2,000.00 was used. A simulated external transfer of ₱500.00 was made to a sample GCash destination. The account balance and transaction history were inspected after the operation.

- **Correction or verification:** The transaction process was verified to ensure that the transfer amount was deducted from the account balance and that the transaction details were recorded with the correct transaction type and simulated status.

- **Retest result:** The account balance became ₱1,500.00 after the simulated transfer. The transaction history also showed an External Transfer record for ₱500.00 marked as Simulated. The test was successful.

- **Additional verification – deposit from another bank:** A test account with a balance of ₱2,000.00 was used. A simulated deposit of ₱750.00 from a sample external bank was performed. The account balance became ₱2,750.00, and the transaction history showed an External Deposit record. The test verified that the incoming deposit was added to the LocBank account and recorded successfully.

These tests verify LocBank's internal account balances and transaction records only. They do not confirm that money was actually sent to or received from GCash, PayPal, or another bank.

## 11. Conclusion

LocBank is an Online Banking Management System prototype focused on digital account management, simulated money movement, and savings growth. Users can view balances, make simulated digital deposits from external sources, transfer money between LocBank accounts, and simulate sending or cashing out money to GCash, PayPal, other online banks, or personal cards. Its signature feature is a simulated 15% annual interest rate for eligible savings accounts, calculated and credited monthly.

The project uses Python lists and dictionaries to organize account and transaction information. Tuples can hold fixed transaction categories, functions handle banking and interest calculations, separate modules organize the program, and JSON file handling saves records between sessions.

LocBank does not accept physical cash, dispense physical cash, or connect to real financial services. External transactions and interest credits are simulations for educational purposes only.

**Limitations:**

- Digital deposits, external transfers, and cash-outs are simulated and do not move actual money.
- The 15% annual interest rate is a fictional project feature and does not represent a real financial product or guaranteed return.
- The application does not connect to GCash, PayPal, card networks, or other banks.
- The project uses one currency unless additional currency support is implemented.
- Login security and user permissions are limited to what is implemented in the prototype.
- The system is an educational project and must not be used to store or process real user funds.

**Possible improvements:**

1. Add stronger login security and password protection.
2. Improve transaction search and filtering.
3. Add printable or downloadable transaction reports.
4. Add data backup and recovery.
5. Add more detailed validation for linked external destinations.
6. Add a monthly interest-credit scheduler and safeguards against duplicate interest payments.
7. If the project is expanded beyond a simulation, investigate secure and authorized payment-service integrations.

## 12. References

- Python Software Foundation. *Python 3 Documentation*. https://docs.python.org/3/
- Python Software Foundation. *The Python Tutorial – Data Structures*. https://docs.python.org/3/tutorial/datastructures.html
- Python Software Foundation. *The Python Tutorial – Input and Output*. https://docs.python.org/3/tutorial/inputoutput.html
- Python Software Foundation. *`json` module documentation*. https://docs.python.org/3/library/json.html
- Python Software Foundation. *`tkinter` documentation*. https://docs.python.org/3/library/tkinter.html
