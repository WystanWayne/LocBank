import random
import re
import sqlite3

from Database import current_timestamp
from Result import Result
from Validation import (
    check_password_strength, is_valid_email, is_valid_contact,
    clean_contact, mask_reference
)

# Types of accounts a customer may connect to LocBank.
CONNECTED_TYPES = ("Bank", "GCash", "PayPal", "Card")


# USER CLASSES
class User:

    # Stores the information shared by all users.
    def __init__(self, user_id, username, role):
        self.user_id = user_id
        self.username = username
        self.role = role


    # Returns the dashboard name used by the user's role.
    def get_dashboard(self):
        return "General Dashboard"


    # Returns the user's basic details.
    def get_details(self):
        return f"{self.username} ({self.role})"



class Customer(User):

    # Creates a customer user.
    def __init__(self, user_id, username, customer_id, full_name,
                 account_status="Active"):
        super().__init__(user_id, username, "Customer")
        self.customer_id = customer_id
        self.full_name = full_name
        self.account_status = account_status


    def get_dashboard(self):
        return "Customer Dashboard"


    def get_details(self):
        return f"{self.full_name} - Customer ID {self.customer_id}"



class Administrator(User):

    # Creates an administrator user.
    def __init__(self, user_id, username):
        super().__init__(user_id, username, "Administrator")
        self.admin_id = user_id
        self.full_name = "Administrator"


    def get_dashboard(self):
        return "Administrator Dashboard"


    def get_details(self):
        return f"{self.username} - Administrator"



