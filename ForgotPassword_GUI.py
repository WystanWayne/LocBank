from PyQt6.QtWidgets import (
    QDialog, QLabel, QPushButton, QVBoxLayout, QHBoxLayout, QStackedWidget,
    QWidget
)
from PyQt6.QtCore import Qt

import Theme
import Feedback
from Validation import check_password_strength
from Widgets import FormField, PasswordRequirements, make_logo_label



class ForgotPasswordDialog(QDialog):

    # Two steps: (1) confirm the account, (2) choose a new password.
    def __init__(self, authentication, parent=None):
        super().__init__(parent)

        self.authentication = authentication

        # Set after step 1 succeeds.
        self.verified_user_id = None

        self.setWindowTitle("LocBank")
        self.setMinimumSize(480, 600)

        self.create_layout()

    def create_layout(self):

        layout = QVBoxLayout()
        layout.setContentsMargins(36, 24, 36, 24)
        layout.setSpacing(4)

        layout.addWidget(make_logo_label(150))

        title = QLabel("Forgot Password")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title.setStyleSheet(
            f"font-size: 24px; font-weight: bold; color: {Theme.NAVY};"
        )
        layout.addWidget(title)

        self.step_label = QLabel()
        self.step_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.step_label.setWordWrap(True)
        self.step_label.setObjectName("Muted")
        layout.addWidget(self.step_label)
        layout.addSpacing(10)

        self.steps = QStackedWidget()
        self.steps.addWidget(self.create_verify_step())
        self.steps.addWidget(self.create_password_step())
        layout.addWidget(self.steps)

        self.setLayout(layout)
        self.show_step(0)


    # STEP 1 - confirm the account
    def create_verify_step(self):

        page = QWidget()
        layout = QVBoxLayout()
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(2)

        self.account_field = FormField(
            "Account (Username / Email / Contact Number)",
            placeholder="Enter your username, email, or contact number"
        )
        self.email_field = FormField(
            "Registered Email Address", placeholder="you@example.com"
        )
        self.contact_field = FormField(
            "Registered Contact Number", placeholder="e.g., 09171234567"
        )

        layout.addWidget(self.account_field)
        layout.addWidget(self.email_field)
        layout.addWidget(self.contact_field)
        layout.addStretch()

        self.continue_button = QPushButton("Continue")
        self.continue_button.setFixedHeight(46)

        self.cancel_button = QPushButton("Cancel")
        self.cancel_button.setObjectName("Secondary")
        self.cancel_button.setFixedHeight(46)

        layout.addWidget(self.continue_button)
        layout.addWidget(self.cancel_button)

        page.setLayout(layout)

        self.continue_button.clicked.connect(self.verify_account)
        self.cancel_button.clicked.connect(self.reject)

        for field in (self.account_field, self.email_field,
                      self.contact_field):
            field.input.returnPressed.connect(self.verify_account)

        return page


    # STEP 2 - choose the new password
    def create_password_step(self):

        page = QWidget()
        layout = QVBoxLayout()
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(2)

        self.new_password_field = FormField(
            "New Password", placeholder="Enter a new password", password=True
        )
        self.confirm_password_field = FormField(
            "Confirm New Password", placeholder="Re-enter the new password",
            password=True
        )

        self.requirements = PasswordRequirements()

        layout.addWidget(self.new_password_field)
        layout.addWidget(self.confirm_password_field)
        layout.addWidget(self.requirements)
        layout.addStretch()

        self.change_button = QPushButton("Change Password")
        self.change_button.setFixedHeight(46)

        self.back_button = QPushButton("Back")
        self.back_button.setObjectName("Secondary")
        self.back_button.setFixedHeight(46)

        layout.addWidget(self.change_button)
        layout.addWidget(self.back_button)

        page.setLayout(layout)

        self.new_password_field.input.textChanged.connect(self.update_requirements)
        self.confirm_password_field.input.textChanged.connect(self.update_requirements)
        self.change_button.clicked.connect(self.change_password)
        self.back_button.clicked.connect(lambda: self.show_step(0))

        return page


    def show_step(self, index):
        self.steps.setCurrentIndex(index)

        self.step_label.setText(
            "Step 1 of 2 - Confirm your account. Enter the details "
            "registered with LocBank." if index == 0 else
            "Step 2 of 2 - Create a new password for your account."
        )


    def update_requirements(self):
        self.requirements.update_state(
            self.new_password_field.input.text(),
            self.confirm_password_field.input.text()
        )


    # Checks the details against the registered account.
    def verify_account(self):

        account = self.account_field.text()
        email = self.email_field.text()
        contact = self.contact_field.text()

        missing = [
            (self.account_field, account,
             "*Missing requirement, enter username/email/contact"),
            (self.email_field, email,
             "*Missing requirement, enter registered email address"),
            (self.contact_field, contact,
             "*Missing requirement, enter registered contact number"),
        ]

        has_error = False

        for field, value, message in missing:
            if value == "":
                field.set_error(message, focus=not has_error)
                has_error = True

        if has_error:
            return

        user_id = self.authentication.find_user_for_reset(
            account, email, contact
        )

        if user_id is None:
            self.contact_field.set_error(
                "*We could not verify these details. Please check and try again."
            )
            return

        self.verified_user_id = user_id
        self.new_password_field.clear()
        self.confirm_password_field.clear()
        self.show_step(1)


    # Saves the new password after validation and confirmation.
    def change_password(self):

        password = self.new_password_field.input.text()
        confirm = self.confirm_password_field.input.text()

        if password == "":
            self.new_password_field.set_error(
                "*Missing requirement, enter new password"
            )
            return

        if check_password_strength(password) is not None:
            self.new_password_field.set_error(
                "*Password does not meet all the requirements"
            )
            return

        if confirm == "":
            self.confirm_password_field.set_error(
                "*Missing requirement, confirm your new password"
            )
            return

        if password != confirm:
            self.confirm_password_field.set_error("*Passwords do not match")
            return

        if not Feedback.confirm(
            self, "Change Password",
            "Do you want to change your password now?", "Change Password"
        ):
            return

        result = self.authentication.reset_password(
            self.verified_user_id, password
        )

        if not result.success:
            self.new_password_field.set_error("*" + result.message)
            return

        Feedback.show_success(
            self, "Your password was changed. You can now sign in with your "
            "new password.", "Password Changed"
        )
        self.accept()