"""
Registration_GUI.py
The Create an Account window and the Data Privacy Notice dialog.
"""
from PyQt6.QtWidgets import (
    QDialog, QWidget, QLabel, QPushButton, QCheckBox, QTextEdit, QFrame,
    QVBoxLayout, QHBoxLayout, QGridLayout
)
from PyQt6.QtCore import Qt, pyqtSignal

import Theme
import Feedback
from Account_management import AccountManagement
from Validation import (
    check_password_strength, is_valid_email, is_valid_contact
)
from Widgets import (
    GradientBackground, FormField, PasswordRequirements, make_logo_label
)

PRIVACY_NOTICE = """
LOCBANK
DATA PRIVACY NOTICE AND TERMS OF USE

1. COLLECTION OF PERSONAL INFORMATION

LocBank collects personal information provided
during account registration, including your full
name, contact number, email address, residential
address, username, and password.

2. PURPOSE OF DATA COLLECTION

Your personal information is collected and used
for the following purposes:
- Creating and managing your account.
- Verifying your identity and login credentials.
- Maintaining your account information.
- Recording deposits and transfers.
- Providing account balance and transaction
  history information.
- Communicating important account updates.

3. DATA STORAGE AND PROTECTION

Your information is stored in the LocBank
database. Reasonable measures are taken to
prevent unauthorized access, alteration,
disclosure, or misuse of personal information.

Access to stored information should be limited
to authorized individuals.

4. CONFIDENTIALITY OF INFORMATION

Your personal information will be treated as
confidential. It will not be shared with
unauthorized individuals without your consent,
unless disclosure is required by applicable law.

5. ACCOUNT SECURITY

You are responsible for maintaining the
confidentiality of your username and password.

Do not share your login credentials with others.
Notify the appropriate administrator if you
suspect unauthorized access to your account.

6. PASSWORD REQUIREMENTS

Your password must contain at least:
- 8 characters
- One uppercase letter
- One lowercase letter
- One number
- One special character

7. DATA ACCURACY AND UPDATES

You are responsible for providing accurate
and updated personal information.

Changes to your personal information are
reviewed and confirmed by the administrator
before they take effect.

8. DATA RETENTION

Personal information will be retained for as
long as necessary to maintain your account
records and transaction history, or as required
by applicable policies and laws.

9. CUSTOMER PRIVACY RIGHTS

You may request access to your personal
information and request corrections to
inaccurate information.

You may also raise concerns regarding how
your personal information is collected,
stored, or used.

10. ACCOUNT TERMS

By creating an account, you agree to provide
accurate information, maintain the security
of your login credentials, and use the
available account services responsibly.

11. ACCEPTANCE

By checking the agreement box and selecting
"Accept and Continue", you confirm that you
have read, understood, and agreed to this
Data Privacy Notice and Terms of Use.
"""


# TERMS AND CONDITIONS
class TermsAndConditions(QDialog):

    # Initializes the Terms and Conditions dialog.
    def __init__(self, parent=None):
        super().__init__(parent)

        self.setWindowTitle("LocBank")
        self.setMinimumSize(580, 600)
        self.create_layout()

    def create_layout(self):

        layout = QVBoxLayout()
        layout.setContentsMargins(24, 20, 24, 20)
        layout.setSpacing(12)

        title = QLabel("Data Privacy Notice and Terms of Use")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title.setStyleSheet(
            f"font-size: 19px; font-weight: bold; color: {Theme.NAVY};"
        )
        layout.addWidget(title)

        self.terms_text = QTextEdit()
        self.terms_text.setReadOnly(True)
        self.terms_text.setPlainText(PRIVACY_NOTICE)
        layout.addWidget(self.terms_text)

        self.agree_checkbox = QCheckBox(
            "I have read and agree to the Data Privacy Notice and Terms of Use."
        )
        layout.addWidget(self.agree_checkbox)

        buttons = QHBoxLayout()

        self.accept_button = QPushButton("Accept and Continue")
        self.accept_button.setEnabled(False)

        self.cancel_button = QPushButton("Cancel")
        self.cancel_button.setObjectName("Secondary")

        buttons.addWidget(self.accept_button)
        buttons.addWidget(self.cancel_button)
        layout.addLayout(buttons)

        self.setLayout(layout)

        self.agree_checkbox.stateChanged.connect(
            lambda state: self.accept_button.setEnabled(bool(state))
        )
        self.accept_button.clicked.connect(self.accept)
        self.cancel_button.clicked.connect(self.reject)


