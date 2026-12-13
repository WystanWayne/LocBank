import sqlite3
from datetime import datetime

from Database import current_timestamp
from Result import Result

# Largest amount allowed in a single deposit or transfer.
MAX_AMOUNT = 1000000.00



class TransactionResult(Result):

    # Holds the outcome of one banking operation.
    # The receipt dictionary is only filled when the operation succeeded.
    @property
    def receipt(self):
        return self.data



class Transactions:

    # Receives the DatabaseManager object to access the database.
    def __init__(self, database):
        self.database = database


    # INTERNAL HELPERS
    def _fail(self, message):
        return TransactionResult(False, message)


    # Retrieves a customer's account and checks that it can be used.
    # Returns (account, None) or (None, error message).
    def _get_active_account(self, customer_id):
        account = self.database.connect().execute("""
            SELECT
                accounts.account_id,
                accounts.account_number,
                accounts.balance,
                accounts.status,
                customers.full_name
            FROM accounts
            INNER JOIN customers
            ON accounts.customer_id = customers.customer_id
            WHERE accounts.customer_id = ?
        """, (customer_id,)).fetchone()

        if account is None:
            return None, "Account not found."

        if account["status"] != "Active":
            return None, (
                "Your account is deactivated. "
                "Please request reactivation from the login screen."
            )

        return account, None


    # Checks an amount. Returns an error message, or None when it is fine.
    def _check_amount(self, amount):
        if amount <= 0:
            return "Amount must be greater than zero."

        if amount > MAX_AMOUNT:
            return f"The maximum amount per transaction is ₱{MAX_AMOUNT:,.2f}."

        return None


    # Creates the reference number printed on a receipt.
    # Example: LB-20261207-000042
    def make_reference(self, transaction_id, transaction_date):
        date_part = transaction_date[:10].replace("-", "")
        return f"LB-{date_part}-{transaction_id:06d}"


    # Saves one row in the transactions table and returns (id, reference).
    # Must be called inside a "with connection:" block.
    def _record(self, connection, account_id, transaction_type, direction,
                amount, description, date, related_account, counterparty,
                balance_after, destination_id=None, note=None,
                reference=None):

        cursor = connection.execute("""
            INSERT INTO transactions
            (account_id, transaction_type, direction, amount, description,
             transaction_date, related_account, counterparty_name,
             balance_after, destination_id, note, reference)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            account_id, transaction_type, direction, amount, description,
            date, related_account, counterparty, balance_after,
            destination_id, note, reference
        ))

        transaction_id = cursor.lastrowid

        if reference is None:
            reference = self.make_reference(transaction_id, date)
            connection.execute(
                "UPDATE transactions SET reference = ? WHERE transaction_id = ?",
                (reference, transaction_id)
            )

        return transaction_id, reference


    # Decides whether a transaction record added money to the account.
    @staticmethod
    def is_incoming(record):
        return record["direction"] == "in"


    # ONE-ACCOUNT OPERATIONS (deposit, external transfer, interest)
    # Changes one account's balance and records the transaction.
    def _single_entry(self, account, transaction_type, direction, amount,
                      description, related_account, counterparty,
                      message, destination_id=None, note=None):

        if direction == "out" and account["balance"] < amount:
            return self._fail("Insufficient balance.")

        sign = 1 if direction == "in" else -1
        new_balance = round(account["balance"] + sign * amount, 2)
        date = current_timestamp()
        connection = self.database.connect()

        try:
            with connection:
                connection.execute(
                    "UPDATE accounts SET balance = ? WHERE account_id = ?",
                    (new_balance, account["account_id"])
                )

                transaction_id, _ = self._record(
                    connection, account["account_id"], transaction_type,
                    direction, amount, description, date, related_account,
                    counterparty, new_balance, destination_id, note
                )

        except sqlite3.Error as error:
            return self._fail(f"Database error: {error}")

        receipt = self.get_receipt_by_id(transaction_id)

        return TransactionResult(True, message, receipt)


    # Deposits money into LocBank from one of the customer's connected accounts.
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
            f"Deposit from {source['destination_type']} - "
            f"{source['destination_name']}",
            source["destination_account"], source["destination_name"],
            "Deposit successful.", destination_id, note.strip() or None
        )


    # Sends money from LocBank to one of the customer's connected accounts.
    def transfer_to_connected(self, customer_id, destination_id, amount,
                              note=""):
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
            f"Transfer to {target['destination_type']} - "
            f"{target['destination_name']}",
            target["destination_account"], target["destination_name"],
            "Transfer successful.", destination_id, note.strip() or None
        )


    # TRANSFER BETWEEN TWO LOCBANK ACCOUNTS
    # Looks up the owner of an account number before sending.
    # Returns (receiver name, None) or (None, error message).
    def find_receiver(self, sender_customer_id, account_number):
        account_number = account_number.strip()

        row = self.database.connect().execute("""
            SELECT accounts.account_id, accounts.status,
                   accounts.customer_id, customers.full_name
            FROM accounts
            INNER JOIN customers
            ON accounts.customer_id = customers.customer_id
            WHERE accounts.account_number = ?
        """, (account_number,)).fetchone()

        if row is None:
            return None, "Account number not found."

        if row["customer_id"] == sender_customer_id:
            return None, "You cannot transfer money to your own account."

        if row["status"] != "Active":
            return None, "This account cannot receive money right now."

        return row["full_name"], None


    # Active LocBank accounts a customer can send money to (not their own).
    # Used by the receiver search drop-down in the transfer window.
    def get_receiver_choices(self, sender_customer_id):
        return self.database.connect().execute("""
            SELECT users.username, accounts.account_number
            FROM accounts
            INNER JOIN customers
            ON accounts.customer_id = customers.customer_id
            INNER JOIN users
            ON customers.user_id = users.user_id
            WHERE accounts.status = 'Active'
            AND accounts.customer_id != ?
            ORDER BY users.username
        """, (sender_customer_id,)).fetchall()


    # Transfers money from a customer's account to another LocBank account.
    def transfer(self, sender_customer_id, receiver_account_number, amount,
                 note=""):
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

        connection = self.database.connect()

        receiver = connection.execute("""
            SELECT account_id, account_number, balance
            FROM accounts WHERE account_number = ?
        """, (receiver_account_number.strip(),)).fetchone()

        if sender["balance"] < amount:
            return self._fail("Insufficient balance.")

        sender_balance = round(sender["balance"] - amount, 2)
        receiver_balance = round(receiver["balance"] + amount, 2)
        date = current_timestamp()
        note = note.strip() or None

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
                    connection, sender["account_id"], "Transfer", "out",
                    amount, f"Transfer to {receiver_name}", date,
                    receiver["account_number"], receiver_name,
                    sender_balance, note=note
                )

                # The receiver's record shares the same reference number.
                self._record(
                    connection, receiver["account_id"], "Transfer", "in",
                    amount, f"Transfer from {sender['full_name']}", date,
                    sender["account_number"], sender["full_name"],
                    receiver_balance, note=note, reference=reference
                )

        except sqlite3.Error as error:
            return self._fail(f"Database error: {error}")

        return TransactionResult(
            True, "Transfer successful.", self.get_receipt_by_id(transaction_id)
        )

    # HISTORY, RECEIPTS
    HISTORY_COLUMNS = """
        transactions.transaction_id,
        transactions.transaction_date,
        transactions.transaction_type,
        transactions.direction,
        transactions.amount,
        transactions.description,
        transactions.related_account,
        transactions.counterparty_name,
        transactions.balance_after,
        transactions.destination_id,
        transactions.note,
        transactions.reference
    """


    # Retrieves the transactions of a customer's account (newest first).
    def get_transaction_history(self, customer_id):
        return self.database.connect().execute(f"""
            SELECT {self.HISTORY_COLUMNS}
            FROM transactions
            INNER JOIN accounts
            ON transactions.account_id = accounts.account_id
            WHERE accounts.customer_id = ?
            ORDER BY transactions.transaction_id DESC
        """, (customer_id,)).fetchall()


    # Retrieves the transactions linked to one connected account.
    def get_connected_account_activity(self, customer_id, destination_id):
        rows = self.database.connect().execute(f"""
            SELECT {self.HISTORY_COLUMNS}
            FROM transactions
            INNER JOIN accounts
            ON transactions.account_id = accounts.account_id
            WHERE accounts.customer_id = ?
            AND transactions.destination_id = ?
            ORDER BY transactions.transaction_id DESC
        """, (customer_id, destination_id)).fetchall()

        deposited = sum(r["amount"] for r in rows if r["direction"] == "in")
        sent = sum(r["amount"] for r in rows if r["direction"] == "out")

        return {
            "rows": rows,
            "deposited": round(deposited, 2),
            "sent": round(sent, 2),
            "count": len(rows),
            "last": rows[0]["transaction_date"] if rows else None,
        }


    # Builds the dictionary used by the receipt window.
    def _build_receipt(self, row):

        incoming = row["direction"] == "in"
        mine_name = row["full_name"]
        mine_number = row["account_number"]
        other_name = row["counterparty_name"]
        other_number = row["related_account"]

        if row["transaction_type"] == "Interest":
            other_name, other_number = "LocBank", None

        # Who the money came from and who received it.
        if incoming:
            from_name, from_account = other_name, other_number
            to_name, to_account = mine_name, mine_number
        else:
            from_name, from_account = mine_name, mine_number
            to_name, to_account = other_name, other_number

        if row["transaction_type"] == "Transfer":
            title = "Transfer Received" if incoming else "Transfer Sent"
        elif row["transaction_type"] == "Interest":
            title = "Interest Credit"
        else:
            title = row["transaction_type"]

        return {
            "reference": row["reference"] or self.make_reference(
                row["transaction_id"], row["transaction_date"]
            ),
            "date": row["transaction_date"],
            "type": row["transaction_type"],
            "title": title,
            "description": row["description"],
            "note": row["note"],
            "amount": row["amount"],
            "direction": row["direction"],
            "from_name": from_name,
            "from_account": from_account,
            "to_name": to_name,
            "to_account": to_account,
            "balance_after": row["balance_after"],
            "status": "Successful",
        }


    def get_receipt_by_id(self, transaction_id, customer_id=None):
        query = f"""
            SELECT {self.HISTORY_COLUMNS},
                   accounts.account_number, customers.full_name
            FROM transactions
            INNER JOIN accounts
            ON transactions.account_id = accounts.account_id
            INNER JOIN customers
            ON accounts.customer_id = customers.customer_id
            WHERE transactions.transaction_id = ?
        """
        values = [transaction_id]

        if customer_id is not None:
            query += " AND accounts.customer_id = ?"
            values.append(customer_id)

        row = self.database.connect().execute(query, values).fetchone()

        return self._build_receipt(row) if row else None


    # Rebuilds the receipt of an older transaction for the history screen.
    def get_receipt(self, customer_id, transaction_id):
        return self.get_receipt_by_id(transaction_id, customer_id)


    # Retrieves the transactions of every account (administrator view).
    def get_all_transactions(self):
        return self.database.connect().execute("""
            SELECT
                transactions.transaction_id,
                transactions.transaction_date,
                transactions.transaction_type,
                transactions.direction,
                transactions.amount,
                transactions.description,
                transactions.reference,
                accounts.account_number,
                customers.full_name
            FROM transactions
            INNER JOIN accounts
            ON transactions.account_id = accounts.account_id
            INNER JOIN customers
            ON accounts.customer_id = customers.customer_id
            ORDER BY transactions.transaction_id DESC
        """).fetchall()


    # DASHBOARD STATISTICS
    # Collects the figures shown on the customer dashboard:
    # money in/out this month, total interest, transaction count,
    # and money in/out for each of the last six months (for the chart).
    def get_summary(self, customer_id):

        history = self.get_transaction_history(customer_id)
        today = datetime.now()

        # Builds the list of the last six months, oldest first.
        months = []
        year, month = today.year, today.month

        for _ in range(6):
            months.append((year, month))
            month -= 1

            if month == 0:
                month = 12
                year -= 1

        months.reverse()

        monthly = {f"{y}-{m:02d}": [0.0, 0.0] for y, m in months}
        interest_total = 0.0

        for record in history:
            key = record["transaction_date"][:7]

            if key in monthly:
                column = 0 if self.is_incoming(record) else 1
                monthly[key][column] += record["amount"]

            if record["transaction_type"] == "Interest":
                interest_total += record["amount"]

        current_key = f"{today.year}-{today.month:02d}"

        chart = [
            (datetime(y, m, 1).strftime("%b"), *monthly[f"{y}-{m:02d}"])
            for y, m in months
        ]

        return {
            "month_in": monthly[current_key][0],
            "month_out": monthly[current_key][1],
            "interest_total": round(interest_total, 2),
            "count": len(history),
            "chart": chart
        }


    # MONTHLY SAVINGS INTEREST
    # Interest for one month = balance x monthly rate.
    def calculate_interest(self, balance, monthly_rate):
        return round(balance * monthly_rate, 2)


    # Reads the data needed to apply interest to one account.
    def get_interest_account(self, account_id):
        return self.database.connect().execute("""
            SELECT
                accounts.account_id,
                accounts.account_number,
                accounts.balance,
                accounts.status,
                customers.full_name,
                account_types.interest_rate
            FROM accounts
            INNER JOIN account_types
            ON accounts.account_type_id = account_types.account_type_id
            INNER JOIN customers
            ON accounts.customer_id = customers.customer_id
            WHERE accounts.account_id = ?
            AND account_types.type_name = 'Savings'
        """, (account_id,)).fetchone()


    # Interest that would be credited to this account right now.
    def preview_interest(self, account_id):
        account = self.get_interest_account(account_id)

        if account is None:
            return 0.0

        return self.calculate_interest(
            account["balance"], account["interest_rate"]
        )


    # True when interest was already credited to this account this month.
    def interest_applied_this_month(self, account_id):
        month = datetime.now().strftime("%Y-%m")

        row = self.database.connect().execute("""
            SELECT transaction_id FROM transactions
            WHERE account_id = ? AND transaction_type = 'Interest'
            AND transaction_date LIKE ?
        """, (account_id, month + "%")).fetchone()

        return row is not None


    # Credits one month of interest to one account (administrator action).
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
            return self._fail(
                "There is no interest to apply. Check that the monthly "
                "interest rate and the balance are above zero."
            )

        return self._single_entry(
            account, "Interest", "in", interest,
            "Monthly savings interest", None, "LocBank",
            f"Interest of ₱{interest:,.2f} was credited to "
            f"{account['full_name']}."
        )


    # Applies interest to every active Savings account (administrator).
    def apply_interest_to_all(self):
        rows = self.database.connect().execute(
            "SELECT account_id FROM accounts"
        ).fetchall()

        applied = 0

        for row in rows:
            if self.apply_interest(row["account_id"]).success:
                applied += 1

        if applied == 0:
            return self._fail("No account received interest.")

        return TransactionResult(
            True, f"Monthly interest was credited to {applied} account(s)."
        )