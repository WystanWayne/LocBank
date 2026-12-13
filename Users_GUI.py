"""
Users_GUI.py
The customer dashboard: sidebar + the three pages (see Customer_Pages.py).
"""
from PyQt6.QtWidgets import (
    QWidget, QLabel, QPushButton, QVBoxLayout, QHBoxLayout, QFrame,
    QStackedWidget
)
from PyQt6.QtCore import Qt, pyqtSignal, QTimer

import Theme
import Feedback
from Requests import REACTIVATION, PROFILE_UPDATE, APPROVED
from Widgets import AvatarLabel, make_logo_label
from Customer_Pages import (
    CustomerContext, OverviewPage, TransactionsPage, AccountPage
)


class CustomerDashboard(QWidget):

    # Signal used to return to the login screen.
    logout_requested = pyqtSignal()

    # Initializes the customer dashboard window.
    def __init__(self, customer_id, customer_name, database):
        super().__init__()

        self.customer_name = customer_name
        self.context = CustomerContext(customer_id, database)

        self.setObjectName("CustomerRoot")
        self.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        self.setWindowTitle("LocBank")
        self.resize(1260, 820)
        self.setMinimumSize(1120, 740)
        self.setStyleSheet(f"""
            QWidget#CustomerRoot {{ background-color: {Theme.PALE_BLUE}; }}

            QFrame#Sidebar {{ background-color: {Theme.NAVY}; }}
            QFrame#Sidebar QLabel {{ color: white; }}

            QFrame#LogoChip {{
                background-color: white;
                border-radius: 12px;
            }}

            QPushButton#NavButton {{
                background-color: transparent;
                color: #CFE0F3;
                text-align: left;
                padding: 13px 18px;
                border-radius: 10px;
                font-size: 15px;
            }}

            QPushButton#NavButton:hover {{ background-color: #0D3470; }}

            QPushButton#NavButton:checked {{
                background-color: white;
                color: {Theme.NAVY};
            }}

            QPushButton#LogoutButton {{
                background-color: transparent;
                color: white;
                border: 1px solid #4F78AD;
            }}

            QPushButton#LogoutButton:hover {{
                background-color: {Theme.RED};
                border: 1px solid {Theme.RED};
            }}
        """)

        self.database = database
        self.allow_close = False
        self.last_status = None
        self.refreshing = False

        self.create_dashboard()
        self.refresh_dashboard()

        # Reloads the screen when another running window (for example the
        # administrator) changes this customer's data.
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.check_for_changes)
        self.timer.start(2000)

        # Shows answers to earlier requests once the window is open.
        first_check = QTimer(self)
        first_check.setSingleShot(True)
        first_check.timeout.connect(self.show_request_updates)
        first_check.start(400)

    def create_dashboard(self):

        root = QHBoxLayout()
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        root.addWidget(self.create_sidebar())

        self.overview_page = OverviewPage(self.context)
        self.transactions_page = TransactionsPage(self.context)
        self.account_page = AccountPage(self.context)

        self.pages = QStackedWidget()
        self.pages.addWidget(self.overview_page)
        self.pages.addWidget(self.transactions_page)
        self.pages.addWidget(self.account_page)
        root.addWidget(self.pages, 1)

        self.setLayout(root)

        # Any change on a page refreshes every page.
        for page in (self.overview_page, self.account_page):
            page.changed.connect(self.refresh_dashboard)

        self.overview_page.show_transactions.connect(lambda: self.switch_page(1))

        self.switch_page(0)

    def create_sidebar(self):

        sidebar = QFrame()
        sidebar.setObjectName("Sidebar")
        sidebar.setFixedWidth(240)

        layout = QVBoxLayout()
        layout.setContentsMargins(16, 22, 16, 20)
        layout.setSpacing(6)

        chip = QFrame()
        chip.setObjectName("LogoChip")
        chip_layout = QVBoxLayout()
        chip_layout.setContentsMargins(8, 8, 8, 8)
        chip_layout.addWidget(make_logo_label(170))
        chip.setLayout(chip_layout)
        layout.addWidget(chip)
        layout.addSpacing(22)

        self.nav_buttons = []

        for index, text in enumerate(["Overview", "Transactions", "My Account"]):
            button = QPushButton(text)
            button.setObjectName("NavButton")
            button.setCheckable(True)
            button.setCursor(Qt.CursorShape.PointingHandCursor)
            button.clicked.connect(lambda _, page=index: self.switch_page(page))
            self.nav_buttons.append(button)
            layout.addWidget(button)

        layout.addStretch()

        user_row = QHBoxLayout()
        user_row.setSpacing(10)
        self.sidebar_avatar = AvatarLabel(44)
        names = QVBoxLayout()
        names.setSpacing(0)
        self.user_label = QLabel(self.customer_name)
        self.user_label.setStyleSheet("font-weight: bold;")
        self.user_label.setWordWrap(True)
        role = QLabel("Customer")
        role.setStyleSheet("color: #9DB8D6; font-size: 12px;")
        names.addWidget(self.user_label)
        names.addWidget(role)
        user_row.addWidget(self.sidebar_avatar)
        user_row.addLayout(names, 1)
        layout.addLayout(user_row)
        layout.addSpacing(8)

        self.logout_button = QPushButton("Logout")
        self.logout_button.setObjectName("LogoutButton")
        self.logout_button.clicked.connect(self.logout)
        layout.addWidget(self.logout_button)

        sidebar.setLayout(layout)
        return sidebar

    # Shows one page and highlights its navigation button.
    def switch_page(self, index):
        self.pages.setCurrentIndex(index)

        for number, button in enumerate(self.nav_buttons):
            button.setChecked(number == index)

    # Reloads every page and the sidebar.
    def refresh_dashboard(self):
        customer = self.context.accounts.get_customer(self.context.customer_id)

        if customer is None:
            return

        self.customer_name = customer["full_name"]

        self.user_label.setText(self.customer_name)
        self.sidebar_avatar.set_photo(
            self.context.accounts.get_profile_photo(self.context.customer_id)
        )

        if self.last_status is None:
            account = self.context.accounts.get_account(self.context.customer_id)
            self.last_status = account["status"] if account else None

        self.overview_page.refresh(self.customer_name)
        self.transactions_page.refresh()
        self.account_page.refresh()

    # Called every 2 seconds. Reloads only when the data really changed.
    def check_for_changes(self):
        if self.refreshing:
            return

        self.refreshing = True

        try:
            if self.database.changed_by_others():
                self.refresh_dashboard()
                self.announce_status_change()
                self.show_request_updates()
        finally:
            self.refreshing = False

    # Tells the customer when the administrator changed the account status.
    def announce_status_change(self):
        account = self.context.accounts.get_account(self.context.customer_id)
        status = account["status"] if account else None

        if self.last_status and status and status != self.last_status:
            if status == "Inactive":
                Feedback.show_error(
                    self, "The administrator deactivated your account. "
                    "You cannot deposit or transfer until it is reactivated.",
                    "Account Deactivated"
                )
            else:
                Feedback.show_success(
                    self, "Your account has been reactivated. You can use "
                    "all features again.", "Account Reactivated"
                )

        self.last_status = status

    # Tells the customer how the administrator answered earlier requests.
    def show_request_updates(self):
        requests = self.context.requests
        answered = requests.get_unseen_resolutions(self.context.customer_id)

        for request in answered:
            approved = request["status"] == APPROVED

            if request["request_type"] == PROFILE_UPDATE:
                if approved:
                    Feedback.show_success(
                        self, "The administrator approved your information "
                        "update. Your profile now shows the new details.",
                        "Update Approved"
                    )
                else:
                    Feedback.show_info(
                        self, "The administrator declined your information "
                        "update. Your details were not changed.",
                        "Update Declined"
                    )
            elif request["request_type"] == REACTIVATION and approved:
                Feedback.show_success(
                    self, "Your account has been reactivated. Welcome back!",
                    "Account Reactivated"
                )

        requests.mark_notified([r["request_id"] for r in answered])

        if answered:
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