# AUTHENTICATION
class AuthenticationManager:

    # Receives the DatabaseManager object to access the database.
    def __init__(self, database):
        self.database = database


    # Builds a Customer object from one database row.
    def _customer_from_row(self, row):
        return Customer(
            row["user_id"], row["username"], row["customer_id"],
            row["full_name"], row["status"] or "Active"
        )


    # Verifies a customer using username, email address, or contact number.
    # Returns a Customer object, or None if the credentials are invalid.
    # The account status is included, so the caller can block deactivated
    # accounts and offer a reactivation request.
    def authenticate_customer(self, identifier, password):
        connection = self.database.connect()

        row = connection.execute("""
            SELECT
                users.user_id,
                users.username,
                customers.customer_id,
                customers.full_name,
                accounts.status
            FROM users
            INNER JOIN customers
            ON customers.user_id = users.user_id
            LEFT JOIN accounts
            ON accounts.customer_id = customers.customer_id
            WHERE users.role = 'Customer'
            AND users.password = ?
            AND (
                users.username = ?
                OR LOWER(customers.email) = LOWER(?)
                OR customers.contact_number = ?
                OR customers.contact_number = ?
            )
        """, (password, identifier, identifier, identifier,
              clean_contact(identifier))).fetchone()

        if row is None:
            return None

        return self._customer_from_row(row)


    # Loads a customer by ID (used after registration to sign in directly).
    def load_customer(self, customer_id):
        row = self.database.connect().execute("""
            SELECT
                users.user_id,
                users.username,
                customers.customer_id,
                customers.full_name,
                accounts.status
            FROM customers
            INNER JOIN users
            ON customers.user_id = users.user_id
            LEFT JOIN accounts
            ON accounts.customer_id = customers.customer_id
            WHERE customers.customer_id = ?
        """, (customer_id,)).fetchone()

        return self._customer_from_row(row) if row else None


    # Verifies the separately provisioned administrator account.
    # Returns an Administrator object, or None if the credentials are invalid.
    def authenticate_admin(self, username, password):
        connection = self.database.connect()

        row = connection.execute("""
            SELECT user_id, username
            FROM users
            WHERE role = 'Administrator'
            AND username = ?
            AND password = ?
        """, (username, password)).fetchone()

        if row is None:
            return None

        return Administrator(row["user_id"], row["username"])


    # Generic entry point used by the login screens.
    def authenticate_user(self, identifier, password, admin=False):
        if admin:
            return self.authenticate_admin(identifier, password)

        return self.authenticate_customer(identifier, password)

    # FORGOT PASSWORD
    # Confirms who the person is by matching the account together with
    # the registered email address and contact number.
    # Returns the user ID, or None when the details do not match.
    def find_user_for_reset(self, identifier, email, contact):
        row = self.database.connect().execute("""
            SELECT users.user_id
            FROM users
            INNER JOIN customers
            ON customers.user_id = users.user_id
            WHERE users.role = 'Customer'
            AND (
                users.username = ?
                OR LOWER(customers.email) = LOWER(?)
                OR customers.contact_number = ?
            )
            AND LOWER(customers.email) = LOWER(?)
            AND customers.contact_number = ?
        """, (identifier, identifier, clean_contact(identifier),
              email, clean_contact(contact))).fetchone()

        return row["user_id"] if row else None


    # Saves a new password for a verified user.
    def reset_password(self, user_id, new_password):
        problem = check_password_strength(new_password)

        if problem is not None:
            return Result(False, problem)

        connection = self.database.connect()

        current = connection.execute(
            "SELECT password FROM users WHERE user_id = ?", (user_id,)
        ).fetchone()

        if current is None:
            return Result(False, "Account not found.")

        if current["password"] == new_password:
            return Result(
                False, "Your new password must be different from the old one."
            )

        with connection:
            connection.execute(
                "UPDATE users SET password = ? WHERE user_id = ?",
                (new_password, user_id)
            )

        return Result(True, "Your password has been changed.")


    # CHANGE PASSWORD (signed-in customer)
    # The customer must enter the current password first.
    # On a wrong field, Result.data is "current" or "new".
    def change_customer_password(self, customer_id, current_password,
                                 new_password):
        connection = self.database.connect()

        row = connection.execute("""
            SELECT users.user_id, users.password
            FROM customers
            INNER JOIN users ON customers.user_id = users.user_id
            WHERE customers.customer_id = ?
        """, (customer_id,)).fetchone()

        if row is None:
            return Result(False, "Account not found.", "current")

        if row["password"] != current_password:
            return Result(False, "*Current password is incorrect", "current")

        if row["password"] == new_password:
            return Result(
                False, "*New password must be different from the current one",
                "new"
            )

        problem = check_password_strength(new_password)

        if problem is not None:
            return Result(False, "*" + problem.rstrip("."), "new")

        with connection:
            connection.execute(
                "UPDATE users SET password = ? WHERE user_id = ?",
                (new_password, row["user_id"])
            )

        return Result(True, "Your password has been changed.")



