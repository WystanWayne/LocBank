from PyQt6.QtWidgets import (
    QDialog, QWidget, QLabel, QPushButton, QVBoxLayout, QHBoxLayout,
    QComboBox, QStackedWidget, QLineEdit, QFrame, QGridLayout, QCompleter
)
from PyQt6.QtCore import Qt, QSize
from PyQt6.QtGui import QStandardItem, QStandardItemModel

import Theme
import Feedback
from Account_management import CONNECTED_TYPES
from Validation import money, pretty_date, mask_reference
from Widgets import (
    FormField, make_amount_input, make_card, make_table, make_cell, repolish
)
from Receipt import ReceiptDialog
from Validation import check_password_strength
from Widgets import PasswordRequirements

QUICK_AMOUNTS = (500, 1000, 5000, 10000)



# Text shown for one connected account in a drop-down list.
def connected_label(row):
    return (
        f"{row['destination_type']} - {row['destination_name']}  "
        f"({row['destination_account']})"
    )



# Creates the title and short description at the top of a dialog.
def add_dialog_heading(layout, title, subtitle):
    title_label = QLabel(title)
    title_label.setStyleSheet(
        f"font-size: 22px; font-weight: bold; color: {Theme.NAVY};"
    )
    subtitle_label = QLabel(subtitle)
    subtitle_label.setObjectName("Muted")
    subtitle_label.setWordWrap(True)

    layout.addWidget(title_label)
    layout.addWidget(subtitle_label)
    layout.addSpacing(10)



# Creates an amount box with quick-amount buttons underneath.
# Returns (field, amount box).
def make_amount_field(caption="Amount"):
    box = make_amount_input()
    field = FormField(caption, box)

    chips = QHBoxLayout()
    chips.setSpacing(8)

    for value in QUICK_AMOUNTS:
        chip = QPushButton(f"{value:,}")
        chip.setObjectName("Chip")
        chip.setCursor(Qt.CursorShape.PointingHandCursor)
        chip.clicked.connect(lambda _, v=value: box.setValue(box.value() + v))
        chips.addWidget(chip)

    clear = QPushButton("Clear")
    clear.setObjectName("Link")
    clear.clicked.connect(lambda: box.setValue(0))
    chips.addStretch()
    chips.addWidget(clear)

    field.layout().insertLayout(field.layout().count() - 1, chips)

    return field, box



# LINK A CONNECTED ACCOUNT
class AddConnectedAccountDialog(QDialog):

    # Collects and saves a new connected bank, e-wallet, PayPal, or card.
    def __init__(self, accounts, customer_id, parent=None):
        super().__init__(parent)

        self.accounts = accounts
        self.customer_id = customer_id

        self.setWindowTitle("LocBank")
        self.setFixedWidth(440)

        layout = QVBoxLayout()
        layout.setContentsMargins(28, 22, 28, 22)
        layout.setSpacing(2)

        add_dialog_heading(
            layout, "Link a Bank Account",
            "Connect an outside account to deposit to LocBank "
            "or send money out."
        )

        self.type_combo = QComboBox()
        self.type_combo.addItems(CONNECTED_TYPES)
        self.type_field = FormField("Account Type", self.type_combo)

        self.name_field = FormField(
            "Account Name", placeholder="e.g., BDO Savings, My GCash"
        )
        self.reference_field = FormField("Account Details")

        layout.addWidget(self.type_field)
        layout.addWidget(self.name_field)
        layout.addWidget(self.reference_field)

        buttons = QHBoxLayout()
        self.save_button = QPushButton("Link Account")
        cancel = QPushButton("Cancel")
        cancel.setObjectName("Secondary")
        buttons.addWidget(self.save_button)
        buttons.addWidget(cancel)
        layout.addLayout(buttons)

        self.setLayout(layout)

        self.type_combo.currentTextChanged.connect(self.update_hint)
        self.save_button.clicked.connect(self.save)
        cancel.clicked.connect(self.reject)

        self.update_hint(self.type_combo.currentText())


    # The details box asks for a different value for each type.
    def update_hint(self, kind):
        self.reference_field.input.setPlaceholderText({
            "Bank": "Bank account number",
            "GCash": "GCash mobile number",
            "PayPal": "PayPal email address",
            "Card": "Card number (only the last 4 digits are kept)",
        }[kind])


    def save(self):

        kind = self.type_combo.currentText()
        name = self.name_field.text()
        reference = self.reference_field.text()

        # Uses the same checks the system applies when saving.
        result = self.accounts.add_connected_account(
            self.customer_id, kind, name, reference
        )

        if not result.success:
            field = {
                "name": self.name_field, "reference": self.reference_field,
                "type": self.type_field,
            }.get(result.data, self.name_field)
            field.set_error(result.message)
            return

        Feedback.show_success(self, result.message, "Account Linked")
        self.accept()



