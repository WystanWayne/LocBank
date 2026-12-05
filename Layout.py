"""
LocBank - Online Banking Management System
Layout.py

Contains reusable GUI styling and layout components.
"""

from PyQt6.QtWidgets import (
    QWidget,
    QLabel,
    QPushButton,
    QLineEdit,
    QFrame,
    QVBoxLayout,
)
from PyQt6.QtGui import QFont
from PyQt6.QtCore import Qt


class Layout:
    """
    Handles the reusable appearance and styling
    of the LocBank graphical user interface.
    """

    # COLOR PALETTE
    PRIMARY_COLOR = "#1E3A5F"
    SECONDARY_COLOR = "#2D5F8B"
    ACCENT_COLOR = "#4A90C2"

    BACKGROUND_COLOR = "#F4F7FB"
    CARD_COLOR = "#FFFFFF"

    TEXT_COLOR = "#263238"
    SECONDARY_TEXT = "#718096"

    BORDER_COLOR = "#DCE3EA"
    SUCCESS_COLOR = "#2E8B57"
    ERROR_COLOR = "#D9534F"

    # GENERAL WINDOW SETTINGS
    @staticmethod
    def setup_window(window, title, width=1000, height=650):
        """Configure the main window appearance."""

        window.setWindowTitle(title)
        window.resize(width, height)
        window.setMinimumSize(800, 550)

        window.setStyleSheet(f"""
            QWidget {{
                background-color: {Layout.BACKGROUND_COLOR};
                color: {Layout.TEXT_COLOR};
                font-family: Arial;
                font-size: 10pt;
            }}
        """)

    # LABELS
    @staticmethod
    def create_title(text, size=24):
        """Create a main heading label."""

        label = QLabel(text)
        label.setFont(QFont("Arial", size, QFont.Weight.Bold))
        label.setStyleSheet(f"""
            color: {Layout.PRIMARY_COLOR};
            background: transparent;
        """)
        label.setAlignment(Qt.AlignmentFlag.AlignCenter)

        return label

    @staticmethod
    def create_subtitle(text, size=11):
        """Create a subtitle or description label."""

        label = QLabel(text)
        label.setFont(QFont("Arial", size))
        label.setStyleSheet(f"""
            color: {Layout.SECONDARY_TEXT};
            background: transparent;
        """)
        label.setAlignment(Qt.AlignmentFlag.AlignCenter)

        return label

    @staticmethod
    def create_label(text, size=10, bold=False):
        """Create a general-purpose label."""

        label = QLabel(text)

        weight = (
            QFont.Weight.Bold if bold
            else QFont.Weight.Normal
        )

        label.setFont(QFont("Arial", size, weight))
        label.setStyleSheet(f"""
            color: {Layout.TEXT_COLOR};
            background: transparent;
        """)

        return label

    # BUTTONS
    @staticmethod
    def create_primary_button(text):
        """Create a primary action button."""

        button = QPushButton(text)
        button.setCursor(Qt.CursorShape.PointingHandCursor)
        button.setMinimumHeight(42)

        button.setStyleSheet(f"""
            QPushButton {{
                background-color: {Layout.PRIMARY_COLOR};
                color: white;
                border: none;
                border-radius: 6px;
                padding: 10px 18px;
                font-weight: bold;
            }}

            QPushButton:hover {{
                background-color: {Layout.SECONDARY_COLOR};
            }}

            QPushButton:pressed {{
                background-color: {Layout.ACCENT_COLOR};
            }}

            QPushButton:disabled {{
                background-color: #AAB7C4;
                color: #EEEEEE;
            }}
        """)

        return button

    @staticmethod
    def create_secondary_button(text):
        """Create a secondary action button."""

        button = QPushButton(text)
        button.setCursor(Qt.CursorShape.PointingHandCursor)
        button.setMinimumHeight(42)

        button.setStyleSheet(f"""
            QPushButton {{
                background-color: white;
                color: {Layout.PRIMARY_COLOR};
                border: 1px solid {Layout.PRIMARY_COLOR};
                border-radius: 6px;
                padding: 10px 18px;
                font-weight: bold;
            }}

            QPushButton:hover {{
                background-color: #EAF1F8;
            }}
        """)

        return button

    # INPUT FIELDS
    @staticmethod
    def create_input(placeholder="", password=False):
        """Create a reusable text input field."""

        field = QLineEdit()
        field.setPlaceholderText(placeholder)
        field.setMinimumHeight(42)

        if password:
            field.setEchoMode(QLineEdit.EchoMode.Password)

        field.setStyleSheet(f"""
            QLineEdit {{
                background-color: white;
                color: {Layout.TEXT_COLOR};
                border: 1px solid {Layout.BORDER_COLOR};
                border-radius: 6px;
                padding: 8px 12px;
            }}

            QLineEdit:focus {{
                border: 2px solid {Layout.ACCENT_COLOR};
            }}
        """)

        return field

    # CARD CONTAINER
    @staticmethod
    def create_card():
        """Create a reusable white card container."""

        card = QFrame()
        card.setObjectName("card")

        card.setStyleSheet(f"""
            QFrame#card {{
                background-color: {Layout.CARD_COLOR};
                border: 1px solid {Layout.BORDER_COLOR};
                border-radius: 10px;
            }}
        """)

        return card

    # VERTICAL LAYOUT
    @staticmethod
    def create_vertical_layout(parent=None, spacing=12):
        """Create a reusable vertical layout."""

        layout = QVBoxLayout(parent)
        layout.setSpacing(spacing)
        layout.setContentsMargins(20, 20, 20, 20)

        return layout
