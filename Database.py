import sqlite3
from pathlib import Path



class DatabaseManager:

    def __init__(self):
        # Get the location of the project folder
        self.project_folder = Path(__file__).parent

        # Create the Data folder
        self.data_folder = self.project_folder / "Data"
        self.data_folder.mkdir(exist_ok=True)

        # Set the database file location
        self.database_path = self.data_folder / "locbank.db"

        # Database connection
        self.connection = None


    def connect(self):
        # Connect to the database
        if self.connection is None:
            self.connection = sqlite3.connect(self.database_path)

            # Allow accessing columns using their names
            self.connection.row_factory = sqlite3.Row

            # Enable foreign keys
            self.connection.execute("PRAGMA foreign_keys = ON")

        return self.connection


    def create_tables(self):
        connection = self.connect()

        # Users Table
        connection.execute("""
            CREATE TABLE IF NOT EXISTS users (
                user_id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                password TEXT NOT NULL,
                role TEXT NOT NULL
            )
        """)

        # Customers Table
        connection.execute("""
            CREATE TABLE IF NOT EXISTS customers (
                customer_id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER UNIQUE NOT NULL,
                full_name TEXT NOT NULL,
                contact_number TEXT UNIQUE NOT NULL,
                email TEXT UNIQUE NOT NULL,
                address TEXT NOT NULL,

                FOREIGN KEY (user_id)
                    REFERENCES users(user_id)
            )
        """)

        # Account Types Table
        connection.execute("""
            CREATE TABLE IF NOT EXISTS account_types (
                account_type_id INTEGER PRIMARY KEY AUTOINCREMENT,
                type_name TEXT UNIQUE NOT NULL,
                interest_rate REAL NOT NULL CHECK (interest_rate >= 0)
            )
        """)

        # Accounts Table
        connection.execute("""
            CREATE TABLE IF NOT EXISTS accounts (
                account_id INTEGER PRIMARY KEY AUTOINCREMENT,
                customer_id INTEGER NOT NULL,
                account_number TEXT UNIQUE NOT NULL,
                account_type_id INTEGER NOT NULL,
                balance REAL NOT NULL CHECK (balance >= 0),
                status TEXT NOT NULL,

                FOREIGN KEY (customer_id)
                    REFERENCES customers(customer_id),

                FOREIGN KEY (account_type_id)
                    REFERENCES account_types(account_type_id)
            )
        """)

        # Transactions Table
        connection.execute("""
            CREATE TABLE IF NOT EXISTS transactions (
                transaction_id INTEGER PRIMARY KEY AUTOINCREMENT,
                account_id INTEGER NOT NULL,
                transaction_type TEXT NOT NULL,
                amount REAL NOT NULL CHECK (amount > 0),
                description TEXT,
                transaction_date TEXT NOT NULL,
                related_account TEXT,

                FOREIGN KEY (account_id)
                    REFERENCES accounts(account_id)
            )
        """)

        # External Destinations Table
        connection.execute("""
            CREATE TABLE IF NOT EXISTS external_destinations (
                destination_id INTEGER PRIMARY KEY AUTOINCREMENT,
                account_id INTEGER NOT NULL,
                destination_name TEXT NOT NULL,
                destination_type TEXT NOT NULL,
                destination_account TEXT NOT NULL,

                FOREIGN KEY (account_id)
                    REFERENCES accounts(account_id)
            )
        """)

        connection.commit()


    def initialize_account_types(self):
        connection = self.connect()

        # Add the default Savings account type
        connection.execute("""
            INSERT OR IGNORE INTO account_types
            (type_name, interest_rate)
            VALUES (?, ?)
        """, ("Savings", 0.0))

        connection.commit()


    def initialize_database(self):
        self.create_tables()
        self.initialize_account_types()


    def close(self):
        # Close the database connection
        if self.connection is not None:
            self.connection.close()
            self.connection = None