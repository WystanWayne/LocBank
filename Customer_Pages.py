from datetime import datetime, timedelta

from PyQt6.QtWidgets import (
    QWidget, QLabel, QPushButton, QComboBox, QDoubleSpinBox,
    QVBoxLayout, QHBoxLayout, QGridLayout, QFrame, QFileDialog, QHeaderView
)
from PyQt6.QtCore import Qt, pyqtSignal, QSize

import Theme
import Feedback
from Account_management import AccountManagement, AuthenticationManager
from Transactions import Transactions
from Requests import RequestManager, PROFILE_UPDATE
from Validation import money, pretty_date
from Widgets import (
    make_card, make_table, make_cell, make_stat_card, make_search_box,
    AvatarLabel, StatusBadge, save_profile_photo, make_amount_input
)
from Charts import ActivityChart
from Receipt import ReceiptDialog
from Customer_Dialogs import (
    DepositDialog, TransferDialog, AddConnectedAccountDialog,
    ConnectedAccountDialog, EditProfileDialog, ChangePasswordDialog
)



class CustomerContext:
    """Everything a page needs: who is signed in and the managers."""

    def __init__(self, customer_id, database):
        self.customer_id = customer_id
        self.database = database
        self.accounts = AccountManagement(database)
        self.authentication = AuthenticationManager(database)
        self.transactions = Transactions(database)
        self.requests = RequestManager(database, self.accounts)



# Fills a transaction table. The first cell of each row remembers the
# transaction ID so a receipt can be opened from any row.
def fill_transaction_table(table, records, detailed):

    table.setRowCount(len(records))

    for number, record in enumerate(records):
        incoming = record["direction"] == "in"
        amount_text = f"{'+' if incoming else '-'} {money(record['amount'])}"
        color = Theme.GREEN if incoming else Theme.RED

        description = record["description"] or ""

        if record["note"]:
            description += f"  ({record['note']})"

        if detailed:
            values = [
                make_cell(record["reference"] or ""),
                make_cell(record["transaction_date"]),
                make_cell(record["transaction_type"]),
                make_cell(amount_text, color=color, bold=True, right=True),
                make_cell(description),
                make_cell(
                    money(record["balance_after"])
                    if record["balance_after"] is not None else "-",
                    right=True
                ),
            ]
        else:
            values = [
                make_cell(record["transaction_date"][:10]),
                make_cell(record["transaction_type"]),
                make_cell(amount_text, color=color, bold=True, right=True),
            ]

        for column, cell in enumerate(values):
            table.setItem(number, column, cell)

        table.item(number, 0).setData(
            Qt.ItemDataRole.UserRole, record["transaction_id"]
        )


# Opens the receipt of the transaction in the given table row.
def open_receipt(context, table, row, parent):

    if row < 0:
        Feedback.show_info(
            parent, "Please select a transaction first.", "Select a Transaction"
        )
        return

    item = table.item(row, 0)

    if item is None:
        return

    receipt = context.transactions.get_receipt(
        context.customer_id, item.data(Qt.ItemDataRole.UserRole)
    )

    if receipt is not None:
        ReceiptDialog(receipt, parent).exec()



