import json

from PyQt6.QtWidgets import (
    QDialog, QWidget, QLabel, QPushButton, QVBoxLayout, QHBoxLayout,
    QGridLayout, QTabWidget, QDoubleSpinBox
)
from PyQt6.QtCore import Qt, pyqtSignal

import Theme
import Feedback
from Requests import REACTIVATION, PROFILE_UPDATE
from Validation import money, pretty_date
from Widgets import (
    FormField, AvatarLabel, StatusBadge, make_card, make_table, make_cell
)



# Creates a label that the administrator can select and copy.
def value_label(text, bold=True):
    label = QLabel(str(text))
    label.setWordWrap(True)
    label.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)

    if bold:
        label.setStyleSheet("font-weight: bold;")

    return label


# Builds a "caption: value" grid inside a card layout.
def add_detail_rows(layout, rows):
    grid = QGridLayout()
    grid.setHorizontalSpacing(18)
    grid.setVerticalSpacing(9)

    for number, (caption, value) in enumerate(rows):
        caption_label = QLabel(caption)
        caption_label.setObjectName("Muted")
        caption_label.setAlignment(
            Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop
        )

        grid.addWidget(caption_label, number, 0)
        grid.addWidget(value_label(value), number, 1)

    grid.setColumnStretch(1, 1)
    layout.addLayout(grid)



# CUSTOMER DETAILS (opened by double-clicking a row)
class CustomerDetailsDialog(QDialog):

    # Shows all the information about one customer.
    # The password is never shown.
    def __init__(self, details, photo_path, transaction_count, parent=None):
        super().__init__(parent)

        self.setWindowTitle("LocBank")
        self.setFixedWidth(760)

        layout = QVBoxLayout()
        layout.setContentsMargins(26, 22, 26, 22)
        layout.setSpacing(14)

        # Header: photo, name, username, status.
        header = QHBoxLayout()
        header.setSpacing(16)

        avatar = AvatarLabel(84)
        avatar.set_photo(photo_path)
        header.addWidget(avatar)

        names = QVBoxLayout()
        names.setSpacing(3)

        name = QLabel(details["full_name"])
        name.setStyleSheet(
            f"font-size: 24px; font-weight: bold; color: {Theme.NAVY};"
        )
        username = QLabel(f"@{details['username']}")
        username.setObjectName("Muted")

        names.addStretch()
        names.addWidget(name)
        names.addWidget(username)
        names.addStretch()

        header.addLayout(names)
        header.addStretch()

        if details["status"]:
            header.addWidget(
                StatusBadge(details["status"]),
                alignment=Qt.AlignmentFlag.AlignTop
            )

        layout.addLayout(header)

        # Two cards side by side.
        columns = QHBoxLayout()
        columns.setSpacing(14)

        personal, personal_layout = make_card("Personal Information")
        add_detail_rows(personal_layout, [
            ("Full Name", details["full_name"]),
            ("Username", details["username"]),
            ("Contact Number", details["contact_number"]),
            ("Email Address", details["email"]),
            ("Address", details["address"]),
            ("Registered On", pretty_date(details["created_at"])),
        ])
        personal_layout.addStretch()

        account, account_layout = make_card("Account Information")

        has_account = details["account_number"] is not None
        add_detail_rows(account_layout, [
            ("Account Number", details["account_number"] or "-"),
            ("Account Type", details["type_name"] or "-"),
            ("Balance", money(details["balance"]) if has_account else "-"),
            ("Monthly Interest",
             f"{details['interest_rate'] * 100:.2f}%" if has_account else "-"),
            ("Status", details["status"] or "-"),
            ("Transactions", transaction_count),
        ])
        account_layout.addStretch()

        columns.addWidget(personal, 1)
        columns.addWidget(account, 1)
        layout.addLayout(columns)

        close = QPushButton("Close")
        close.setFixedHeight(44)
        close.clicked.connect(self.accept)
        layout.addWidget(close)

        self.setLayout(layout)



