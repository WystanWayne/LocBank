import json

from Database import current_timestamp
from Result import Result
from Validation import clean_contact

REACTIVATION = "Reactivation"
PROFILE_UPDATE = "Profile Update"

PENDING = "Pending"
APPROVED = "Approved"
REJECTED = "Rejected"



class RequestManager:
    """Requests that customers send to the administrator:
    account reactivation and changes to personal information."""

    # Receives the database and the AccountManagement object.
    def __init__(self, database, accounts):
        self.database = database
        self.accounts = accounts


    # ---------- Customer side ----------
    def has_pending(self, customer_id, request_type):
        row = self.database.connect().execute("""
            SELECT request_id FROM requests
            WHERE customer_id = ? AND request_type = ? AND status = ?
        """, (customer_id, request_type, PENDING)).fetchone()

        return row is not None


    def _create(self, customer_id, request_type, details=None):
        connection = self.database.connect()

        with connection:
            connection.execute("""
                INSERT INTO requests
                (customer_id, request_type, details, status, created_at,
                 customer_notified)
                VALUES (?, ?, ?, ?, ?, 0)
            """, (
                customer_id, request_type,
                json.dumps(details) if details else None,
                PENDING, current_timestamp()
            ))


    # Asks the administrator to reactivate a deactivated account.
    def create_reactivation_request(self, customer_id):
        if self.has_pending(customer_id, REACTIVATION):
            return Result(
                False,
                "Your reactivation request is already waiting for the "
                "administrator's review."
            )

        self._create(customer_id, REACTIVATION)

        return Result(
            True,
            "Your reactivation request was sent to the administrator. "
            "You can sign in again once it is approved."
        )


    # Sends changed personal information to the administrator for approval.
    # On a field problem, Result.data is {field name: message}.
    def create_profile_update_request(self, customer_id, full_name, contact,
                                      email, address):
        errors = self.accounts.validate_profile(
            full_name, contact, email, address, customer_id
        )

        if errors:
            return Result(False, "Please check the highlighted fields.", errors)

        current = self.accounts.get_customer(customer_id)

        new_values = {
            "full_name": full_name.strip(),
            "contact": clean_contact(contact),
            "email": email.strip(),
            "address": address.strip(),
        }

        unchanged = (
            new_values["full_name"] == current["full_name"]
            and new_values["contact"] == current["contact_number"]
            and new_values["email"] == current["email"]
            and new_values["address"] == current["address"]
        )

        if unchanged:
            return Result(False, "You have not changed any information.")

        if self.has_pending(customer_id, PROFILE_UPDATE):
            return Result(
                False,
                "You already have an update request waiting for approval. "
                "Please wait for the administrator's decision."
            )

        self._create(customer_id, PROFILE_UPDATE, new_values)

        return Result(
            True,
            "Your update request was sent to the administrator. "
            "Your information will change once it is approved."
        )


    def get_latest(self, customer_id, request_type):
        return self.database.connect().execute("""
            SELECT * FROM requests
            WHERE customer_id = ? AND request_type = ?
            ORDER BY request_id DESC
            LIMIT 1
        """, (customer_id, request_type)).fetchone()


    # Requests that were answered but the customer has not been told yet.
    def get_unseen_resolutions(self, customer_id):
        return self.database.connect().execute("""
            SELECT * FROM requests
            WHERE customer_id = ? AND status != ? AND customer_notified = 0
            ORDER BY request_id
        """, (customer_id, PENDING)).fetchall()


    def mark_notified(self, request_ids):
        connection = self.database.connect()

        with connection:
            for request_id in request_ids:
                connection.execute(
                    "UPDATE requests SET customer_notified = 1 "
                    "WHERE request_id = ?", (request_id,)
                )


    # ---------- Administrator side ----------
    def count_pending(self):
        return self.database.connect().execute(
            "SELECT COUNT(*) FROM requests WHERE status = ?", (PENDING,)
        ).fetchone()[0]


    # Pending requests of one type, oldest first, with customer details.
    def get_pending(self, request_type):
        return self.database.connect().execute("""
            SELECT
                requests.request_id,
                requests.customer_id,
                requests.details,
                requests.created_at,
                customers.full_name,
                customers.contact_number,
                customers.email,
                customers.address,
                users.username,
                accounts.account_number
            FROM requests
            INNER JOIN customers
            ON requests.customer_id = customers.customer_id
            INNER JOIN users
            ON customers.user_id = users.user_id
            LEFT JOIN accounts
            ON accounts.customer_id = customers.customer_id
            WHERE requests.status = ? AND requests.request_type = ?
            ORDER BY requests.request_id
        """, (PENDING, request_type)).fetchall()


    def _get_pending_request(self, request_id):
        return self.database.connect().execute(
            "SELECT * FROM requests WHERE request_id = ? AND status = ?",
            (request_id, PENDING)
        ).fetchone()


    def _close(self, request_id, status):
        connection = self.database.connect()

        with connection:
            connection.execute("""
                UPDATE requests
                SET status = ?, resolved_at = ?, customer_notified = 0
                WHERE request_id = ?
            """, (status, current_timestamp(), request_id))


    # Approves a request and carries out the change.
    def approve(self, request_id):
        request = self._get_pending_request(request_id)

        if request is None:
            return Result(False, "This request was already answered.")

        if request["request_type"] == REACTIVATION:
            account = self.accounts.get_account(request["customer_id"])

            if account is None:
                return Result(False, "The customer has no account.")

            self.accounts.set_account_status(account["account_id"], "Active")
            message = "The account has been reactivated."

        else:
            new = json.loads(request["details"])

            result = self.accounts.update_customer(
                request["customer_id"], new["full_name"], new["contact"],
                new["email"], new["address"]
            )

            if not result.success:
                return Result(False, result.message)

            message = "The customer information has been updated."

        self._close(request_id, APPROVED)

        return Result(True, message)


    # Declines a request without changing anything.
    def reject(self, request_id):
        if self._get_pending_request(request_id) is None:
            return Result(False, "This request was already answered.")

        self._close(request_id, REJECTED)

        return Result(True, "The request was declined.")