# OVERVIEW PAGE
class OverviewPage(QWidget):

    changed = pyqtSignal()
    show_transactions = pyqtSignal()

    def __init__(self, context):
        super().__init__()
        self.context = context
        self.balance = 0.0
        self.history = []

        layout = QVBoxLayout()
        layout.setContentsMargins(30, 24, 30, 24)
        layout.setSpacing(16)

        greeting_row = QHBoxLayout()
        self.greeting_label = QLabel("")
        self.greeting_label.setObjectName("PageTitle")
        date_label = QLabel(datetime.now().strftime("%A, %B %d, %Y"))
        date_label.setObjectName("Muted")
        greeting_row.addWidget(self.greeting_label)
        greeting_row.addStretch()
        greeting_row.addWidget(date_label)
        layout.addLayout(greeting_row)

        # Warning shown when the account was deactivated.
        self.inactive_banner = QLabel(
            "Your account is deactivated. You cannot deposit or transfer "
            "until it is reactivated."
        )
        self.inactive_banner.setWordWrap(True)
        self.inactive_banner.setStyleSheet(
            f"background-color: #FDECEA; color: {Theme.RED};"
            "border-radius: 8px; padding: 10px; font-weight: bold;"
        )
        layout.addWidget(self.inactive_banner)

        top_row = QHBoxLayout()
        top_row.setSpacing(16)
        top_row.addWidget(self.create_account_card(), 5)
        top_row.addLayout(self.create_stats(), 6)
        layout.addLayout(top_row)

        layout.addLayout(self.create_actions())

        bottom_row = QHBoxLayout()
        bottom_row.setSpacing(16)

        chart_card, chart_layout = make_card("Activity - Last 6 Months")
        self.chart = ActivityChart()
        chart_layout.addWidget(self.chart, 1)
        bottom_row.addWidget(chart_card, 5)

        recent_card, recent_layout = make_card("Recent Transactions")
        self.recent_table = make_table(["Date", "Type", "Amount"])
        recent_layout.addWidget(self.recent_table, 1)

        view_all = QPushButton("View All Transactions")
        view_all.setObjectName("Secondary")
        view_all.clicked.connect(self.show_transactions.emit)
        recent_layout.addWidget(view_all)
        bottom_row.addWidget(recent_card, 6)

        layout.addLayout(bottom_row, 1)
        self.setLayout(layout)

        self.recent_table.cellDoubleClicked.connect(
            lambda row, column: open_receipt(
                self.context, self.recent_table, row, self
            )
        )


    def create_account_card(self):

        card = QFrame()
        card.setObjectName("AccountCard")
        card.setStyleSheet(f"""
            QFrame#AccountCard {{
                border-radius: 16px;
                background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                    stop:0 {Theme.NAVY}, stop:1 {Theme.BLUE});
            }}
            QFrame#AccountCard QLabel {{ color: white; }}
        """)

        layout = QVBoxLayout()
        layout.setContentsMargins(26, 20, 26, 20)
        layout.setSpacing(3)

        caption = QLabel("AVAILABLE BALANCE")
        caption.setStyleSheet("font-size: 12px; letter-spacing: 2px; color: #BBD3F3;")

        self.balance_label = QLabel("₱0.00")
        self.balance_label.setStyleSheet("font-size: 38px; font-weight: bold;")

        self.account_number_label = QLabel("")
        self.account_number_label.setStyleSheet("font-size: 14px; letter-spacing: 1px;")

        footer = QHBoxLayout()
        self.account_type_label = QLabel("")
        self.account_type_label.setStyleSheet("color: #BBD3F3; font-size: 13px;")
        self.account_status_label = QLabel("")
        self.account_status_label.setStyleSheet("font-weight: bold; font-size: 13px;")
        footer.addWidget(self.account_type_label)
        footer.addStretch()
        footer.addWidget(self.account_status_label)

        layout.addWidget(caption)
        layout.addWidget(self.balance_label)
        layout.addStretch()
        layout.addWidget(self.account_number_label)
        layout.addLayout(footer)

        card.setLayout(layout)
        return card


    def create_stats(self):
        grid = QGridLayout()
        grid.setSpacing(12)

        card, self.money_in_label = make_stat_card("Money in this month", Theme.GREEN)
        grid.addWidget(card, 0, 0)
        card, self.money_out_label = make_stat_card("Money out this month", Theme.RED)
        grid.addWidget(card, 0, 1)
        card, self.interest_label = make_stat_card("Interest earned", Theme.BLUE)
        grid.addWidget(card, 1, 0)
        card, self.count_label = make_stat_card("Total transactions", Theme.NAVY)
        grid.addWidget(card, 1, 1)

        for label in (self.money_in_label, self.money_out_label,
                      self.interest_label):
            label.setStyleSheet(label.styleSheet().replace("26px", "20px"))

        return grid


    def create_actions(self):
        row = QHBoxLayout()
        row.setSpacing(12)

        self.deposit_button = QPushButton("  Deposit")
        self.transfer_button = QPushButton("  Transfer Money")

        for button, icon_name, color, hover in (
            (self.deposit_button, "deposit_white", Theme.BLUE, Theme.BLUE_HOVER),
            (self.transfer_button, "transfer_white", Theme.DARK_BLUE, Theme.NAVY),
        ):
            button.setIcon(Theme.icon(icon_name))
            button.setIconSize(QSize(24, 24))
            button.setFixedHeight(54)
            button.setCursor(Qt.CursorShape.PointingHandCursor)
            button.setStyleSheet(f"""
                QPushButton {{
                    background-color: {color}; color: white;
                    font-size: 16px; border-radius: 10px;
                }}
                QPushButton:hover {{ background-color: {hover}; }}
                QPushButton:disabled {{ background-color: #B9C6D8; }}
            """)
            row.addWidget(button)

        self.deposit_button.clicked.connect(self.deposit)
        self.transfer_button.clicked.connect(self.transfer)

        return row


    def refresh(self, customer_name):
        context = self.context

        hour = datetime.now().hour
        greeting = ("Good morning" if hour < 12
                    else "Good afternoon" if hour < 18 else "Good evening")
        self.greeting_label.setText(f"{greeting}, {customer_name.split()[0]}")

        account = context.accounts.get_account(context.customer_id)
        active = account is not None and account["status"] == "Active"

        if account is not None:
            self.balance = account["balance"]
            self.balance_label.setText(money(account["balance"]))
            self.account_number_label.setText(
                f"Account No. {account['account_number']}"
            )
            self.account_type_label.setText(f"{account['type_name']} Account")
            self.account_status_label.setText(f"●  {account['status']}")

        self.inactive_banner.setVisible(not active)
        self.deposit_button.setEnabled(active)
        self.transfer_button.setEnabled(active)

        summary = context.transactions.get_summary(context.customer_id)
        self.money_in_label.setText(money(summary["month_in"]))
        self.money_out_label.setText(money(summary["month_out"]))
        self.interest_label.setText(money(summary["interest_total"]))
        self.count_label.setText(str(summary["count"]))
        self.chart.set_data(summary["chart"])

        self.history = context.transactions.get_transaction_history(
            context.customer_id
        )
        fill_transaction_table(self.recent_table, self.history[:6], False)


    def deposit(self):
        dialog = DepositDialog(
            self.context.accounts, self.context.transactions,
            self.context.customer_id, self.balance, self
        )
        dialog.exec()
        self.changed.emit()

        if dialog.receipt is not None:
            ReceiptDialog(dialog.receipt, self).exec()


    def transfer(self):
        dialog = TransferDialog(
            self.context.accounts, self.context.transactions,
            self.context.customer_id, self.balance, self
        )
        dialog.exec()
        self.changed.emit()

        if dialog.receipt is not None:
            ReceiptDialog(dialog.receipt, self).exec()