# DEPOSIT
class DepositDialog(QDialog):

    # Moves money from a connected account into the LocBank account.
    def __init__(self, accounts, transactions, customer_id, balance,
                 parent=None):
        super().__init__(parent)

        self.accounts = accounts
        self.transactions = transactions
        self.customer_id = customer_id
        self.balance = balance

        # Receipt of the completed deposit (None until it succeeds).
        self.receipt = None

        self.setWindowTitle("LocBank")
        self.setFixedWidth(500)

        layout = QVBoxLayout()
        layout.setContentsMargins(30, 24, 30, 24)
        layout.setSpacing(2)

        add_dialog_heading(
            layout, "Deposit to LocBank",
            "Move money from one of your connected bank accounts "
            "into your LocBank account."
        )

        # Source account.
        self.source_combo = QComboBox()
        self.source_field = FormField("Deposit From", self.source_combo)
        layout.addWidget(self.source_field)

        link_row = QHBoxLayout()
        self.source_info = QLabel("")
        self.source_info.setObjectName("Muted")
        self.link_button = QPushButton("+ Link a new account")
        self.link_button.setObjectName("Link")
        link_row.addWidget(self.source_info)
        link_row.addStretch()
        link_row.addWidget(self.link_button)
        self.source_field.add_below_input(link_row)
        layout.addSpacing(4)

        self.amount_field, self.amount_input = make_amount_field()
        layout.addWidget(self.amount_field)

        self.note_field = FormField(
            "Note (optional)", placeholder="e.g., Savings top-up"
        )
        layout.addWidget(self.note_field)

        # Balance preview.
        self.preview = QLabel("")
        self.preview.setStyleSheet(
            f"background-color: {Theme.LIGHT_BLUE}; color: {Theme.DARK_BLUE};"
            "border-radius: 8px; padding: 10px; font-weight: bold;"
        )
        layout.addWidget(self.preview)
        layout.addSpacing(10)

        buttons = QHBoxLayout()
        self.deposit_button = QPushButton("Review Deposit")
        self.deposit_button.setFixedHeight(46)
        cancel = QPushButton("Cancel")
        cancel.setObjectName("Secondary")
        cancel.setFixedHeight(46)
        buttons.addWidget(self.deposit_button, 2)
        buttons.addWidget(cancel, 1)
        layout.addLayout(buttons)

        self.setLayout(layout)

        self.load_sources()

        self.source_combo.currentIndexChanged.connect(self.update_source_info)
        self.amount_input.valueChanged.connect(self.update_preview)
        self.link_button.clicked.connect(self.link_account)
        self.deposit_button.clicked.connect(self.review)
        cancel.clicked.connect(self.reject)

        self.update_preview()


    # Fills the list with the customer's connected accounts.
    def load_sources(self, select_id=None):

        self.sources = self.accounts.get_connected_accounts(self.customer_id)
        self.source_combo.clear()

        for row in self.sources:
            self.source_combo.addItem(
                connected_label(row), row["destination_id"]
            )

        if select_id is not None:
            index = self.source_combo.findData(select_id)
            self.source_combo.setCurrentIndex(max(index, 0))

        has_sources = bool(self.sources)
        self.deposit_button.setEnabled(has_sources)
        self.amount_input.setEnabled(has_sources)

        if not has_sources:
            self.source_combo.addItem("No connected accounts yet")
            self.source_info.setText(
                "Link a bank, GCash, PayPal, or card to start depositing."
            )
        else:
            self.update_source_info()


    def update_source_info(self):
        index = self.source_combo.currentIndex()

        if 0 <= index < len(self.sources):
            self.source_info.setText(
                f"Source: {self.sources[index]['destination_type']}"
            )


    def update_preview(self):
        amount = self.amount_input.value()
        self.preview.setText(
            f"New balance after deposit:  {money(self.balance + amount)}"
        )


    # Opens the link-account window, then selects the new account.
    def link_account(self):
        dialog = AddConnectedAccountDialog(
            self.accounts, self.customer_id, self
        )

        if dialog.exec() == QDialog.DialogCode.Accepted:
            newest = max(
                self.accounts.get_connected_accounts(self.customer_id),
                key=lambda row: row["destination_id"]
            )
            self.load_sources(select_id=newest["destination_id"])


    # Checks the amount, asks for confirmation, then deposits.
    def review(self):

        amount = round(self.amount_input.value(), 2)

        if amount <= 0:
            self.amount_field.set_error("*Missing requirement, enter an amount")
            return

        index = self.source_combo.currentIndex()
        source = self.sources[index]

        if not Feedback.confirm(
            self, "Confirm Deposit",
            f"Deposit {money(amount)} to your LocBank account?\n\n"
            f"From: {source['destination_type']} - "
            f"{source['destination_name']}\n"
            f"Account: {source['destination_account']}",
            "Deposit"
        ):
            return

        result = self.transactions.deposit(
            self.customer_id, source["destination_id"], amount,
            self.note_field.text()
        )

        if not result.success:
            self.amount_field.set_error("*" + result.message.rstrip("."))
            return

        self.receipt = result.receipt

        Feedback.show_success(
            self, f"{money(amount)} was added to your LocBank account.",
            "Deposit Successful"
        )
        self.accept()