# ACCOUNT MANAGEMENT
class AccountManagement:

    # Receives the DatabaseManager object to access the database.
    def __init__(self, database):
        self.database = database


    # ---------- Registration ----------
    # Generates a unique 12-digit account number.
    def _generate_account_number(self):
        connection = self.database.connect()

        while True:
            number = str(random.randint(100000000000, 999999999999))

            used = connection.execute(
                "SELECT account_id FROM accounts WHERE account_number = ?",
                (number,)
            ).fetchone()

            if used is None:
                return number


    # Finds which of the unique details are already registered.
    # Returns {field name: message}. An empty dictionary means no conflict.
    # exclude_customer_id lets a customer keep their own current details.
    def find_conflicts(self, username=None, email=None, contact=None,
                       exclude_customer_id=None):
        connection = self.database.connect()
        conflicts = {}

        if username:
            row = connection.execute("""
                SELECT users.user_id FROM users
                LEFT JOIN customers ON customers.user_id = users.user_id
                WHERE users.username = ?
                AND (customers.customer_id IS NULL OR customers.customer_id != ?)
            """, (username, exclude_customer_id or -1)).fetchone()

            if row:
                conflicts["username"] = "*This username is already taken"

        if email:
            row = connection.execute("""
                SELECT customer_id FROM customers
                WHERE LOWER(email) = LOWER(?) AND customer_id != ?
            """, (email, exclude_customer_id or -1)).fetchone()

            if row:
                conflicts["email"] = "*This email address is already registered"

        if contact:
            row = connection.execute("""
                SELECT customer_id FROM customers
                WHERE contact_number = ? AND customer_id != ?
            """, (clean_contact(contact), exclude_customer_id or -1)).fetchone()

            if row:
                conflicts["contact"] = "*This contact number is already registered"

        return conflicts


    # Creates the login, the customer record, and the initial Savings account.
    # Returns Result(data=customer_id).
    def register_customer(self, full_name, contact, email, address,
                          username, password):
        connection = self.database.connect()

        try:
            with connection:
                account_type = connection.execute(
                    "SELECT account_type_id FROM account_types "
                    "WHERE type_name = 'Savings'"
                ).fetchone()

                if account_type is None:
                    return Result(False, "Savings account type was not found.")

                cursor = connection.execute("""
                    INSERT INTO users (username, password, role)
                    VALUES (?, ?, ?)
                """, (username, password, "Customer"))

                cursor = connection.execute("""
                    INSERT INTO customers
                    (user_id, full_name, contact_number, email, address,
                     created_at)
                    VALUES (?, ?, ?, ?, ?, ?)
                """, (
                    cursor.lastrowid, full_name, clean_contact(contact),
                    email, address, current_timestamp()
                ))

                customer_id = cursor.lastrowid
                account_number = self._generate_account_number()

                connection.execute("""
                    INSERT INTO accounts
                    (customer_id, account_number, account_type_id,
                     balance, status)
                    VALUES (?, ?, ?, ?, ?)
                """, (customer_id, account_number,
                      account_type["account_type_id"], 0.00, "Active"))

        except sqlite3.IntegrityError:
            return Result(
                False,
                "Your username, email address, or contact number "
                "is already registered."
            )

        return Result(True, "Account created.", customer_id)


    # ---------- Reading account information ----------
    # Retrieves the account information of a customer using their customer ID.
    def get_account(self, customer_id):
        return self.database.connect().execute("""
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


    # Retrieves the current balance of a customer's account.
    def get_balance(self, customer_id):
        account = self.database.connect().execute(
            "SELECT balance FROM accounts WHERE customer_id = ?",
            (customer_id,)
        ).fetchone()

        return account["balance"] if account is not None else None


    # Retrieves the personal information of a customer using their customer ID.
    def get_customer(self, customer_id):
        return self.database.connect().execute(
            "SELECT * FROM customers WHERE customer_id = ?", (customer_id,)
        ).fetchone()


    # Retrieves everything about one customer for the administrator's
    # detail window. The password is never included.
    def get_customer_details(self, customer_id):
        return self.database.connect().execute("""
            SELECT
                customers.customer_id,
                customers.full_name,
                customers.contact_number,
                customers.email,
                customers.address,
                customers.created_at,
                customers.profile_image,
                users.username,
                accounts.account_id,
                accounts.account_number,
                accounts.balance,
                accounts.status,
                account_types.type_name,
                account_types.interest_rate
            FROM customers
            INNER JOIN users
            ON customers.user_id = users.user_id
            LEFT JOIN accounts
            ON accounts.customer_id = customers.customer_id
            LEFT JOIN account_types
            ON accounts.account_type_id = account_types.account_type_id
            WHERE customers.customer_id = ?
        """, (customer_id,)).fetchone()


    # ---------- Administrator functions ----------
    # Retrieves every customer together with their account information.
    def get_all_customers(self):
        return self.database.connect().execute("""
            SELECT
                customers.customer_id,
                customers.full_name,
                customers.contact_number,
                customers.email,
                customers.address,
                customers.created_at,
                users.username,
                accounts.account_id,
                accounts.account_number,
                accounts.balance,
                accounts.status,
                account_types.type_name
            FROM customers
            INNER JOIN users
            ON customers.user_id = users.user_id
            LEFT JOIN accounts
            ON accounts.customer_id = customers.customer_id
            LEFT JOIN account_types
            ON accounts.account_type_id = account_types.account_type_id
            ORDER BY customers.full_name
        """).fetchall()


    # Checks profile information. Returns {field name: message} for problems.
    def validate_profile(self, full_name, contact, email, address,
                         customer_id=None):
        errors = {}

        if full_name.strip() == "":
            errors["name"] = "*Missing requirement, enter full name"

        if contact.strip() == "":
            errors["contact"] = "*Missing requirement, enter contact number"
        elif not is_valid_contact(contact):
            errors["contact"] = "*Enter a valid contact number (7-15 digits)"

        if email.strip() == "":
            errors["email"] = "*Missing requirement, enter email address"
        elif not is_valid_email(email):
            errors["email"] = "*Enter a valid email address"

        if address.strip() == "":
            errors["address"] = "*Missing requirement, enter address"

        if not errors.keys() & {"contact", "email"}:
            conflicts = self.find_conflicts(
                email=email.strip(), contact=contact,
                exclude_customer_id=customer_id
            )
            errors.update(conflicts)

        return errors


    # Updates a customer's profile information.
    def update_customer(self, customer_id, full_name, contact, email, address):
        errors = self.validate_profile(
            full_name, contact, email, address, customer_id
        )

        if errors:
            return Result(False, next(iter(errors.values())).lstrip("*"), errors)

        connection = self.database.connect()

        try:
            with connection:
                connection.execute("""
                    UPDATE customers
                    SET full_name = ?, contact_number = ?,
                        email = ?, address = ?
                    WHERE customer_id = ?
                """, (
                    full_name.strip(), clean_contact(contact),
                    email.strip(), address.strip(), customer_id
                ))

        except sqlite3.IntegrityError:
            return Result(
                False, "Email address or contact number is already registered."
            )

        return Result(True, "Customer information updated.")


    # Activates or deactivates an account (safer than deleting records).
    def set_account_status(self, account_id, status):
        if status not in ("Active", "Inactive"):
            return Result(False, "Invalid account status.")

        connection = self.database.connect()

        with connection:
            connection.execute(
                "UPDATE accounts SET status = ? WHERE account_id = ?",
                (status, account_id)
            )

        return Result(True, f"Account status changed to {status}.")


    # Returns the MONTHLY interest rate as a fraction (0.01 = 1% per month).
    def get_interest_rate(self, type_name="Savings"):
        row = self.database.connect().execute(
            "SELECT interest_rate FROM account_types WHERE type_name = ?",
            (type_name,)
        ).fetchone()

        return row["interest_rate"] if row else 0.0


    # Sets the monthly interest rate (for example, 0.01 = 1% per month).
    def set_interest_rate(self, type_name, rate):
        if rate < 0:
            return Result(False, "Interest rate cannot be negative.")

        connection = self.database.connect()

        with connection:
            connection.execute(
                "UPDATE account_types SET interest_rate = ? WHERE type_name = ?",
                (rate, type_name)
            )

        return Result(True, "Monthly interest rate updated.")


    # ---------- Profile photo ----------
    # Returns the full path of the customer's photo, or None.
    def get_profile_photo(self, customer_id):
        customer = self.get_customer(customer_id)

        if customer is None or not customer["profile_image"]:
            return None

        path = self.database.data_folder / customer["profile_image"]

        return path if path.exists() else None


    # The photo file is always saved under the same name for each customer.
    def photo_save_path(self, customer_id):
        return self.database.photo_folder / f"customer_{customer_id}.png"


    def set_profile_photo(self, customer_id):
        connection = self.database.connect()

        with connection:
            connection.execute(
                "UPDATE customers SET profile_image = ? WHERE customer_id = ?",
                (f"profiles/customer_{customer_id}.png", customer_id)
            )


    def remove_profile_photo(self, customer_id):
        path = self.get_profile_photo(customer_id)

        if path is not None:
            path.unlink(missing_ok=True)

        connection = self.database.connect()

        with connection:
            connection.execute(
                "UPDATE customers SET profile_image = NULL "
                "WHERE customer_id = ?", (customer_id,)
            )


    # ---------- Connected bank accounts ----------
    # Retrieves the connected accounts of a customer.
    def get_connected_accounts(self, customer_id):
        return self.database.connect().execute("""
            SELECT external_destinations.*
            FROM external_destinations
            INNER JOIN accounts
            ON external_destinations.account_id = accounts.account_id
            WHERE accounts.customer_id = ?
            ORDER BY external_destinations.destination_type,
                     external_destinations.destination_name
        """, (customer_id,)).fetchall()


    # Retrieves one connected account (only if it belongs to the customer).
    def get_connected_account(self, customer_id, destination_id):
        return self.database.connect().execute("""
            SELECT external_destinations.*
            FROM external_destinations
            INNER JOIN accounts
            ON external_destinations.account_id = accounts.account_id
            WHERE accounts.customer_id = ?
            AND external_destinations.destination_id = ?
        """, (customer_id, destination_id)).fetchone()


    # Checks the reference number for the chosen type.
    # Returns (cleaned reference, error message or None).
    def _check_reference(self, destination_type, reference):
        reference = reference.strip()

        if reference == "":
            return None, "*Missing requirement, enter the account details"

        if destination_type == "PayPal":
            if not is_valid_email(reference):
                return None, "*Enter the PayPal email address"
            return reference, None

        digits = re.sub(r"[\s\-]", "", reference)

        if destination_type == "GCash":
            if not is_valid_contact(digits):
                return None, "*Enter the GCash mobile number"
            return digits, None

        if destination_type == "Card":
            if not digits.isdigit() or not 12 <= len(digits) <= 19:
                return None, "*Enter the card number (12 to 19 digits)"
            # Only the last four digits are kept for safety.
            return mask_reference(digits), None

        if not digits.isdigit() or not 6 <= len(digits) <= 20:
            return None, "*Enter the bank account number (6 to 20 digits)"

        return digits, None


    # Connects a new Bank, GCash, PayPal, or Card account.
    # On failure, Result.data names the field with the problem.
    def add_connected_account(self, customer_id, destination_type, name,
                              reference):
        if destination_type not in CONNECTED_TYPES:
            return Result(False, "*Choose a valid account type", "type")

        if name.strip() == "":
            return Result(
                False, "*Missing requirement, enter an account name", "name"
            )

        reference, problem = self._check_reference(destination_type, reference)

        if problem:
            return Result(False, problem, "reference")

        account = self.get_account(customer_id)

        if account is None:
            return Result(False, "Account not found.", "name")

        connection = self.database.connect()

        duplicate = connection.execute("""
            SELECT destination_id FROM external_destinations
            WHERE account_id = ? AND destination_type = ?
            AND destination_account = ?
        """, (account["account_id"], destination_type, reference)).fetchone()

        if duplicate:
            return Result(
                False, "*This account is already connected", "reference"
            )

        with connection:
            connection.execute("""
                INSERT INTO external_destinations
                (account_id, destination_name, destination_type,
                 destination_account)
                VALUES (?, ?, ?, ?)
            """, (account["account_id"], name.strip(),
                  destination_type, reference))

        return Result(True, f"{name.strip()} is now connected to LocBank.")


    # Removes a connected account (past transactions are kept).
    def remove_connected_account(self, customer_id, destination_id):
        if self.get_connected_account(customer_id, destination_id) is None:
            return Result(False, "Connected account not found.")

        connection = self.database.connect()

        with connection:
            connection.execute(
                "DELETE FROM external_destinations WHERE destination_id = ?",
                (destination_id,)
            )

        return Result(True, "The account has been disconnected.")