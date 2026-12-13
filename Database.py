import sqlite3
from datetime import datetime
from pathlib import Path


# Current date and time in the format saved in the database.
def current_timestamp():
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


# Version of the database layout. Raise it when the tables change.
DATABASE_VERSION = 1


class DatabaseManager:

    # Initializes the database folder, database file path, and connection.
    def __init__(self):
        self.project_folder = Path(__file__).parent
        self.data_folder = self.project_folder / "Data"
        self.photo_folder = self.data_folder / "profiles"

        # Creates the folders if they do not exist.
        self.data_folder.mkdir(exist_ok=True)
        self.photo_folder.mkdir(exist_ok=True)

        # Sets the location of the SQLite database file.
        self.database_path = self.data_folder / "locbank.db"

        # Stores the database connection.
        self.connection = None

        # Used to detect changes made by another running window.
        self.last_data_version = None


    # Opens the SQLite database connection or returns the existing connection.
    def connect(self):
        if self.connection is None:
            self.connection = sqlite3.connect(self.database_path, timeout=10)

            # Allows database rows to be accessed using column names.
            self.connection.row_factory = sqlite3.Row

            # Lets several running copies read while one is writing.
            try:
                self.connection.execute("PRAGMA journal_mode = WAL")
            except sqlite3.OperationalError:
                pass    # another copy is busy; the normal mode still works

            # Enables foreign key relationships in SQLite.
            self.connection.execute("PRAGMA foreign_keys = ON")

            # Starting point for detecting changes made by other windows.
            self.last_data_version = self.connection.execute(
                "PRAGMA data_version"
            ).fetchone()[0]

        return self.connection


    # TABLES
    # Creates every table required by the LocBank system.
    def create_tables(self):
        connection = self.connect()

        connection.execute("""
            CREATE TABLE IF NOT EXISTS users (
                user_id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                password TEXT NOT NULL,
                role TEXT NOT NULL
            )
        """)

        connection.execute("""
            CREATE TABLE IF NOT EXISTS customers (
                customer_id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER UNIQUE NOT NULL,
                full_name TEXT NOT NULL,
                contact_number TEXT UNIQUE NOT NULL,
                email TEXT UNIQUE NOT NULL,
                address TEXT NOT NULL,
                created_at TEXT,
                profile_image TEXT,

                FOREIGN KEY (user_id)
                REFERENCES users(user_id)
            )
        """)

        connection.execute("""
            CREATE TABLE IF NOT EXISTS account_types (
                account_type_id INTEGER PRIMARY KEY AUTOINCREMENT,
                type_name TEXT UNIQUE NOT NULL,
                interest_rate REAL NOT NULL CHECK (interest_rate >= 0)
            )
        """)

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

        # direction is "in" (money added) or "out" (money removed).
        connection.execute("""
            CREATE TABLE IF NOT EXISTS transactions (
                transaction_id INTEGER PRIMARY KEY AUTOINCREMENT,
                account_id INTEGER NOT NULL,
                transaction_type TEXT NOT NULL,
                direction TEXT,
                amount REAL NOT NULL CHECK (amount > 0),
                description TEXT,
                transaction_date TEXT NOT NULL,
                related_account TEXT,
                counterparty_name TEXT,
                balance_after REAL,
                destination_id INTEGER,
                note TEXT,
                reference TEXT,

                FOREIGN KEY (account_id)
                REFERENCES accounts(account_id)
            )
        """)

        # Connected bank accounts (banks, e-wallets, cards) of a customer.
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

        # Requests sent to the administrator
        # (account reactivation and profile information changes).
        connection.execute("""
            CREATE TABLE IF NOT EXISTS requests (
                request_id INTEGER PRIMARY KEY AUTOINCREMENT,
                customer_id INTEGER NOT NULL,
                request_type TEXT NOT NULL,
                details TEXT,
                status TEXT NOT NULL,
                created_at TEXT NOT NULL,
                resolved_at TEXT,
                customer_notified INTEGER NOT NULL DEFAULT 1,

                FOREIGN KEY (customer_id)
                REFERENCES customers(customer_id)
            )
        """)

        connection.commit()


    # UPGRADING AN OLDER DATABASE
    def _table_exists(self, name):
        row = self.connect().execute("""
            SELECT name FROM sqlite_master
            WHERE type = 'table' AND name = ?
        """, (name,)).fetchone()

        return row is not None


    def _add_column(self, table, column, definition):
        existing = [
            row["name"] for row in
            self.connect().execute(f"PRAGMA table_info({table})")
        ]

        if column not in existing:
            self.connect().execute(
                f"ALTER TABLE {table} ADD COLUMN {column} {definition}"
            )


    # Brings a database made by the older version up to date:
    # adds the new columns, fills them in for old records, and converts the
    # yearly interest rate to the monthly rate.
    def _upgrade_to_version_1(self):
        connection = self.connect()

        with connection:
            self._add_column("customers", "created_at", "TEXT")
            self._add_column("customers", "profile_image", "TEXT")

            for column, kind in (
                ("direction", "TEXT"), ("counterparty_name", "TEXT"),
                ("balance_after", "REAL"), ("destination_id", "INTEGER"),
                ("note", "TEXT"), ("reference", "TEXT"),
            ):
                self._add_column("transactions", column, kind)

            # Registered date: the first transaction, or today if none.
            for customer in connection.execute(
                "SELECT customer_id FROM customers WHERE created_at IS NULL"
            ).fetchall():
                first = connection.execute("""
                    SELECT MIN(transactions.transaction_date)
                    FROM transactions
                    INNER JOIN accounts
                    ON transactions.account_id = accounts.account_id
                    WHERE accounts.customer_id = ?
                """, (customer["customer_id"],)).fetchone()[0]

                connection.execute(
                    "UPDATE customers SET created_at = ? WHERE customer_id = ?",
                    (first or current_timestamp(), customer["customer_id"])
                )

            self._fill_old_transactions()

            # The saved rate used to be a yearly rate (balance * rate / 12).
            connection.execute(
                "UPDATE account_types SET interest_rate = interest_rate / 12"
            )


    # Fills the new transaction columns for records made before the upgrade.
    def _fill_old_transactions(self):
        connection = self.connect()

        rows = connection.execute("""
            SELECT transaction_id, account_id, transaction_type, amount,
                   description, transaction_date, related_account
            FROM transactions
            ORDER BY transaction_id
        """).fetchall()

        balances = {}

        for row in rows:
            description = row["description"] or ""
            incoming = (
                row["transaction_type"] in ("Deposit", "Interest")
                or description == "Transfer received"
            )

            balance = balances.get(row["account_id"], 0.0)
            balance += row["amount"] if incoming else -row["amount"]
            balances[row["account_id"]] = round(balance, 2)

            name = None
            related = row["related_account"]

            if related:
                owner = connection.execute("""
                    SELECT customers.full_name
                    FROM accounts
                    INNER JOIN customers
                    ON accounts.customer_id = customers.customer_id
                    WHERE accounts.account_number = ?
                """, (related,)).fetchone()

                if owner:
                    name = owner["full_name"]

            # Rewrites the old wording so nothing says "simulated".
            if description.startswith("Simulated external transfer to "):
                target = description[len("Simulated external transfer to "):]
                name = target.split(" - ", 1)[-1]
                description = f"Transfer to {target}"

            elif description == "Simulated incoming deposit":
                name = related
                description = f"Deposit from {related}"

            elif description == "Transfer sent" and name:
                description = f"Transfer to {name}"

            elif description == "Transfer received" and name:
                description = f"Transfer from {name}"

            elif "imulated" in description:
                description = description.replace(" (simulated)", "")

            elif description == "Cash deposit":
                description = "Deposit"

            elif description == "Cash withdrawal":
                description = "Withdrawal"

            date_part = row["transaction_date"][:10].replace("-", "")
            reference = f"LB-{date_part}-{row['transaction_id']:06d}"

            connection.execute("""
                UPDATE transactions
                SET direction = ?, counterparty_name = ?, balance_after = ?,
                    description = ?, reference = ?
                WHERE transaction_id = ?
            """, (
                "in" if incoming else "out", name,
                balances[row["account_id"]], description, reference,
                row["transaction_id"]
            ))


    # ACCOUNT TYPES AND ADMINISTRATOR
    # Inserts the default Savings account type if it does not already exist.
    # The interest rate is a MONTHLY rate (0.01 = 1% per month).
    def initialize_account_types(self):
        connection = self.connect()

        connection.execute("""
            INSERT OR IGNORE INTO account_types
            (type_name, interest_rate)
            VALUES (?, ?)
        """, ("Savings", 0.0))

        connection.commit()


    # Checks whether an Administrator account already exists.
    def admin_exists(self):
        connection = self.connect()

        admin = connection.execute("""
            SELECT user_id
            FROM users
            WHERE role = 'Administrator'
        """).fetchone()

        return admin is not None


    # Provisions the Administrator account during authorized first-time setup.
    # Does nothing if an administrator already exists (no duplicates).
    def create_initial_admin(self, username, password):
        if self.admin_exists():
            return False

        connection = self.connect()

        with connection:
            connection.execute("""
                INSERT INTO users (username, password, role)
                VALUES (?, ?, ?)
            """, (username, password, "Administrator"))

        return True


    # Creates the tables, upgrades an older database, and adds account types.
    def initialize_database(self):
        connection = self.connect()

        is_new_database = not self._table_exists("users")
        version = connection.execute("PRAGMA user_version").fetchone()[0]

        self.create_tables()

        if not is_new_database and version < 1:
            self._upgrade_to_version_1()

        connection.execute(f"PRAGMA user_version = {DATABASE_VERSION}")
        self.initialize_account_types()


    # LIVE UPDATES BETWEEN RUNNING WINDOWS
    # SQLite raises "data_version" whenever ANOTHER connection (for example,
    # another running copy of LocBank) saves a change. Comparing it is a very
    # cheap way to know when the screens need to reload.
    def changed_by_others(self):
        version = self.connect().execute("PRAGMA data_version").fetchone()[0]

        if self.last_data_version is None:
            self.last_data_version = version
            return False

        changed = version != self.last_data_version
        self.last_data_version = version

        return changed


    # Closes the database connection when it is no longer needed.
    def close(self):
        if self.connection is not None:
            self.connection.close()
            self.connection = None
            self.last_data_version = None