# RECEIVER SEARCH DROP-DOWN
class ReceiverCompleter(QCompleter):

    # Lists "username - account number" while typing. Clicking an entry
    # puts only the account number in the text box.
    def pathFromIndex(self, index):
        return index.data(Qt.ItemDataRole.UserRole)



# TRANSFER
class TransferDialog(QDialog):

    # Online transfer to another LocBank account or to a connected account.
    def __init__(self, accounts, transactions, customer_id, balance,
                 parent=None):
        super().__init__(parent)

        self.accounts = accounts
        self.transactions = transactions
        self.customer_id = customer_id
        self.balance = balance

        # Receipt of the completed transfer (None until it succeeds).
        self.receipt = None

        # Name of the verified LocBank receiver (None until found).
        self.receiver_name = None

        self.setWindowTitle("LocBank")
        self.setFixedWidth(520)

        layout = QVBoxLayout()
        layout.setContentsMargins(30, 24, 30, 24)
        layout.setSpacing(2)

        add_dialog_heading(
            layout, "Transfer Money",
            f"Available balance: {money(balance)}"
        )

        # Choose the kind of transfer.
        mode_row = QHBoxLayout()
        mode_row.setSpacing(8)

        self.locbank_button = QPushButton("To LocBank Account")
        self.connected_button = QPushButton("To Connected Account")

        for button in (self.locbank_button, self.connected_button):
            button.setObjectName("Toggle")
            button.setCheckable(True)
            button.setFixedHeight(42)
            mode_row.addWidget(button)

        self.locbank_button.setChecked(True)
        layout.addLayout(mode_row)
        layout.addSpacing(10)

        self.modes = QStackedWidget()
        self.modes.addWidget(self.create_locbank_page())
        self.modes.addWidget(self.create_connected_page())
        layout.addWidget(self.modes)

        self.amount_field, self.amount_input = make_amount_field()
        layout.addWidget(self.amount_field)

        self.note_field = FormField(
            "Note (optional)", placeholder="e.g., Rent for December"
        )
        layout.addWidget(self.note_field)
        layout.addSpacing(8)

        buttons = QHBoxLayout()
        self.send_button = QPushButton("Review Transfer")
        self.send_button.setFixedHeight(46)
        cancel = QPushButton("Cancel")
        cancel.setObjectName("Secondary")
        cancel.setFixedHeight(46)
        buttons.addWidget(self.send_button, 2)
        buttons.addWidget(cancel, 1)
        layout.addLayout(buttons)

        self.setLayout(layout)

        self.locbank_button.clicked.connect(lambda: self.set_mode(0))
        self.connected_button.clicked.connect(lambda: self.set_mode(1))
        self.account_field.input.textChanged.connect(self.lookup_receiver)
        self.link_button.clicked.connect(self.link_account)
        self.send_button.clicked.connect(self.review)
        cancel.clicked.connect(self.reject)

        self.load_destinations()


    def create_locbank_page(self):
        page = QWidget()
        layout = QVBoxLayout()
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(2)

        self.account_field = FormField(
            "Receiver Account Number",
            placeholder="Search a username or enter the 12-digit account number"
        )
        self.setup_receiver_search()
        self.receiver_label = QLabel("")
        self.receiver_label.setMinimumHeight(40)
        self.receiver_label.setWordWrap(True)

        layout.addWidget(self.account_field)
        layout.addWidget(self.receiver_label)
        page.setLayout(layout)
        return page


    # Adds the filtering drop-down under the receiver account number box.
    def setup_receiver_search(self):

        model = QStandardItemModel(self)

        for row in self.transactions.get_receiver_choices(self.customer_id):
            item = QStandardItem(
                f"{row['username']}   •   {row['account_number']}"
            )
            item.setData(row["account_number"], Qt.ItemDataRole.UserRole)
            model.appendRow(item)

        completer = ReceiverCompleter(model, self)
        completer.setFilterMode(Qt.MatchFlag.MatchContains)
        completer.setCaseSensitivity(Qt.CaseSensitivity.CaseInsensitive)
        completer.setMaxVisibleItems(6)
        completer.popup().setStyleSheet(f"""
            QListView {{
                background: white; border: 1px solid {Theme.BORDER};
                border-radius: 8px; padding: 4px; font-size: 14px; outline: none;
            }}
            QListView::item {{ padding: 8px 10px; border-radius: 6px; }}
            QListView::item:selected, QListView::item:hover {{
                background: {Theme.LIGHT_BLUE}; color: {Theme.NAVY};
            }}
        """)

        self.account_field.input.setCompleter(completer)
        self.receiver_completer = completer


    def create_connected_page(self):
        page = QWidget()
        layout = QVBoxLayout()
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(2)

        self.destination_combo = QComboBox()
        self.destination_field = FormField("Send To", self.destination_combo)

        self.link_button = QPushButton("+ Link a new account")
        self.link_button.setObjectName("Link")

        link_row = QHBoxLayout()
        link_row.addStretch()
        link_row.addWidget(self.link_button)

        self.destination_field.add_below_input(link_row)
        layout.addWidget(self.destination_field)
        page.setLayout(layout)
        return page


    def set_mode(self, index):
        self.modes.setCurrentIndex(index)
        self.locbank_button.setChecked(index == 0)
        self.connected_button.setChecked(index == 1)


    # Fills the connected accounts list.
    def load_destinations(self, select_id=None):

        self.destinations = self.accounts.get_connected_accounts(self.customer_id)
        self.destination_combo.clear()

        for row in self.destinations:
            self.destination_combo.addItem(
                connected_label(row), row["destination_id"]
            )

        if select_id is not None:
            self.destination_combo.setCurrentIndex(
                max(self.destination_combo.findData(select_id), 0)
            )

        if not self.destinations:
            self.destination_combo.addItem("No connected accounts yet")


    # Shows the receiver's name as soon as a full account number is typed.
    def lookup_receiver(self, text):

        text = text.strip()
        self.receiver_name = None

        if len(text) < 12:
            self.receiver_label.setText("")
            self.receiver_label.setStyleSheet("")
            return

        name, error = self.transactions.find_receiver(self.customer_id, text)

        if error:
            self.receiver_label.setText("✗  " + error)
            self.receiver_label.setStyleSheet(
                f"color: {Theme.RED}; font-weight: bold;"
            )
            return

        self.receiver_name = name
        self.receiver_label.setText(f"✓  Account holder: {name}")
        self.receiver_label.setStyleSheet(
            f"background-color: #E6F6EE; color: {Theme.GREEN};"
            "border-radius: 8px; padding: 8px; font-weight: bold;"
        )


    def link_account(self):
        dialog = AddConnectedAccountDialog(
            self.accounts, self.customer_id, self
        )

        if dialog.exec() == QDialog.DialogCode.Accepted:
            newest = max(
                self.accounts.get_connected_accounts(self.customer_id),
                key=lambda row: row["destination_id"]
            )
            self.load_destinations(select_id=newest["destination_id"])


    # Checks the inputs, asks for confirmation, then sends the money.
    def review(self):

        amount = round(self.amount_input.value(), 2)
        to_locbank = self.modes.currentIndex() == 0

        # Receiver checks.
        if to_locbank:
            number = self.account_field.text()

            if number == "":
                self.account_field.set_error(
                    "*Missing requirement, enter the receiver account number"
                )
                return

            if self.receiver_name is None:
                self.account_field.set_error(
                    "*Enter a valid LocBank account number"
                )
                return

            target = f"{self.receiver_name}\nAccount No. {number}"
        else:
            if not self.destinations:
                self.destination_field.set_error(
                    "*Link a connected account first"
                )
                return

            row = self.destinations[self.destination_combo.currentIndex()]
            target = (
                f"{row['destination_name']} ({row['destination_type']})\n"
                f"{row['destination_account']}"
            )

        # Amount checks.
        if amount <= 0:
            self.amount_field.set_error("*Missing requirement, enter an amount")
            return

        if amount > self.balance:
            self.amount_field.set_error(
                f"*Insufficient balance. Available: {money(self.balance)}"
            )
            return

        if not Feedback.confirm(
            self, "Confirm Transfer",
            f"Send {money(amount)} to:\n\n{target}", "Send Money"
        ):
            return

        if to_locbank:
            result = self.transactions.transfer(
                self.customer_id, self.account_field.text(), amount,
                self.note_field.text()
            )
        else:
            result = self.transactions.transfer_to_connected(
                self.customer_id,
                self.destination_combo.currentData(), amount,
                self.note_field.text()
            )

        if not result.success:
            Feedback.show_error(self, result.message, "Transfer Failed")
            return

        self.receipt = result.receipt

        Feedback.show_success(
            self, f"{money(amount)} was sent successfully.",
            "Transfer Successful"
        )
        self.accept()