# TRANSACTIONS PAGE
class TransactionsPage(QWidget):

    def __init__(self, context):
        super().__init__()
        self.context = context
        self.history = []

        layout = QVBoxLayout()
        layout.setContentsMargins(30, 24, 30, 24)
        layout.setSpacing(12)

        title = QLabel("Transaction History")
        title.setObjectName("PageTitle")
        layout.addWidget(title)

        filters, filters_layout = make_card(margins=(16, 12, 16, 12))

        row1 = QHBoxLayout()
        row1.setSpacing(10)
        self.search_box = make_search_box(
            "Search reference, description, name, or note"
        )
        self.type_combo = QComboBox()
        self.type_combo.addItems([
            "All Transactions", "Deposits", "Transfers Sent",
            "Transfers Received", "Interest"
        ])
        self.sort_combo = QComboBox()
        self.sort_combo.addItems([
            "Most Recent", "Oldest", "Highest Amount", "Lowest Amount"
        ])
        for combo in (self.type_combo, self.sort_combo):
            combo.setMinimumHeight(40)

        row1.addWidget(self.search_box, 1)
        row1.addWidget(self.type_combo)
        row1.addWidget(self.sort_combo)

        row2 = QHBoxLayout()
        row2.setSpacing(10)
        self.period_combo = QComboBox()
        self.period_combo.addItems([
            "All Time", "Today", "Last 7 Days", "Last 30 Days",
            "This Month", "This Year"
        ])
        self.amount_mode = QComboBox()
        self.amount_mode.addItems(["Any Amount", "Above", "Below"])
        self.amount_value = make_amount_input()
        self.amount_value.setEnabled(False)

        self.reset_button = QPushButton("Reset Filters")
        self.reset_button.setObjectName("Secondary")

        for widget in (self.period_combo, self.amount_mode, self.amount_value):
            widget.setMinimumHeight(40)

        row2.addWidget(QLabel("Period:"))
        row2.addWidget(self.period_combo)
        row2.addSpacing(10)
        row2.addWidget(QLabel("Amount:"))
        row2.addWidget(self.amount_mode)
        row2.addWidget(self.amount_value)
        row2.addStretch()
        row2.addWidget(self.reset_button)

        filters_layout.addLayout(row1)
        filters_layout.addLayout(row2)
        layout.addWidget(filters)

        info_row = QHBoxLayout()
        hint = QLabel("Double-click a row to open its receipt.")
        hint.setObjectName("Muted")
        self.summary_label = QLabel("")
        self.summary_label.setObjectName("Muted")
        info_row.addWidget(hint)
        info_row.addStretch()
        info_row.addWidget(self.summary_label)
        layout.addLayout(info_row)

        self.table = make_table([
            "Reference", "Date", "Type", "Amount", "Description", "Balance"
        ])
        header = self.table.horizontalHeader()
        header.setSectionResizeMode(4, QHeaderView.ResizeMode.Stretch)
        for column in (0, 1, 2, 3, 5):
            header.setSectionResizeMode(
                column, QHeaderView.ResizeMode.ResizeToContents
            )
        layout.addWidget(self.table, 1)

        receipt_button = QPushButton("View Receipt")
        receipt_button.setFixedHeight(44)
        layout.addWidget(receipt_button)

        self.setLayout(layout)

        self.search_box.textChanged.connect(self.apply_filters)
        for combo in (self.type_combo, self.sort_combo, self.period_combo,
                      self.amount_mode):
            combo.currentIndexChanged.connect(self.apply_filters)
        self.amount_mode.currentIndexChanged.connect(
            lambda: self.amount_value.setEnabled(
                self.amount_mode.currentIndex() != 0
            )
        )
        self.amount_value.valueChanged.connect(self.apply_filters)
        self.reset_button.clicked.connect(self.reset_filters)
        receipt_button.clicked.connect(
            lambda: open_receipt(
                self.context, self.table, self.table.currentRow(), self
            )
        )
        self.table.cellDoubleClicked.connect(
            lambda row, column: open_receipt(self.context, self.table, row, self)
        )


    def refresh(self):
        self.history = self.context.transactions.get_transaction_history(
            self.context.customer_id
        )
        self.apply_filters()


    def reset_filters(self):
        self.search_box.clear()
        for combo in (self.type_combo, self.sort_combo, self.period_combo,
                      self.amount_mode):
            combo.setCurrentIndex(0)
        self.amount_value.setValue(0)


    # Does the record match the selected transaction type?
    def matches_type(self, record, choice):
        kind, incoming = record["transaction_type"], record["direction"] == "in"

        return {
            "All Transactions": True,
            "Deposits": kind == "Deposit",
            "Transfers Sent": kind == "Transfer" and not incoming,
            "Transfers Received": kind == "Transfer" and incoming,
            "Interest": kind == "Interest",
        }[choice]


    # Is the record inside the selected period?
    def matches_period(self, record, choice):
        date = record["transaction_date"][:10]
        today = datetime.now().date()

        if choice == "Today":
            return date == today.isoformat()
        if choice == "Last 7 Days":
            return date >= (today - timedelta(days=7)).isoformat()
        if choice == "Last 30 Days":
            return date >= (today - timedelta(days=30)).isoformat()
        if choice == "This Month":
            return date[:7] == today.strftime("%Y-%m")
        if choice == "This Year":
            return date[:4] == str(today.year)

        return True


    def apply_filters(self):

        query = self.search_box.text().strip().lower()
        mode = self.amount_mode.currentText()
        limit = self.amount_value.value()

        rows = []

        for record in self.history:
            if not self.matches_type(record, self.type_combo.currentText()):
                continue
            if not self.matches_period(record, self.period_combo.currentText()):
                continue
            if mode == "Above" and not record["amount"] > limit:
                continue
            if mode == "Below" and not record["amount"] < limit:
                continue

            text = " ".join([
                record["reference"] or "", record["description"] or "",
                record["counterparty_name"] or "", record["note"] or "",
                record["transaction_type"], f"{record['amount']:.2f}"
            ]).lower()

            if query in text:
                rows.append(record)

        # History arrives newest first.
        choice = self.sort_combo.currentText()

        if choice == "Oldest":
            rows.reverse()
        elif choice == "Highest Amount":
            rows.sort(key=lambda r: r["amount"], reverse=True)
        elif choice == "Lowest Amount":
            rows.sort(key=lambda r: r["amount"])

        fill_transaction_table(self.table, rows, True)

        money_in = sum(r["amount"] for r in rows if r["direction"] == "in")
        money_out = sum(r["amount"] for r in rows if r["direction"] == "out")

        self.summary_label.setText(
            f"Showing {len(rows)} of {len(self.history)}   |   "
            f"In: {money(money_in)}   Out: {money(money_out)}"
        )



