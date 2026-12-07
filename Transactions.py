from datetime import datetime



class Transactions:

    # Receives the DatabaseManager object to access the database.
    def __init__(self, database):
        self.database = database


    # Deposits money into a customer's account.
    def deposit(self, customer_id, amount):
        connection = self.database.connect()

        # Checks if the amount is greater than zero.
        if amount <= 0:
            return "Deposit amount must be greater than zero."

        # Retrieves the customer's account.
        account = connection.execute("""
            SELECT account_id, balance, status
            FROM accounts
            WHERE customer_id = ?
        """, (customer_id,)).fetchone()

        if account is None:
            return "Account not found."

        if account["status"] != "Active":
            return "This account is not active."

        # Calculates the new account balance.
        new_balance = account["balance"] + amount

        # Gets the current date and time.
        transaction_date = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        # Updates the balance and records the deposit together.
        with connection:
            connection.execute("""
                UPDATE accounts
                SET balance = ?
                WHERE account_id = ?
            """, (new_balance, account["account_id"]))

            connection.execute("""
                INSERT INTO transactions
                (account_id, transaction_type, amount, description,
                 transaction_date, related_account)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (
                account["account_id"],
                "Deposit",
                amount,
                "Cash deposit",
                transaction_date,
                None
            ))

        return "Deposit successful."


    # Withdraws money from a customer's account.
    def withdraw(self, customer_id, amount):
        connection = self.database.connect()

        # Checks if the amount is greater than zero.
        if amount <= 0:
            return "Withdrawal amount must be greater than zero."

        # Retrieves the customer's account.
        account = connection.execute("""
            SELECT account_id, balance, status
            FROM accounts
            WHERE customer_id = ?
        """, (customer_id,)).fetchone()

        if account is None:
            return "Account not found."

        if account["status"] != "Active":
            return "This account is not active."

        # Checks if the account has enough balance.
        if account["balance"] < amount:
            return "Insufficient balance."

        # Calculates the remaining balance.
        new_balance = account["balance"] - amount

        # Gets the current date and time.
        transaction_date = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        # Updates the balance and records the withdrawal together.
        with connection:
            connection.execute("""
                UPDATE accounts
                SET balance = ?
                WHERE account_id = ?
            """, (new_balance, account["account_id"]))

            connection.execute("""
                INSERT INTO transactions
                (account_id, transaction_type, amount, description,
                 transaction_date, related_account)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (
                account["account_id"],
                "Withdrawal",
                amount,
                "Cash withdrawal",
                transaction_date,
                None
            ))

        return "Withdrawal successful."


    # Transfers money from a customer's account to another LocBank account.
    def transfer(self, sender_customer_id, receiver_account_number, amount):
        connection = self.database.connect()

        # Checks if the transfer amount is greater than zero.
        if amount <= 0:
            return "Transfer amount must be greater than zero."

        # Retrieves the sender's account.
        sender = connection.execute("""
            SELECT account_id, account_number, balance, status
            FROM accounts
            WHERE customer_id = ?
        """, (sender_customer_id,)).fetchone()

        if sender is None:
            return "Sender account not found."

        if sender["status"] != "Active":
            return "Sender account is not active."

        # Retrieves the receiver's account using their account number.
        receiver = connection.execute("""
            SELECT account_id, account_number, balance, status
            FROM accounts
            WHERE account_number = ?
        """, (receiver_account_number,)).fetchone()

        if receiver is None:
            return "Receiver account not found."

        if receiver["status"] != "Active":
            return "Receiver account is not active."

        # Prevents transferring money to the same account.
        if sender["account_id"] == receiver["account_id"]:
            return "You cannot transfer money to your own account."

        # Checks if the sender has enough balance.
        if sender["balance"] < amount:
            return "Insufficient balance."

        # Calculates the new balances.
        sender_balance = sender["balance"] - amount
        receiver_balance = receiver["balance"] + amount

        # Gets the current date and time.
        transaction_date = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        # Updates both balances and records both sides of the transfer.
        with connection:
            connection.execute("""
                UPDATE accounts
                SET balance = ?
                WHERE account_id = ?
            """, (sender_balance, sender["account_id"]))

            connection.execute("""
                UPDATE accounts
                SET balance = ?
                WHERE account_id = ?
            """, (receiver_balance, receiver["account_id"]))

            # Records the sender's transfer.
            connection.execute("""
                INSERT INTO transactions
                (account_id, transaction_type, amount, description,
                 transaction_date, related_account)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (
                sender["account_id"],
                "Transfer",
                amount,
                "Transfer sent",
                transaction_date,
                receiver["account_number"]
            ))

            # Records the receiver's transfer.
            connection.execute("""
                INSERT INTO transactions
                (account_id, transaction_type, amount, description,
                 transaction_date, related_account)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (
                receiver["account_id"],
                "Transfer",
                amount,
                "Transfer received",
                transaction_date,
                sender["account_number"]
            ))

        return "Transfer successful."