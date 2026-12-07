import sqlite3
from datetime import datetime



class Transactions:

    # Initialize database connection
    def __init__(self, database):
        self.database = database

    # Deposit money
    def deposit(self, customer_id, amount):
        if amount <= 0:
            return False, "Invalid deposit amount."

        connection = self.database.connect()

        try:
            with connection:
                account = connection.execute("""
                    SELECT account_id FROM accounts
                    WHERE customer_id = ? AND status = 'Active'
                """, (customer_id,)).fetchone()

                if account is None:
                    return False, "Account not found."

                account_id = account["account_id"]

                connection.execute("""
                    UPDATE accounts
                    SET balance = balance + ?
                    WHERE account_id = ?
                """, (amount, account_id))

                connection.execute("""
                    INSERT INTO transactions
                    (account_id, transaction_type, amount, description, transaction_date)
                    VALUES (?, ?, ?, ?, ?)
                """, (account_id, "Deposit", amount, "Cash deposit", datetime.now().strftime("%Y-%m-%d %H:%M:%S")))

            return True, "Deposit successful."

        except sqlite3.Error as error:
            return False, f"Deposit failed: {error}"


    # Withdraw money
    def withdraw(self, customer_id, amount):
        if amount <= 0:
            return False, "Invalid withdrawal amount."

        connection = self.database.connect()

        try:
            with connection:
                account = connection.execute("""
                    SELECT account_id, balance FROM accounts
                    WHERE customer_id = ? AND status = 'Active'
                """, (customer_id,)).fetchone()

                if account is None:
                    return False, "Account not found."

                if account["balance"] < amount:
                    return False, "Insufficient balance."

                account_id = account["account_id"]

                connection.execute("""
                    UPDATE accounts
                    SET balance = balance - ?
                    WHERE account_id = ?
                """, (amount, account_id))

                connection.execute("""
                    INSERT INTO transactions
                    (account_id, transaction_type, amount, description, transaction_date)
                    VALUES (?, ?, ?, ?, ?)
                """, (account_id, "Withdrawal", amount, "Cash withdrawal", datetime.now().strftime("%Y-%m-%d %H:%M:%S")))

            return True, "Withdrawal successful."

        except sqlite3.Error as error:
            return False, f"Withdrawal failed: {error}"


    # Transfer money
    def transfer(self, sender_customer_id, receiver_account_number, amount):
        if amount <= 0:
            return False, "Invalid transfer amount."

        connection = self.database.connect()

        try:
            with connection:

                # Get sender account
                sender = connection.execute("""
                    SELECT account_id, account_number, balance FROM accounts
                    WHERE customer_id = ? AND status = 'Active'
                """, (sender_customer_id,)).fetchone()

                if sender is None:
                    return False, "Sender account not found."

                # Get receiver account
                receiver = connection.execute("""
                    SELECT account_id, account_number FROM accounts
                    WHERE account_number = ?
                    AND status = 'Active'
                """, (receiver_account_number,)).fetchone()

                if receiver is None:
                    return False, "Receiver account not found."

                if sender["account_id"] == receiver["account_id"]:
                    return False, "You cannot transfer to your own account."

                if sender["balance"] < amount:
                    return False, "Insufficient balance."

                current_date = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

                # Deduct from sender
                connection.execute("""
                    UPDATE accounts
                    SET balance = balance - ?
                    WHERE account_id = ?
                """, (amount, sender["account_id"]))

                # Add to receiver
                connection.execute("""
                    UPDATE accounts
                    SET balance = balance + ?
                    WHERE account_id = ?
                """, (amount, receiver["account_id"]))

                # Record sender transaction
                connection.execute("""
                    INSERT INTO transactions
                    (account_id, transaction_type, amount, description, transaction_date, related_account)
                    VALUES (?, ?, ?, ?, ?, ?)
                """, (sender["account_id"], "Transfer Out", amount, "Money transfer", current_date, receiver["account_number"]))

                # Record receiver transaction
                connection.execute("""
                    INSERT INTO transactions
                    (account_id, transaction_type, amount,
                     description, transaction_date, related_account)
                    VALUES (?, ?, ?, ?, ?, ?)
                """, (receiver["account_id"], "Transfer In", amount, "Received money transfer", current_date, sender["account_number"]))

            return True, "Transfer successful."

        except sqlite3.Error as error:
            return False, f"Transfer failed: {error}"
