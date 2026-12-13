from PyQt6.QtWidgets import (
    QLabel, QPushButton, QVBoxLayout, QHBoxLayout, QFrame
)
from PyQt6.QtCore import Qt, pyqtSignal, QSize

import Theme
from Widgets import GradientBackground, FormField, make_logo_label

# Text shown in red under an empty box.
MISSING_IDENTIFIER = "*Missing requirement, enter username/email/contact"
MISSING_PASSWORD = "*Missing requirement, enter password"



class LoginWindow(GradientBackground):

    # Signals used to communicate with other windows.
    admin_login_requested = pyqtSignal()
    register_requested = pyqtSignal()
    forgot_password_requested = pyqtSignal()
    login_requested = pyqtSignal(str, str)

    # Initializes the login window and its interface.
    def __init__(self):
        super().__init__()

        self.setWindowTitle("LocBank")
        self.setFixedSize(940, 740)
        self.setStyleSheet(f"""
            QFrame#LoginCard {{
                background-color: white;
                border-radius: 22px;
            }}

            QPushButton#AdminIcon {{
                background-color: white;
                border-radius: 25px;
                padding: 0px;
            }}

            QPushButton#AdminIcon:hover {{
                background-color: {Theme.LIGHT_BLUE};
            }}

            QPushButton#LoginButton {{
                font-size: 16px;
                letter-spacing: 1px;
            }}
        """)

        self.create_layout()


    # Creates and arranges all login window widgets.
    def create_layout(self):

        root = QVBoxLayout()
        root.setContentsMargins(26, 22, 26, 22)

        # Administrator login icon (top right corner).
        top_row = QHBoxLayout()
        top_row.addStretch()

        self.admin_button = QPushButton()
        self.admin_button.setObjectName("AdminIcon")
        self.admin_button.setIcon(Theme.icon("admin"))
        self.admin_button.setIconSize(QSize(30, 30))
        self.admin_button.setFixedSize(50, 50)
        self.admin_button.setToolTip("Administrator Login")
        self.admin_button.setCursor(Qt.CursorShape.PointingHandCursor)

        top_row.addWidget(self.admin_button)
        root.addLayout(top_row)

        # White login card in the middle of the window.
        card = QFrame()
        card.setObjectName("LoginCard")
        card.setFixedWidth(440)

        layout = QVBoxLayout()
        layout.setContentsMargins(40, 26, 40, 28)
        layout.setSpacing(2)

        layout.addWidget(make_logo_label(190))
        layout.addSpacing(4)

        title = QLabel("Welcome Back")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title.setStyleSheet(
            f"font-size: 28px; font-weight: bold; color: {Theme.NAVY};"
        )

        subtitle = QLabel("Sign in to continue to your account")
        subtitle.setAlignment(Qt.AlignmentFlag.AlignCenter)
        subtitle.setStyleSheet(f"color: {Theme.MUTED}; font-size: 14px;")

        layout.addWidget(title)
        layout.addWidget(subtitle)
        layout.addSpacing(14)

        self.identifier_field = FormField(
            "Username / Email / Contact Number",
            placeholder="Enter your username, email, or contact number"
        )
        self.password_field = FormField(
            "Password", placeholder="Enter your password", password=True
        )

        layout.addWidget(self.identifier_field)
        layout.addWidget(self.password_field)

        # "Forgot password?" link.
        forgot_row = QHBoxLayout()
        forgot_row.addStretch()

        self.forgot_button = QPushButton("Forgot password?")
        self.forgot_button.setObjectName("Link")
        self.forgot_button.setCursor(Qt.CursorShape.PointingHandCursor)
        forgot_row.addWidget(self.forgot_button)

        layout.addLayout(forgot_row)
        layout.addSpacing(6)

        self.login_button = QPushButton("LOGIN")
        self.login_button.setObjectName("LoginButton")
        self.login_button.setFixedHeight(48)
        self.login_button.setCursor(Qt.CursorShape.PointingHandCursor)
        layout.addWidget(self.login_button)

        layout.addSpacing(14)

        new_label = QLabel("New to LocBank?")
        new_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        new_label.setObjectName("Muted")
        layout.addWidget(new_label)

        self.register_button = QPushButton("Create an Account")
        self.register_button.setObjectName("Secondary")
        self.register_button.setFixedHeight(46)
        self.register_button.setCursor(Qt.CursorShape.PointingHandCursor)
        layout.addWidget(self.register_button)

        card.setLayout(layout)

        card_row = QHBoxLayout()
        card_row.addStretch()
        card_row.addWidget(card)
        card_row.addStretch()

        root.addStretch()
        root.addLayout(card_row)
        root.addStretch()

        self.setLayout(root)

        # Connects buttons to their methods.
        self.admin_button.clicked.connect(self.admin_login_requested.emit)
        self.register_button.clicked.connect(self.register_requested.emit)
        self.forgot_button.clicked.connect(self.forgot_password_requested.emit)
        self.login_button.clicked.connect(self.login)

        # Pressing Enter in either field also logs in.
        self.identifier_field.input.returnPressed.connect(self.login)
        self.password_field.input.returnPressed.connect(self.login)


    # Checks the login fields before sending the login request.
    # Problems are shown in red under the box instead of a pop-up.
    def login(self):

        identifier = self.identifier_field.text()
        password = self.password_field.input.text()

        valid = True

        if identifier == "":
            self.identifier_field.set_error(MISSING_IDENTIFIER)
            valid = False

        if password == "":
            self.password_field.set_error(
                MISSING_PASSWORD, focus=identifier != ""
            )
            valid = False

        if valid:
            self.login_requested.emit(identifier, password)


    # Shows a failed-login message in red under the password box.
    def show_login_error(self, message):
        self.password_field.set_error(message)


    # Clears the form when the window is shown again.
    def clear_form(self):
        self.identifier_field.clear()
        self.password_field.clear()
        self.password_field.input.hide_password()