# MY ACCOUNT PAGE
class AccountPage(QWidget):

    changed = pyqtSignal()

    def __init__(self, context):
        super().__init__()
        self.context = context
        self.connected = []

        layout = QVBoxLayout()
        layout.setContentsMargins(30, 24, 30, 24)
        layout.setSpacing(14)

        title = QLabel("My Account")
        title.setObjectName("PageTitle")
        layout.addWidget(title)

        layout.addWidget(self.create_profile_card())

        self.pending_banner = QLabel(
            "Your information update is waiting for the administrator's "
            "approval."
        )
        self.pending_banner.setStyleSheet(
            "background-color: #FFF4DC; color: #9A6200; border-radius: 8px;"
            "padding: 10px; font-weight: bold;"
        )
        layout.addWidget(self.pending_banner)

        layout.addWidget(self.create_details_card())
        layout.addWidget(self.create_connected_card(), 1)

        self.setLayout(layout)


    def create_profile_card(self):
        card, layout = make_card(margins=(22, 16, 22, 16))
        row = QHBoxLayout()
        row.setSpacing(18)

        self.avatar = AvatarLabel(96)
        row.addWidget(self.avatar)

        info = QVBoxLayout()
        info.setSpacing(3)
        self.name_label = QLabel("")
        self.name_label.setStyleSheet(
            f"font-size: 22px; font-weight: bold; color: {Theme.NAVY};"
        )
        self.number_label = QLabel("")
        self.number_label.setObjectName("Muted")
        self.status_badge = StatusBadge("Active")
        info.addStretch()
        info.addWidget(self.name_label)
        info.addWidget(self.number_label)
        info.addWidget(self.status_badge)
        info.addStretch()
        row.addLayout(info)
        row.addStretch()

        buttons = QVBoxLayout()
        buttons.setSpacing(8)
        self.edit_button = QPushButton("Edit Information")
        photo_row = QHBoxLayout()
        self.photo_button = QPushButton("Change Photo")
        self.photo_button.setObjectName("Secondary")
        self.remove_photo_button = QPushButton("Remove")
        self.remove_photo_button.setObjectName("Secondary")
        photo_row.addWidget(self.photo_button)
        photo_row.addWidget(self.remove_photo_button)
        self.password_button = QPushButton("Change Password")
        self.password_button.setObjectName("Secondary")
        buttons.addWidget(self.edit_button)
        buttons.addWidget(self.password_button)
        buttons.addLayout(photo_row)
        row.addLayout(buttons)

        layout.addLayout(row)

        self.edit_button.clicked.connect(self.edit_information)
        self.password_button.clicked.connect(self.change_password)
        self.photo_button.clicked.connect(self.change_photo)
        self.remove_photo_button.clicked.connect(self.remove_photo)
        return card


    def create_details_card(self):
        card, layout = make_card("Account Details")
        grid = QGridLayout()
        grid.setHorizontalSpacing(30)
        grid.setVerticalSpacing(10)

        self.detail_labels = {}

        fields = [
            ("name", "Full Name"), ("account_number", "Account Number"),
            ("contact", "Contact Number"), ("account_type", "Account Type"),
            ("email", "Email Address"), ("rate", "Interest Rate"),
            ("address", "Address"), ("since", "Member Since"),
        ]

        for index, (key, caption) in enumerate(fields):
            cell = QVBoxLayout()
            cell.setSpacing(0)
            caption_label = QLabel(caption)
            caption_label.setObjectName("Muted")
            value = QLabel("-")
            value.setStyleSheet("font-weight: bold;")
            value.setWordWrap(True)
            self.detail_labels[key] = value
            cell.addWidget(caption_label)
            cell.addWidget(value)
            grid.addLayout(cell, index // 2, index % 2)

        layout.addLayout(grid)
        return card


    def create_connected_card(self):
        card, layout = make_card("Connected Bank Accounts")

        hint = QLabel(
            "Your outside accounts linked to LocBank. Double-click one to "
            "see its transaction summary."
        )
        hint.setObjectName("Muted")
        layout.addWidget(hint)

        self.connected_table = make_table(["Type", "Account Name", "Account Details"])
        self.connected_table.setMinimumHeight(120)
        layout.addWidget(self.connected_table, 1)

        buttons = QHBoxLayout()
        self.link_button = QPushButton("+ Link Bank Account")
        self.remove_button = QPushButton("Disconnect")
        self.remove_button.setObjectName("Danger")
        buttons.addWidget(self.link_button)
        buttons.addStretch()
        buttons.addWidget(self.remove_button)
        layout.addLayout(buttons)

        self.link_button.clicked.connect(self.link_account)
        self.remove_button.clicked.connect(self.remove_account)
        self.connected_table.cellDoubleClicked.connect(self.show_summary)
        return card


    def refresh(self):
        context = self.context
        customer = context.accounts.get_customer(context.customer_id)
        account = context.accounts.get_account(context.customer_id)

        photo = context.accounts.get_profile_photo(context.customer_id)
        self.avatar.set_photo(photo)
        self.remove_photo_button.setEnabled(photo is not None)

        self.name_label.setText(customer["full_name"])
        self.detail_labels["name"].setText(customer["full_name"])
        self.detail_labels["contact"].setText(customer["contact_number"])
        self.detail_labels["email"].setText(customer["email"])
        self.detail_labels["address"].setText(customer["address"])
        self.detail_labels["since"].setText(
            pretty_date(customer["created_at"], with_time=False)
        )

        if account is not None:
            self.number_label.setText(f"Account No. {account['account_number']}")
            self.status_badge.set_status(account["status"])
            self.detail_labels["account_number"].setText(account["account_number"])
            self.detail_labels["account_type"].setText(account["type_name"])
            self.detail_labels["rate"].setText(
                f"{account['interest_rate'] * 100:.2f}% per month"
            )

        pending = context.requests.has_pending(context.customer_id, PROFILE_UPDATE)
        self.pending_banner.setVisible(pending)
        self.edit_button.setEnabled(not pending)
        self.edit_button.setToolTip(
            "You already have an update waiting for approval." if pending else ""
        )

        self.connected = context.accounts.get_connected_accounts(context.customer_id)
        self.connected_table.setRowCount(len(self.connected))

        for number, row in enumerate(self.connected):
            for column, text in enumerate([
                row["destination_type"], row["destination_name"],
                row["destination_account"]
            ]):
                self.connected_table.setItem(
                    number, column, make_cell(text, bold=column == 1)
                )


    def selected_connected(self):
        index = self.connected_table.currentRow()
        return self.connected[index] if 0 <= index < len(self.connected) else None


    def show_summary(self, row, column):
        if 0 <= row < len(self.connected):
            ConnectedAccountDialog(
                self.context.transactions, self.context.customer_id,
                self.connected[row], self
            ).exec()


    def link_account(self):
        dialog = AddConnectedAccountDialog(
            self.context.accounts, self.context.customer_id, self
        )

        if dialog.exec() == dialog.DialogCode.Accepted:
            self.changed.emit()


    def remove_account(self):
        row = self.selected_connected()

        if row is None:
            Feedback.show_info(
                self, "Please select a connected account first.",
                "Select an Account"
            )
            return

        if not Feedback.confirm(
            self, "Disconnect Account",
            f"Disconnect {row['destination_name']} from LocBank?\n\n"
            "Your past transactions are kept.", "Disconnect", danger=True
        ):
            return

        result = self.context.accounts.remove_connected_account(
            self.context.customer_id, row["destination_id"]
        )

        if result.success:
            Feedback.show_success(self, result.message, "Account Disconnected")
        else:
            Feedback.show_error(self, result.message)

        self.changed.emit()


    def edit_information(self):
        customer = self.context.accounts.get_customer(self.context.customer_id)
        dialog = EditProfileDialog(
            self.context.accounts, self.context.requests, customer, self
        )

        if dialog.exec() == dialog.DialogCode.Accepted:
            self.changed.emit()


    def change_password(self):
        ChangePasswordDialog(
            self.context.authentication, self.context.customer_id, self
        ).exec()


    def change_photo(self):
        path, _ = QFileDialog.getOpenFileName(
            self, "LocBank", "", "Pictures (*.png *.jpg *.jpeg *.bmp *.webp)"
        )

        if not path:
            return

        accounts = self.context.accounts
        customer_id = self.context.customer_id

        if not save_profile_photo(path, accounts.photo_save_path(customer_id)):
            Feedback.show_error(
                self, "That file could not be opened as a picture. "
                "Please choose a PNG or JPG image."
            )
            return

        accounts.set_profile_photo(customer_id)
        Feedback.show_success(self, "Your profile photo was updated.", "Photo Saved")
        self.changed.emit()


    def remove_photo(self):
        if Feedback.confirm(
            self, "Remove Photo", "Remove your profile photo?", "Remove",
            danger=True
        ):
            self.context.accounts.remove_profile_photo(self.context.customer_id)
            Feedback.show_success(self, "Your profile photo was removed.", "Photo Removed")
            self.changed.emit()