# CONNECTED ACCOUNT SUMMARY
class ConnectedAccountDialog(QDialog):

    # Shows the transactions and totals linked to one connected account.
    def __init__(self, transactions, customer_id, destination, parent=None):
        super().__init__(parent)

        self.transactions = transactions
        self.customer_id = customer_id

        activity = transactions.get_connected_account_activity(
            customer_id, destination["destination_id"]
        )
        self.rows = activity["rows"]

        self.setWindowTitle("LocBank")
        self.setMinimumSize(700, 620)

        layout = QVBoxLayout()
        layout.setContentsMargins(26, 22, 26, 22)
        layout.setSpacing(12)

        title = QLabel(destination["destination_name"])
        title.setStyleSheet(
            f"font-size: 24px; font-weight: bold; color: {Theme.NAVY};"
        )
        subtitle = QLabel(
            f"{destination['destination_type']}  •  "
            f"{destination['destination_account']}"
        )
        subtitle.setObjectName("Muted")
        layout.addWidget(title)
        layout.addWidget(subtitle)

        # Summary tiles.
        tiles = QHBoxLayout()
        tiles.setSpacing(12)

        for caption, value, color in (
            ("Deposited to LocBank", money(activity["deposited"]), Theme.GREEN),
            ("Sent from LocBank", money(activity["sent"]), Theme.RED),
            ("Transactions", str(activity["count"]), Theme.NAVY),
        ):
            card, card_layout = make_card(margins=(16, 12, 16, 12), spacing=2)
            caption_label = QLabel(caption)
            caption_label.setObjectName("Muted")
            value_label = QLabel(value)
            value_label.setStyleSheet(
                f"font-size: 19px; font-weight: bold; color: {color};"
            )
            card_layout.addWidget(caption_label)
            card_layout.addWidget(value_label)
            tiles.addWidget(card)

        layout.addLayout(tiles)

        last = QLabel(
            "Last activity: " + pretty_date(activity["last"])
            if activity["last"] else "No transactions with this account yet."
        )
        last.setObjectName("Muted")
        layout.addWidget(last)

        self.table = make_table(["Date", "Type", "Amount", "Reference"])
        self.table.setRowCount(len(self.rows))

        for number, row in enumerate(self.rows):
            incoming = row["direction"] == "in"
            kind = "Deposit" if incoming else "Transfer Out"

            self.table.setItem(number, 0, make_cell(row["transaction_date"]))
            self.table.setItem(number, 1, make_cell(kind))
            self.table.setItem(number, 2, make_cell(
                f"{'+' if incoming else '-'} {money(row['amount'])}",
                color=Theme.GREEN if incoming else Theme.RED,
                right=True, bold=True
            ))
            self.table.setItem(number, 3, make_cell(row["reference"] or ""))

        layout.addWidget(self.table, 1)

        hint = QLabel("Double-click a transaction to open its receipt.")
        hint.setObjectName("Muted")
        layout.addWidget(hint)

        close = QPushButton("Close")
        close.setFixedHeight(44)
        close.clicked.connect(self.accept)
        layout.addWidget(close)

        self.setLayout(layout)

        self.table.cellDoubleClicked.connect(self.open_receipt)


    def open_receipt(self, row, column):
        receipt = self.transactions.get_receipt(
            self.customer_id, self.rows[row]["transaction_id"]
        )

        if receipt is not None:
            ReceiptDialog(receipt, self).exec()



