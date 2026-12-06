class AccountManagement:

    # Initialize database connection
    def __init__(self, database):
        self.database = database


    # Get customer account
    def get_account(self, customer_id):
        connection = self.database.connect()

        account = connection.execute("""
            SELECT *
            FROM accounts
            WHERE customer_id = ?
        """, (customer_id,)).fetchone()

        return account


    # Check account balance
    def get_balance(self, customer_id):
        account = self.get_account(customer_id)

        if account is None:
            return None

        return account["balance"]


    # Get account number
    def get_account_number(self, customer_id):
        account = self.get_account(customer_id)

        if account is None:
            return None

        return account["account_number"]


    # Get customer information
    def get_customer(self, customer_id):
        connection = self.database.connect()

        customer = connection.execute("""
            SELECT *
            FROM customers
            WHERE customer_id = ?
        """, (customer_id,)).fetchone()

        return customer