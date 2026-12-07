class AccountManagement:

    # Receives the DatabaseManager object to access the database.
    def __init__(self, database):
        self.database = database


    # Retrieves the account information of a customer using their customer ID.
    def get_account(self, customer_id):
        connection = self.database.connect()

        account = connection.execute("""
            SELECT
                accounts.account_id,
                accounts.customer_id,
                accounts.account_number,
                accounts.balance,
                accounts.status,
                account_types.type_name,
                account_types.interest_rate
            FROM accounts
            INNER JOIN account_types
            ON accounts.account_type_id = account_types.account_type_id
            WHERE accounts.customer_id = ?
        """, (customer_id,)).fetchone()

        return account


    # Retrieves the current balance of a customer's account.
    def get_balance(self, customer_id):
        connection = self.database.connect()

        account = connection.execute("""
            SELECT balance
            FROM accounts
            WHERE customer_id = ?
        """, (customer_id,)).fetchone()

        if account is not None:
            return account["balance"]

        return None


    # Retrieves the account number of a customer's account.
    def get_account_number(self, customer_id):
        connection = self.database.connect()

        account = connection.execute("""
            SELECT account_number
            FROM accounts
            WHERE customer_id = ?
        """, (customer_id,)).fetchone()

        if account is not None:
            return account["account_number"]

        return None


    # Retrieves the personal information of a customer using their customer ID.
    def get_customer(self, customer_id):
        connection = self.database.connect()

        customer = connection.execute("""
            SELECT *
            FROM customers
            WHERE customer_id = ?
        """, (customer_id,)).fetchone()

        return customer