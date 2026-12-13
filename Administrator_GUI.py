from PyQt6.QtWidgets import (
    QDialog, QLabel, QPushButton, QVBoxLayout, QHBoxLayout, QFrame
)
from PyQt6.QtCore import Qt, pyqtSignal

import Theme
from Validation import check_password_strength
from Widgets import (
    GradientBackground, FormField, PasswordRequirements, make_logo_label
)



# FIRST-TIME ADMINISTRATOR SETUP
class AdminSetupDialog(QDialog):

    # Authorized first-time setup. Shown only when no administrator exists,
    # so no administrator credentials are hard-coded or displayed anywhere.
    def __init__(self):
        super().__init__()

        self.setWindowTitle("LocBank")
        self.setMinimumSize(480, 660)

        layout = QVBoxLayout()
        layout.setContentsMargins(36, 22, 36, 22)
        layout.setSpacing(2)

        layout.addWidget(make_logo_label(150))

        title = QLabel("Create the Administrator Account")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title.setStyleSheet(
            f"font-size: 20px; font-weight: bold; color: {Theme.NAVY};"
        )
        layout.addWidget(title)

        note = QLabel(
            "No administrator exists yet. Choose the credentials the "
            "administrator will use with the Administrator Login button."
        )
        note.setWordWrap(True)
        note.setAlignment(Qt.AlignmentFlag.AlignCenter)
        note.setObjectName("Muted")
        layout.addWidget(note)
        layout.addSpacing(10)

        self.username_field = FormField(
            "Username", placeholder="Choose an administrator username"
        )
        self.password_field = FormField(
            "Password", placeholder="Choose a password", password=True
        )
        self.confirm_field = FormField(
            "Confirm Password", placeholder="Re-enter the password",
            password=True
        )
        self.requirements = PasswordRequirements()

        layout.addWidget(self.username_field)
        layout.addWidget(self.password_field)
        layout.addWidget(self.confirm_field)
        layout.addWidget(self.requirements)
        layout.addStretch()

        self.create_button = QPushButton("Create Administrator")
        self.create_button.setFixedHeight(46)
        layout.addWidget(self.create_button)

        self.setLayout(layout)

        self.password_field.input.textChanged.connect(self.update_requirements)
        self.confirm_field.input.textChanged.connect(self.update_requirements)
        self.create_button.clicked.connect(self.validate)


    def update_requirements(self):
        self.requirements.update_state(
            self.password_field.input.text(), self.confirm_field.input.text()
        )


    # The chosen administrator credentials.
    def get_credentials(self):
        return self.username_field.text(), self.password_field.input.text()


    # Validates the setup form before accepting.
    def validate(self):

        username, password = self.get_credentials()

        if username == "":
            self.username_field.set_error("*Missing requirement, enter username")
            return

        if password == "":
            self.password_field.set_error("*Missing requirement, enter password")
            return

        if check_password_strength(password) is not None:
            self.password_field.set_error(
                "*Password does not meet all the requirements"
            )
            return

        if password != self.confirm_field.input.text():
            self.confirm_field.set_error("*Passwords do not match")
            return

        self.accept()



# ADMINISTRATOR LOGIN
class AdminLoginWindow(GradientBackground):

    # Signals used to communicate with other windows.
    admin_login_submitted = pyqtSignal(str, str)
    back_to_login = pyqtSignal()

    # Initializes the separate administrator sign-in view.
    def __init__(self):
        super().__init__()

        self.setWindowTitle("LocBank")
        self.setFixedSize(940, 740)
        self.setStyleSheet("""
            QFrame#LoginCard {
                background-color: white;
                border-radius: 22px;
            }

            QPushButton#LoginButton {
                font-size: 16px;
                letter-spacing: 1px;
            }
        """)

        self.create_layout()


    def create_layout(self):

        card = QFrame()
        card.setObjectName("LoginCard")
        card.setFixedWidth(440)

        layout = QVBoxLayout()
        layout.setContentsMargins(40, 28, 40, 30)
        layout.setSpacing(2)

        layout.addWidget(make_logo_label(190))
        layout.addSpacing(4)

        title = QLabel("Administrator Portal")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title.setStyleSheet(
            f"font-size: 26px; font-weight: bold; color: {Theme.NAVY};"
        )

        subtitle = QLabel("Authorized personnel only")
        subtitle.setAlignment(Qt.AlignmentFlag.AlignCenter)
        subtitle.setStyleSheet(f"color: {Theme.MUTED}; font-size: 14px;")

        layout.addWidget(title)
        layout.addWidget(subtitle)
        layout.addSpacing(16)

        self.username_field = FormField(
            "Administrator Username", placeholder="Enter administrator username"
        )
        self.password_field = FormField(
            "Administrator Password", placeholder="Enter administrator password",
            password=True
        )

        layout.addWidget(self.username_field)
        layout.addWidget(self.password_field)
        layout.addSpacing(8)

        self.login_button = QPushButton("LOGIN AS ADMINISTRATOR")
        self.login_button.setObjectName("LoginButton")
        self.login_button.setFixedHeight(48)
        self.login_button.setCursor(Qt.CursorShape.PointingHandCursor)

        self.back_button = QPushButton("Back to Customer Login")
        self.back_button.setObjectName("Secondary")
        self.back_button.setFixedHeight(46)
        self.back_button.setCursor(Qt.CursorShape.PointingHandCursor)

        layout.addWidget(self.login_button)
        layout.addSpacing(8)
        layout.addWidget(self.back_button)

        card.setLayout(layout)

        card_row = QHBoxLayout()
        card_row.addStretch()
        card_row.addWidget(card)
        card_row.addStretch()

        root = QVBoxLayout()
        root.addStretch()
        root.addLayout(card_row)
        root.addStretch()
        self.setLayout(root)

        self.login_button.clicked.connect(self.login)
        self.username_field.input.returnPressed.connect(self.login)
        self.password_field.input.returnPressed.connect(self.login)
        self.back_button.clicked.connect(self.back_to_login.emit)


    # Checks the fields before sending the login request.
    def login(self):

        username = self.username_field.text()
        password = self.password_field.input.text()

        valid = True

        if username == "":
            self.username_field.set_error(
                "*Missing requirement, enter administrator username"
            )
            valid = False

        if password == "":
            self.password_field.set_error(
                "*Missing requirement, enter administrator password",
                focus=username != ""
            )
            valid = False

        if valid:
            self.admin_login_submitted.emit(username, password)


    def show_login_error(self, message):
        self.password_field.set_error(message)


    # Clears the fields when the view is left.
    def clear_form(self):
        self.username_field.clear()
        self.password_field.clear()
        self.password_field.input.hide_password()