# CUSTOMER REGISTRATION
class RegistrationWindow(GradientBackground):

    # Signals used to communicate with other windows.
    back_to_login = pyqtSignal()
    registration_completed = pyqtSignal(int)      # the new customer ID

    # Initializes the registration window.
    def __init__(self, database):
        super().__init__()

        self.accounts = AccountManagement(database)

        self.setWindowTitle("LocBank")
        self.setFixedSize(1040, 700)
        self.setStyleSheet(f"""
            QFrame#RegisterCard {{
                background-color: white;
                border-radius: 22px;
            }}

            QFrame#BrandPanel {{
                border-top-left-radius: 22px;
                border-bottom-left-radius: 22px;
                background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                    stop:0 {Theme.NAVY}, stop:1 {Theme.BLUE});
            }}

            QFrame#LogoChip {{
                background-color: white;
                border-radius: 16px;
            }}

            QLabel#BrandText {{
                color: white;
                font-size: 14px;
            }}
        """)

        self.create_layout()

    # Creates the card: brand panel on the left, form on the right.
    def create_layout(self):

        card = QFrame()
        card.setObjectName("RegisterCard")

        card_layout = QHBoxLayout()
        card_layout.setContentsMargins(0, 0, 0, 0)
        card_layout.setSpacing(0)
        card_layout.addWidget(self.create_brand_panel())
        card_layout.addWidget(self.create_form_panel(), 1)
        card.setLayout(card_layout)

        root = QVBoxLayout()
        root.setContentsMargins(36, 30, 36, 30)
        root.addWidget(card)
        self.setLayout(root)

    def create_brand_panel(self):

        panel = QFrame()
        panel.setObjectName("BrandPanel")
        panel.setFixedWidth(290)

        layout = QVBoxLayout()
        layout.setContentsMargins(26, 36, 26, 30)
        layout.setSpacing(10)

        chip = QFrame()
        chip.setObjectName("LogoChip")
        chip_layout = QVBoxLayout()
        chip_layout.setContentsMargins(12, 12, 12, 12)
        chip_layout.addWidget(make_logo_label(200))
        chip.setLayout(chip_layout)
        layout.addWidget(chip)

        layout.addSpacing(22)

        headline = QLabel("Join LocBank today")
        headline.setStyleSheet("color: white; font-size: 22px; font-weight: bold;")
        layout.addWidget(headline)

        for text in (
            "Send money to any LocBank account in seconds.",
            "Connect your bank, GCash, PayPal, or card.",
            "Earn monthly interest on your savings.",
            "Track every transaction with downloadable receipts.",
        ):
            line = QLabel("✓  " + text)
            line.setObjectName("BrandText")
            line.setWordWrap(True)
            layout.addWidget(line)

        layout.addStretch()

        tagline = QLabel("Banking Made Easy, Anytime, Anywhere")
        tagline.setStyleSheet("color: #B9D2F5; font-size: 12px;")
        tagline.setWordWrap(True)
        layout.addWidget(tagline)

        panel.setLayout(layout)
        return panel

    def create_form_panel(self):

        panel = QWidget()

        layout = QVBoxLayout()
        layout.setContentsMargins(36, 26, 36, 24)
        layout.setSpacing(2)

        title = QLabel("Create Your Account")
        title.setStyleSheet(
            f"font-size: 27px; font-weight: bold; color: {Theme.NAVY};"
        )
        subtitle = QLabel("Enter your information to register with LocBank.")
        subtitle.setStyleSheet(f"color: {Theme.MUTED};")

        layout.addWidget(title)
        layout.addWidget(subtitle)
        layout.addSpacing(12)

        self.full_name_field = FormField("Full Name", placeholder="Enter your full name")
        self.username_field = FormField("Username", placeholder="Create a username")
        self.contact_field = FormField("Contact Number", placeholder="e.g., 09171234567")
        self.email_field = FormField("Email Address", placeholder="you@example.com")
        self.address_field = FormField("Address", placeholder="Enter your address")
        self.password_field = FormField(
            "Password", placeholder="Create a password", password=True
        )
        self.confirm_field = FormField(
            "Confirm Password", placeholder="Confirm your password", password=True
        )

        grid = QGridLayout()
        grid.setHorizontalSpacing(16)
        grid.setVerticalSpacing(4)

        grid.addWidget(self.full_name_field, 0, 0)
        grid.addWidget(self.username_field, 0, 1)
        grid.addWidget(self.contact_field, 1, 0)
        grid.addWidget(self.email_field, 1, 1)
        grid.addWidget(self.address_field, 2, 0, 1, 2)
        grid.addWidget(self.password_field, 3, 0)
        grid.addWidget(self.confirm_field, 3, 1)

        layout.addLayout(grid)

        self.requirements = PasswordRequirements()
        layout.addWidget(self.requirements)
        layout.addStretch()

        buttons = QHBoxLayout()
        buttons.setSpacing(12)

        self.register_button = QPushButton("CREATE ACCOUNT")
        self.register_button.setFixedHeight(48)
        self.register_button.setCursor(Qt.CursorShape.PointingHandCursor)

        self.back_button = QPushButton("Back to Login")
        self.back_button.setObjectName("Secondary")
        self.back_button.setFixedHeight(48)
        self.back_button.setCursor(Qt.CursorShape.PointingHandCursor)

        buttons.addWidget(self.register_button, 3)
        buttons.addWidget(self.back_button, 2)
        layout.addLayout(buttons)

        panel.setLayout(layout)

        self.password_field.input.textChanged.connect(self.update_requirements)
        self.confirm_field.input.textChanged.connect(self.update_requirements)
        self.register_button.clicked.connect(self.register_customer)
        self.back_button.clicked.connect(self.back_to_login.emit)

        return panel

    def update_requirements(self):
        self.requirements.update_state(
            self.password_field.input.text(), self.confirm_field.input.text()
        )

    # Checks every field. Problems appear in red under each box.
    # Returns True when everything is valid.
    def validate_registration(self):

        values = {
            "name": self.full_name_field.text(),
            "username": self.username_field.text(),
            "contact": self.contact_field.text(),
            "email": self.email_field.text(),
            "address": self.address_field.text(),
        }
        password = self.password_field.input.text()
        confirm = self.confirm_field.input.text()

        fields = {
            "name": self.full_name_field,
            "username": self.username_field,
            "contact": self.contact_field,
            "email": self.email_field,
            "address": self.address_field,
        }
        captions = {
            "name": "full name", "username": "username",
            "contact": "contact number", "email": "email address",
            "address": "address",
        }

        errors = {}

        for key, value in values.items():
            if value == "":
                errors[key] = f"*Missing requirement, enter {captions[key]}"

        if "username" not in errors and (
            len(values["username"]) < 4 or " " in values["username"]
        ):
            errors["username"] = (
                "*Username needs at least 4 characters and no spaces"
            )

        if "email" not in errors and not is_valid_email(values["email"]):
            errors["email"] = "*Enter a valid email address"

        if "contact" not in errors and not is_valid_contact(values["contact"]):
            errors["contact"] = "*Enter a valid contact number (7-15 digits)"

        # Already-registered details.
        conflicts = self.accounts.find_conflicts(
            username=values["username"] if "username" not in errors else None,
            email=values["email"] if "email" not in errors else None,
            contact=values["contact"] if "contact" not in errors else None,
        )
        errors.update({k: v for k, v in conflicts.items() if k not in errors})

        # Shows the errors, focusing on the first one from the top.
        first = True

        for key in ("name", "username", "contact", "email", "address"):
            if key in errors:
                fields[key].set_error(errors[key], focus=first)
                first = False
            else:
                fields[key].clear_error()

        password_error = None

        if password == "":
            password_error = "*Missing requirement, enter password"
        elif check_password_strength(password) is not None:
            password_error = "*Password does not meet all the requirements"

        if password_error:
            self.password_field.set_error(password_error, focus=first)
            first = False

        confirm_error = None

        if confirm == "":
            confirm_error = "*Missing requirement, confirm your password"
        elif password != confirm and password_error is None:
            confirm_error = "*Passwords do not match"

        if confirm_error:
            self.confirm_field.set_error(confirm_error, focus=first)

        return not errors and password_error is None and confirm_error is None

    # Validates, asks for agreement and confirmation, then creates the account.
    def register_customer(self):

        if not self.validate_registration():
            return

        if TermsAndConditions(self).exec() != QDialog.DialogCode.Accepted:
            return

        if not Feedback.confirm(
            self, "Create Account",
            "Create your LocBank account with the information you entered?",
            "Confirm"
        ):
            return

        full_name = self.full_name_field.text()

        result = self.accounts.register_customer(
            full_name, self.contact_field.text(), self.email_field.text(),
            self.address_field.text(), self.username_field.text(),
            self.password_field.input.text()
        )

        if not result.success:
            Feedback.show_error(self, result.message, "Registration Failed")
            return

        account = self.accounts.get_account(result.data)

        Feedback.show_success(
            self,
            f"Welcome to LocBank, {full_name.split()[0]}!\n\n"
            f"Your account number is {account['account_number']}.\n"
            "You will now be taken to your dashboard.",
            "Account Created"
        )

        self.clear_form()

        # Main signs the new customer in and opens the dashboard.
        self.registration_completed.emit(result.data)

    # Clears all registration fields.
    def clear_form(self):

        for field in (self.full_name_field, self.username_field,
                      self.contact_field, self.email_field,
                      self.address_field, self.password_field,
                      self.confirm_field):
            field.clear()

        self.password_field.input.hide_password()
        self.confirm_field.input.hide_password()
        self.update_requirements()