# EDIT PERSONAL INFORMATION (needs administrator approval)
class EditProfileDialog(QDialog):

    def __init__(self, accounts, requests, customer, parent=None):
        super().__init__(parent)

        self.accounts = accounts
        self.requests = requests
        self.customer_id = customer["customer_id"]

        self.setWindowTitle("LocBank")
        self.setFixedWidth(480)

        layout = QVBoxLayout()
        layout.setContentsMargins(30, 24, 30, 24)
        layout.setSpacing(2)

        add_dialog_heading(
            layout, "Edit Information",
            "Your changes are sent to the administrator for verification. "
            "Your information will update once they approve."
        )

        self.name_field = FormField("Full Name")
        self.contact_field = FormField("Contact Number")
        self.email_field = FormField("Email Address")
        self.address_field = FormField("Address")

        self.name_field.input.setText(customer["full_name"])
        self.contact_field.input.setText(customer["contact_number"])
        self.email_field.input.setText(customer["email"])
        self.address_field.input.setText(customer["address"])

        for field in (self.name_field, self.contact_field,
                      self.email_field, self.address_field):
            layout.addWidget(field)

        buttons = QHBoxLayout()
        submit = QPushButton("Submit for Approval")
        submit.setFixedHeight(46)
        cancel = QPushButton("Cancel")
        cancel.setObjectName("Secondary")
        cancel.setFixedHeight(46)
        buttons.addWidget(submit, 2)
        buttons.addWidget(cancel, 1)
        layout.addLayout(buttons)

        self.setLayout(layout)

        submit.clicked.connect(self.submit)
        cancel.clicked.connect(self.reject)


    def submit(self):

        values = (
            self.name_field.text(), self.contact_field.text(),
            self.email_field.text(), self.address_field.text()
        )

        # Checks the fields first so the errors appear under the boxes.
        errors = self.accounts.validate_profile(*values, self.customer_id)

        fields = {
            "name": self.name_field, "contact": self.contact_field,
            "email": self.email_field, "address": self.address_field,
        }

        first = True

        for key, field in fields.items():
            if key in errors:
                field.set_error(errors[key], focus=first)
                first = False

        if errors:
            return

        if not Feedback.confirm(
            self, "Submit Changes",
            "Send these changes to the administrator for approval?",
            "Submit"
        ):
            return

        result = self.requests.create_profile_update_request(
            self.customer_id, *values
        )

        if not result.success:
            Feedback.show_error(self, result.message, "Request Not Sent")
            return

        Feedback.show_success(self, result.message, "Request Sent")
        self.accept()



