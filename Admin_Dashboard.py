from PyQt6.QtWidgets import (
    QWidget, QDialog, QLabel, QLineEdit, QPushButton, QComboBox, QTabWidget, QHeaderView,
    QVBoxLayout, QHBoxLayout, QFrame
)
from PyQt6.QtCore import Qt, pyqtSignal, QSize, QTimer, QDate

import Theme
import Feedback
from Account_management import AccountManagement
from Transactions import Transactions
from Requests import RequestManager
from Validation import money, pretty_date
from Widgets import (
    make_card, make_table, make_cell, make_logo_label, repolish,
    status_color, make_stat_card, make_search_box
)
from Admin_Dialogs import (
    CustomerDetailsDialog, InterestRateDialog, RequestsDialog
)



class AdministratorDashboard(QWidget):

    # Signal used to return to the login screen.
    logout_requested = pyqtSignal()

    # Initializes the administrator dashboard.
    def __init__(self, admin, database):
        super().__init__()

        self.admin = admin
        self.database = database
        self.allow_close = False

        self.accounts = AccountManagement(database)
        self.transactions = Transactions(database)
        self.requests = RequestManager(database, self.accounts)

        # Customer rows by customer ID.
        self.customers = {}

        self.setObjectName("AdminRoot")
        self.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        self.setWindowTitle("LocBank")
        self.resize(1320, 820)
        self.setMinimumSize(1120, 720)
        self.setStyleSheet(f"""
            QWidget#AdminRoot {{ background-color: {Theme.PALE_BLUE}; }}

            QFrame#AdminHeader {{
                background-color: white;
                border-bottom: 1px solid {Theme.BORDER};
            }}

            QPushButton#BellButton {{
                background-color: {Theme.LIGHT_BLUE};
                border-radius: 23px;
                padding: 0px;
            }}

            QPushButton#BellButton:hover {{ background-color: #CFE0F6; }}

            QLabel#Badge {{
                background-color: {Theme.RED};
                color: white;
                border-radius: 9px;
                font-size: 11px;
                font-weight: bold;
            }}
        """)

        self.create_dashboard()
        self.refresh_dashboard()

        # Reloads the screen when another running window changes the data
        # (for example, a customer sends a request or makes a transfer).
        self.refreshing = False
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.check_for_changes)
        self.timer.start(2000)


    # BUILDING THE INTERFACE
    def create_dashboard(self):

        root = QVBoxLayout()
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        root.addWidget(self.create_header())

        body = QVBoxLayout()
        body.setContentsMargins(30, 20, 30, 24)
        body.setSpacing(16)

        body.addLayout(self.create_stats_row())

        self.tabs = QTabWidget()
        self.tabs.addTab(self.create_customers_tab(), "Customers and Accounts")
        self.tabs.addTab(self.create_transactions_tab(), "All Transactions")
        body.addWidget(self.tabs, 1)

        root.addLayout(body, 1)
        self.setLayout(root)


    def create_header(self):

        header = QFrame()
        header.setObjectName("AdminHeader")
        header.setFixedHeight(76)

        layout = QHBoxLayout()
        layout.setContentsMargins(30, 0, 30, 0)
        layout.setSpacing(14)

        layout.addWidget(make_logo_label(96))

        title = QLabel("Administrator Dashboard")
        title.setStyleSheet(
            f"font-size: 22px; font-weight: bold; color: {Theme.NAVY};"
        )
        layout.addSpacing(10)
        layout.addWidget(title)
        layout.addStretch()

        # Notification bell with a red counter.
        self.bell_button = QPushButton()
        self.bell_button.setObjectName("BellButton")
        self.bell_button.setIcon(Theme.icon("bell"))
        self.bell_button.setIconSize(QSize(24, 24))
        self.bell_button.setFixedSize(46, 46)
        self.bell_button.setToolTip("Customer requests")
        self.bell_button.setCursor(Qt.CursorShape.PointingHandCursor)

        self.badge = QLabel("0", self.bell_button)
        self.badge.setObjectName("Badge")
        self.badge.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.badge.setFixedSize(20, 18)
        self.badge.move(28, 0)
        self.badge.setAttribute(
            Qt.WidgetAttribute.WA_TransparentForMouseEvents, True
        )
        self.badge.hide()

        signed_in = QLabel(f"Signed in as <b>{self.admin.username}</b>")
        signed_in.setStyleSheet(f"color: {Theme.MUTED};")

        self.logout_button = QPushButton("Logout")
        self.logout_button.setObjectName("Secondary")
        self.logout_button.setFixedWidth(100)

        layout.addWidget(self.bell_button)
        layout.addSpacing(6)
        layout.addWidget(signed_in)
        layout.addWidget(self.logout_button)

        header.setLayout(layout)

        self.bell_button.clicked.connect(self.open_requests)
        self.logout_button.clicked.connect(self.logout)

        return header


    def create_stats_row(self):

        row = QHBoxLayout()
        row.setSpacing(14)

        card, self.total_customers_label = make_stat_card("Customers", Theme.NAVY)
        row.addWidget(card)

        card, self.active_label = make_stat_card("Active Accounts", Theme.GREEN)
        row.addWidget(card)

        card, self.inactive_label = make_stat_card("Inactive Accounts", Theme.RED)
        row.addWidget(card)

        card, self.total_balance_label = make_stat_card("Total Balances", Theme.BLUE)
        row.addWidget(card, 2)

        card, self.pending_label = make_stat_card("Pending Requests", Theme.ORANGE)
        row.addWidget(card)

        return row


    # One column fills the free space, the others fit their content.
    def size_columns(self, table, stretch_column):
        header = table.horizontalHeader()

        for column in range(table.columnCount()):
            header.setSectionResizeMode(
                column,
                QHeaderView.ResizeMode.Stretch if column == stretch_column
                else QHeaderView.ResizeMode.ResizeToContents
            )


    # Customers tab.
    def create_customers_tab(self):

        tab = QWidget()
        layout = QVBoxLayout()
        layout.setContentsMargins(0, 12, 0, 0)
        layout.setSpacing(10)

        toolbar = QHBoxLayout()
        toolbar.setSpacing(10)

        self.customer_search = make_search_box(
            "Search by name, username, contact, email, or account number"
        )

        self.status_filter = QComboBox()
        self.status_filter.addItems(["All Statuses", "Active", "Inactive"])
        self.status_filter.setMinimumHeight(40)
        self.status_filter.setFixedWidth(160)

        hint = QLabel("Click a column to sort. Double-click a row for full details.")
        hint.setObjectName("Muted")

        self.customer_count_label = QLabel("")
        self.customer_count_label.setObjectName("Muted")

        toolbar.addWidget(self.customer_search, 1)
        toolbar.addWidget(self.status_filter)
        layout.addLayout(toolbar)

        hint_row = QHBoxLayout()
        hint_row.addWidget(hint)
        hint_row.addStretch()
        hint_row.addWidget(self.customer_count_label)
        layout.addLayout(hint_row)

        self.customer_table = make_table([
            "Full Name", "Username", "Contact", "Email", "Account No.",
            "Balance", "Registered", "Status"
        ])
        self.size_columns(self.customer_table, stretch_column=0)
        self.customer_table.setSortingEnabled(True)
        layout.addWidget(self.customer_table, 1)

        buttons = QHBoxLayout()
        buttons.setSpacing(10)

        self.status_button = QPushButton("Deactivate Account")
        self.interest_rate_button = QPushButton("Set Monthly Interest Rate")
        self.interest_apply_button = QPushButton("Apply Interest")
        self.interest_all_button = QPushButton("Apply to All Accounts")

        for button in (self.interest_rate_button, self.interest_all_button):
            button.setObjectName("Secondary")

        buttons.addWidget(self.status_button)
        buttons.addStretch()
        buttons.addWidget(self.interest_rate_button)
        buttons.addWidget(self.interest_all_button)
        buttons.addWidget(self.interest_apply_button)
        layout.addLayout(buttons)

        tab.setLayout(layout)

        self.customer_search.textChanged.connect(self.apply_customer_filter)
        self.status_filter.currentIndexChanged.connect(self.apply_customer_filter)
        self.customer_table.itemSelectionChanged.connect(self.update_buttons)
        self.customer_table.cellDoubleClicked.connect(self.view_details)

        self.status_button.clicked.connect(self.toggle_status)
        self.interest_rate_button.clicked.connect(self.set_interest_rate)
        self.interest_apply_button.clicked.connect(self.apply_interest)
        self.interest_all_button.clicked.connect(self.apply_interest_to_all)

        return tab


    # Transactions tab.
    def create_transactions_tab(self):

        tab = QWidget()
        layout = QVBoxLayout()
        layout.setContentsMargins(0, 12, 0, 0)
        layout.setSpacing(10)

        toolbar = QHBoxLayout()
        toolbar.setSpacing(10)

        self.transaction_search = make_search_box(
            "Search by customer, account number, reference, or description"
        )

        self.type_filter = QComboBox()
        self.type_filter.addItems(["All Types", "Deposit", "Transfer", "Interest"])
        self.type_filter.setMinimumHeight(40)
        self.type_filter.setFixedWidth(160)

        toolbar.addWidget(self.transaction_search, 1)
        toolbar.addWidget(self.type_filter)
        layout.addLayout(toolbar)

        self.transaction_count_label = QLabel("")
        self.transaction_count_label.setObjectName("Muted")
        self.transaction_count_label.setAlignment(Qt.AlignmentFlag.AlignRight)
        layout.addWidget(self.transaction_count_label)

        self.transaction_table = make_table([
            "Date", "Reference", "Customer", "Account No.", "Type",
            "Amount", "Description"
        ])
        self.size_columns(self.transaction_table, stretch_column=6)
        self.transaction_table.setSortingEnabled(True)
        layout.addWidget(self.transaction_table, 1)

        tab.setLayout(layout)

        self.transaction_search.textChanged.connect(self.apply_transaction_filter)
        self.type_filter.currentIndexChanged.connect(self.apply_transaction_filter)

        return tab


    # SHOWING DATA
    def refresh_dashboard(self):
        selected = self.selected_customer_id()

        self.fill_customers()
        self.fill_transactions()
        self.refresh_notifications()

        if selected is not None:
            self.select_customer(selected)

        self.update_buttons()


    def check_for_changes(self):
        if self.refreshing:
            return

        self.refreshing = True

        try:
            if self.database.changed_by_others():
                self.refresh_dashboard()
        finally:
            self.refreshing = False


    def refresh_notifications(self):
        count = self.requests.count_pending()

        self.pending_label.setText(str(count))
        self.badge.setText(str(count) if count < 100 else "99+")
        self.badge.setVisible(count > 0)


    def fill_customers(self):

        rows = self.accounts.get_all_customers()
        self.customers = {row["customer_id"]: row for row in rows}

        table = self.customer_table
        table.setSortingEnabled(False)
        table.setRowCount(len(rows))

        total_balance = 0.0
        active = inactive = 0

        for number, row in enumerate(rows):
            balance = row["balance"]
            status = row["status"] or "-"

            if row["status"] == "Active":
                active += 1
            elif row["status"] == "Inactive":
                inactive += 1

            total_balance += balance or 0.0

            cells = [
                make_cell(row["full_name"], bold=True,
                          sort_value=row["full_name"].lower()),
                make_cell(row["username"], sort_value=row["username"].lower()),
                make_cell(row["contact_number"],
                          sort_value=row["contact_number"]),
                make_cell(row["email"], sort_value=row["email"].lower()),
                make_cell(row["account_number"] or "-",
                          sort_value=row["account_number"] or ""),
                make_cell(money(balance) if balance is not None else "-",
                          right=True, sort_value=balance or 0.0),
                make_cell(pretty_date(row["created_at"], with_time=False),
                          sort_value=row["created_at"] or ""),
                make_cell(f"●  {status}", color=status_color(status),
                          bold=True, sort_value=status),
            ]

            for column, cell in enumerate(cells):
                table.setItem(number, column, cell)

            # The first cell remembers the customer ID and the search text.
            first = table.item(number, 0)
            first.setData(Qt.ItemDataRole.UserRole, row["customer_id"])
            first.setData(Qt.ItemDataRole.UserRole + 1, " ".join([
                row["full_name"], row["username"], row["contact_number"],
                row["email"], row["account_number"] or "", status
            ]).lower())

        table.setSortingEnabled(True)

        self.total_customers_label.setText(str(len(rows)))
        self.active_label.setText(str(active))
        self.inactive_label.setText(str(inactive))
        self.total_balance_label.setText(money(total_balance))

        self.apply_customer_filter()


    def fill_transactions(self):

        history = self.transactions.get_all_transactions()

        table = self.transaction_table
        table.setSortingEnabled(False)
        table.setRowCount(len(history))

        for number, record in enumerate(history):
            incoming = record["direction"] == "in"
            sign = "+" if incoming else "-"

            cells = [
                make_cell(record["transaction_date"],
                          sort_value=record["transaction_date"]),
                make_cell(record["reference"] or "",
                          sort_value=record["reference"] or ""),
                make_cell(record["full_name"], bold=True,
                          sort_value=record["full_name"].lower()),
                make_cell(record["account_number"],
                          sort_value=record["account_number"]),
                make_cell(record["transaction_type"],
                          sort_value=record["transaction_type"]),
                make_cell(f"{sign} {money(record['amount'])}",
                          color=Theme.GREEN if incoming else Theme.RED,
                          right=True, sort_value=record["amount"]),
                make_cell(record["description"] or "",
                          sort_value=(record["description"] or "").lower()),
            ]

            for column, cell in enumerate(cells):
                table.setItem(number, column, cell)

            table.item(number, 0).setData(
                Qt.ItemDataRole.UserRole + 1, " ".join([
                    record["full_name"], record["account_number"],
                    record["reference"] or "", record["description"] or ""
                ]).lower()
            )

        table.setSortingEnabled(True)
        self.apply_transaction_filter()


    # SEARCH AND FILTER
    def apply_customer_filter(self):

        query = self.customer_search.text().strip().lower()
        status = self.status_filter.currentText()
        visible = 0

        for row in range(self.customer_table.rowCount()):
            blob = self.customer_table.item(row, 0).data(
                Qt.ItemDataRole.UserRole + 1
            )
            row_status = self.customer_table.item(row, 7).text()

            show = query in blob and (
                status == "All Statuses" or row_status.endswith(status)
            )

            self.customer_table.setRowHidden(row, not show)
            visible += show

        self.customer_count_label.setText(
            f"Showing {visible} of {self.customer_table.rowCount()} customers"
        )


    def apply_transaction_filter(self):

        query = self.transaction_search.text().strip().lower()
        kind = self.type_filter.currentText()
        visible = 0

        for row in range(self.transaction_table.rowCount()):
            blob = self.transaction_table.item(row, 0).data(
                Qt.ItemDataRole.UserRole + 1
            )
            row_type = self.transaction_table.item(row, 4).text()

            show = query in blob and (kind == "All Types" or row_type == kind)

            self.transaction_table.setRowHidden(row, not show)
            visible += show

        self.transaction_count_label.setText(
            f"Showing {visible} of {self.transaction_table.rowCount()} transactions"
        )


    # SELECTION
    def selected_customer_id(self):
        row = self.customer_table.currentRow()

        if row < 0:
            return None

        item = self.customer_table.item(row, 0)

        return item.data(Qt.ItemDataRole.UserRole) if item else None


    def selected_customer(self):
        return self.customers.get(self.selected_customer_id())


    # Selects the row of a customer again after the table was reloaded.
    def select_customer(self, customer_id):
        for row in range(self.customer_table.rowCount()):
            if self.customer_table.item(row, 0).data(
                Qt.ItemDataRole.UserRole
            ) == customer_id:
                self.customer_table.selectRow(row)
                return


    # Enables the buttons that need a selected customer and
    # switches the status button between Deactivate and Reactivate.
    def update_buttons(self):

        customer = self.selected_customer()
        has_account = customer is not None and customer["account_id"] is not None

        self.status_button.setEnabled(has_account)
        self.interest_apply_button.setEnabled(has_account)

        if customer is not None and customer["status"] == "Inactive":
            self.status_button.setText("Reactivate Account")
            self.status_button.setObjectName("Success")
        else:
            self.status_button.setText("Deactivate Account")
            self.status_button.setObjectName("Danger")

        repolish(self.status_button)


    # Returns the selected customer, or shows a message.
    def require_customer(self):
        customer = self.selected_customer()

        if customer is None:
            Feedback.show_info(
                self, "Please select a customer from the table first.",
                "Select a Customer"
            )

        return customer


    # ACTIONS
    # Shows every detail of the double-clicked customer.
    def view_details(self, row, column):

        item = self.customer_table.item(row, 0)

        if item is None:
            return

        customer_id = item.data(Qt.ItemDataRole.UserRole)
        details = self.accounts.get_customer_details(customer_id)

        if details is None:
            return

        count = len(self.transactions.get_transaction_history(customer_id))

        CustomerDetailsDialog(
            details, self.accounts.get_profile_photo(customer_id), count, self
        ).exec()


    # Deactivates or reactivates the selected account.
    def toggle_status(self):

        customer = self.require_customer()

        if customer is None or customer["account_id"] is None:
            return

        name = customer["full_name"]

        if customer["status"] == "Active":
            new_status = "Inactive"
            question = (
                f"Deactivate the account of {name}?\n\n"
                "The customer will not be able to use the account and will be "
                "notified at login. They can send a reactivation request."
            )
            button_text = "Deactivate"
        else:
            new_status = "Active"
            question = f"Reactivate the account of {name}?"
            button_text = "Reactivate"

        if not Feedback.confirm(
            self, f"{button_text} Account", question, button_text,
            danger=new_status == "Inactive"
        ):
            return

        result = self.accounts.set_account_status(
            customer["account_id"], new_status
        )

        if result.success:
            Feedback.show_success(
                self, f"The account of {name} is now {new_status}.",
                "Account Updated"
            )
        else:
            Feedback.show_error(self, result.message)

        self.refresh_dashboard()


    # Changes the monthly Savings interest rate.
    def set_interest_rate(self):

        current = self.accounts.get_interest_rate("Savings") * 100

        dialog = InterestRateDialog(current, self)

        if dialog.exec() != QDialog.DialogCode.Accepted:
            return

        percent = dialog.percent()

        if not Feedback.confirm(
            self, "Set Interest Rate",
            f"Change the Savings interest rate to {percent:.2f}% per month?",
            "Save Rate"
        ):
            return

        result = self.accounts.set_interest_rate("Savings", percent / 100)

        if result.success:
            Feedback.show_success(
                self, f"The Savings interest rate is now {percent:.2f}% "
                "per month.", "Interest Rate Updated"
            )
        else:
            Feedback.show_error(self, result.message)


    # Credits one month of interest to the selected account.
    def apply_interest(self):

        customer = self.require_customer()

        if customer is None or customer["account_id"] is None:
            return

        account_id = customer["account_id"]
        interest = self.transactions.preview_interest(account_id)
        rate = self.accounts.get_interest_rate("Savings") * 100

        if interest <= 0:
            Feedback.show_error(
                self, "There is no interest to apply. Check that the monthly "
                "interest rate and the account balance are above zero.",
                "No Interest to Apply"
            )
            return

        text = (
            f"Credit {money(interest)} interest to {customer['full_name']}?\n\n"
            f"Balance: {money(customer['balance'])}\n"
            f"Monthly rate: {rate:.2f}%"
        )

        if self.transactions.interest_applied_this_month(account_id):
            text += (
                "\n\nNote: interest was already credited to this account "
                "this month."
            )

        if not Feedback.confirm(self, "Apply Interest", text, "Apply Interest"):
            return

        result = self.transactions.apply_interest(account_id)

        if result.success:
            Feedback.show_success(self, result.message, "Interest Applied")
        else:
            Feedback.show_error(self, result.message, "Interest Not Applied")

        self.refresh_dashboard()


    # Credits one month of interest to every active account.
    def apply_interest_to_all(self):

        if not Feedback.confirm(
            self, "Apply Interest to All Accounts",
            "Credit one month of interest to every active Savings account?",
            "Apply to All"
        ):
            return

        result = self.transactions.apply_interest_to_all()

        if result.success:
            Feedback.show_success(self, result.message, "Interest Applied")
        else:
            Feedback.show_error(self, result.message, "Interest Not Applied")

        self.refresh_dashboard()


    # Opens the customer requests inbox.
    def open_requests(self):

        dialog = RequestsDialog(self.requests, self)
        dialog.changed.connect(self.refresh_dashboard)
        dialog.exec()

        self.refresh_dashboard()


    # The X button asks first. Normal logout skips this question.
    def closeEvent(self, event):
        if self.allow_close or Feedback.confirm(
            self, "Log Out and Exit",
            "Do you want to log out and close LocBank?", "Log Out"
        ):
            self.timer.stop()
            event.accept()
        else:
            event.ignore()


    def logout(self):
        if Feedback.confirm(
            self, "Logout", "Do you want to log out?", "Logout"
        ):
            self.timer.stop()
            self.logout_requested.emit()