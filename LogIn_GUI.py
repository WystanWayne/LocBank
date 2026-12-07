import sys
from PyQt6.QtWidgets import (
    QWidget, QLabel, QLineEdit, QPushButton,
    QCheckBox, QVBoxLayout, QHBoxLayout, QMessageBox
)
from PyQt6.QtCore import Qt, pyqtSignal



class LoginWindow(QWidget):

    # Signals used to communicate with other windows.
    admin_login_requested = pyqtSignal()
    register_requested = pyqtSignal()
    login_requested = pyqtSignal(str, str)


    # Initializes the login window and its interface.
    def __init__(self):
        super().__init__()

        self.setWindowTitle("LocBank - Login")
        self.setFixedSize(700, 500)

        self.setStyleSheet("""
            QWidget {
                background-color: #F4F7FB;
                font-family: "Segoe UI";
                color: #1B263B;
            }

            QLabel {
                font-size: 14px;
            }

            QLineEdit {
                background-color: white;
                border: 1px solid #B8C7D9;
                border-radius: 6px;
                padding: 8px;
                font-size: 14px;
            }

            QPushButton {
                background-color: #1D4E89;
                color: white;
                border: none;
                border-radius: 6px;
                padding: 10px;
                font-size: 14px;
            }

            QPushButton:hover {
                background-color: #163A65;
            }

            QCheckBox {
                background-color: #DCE8F5;
                color: #163A65;
                font-size: 14px;
                font-weight: bold;
                spacing: 8px;
                padding: 8px;
                border: 1px solid #A9C5E2;
                border-radius: 6px;
            }
        """)

        self.create_layout()


    # Creates and arranges all login window widgets.
    def create_layout(self):

        main_layout = QVBoxLayout()
        main_layout.setContentsMargins(80, 20, 80, 20)
        main_layout.setSpacing(8)

        # Admin login icon.
        top_layout = QHBoxLayout()

        self.admin_button = QPushButton("👨‍💼")
        self.admin_button.setFixedSize(50, 40)
        self.admin_button.setToolTip("Administrator Login")

        top_layout.addWidget(self.admin_button)
        top_layout.addStretch()

        main_layout.addLayout(top_layout)

        # LocBank title.
        title_label = QLabel("LocBank")
        title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title_label.setStyleSheet("""
            font-size: 32px;
            font-weight: bold;
            color: #163A65;
        """)

        subtitle_label = QLabel("Online Banking Management System")
        subtitle_label.setAlignment(Qt.AlignmentFlag.AlignCenter)

        main_layout.addWidget(title_label)
        main_layout.addWidget(subtitle_label)

        main_layout.addSpacing(12)

        # Username, email, or contact number input.
        username_label = QLabel("Username / Email / Contact Number")

        self.username_input = QLineEdit()
        self.username_input.setPlaceholderText(
            "Enter your username, email, or contact number"
        )
        self.username_input.setFixedHeight(40)

        main_layout.addWidget(username_label)
        main_layout.addWidget(self.username_input)

        # Password input.
        password_label = QLabel("Password")

        self.password_input = QLineEdit()
        self.password_input.setPlaceholderText("Enter your password")
        self.password_input.setFixedHeight(40)

        # Hides the password by default.
        self.password_input.setEchoMode(
            QLineEdit.EchoMode.Password
        )

        main_layout.addWidget(password_label)
        main_layout.addWidget(self.password_input)

        # Show Password checkbox.
        self.show_password_checkbox = QCheckBox("Show Password")
        self.show_password_checkbox.setMinimumWidth(150)
        self.show_password_checkbox.setFixedHeight(38)
        self.show_password_checkbox.setChecked(False)

        # Places the checkbox in its own row.
        checkbox_layout = QHBoxLayout()
        checkbox_layout.addWidget(self.show_password_checkbox)
        checkbox_layout.addStretch()

        main_layout.addLayout(checkbox_layout)

        main_layout.addSpacing(8)

        # Login button.
        self.login_button = QPushButton("Login")
        self.login_button.setFixedHeight(42)

        main_layout.addWidget(self.login_button)

        # Registration button.
        self.register_button = QPushButton("Create an Account")
        self.register_button.setFixedHeight(42)

        self.register_button.setStyleSheet("""
            QPushButton {
                background-color: #DCE8F5;
                color: #163A65;
            }

            QPushButton:hover {
                background-color: #C5D9EF;
            }
        """)

        main_layout.addWidget(self.register_button)

        # Adds the layout to the window.
        self.setLayout(main_layout)

        # Connects buttons and checkbox to their methods.
        self.admin_button.clicked.connect(
            self.admin_login_requested.emit
        )

        self.register_button.clicked.connect(
            self.register_requested.emit
        )

        self.login_button.clicked.connect(
            self.login
        )

        self.show_password_checkbox.stateChanged.connect(
            self.toggle_password
        )


    # Shows or hides the password based on the checkbox state.
    def toggle_password(self, state):

        if state:
            self.password_input.setEchoMode(
                QLineEdit.EchoMode.Normal
            )
        else:
            self.password_input.setEchoMode(
                QLineEdit.EchoMode.Password
            )


    # Checks the login fields before sending the login request.
    def login(self):

        username = self.username_input.text().strip()
        password = self.password_input.text()

        if username == "" or password == "":
            QMessageBox.warning(
                self,
                "Login Error",
                "Please enter your username and password."
            )
            return

        self.login_requested.emit(username, password)