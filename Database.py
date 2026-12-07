import sqlite3
from pathlib import Path



class DatabaseManager:

    # Initializes the database folder, database file path, and connection.
    def __init__(self):
        self.project_folder = Path(__file__).parent
        self.data_folder = self.project_folder / "Data"

        # Creates the Data folder if it does not exist.
        self.data_folder.mkdir(exist_ok=True)

        # Sets the location of the SQLite database file.
        self.database_path = self.data_folder / "locbank.db"

        # Stores the database connection.
        self.connection = None


    # Opens the SQLite database connection or returns the existing connection.
    def connect(self):
        if self.connection is None:
            self.connection = sqlite3.connect(self.database_path)

            # Allows database rows to be accessed using column names.
            self.connection.row_factory = sqlite3.Row

            # Enables foreign key relationships in SQLite.
            self.connection.execute("PRAGMA foreign_keys = ON")

        return self.connection


    # Creates all six tables required by the LocBank system.
    def create_tables(self):
        connection = self.connect()

        # User table
        connection.execute("""
            CREATE TABLE IF NOT EXISTS users (
                user_id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                password TEXT NOT NULL,
                role TEXT NOT NULL
            )
        """)

        # Customer table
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

        # Account Types table
        connection.execute("""
            CREATE TABLE IF NOT EXISTS account_types (
                account_type_id INTEGER PRIMARY KEY AUTOINCREMENT,
                type_name TEXT UNIQUE NOT NULL,
                interest_rate REAL NOT NULL CHECK (interest_rate >= 0)
            )
        """)

        # Accounts table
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

        # Transactions table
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

        # External Destinations table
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

        # Saves the table creation changes.
        connection.commit()


    # Inserts the default Savings account type if it does not already exist.
    def initialize_account_types(self):
        connection = self.connect()

        connection.execute("""
            INSERT OR IGNORE INTO account_types
            (type_name, interest_rate)
            VALUES (?, ?)
        """, ("Savings", 0.0))

        # Saves the account type record.
        connection.commit()


    # Initializes the database by creating tables and account types.
    def initialize_database(self):
        self.create_tables()
        self.initialize_account_types()


    # Closes the database connection when it is no longer needed.
    def close(self):
        if self.connection is not None:
            self.connection.close()
            self.connection = None