# CHANGE PASSWORD
class ChangePasswordDialog(QDialog):

    # Lets a signed-in customer choose a new password.
    def __init__(self, authentication, customer_id, parent=None):
        super().__init__(parent)

        self.authentication = authentication
        self.customer_id = customer_id

        self.setWindowTitle("LocBank")
        self.setMinimumWidth(460)

        layout = QVBoxLayout()
        layout.setContentsMargins(30, 24, 30, 24)
        layout.setSpacing(2)

        add_dialog_heading(
            layout, "Change Password",
            "Enter your current password, then choose a new one."
        )

        self.current_field = FormField(
            "Current Password", placeholder="Enter your current password",
            password=True
        )
        self.new_field = FormField(
            "New Password", placeholder="Enter a new password", password=True
        )
        self.confirm_field = FormField(
            "Confirm New Password", placeholder="Re-enter the new password",
            password=True
        )
        self.requirements = PasswordRequirements()

        layout.addWidget(self.current_field)
        layout.addWidget(self.new_field)
        layout.addWidget(self.confirm_field)
        layout.addWidget(self.requirements)
        layout.addSpacing(12)

        buttons = QHBoxLayout()
        save = QPushButton("Change Password")
        save.setFixedHeight(46)
        cancel = QPushButton("Cancel")
        cancel.setObjectName("Secondary")
        cancel.setFixedHeight(46)
        buttons.addWidget(save, 2)
        buttons.addWidget(cancel, 1)
        layout.addLayout(buttons)

        self.setLayout(layout)

        self.new_field.input.textChanged.connect(self.update_requirements)
        self.confirm_field.input.textChanged.connect(self.update_requirements)
        save.clicked.connect(self.save)
        cancel.clicked.connect(self.reject)


    def update_requirements(self):
        self.requirements.update_state(
            self.new_field.input.text(), self.confirm_field.input.text()
        )


    def save(self):

        current = self.current_field.input.text()
        new = self.new_field.input.text()
        confirm = self.confirm_field.input.text()

        if current == "":
            self.current_field.set_error(
                "*Missing requirement, enter your current password"
            )
            return

        if new == "":
            self.new_field.set_error("*Missing requirement, enter new password")
            return

        if check_password_strength(new) is not None:
            self.new_field.set_error("*Password does not meet all the requirements")
            return

        if confirm == "":
            self.confirm_field.set_error(
                "*Missing requirement, confirm your new password"
            )
            return

        if new != confirm:
            self.confirm_field.set_error("*Passwords do not match")
            return

        if not Feedback.confirm(
            self, "Change Password",
            "Do you want to change your password?", "Confirm"
        ):
            return

        result = self.authentication.change_customer_password(
            self.customer_id, current, new
        )

        if not result.success:
            field = self.current_field if result.data == "current" else self.new_field
            field.set_error(result.message)
            return

        Feedback.show_success(
            self, "Use your new password the next time you sign in.",
            "Password Changed"
        )
        self.accept()