# MONTHLY INTEREST RATE
class InterestRateDialog(QDialog):

    def __init__(self, current_percent, parent=None):
        super().__init__(parent)

        self.setWindowTitle("LocBank")
        self.setFixedWidth(400)

        layout = QVBoxLayout()
        layout.setContentsMargins(28, 22, 28, 22)
        layout.setSpacing(8)

        title = QLabel("Savings Interest Rate")
        title.setObjectName("CardTitle")
        title.setStyleSheet("font-size: 20px;")

        note = QLabel(
            "This rate is credited every month to Savings accounts. "
            "Monthly interest = balance x monthly rate."
        )
        note.setWordWrap(True)
        note.setObjectName("Muted")

        self.rate_input = QDoubleSpinBox()
        self.rate_input.setDecimals(2)
        self.rate_input.setRange(0.0, 100.0)
        self.rate_input.setSingleStep(0.05)
        self.rate_input.setSuffix(" % per month")
        self.rate_input.setValue(current_percent)
        self.rate_input.setMinimumHeight(42)
        self.rate_input.setButtonSymbols(QDoubleSpinBox.ButtonSymbols.NoButtons)

        layout.addWidget(title)
        layout.addWidget(note)
        layout.addSpacing(6)
        layout.addWidget(self.rate_input)
        layout.addSpacing(6)

        buttons = QHBoxLayout()
        save = QPushButton("Save Rate")
        cancel = QPushButton("Cancel")
        cancel.setObjectName("Secondary")
        buttons.addWidget(save)
        buttons.addWidget(cancel)
        layout.addLayout(buttons)

        self.setLayout(layout)

        save.clicked.connect(self.accept)
        cancel.clicked.connect(self.reject)


    def percent(self):
        return self.rate_input.value()



# REQUESTS INBOX
class RequestTab(QWidget):

    changed = pyqtSignal()

    # One tab listing the pending requests of one type.
    def __init__(self, requests, request_type, parent=None):
        super().__init__(parent)

        self.requests = requests
        self.request_type = request_type
        self.rows = []

        is_update = request_type == PROFILE_UPDATE

        layout = QVBoxLayout()
        layout.setContentsMargins(0, 14, 0, 0)
        layout.setSpacing(10)

        self.table = make_table(
            ["Requested", "Customer", "Username", "Account No."]
        )
        self.table.setMinimumHeight(120)
        layout.addWidget(self.table, 1)

        self.empty_label = QLabel("No pending requests.")
        self.empty_label.setObjectName("Muted")
        self.empty_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self.empty_label)

        # Side-by-side comparison, only for information changes.
        self.compare_table = None

        if is_update:
            caption = QLabel("Requested changes")
            caption.setObjectName("CardTitle")
            layout.addWidget(caption)

            self.compare_table = make_table(
                ["Information", "Current", "Requested"]
            )
            self.compare_table.setMinimumHeight(205)
            layout.addWidget(self.compare_table)

        buttons = QHBoxLayout()

        self.approve_button = QPushButton(
            "Approve Update" if is_update else "Approve Reactivation"
        )
        self.approve_button.setObjectName("Success")

        self.decline_button = QPushButton("Decline")
        self.decline_button.setObjectName("Danger")

        buttons.addStretch()
        buttons.addWidget(self.decline_button)
        buttons.addWidget(self.approve_button)
        layout.addLayout(buttons)

        self.setLayout(layout)

        self.table.itemSelectionChanged.connect(self.update_selection)
        self.approve_button.clicked.connect(self.approve)
        self.decline_button.clicked.connect(self.decline)

        self.refresh()


    def refresh(self):

        self.rows = self.requests.get_pending(self.request_type)
        self.table.setRowCount(len(self.rows))

        for number, row in enumerate(self.rows):
            for column, text in enumerate([
                pretty_date(row["created_at"]), row["full_name"],
                row["username"], row["account_number"] or "-"
            ]):
                self.table.setItem(number, column, make_cell(text))

        self.empty_label.setVisible(len(self.rows) == 0)

        if self.rows:
            self.table.selectRow(0)

        self.update_selection()


    def selected_row(self):
        index = self.table.currentRow()
        return self.rows[index] if 0 <= index < len(self.rows) else None


    def update_selection(self):

        row = self.selected_row()

        self.approve_button.setEnabled(row is not None)
        self.decline_button.setEnabled(row is not None)

        if self.compare_table is None:
            return

        self.compare_table.setRowCount(0)

        if row is None:
            return

        new = json.loads(row["details"])

        fields = [
            ("Full Name", row["full_name"], new["full_name"]),
            ("Contact Number", row["contact_number"], new["contact"]),
            ("Email Address", row["email"], new["email"]),
            ("Address", row["address"], new["address"]),
        ]

        self.compare_table.setRowCount(len(fields))

        for number, (name, current, requested) in enumerate(fields):
            changed = current != requested

            self.compare_table.setItem(number, 0, make_cell(name))
            self.compare_table.setItem(number, 1, make_cell(current))
            self.compare_table.setItem(number, 2, make_cell(
                requested, color=Theme.BLUE if changed else None,
                bold=changed
            ))


    def approve(self):
        row = self.selected_row()

        if row is None:
            return

        what = (
            "apply these information changes" if self.compare_table
            else "reactivate this account"
        )

        if not Feedback.confirm(
            self, "Approve Request",
            f"Do you want to {what} for {row['full_name']}?", "Approve"
        ):
            return

        result = self.requests.approve(row["request_id"])

        if result.success:
            Feedback.show_success(self, result.message, "Request Approved")
        else:
            Feedback.show_error(self, result.message, "Could Not Approve")

        self.refresh()
        self.changed.emit()


    def decline(self):
        row = self.selected_row()

        if row is None:
            return

        if not Feedback.confirm(
            self, "Decline Request",
            f"Do you want to decline the request of {row['full_name']}?",
            "Decline", danger=True
        ):
            return

        result = self.requests.reject(row["request_id"])

        if result.success:
            Feedback.show_success(self, result.message, "Request Declined")
        else:
            Feedback.show_error(self, result.message)

        self.refresh()
        self.changed.emit()



