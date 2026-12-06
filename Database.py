import sqlite3
from pathlib import Path



class DatabaseManager:

    # Initialize database connection and set the database path
    def __init__(self, database_name="locbank.db"):
        project_folder = Path(__file__).resolve().parent

        data_folder = project_folder / "data"
        data_folder.mkdir(exist_ok=True)

        self.database_path = data_folder / database_name
        self.connection = None


    # Connect to database
    def connect(self):
        try:
            if self.connection is None:
                self.connection = sqlite3.connect(str(self.database_path))
                self.connection.row_factory = sqlite3.Row
                self.connection.execute("PRAGMA foreign_keys = ON")

            return self.connection

        except sqlite3.Error as error:
            print(f"Error connecting to database: {error}")
            raise


    # Create database tables
    def create_table(self):
        connection = self.connect()

        try:
            connection.executescript("""
                CREATE TABLE IF NOT EXISTS users (
                    user_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    username TEXT UNIQUE NOT NULL,
                    password_hash TEXT NOT NULL,
                    role TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS customers (
                    customer_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER UNIQUE NOT NULL,
                    full_name TEXT NOT NULL,
                    contact_number TEXT NOT NULL,
                    address TEXT NOT NULL,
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
                    amount REAL NOT NULL CHECK (amount > 0),
                    description TEXT,
                    transaction_date TEXT NOT NULL,
                    related_account TEXT,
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
            """)

            connection.commit()

            print("Database tables created successfully.")

        except sqlite3.Error as error:
            print("Table creation error:", error)
            raise


    # Insert default account type (savings)
    def initialize_account_type(self):
        connection = self.connect()

        try:
            connection.execute("""
               INSERT OR IGNORE INTO account_types
               (type_name, interest_rate)
               VALUES (?, ?) 
            """, ("savings", 0.0))

            connection.commit()

            print("Default account type initialized.")

        except sqlite3.Error as error:
            connection.rollback()

            print("Account type initialization error:", error)
            raise


    # Initialize database
    def initialize_database(self):
        try:
            self.connect()
            self.create_table()
            self.initialize_account_type()

            print("Locbank database initialized successfully.")
            print("Database location:", self.database_path)

        except sqlite3.Error as error:
            print("Failed to initialize Locbank database:")
            raise


    # Close database connection
    def clode(self):
        if self.connection is not None:
            self.connection.close()
            self.connection = None

            print("Database connection closed.")