class RequestsDialog(QDialog):

    # Inbox of requests sent by customers.
    changed = pyqtSignal()

    def __init__(self, requests, parent=None):
        super().__init__(parent)

        self.requests = requests

        self.setWindowTitle("LocBank")
        self.setMinimumSize(900, 700)
        self.resize(920, 760)

        layout = QVBoxLayout()
        layout.setContentsMargins(26, 22, 26, 22)
        layout.setSpacing(10)

        title = QLabel("Notifications and Requests")
        title.setObjectName("PageTitle")
        layout.addWidget(title)

        subtitle = QLabel(
            "Review account reactivation requests and customer information "
            "changes."
        )
        subtitle.setObjectName("Muted")
        layout.addWidget(subtitle)

        self.tabs = QTabWidget()
        self.reactivation_tab = RequestTab(requests, REACTIVATION)
        self.update_tab = RequestTab(requests, PROFILE_UPDATE)

        self.tabs.addTab(self.reactivation_tab, "")
        self.tabs.addTab(self.update_tab, "")
        layout.addWidget(self.tabs, 1)

        close = QPushButton("Close")
        close.setObjectName("Secondary")
        close.clicked.connect(self.accept)
        layout.addWidget(close)

        self.setLayout(layout)

        for tab in (self.reactivation_tab, self.update_tab):
            tab.changed.connect(self.on_changed)

        self.update_titles()

        # Opens on the tab that has something waiting.
        if not self.reactivation_tab.rows and self.update_tab.rows:
            self.tabs.setCurrentIndex(1)


    def update_titles(self):
        self.tabs.setTabText(
            0, f"Reactivation Requests ({len(self.reactivation_tab.rows)})"
        )
        self.tabs.setTabText(
            1, f"Information Changes ({len(self.update_tab.rows)})"
        )


    def on_changed(self):
        self.update_titles()
        self.changed.emit()