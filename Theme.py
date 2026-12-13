"""
Theme.py
Colors, the application-wide stylesheet and small helpers for icons/logo.
Every window uses these so the whole system looks the same.
"""
from pathlib import Path

from PyQt6.QtGui import QIcon, QPixmap
from PyQt6.QtCore import Qt

ICON_FOLDER = Path(__file__).parent / "Icons"

# Colors taken from the LocBank logo.
NAVY = "#04204F"
DARK_BLUE = "#0A3A82"
BLUE = "#0A63D8"
BLUE_HOVER = "#084FAF"
LIGHT_BLUE = "#E6EFFB"
PALE_BLUE = "#F2F6FC"
BORDER = "#D5E1F1"
TEXT = "#14233F"
MUTED = "#6B7C93"
GREEN = "#1E8E5A"
RED = "#C9302C"
ORANGE = "#E08A00"
WHITE = "#FFFFFF"
ARROW_DOWN = (ICON_FOLDER / "arrow_down.png").as_posix()


def icon(name):
    return QIcon(str(ICON_FOLDER / f"{name}.png"))


def pixmap(name):
    return QPixmap(str(ICON_FOLDER / f"{name}.png"))


# Returns the logo scaled to the requested width (smooth edges).
def logo_pixmap(width):
    return pixmap("LocBank_Logo").scaledToWidth(
        width, Qt.TransformationMode.SmoothTransformation
    )


def app_icon():
    return icon("LocBank_Logo")


APP_STYLE = f"""
    QWidget {{
        font-family: "Segoe UI", "Helvetica Neue", Arial, sans-serif;
        font-size: 14px;
        color: {TEXT};
    }}

    QLabel {{
        background: transparent;
    }}

    QDialog, QMessageBox {{
        background-color: {PALE_BLUE};
    }}

    /* ---------- Inputs ---------- */
    QLineEdit, QComboBox, QDoubleSpinBox, QDateEdit, QTextEdit {{
        background-color: white;
        border: 1px solid {BORDER};
        border-radius: 8px;
        padding: 8px 10px;
        font-size: 14px;
        selection-background-color: {BLUE};
        selection-color: white;
    }}

    QLineEdit:focus, QComboBox:focus, QDoubleSpinBox:focus {{
        border: 2px solid {BLUE};
    }}

    QLineEdit[invalid="true"], QDoubleSpinBox[invalid="true"],
    QComboBox[invalid="true"] {{
        border: 1px solid {RED};
        background-color: #FFF7F6;
    }}

    QLineEdit:disabled, QComboBox:disabled {{
        background-color: #EEF2F7;
        color: {MUTED};
    }}

    QComboBox::drop-down {{
        border: none;
        width: 28px;
    }}

    QComboBox::down-arrow {{
        image: url({ARROW_DOWN});
        width: 12px;
        height: 12px;
    }}

    QComboBox QAbstractItemView {{
        background: white;
        border: 1px solid {BORDER};
        selection-background-color: {LIGHT_BLUE};
        selection-color: {DARK_BLUE};
        outline: none;
    }}

    /* ---------- Buttons ---------- */
    QPushButton {{
        background-color: {BLUE};
        color: white;
        border: none;
        border-radius: 8px;
        padding: 10px 18px;
        font-size: 14px;
        font-weight: bold;
    }}

    QPushButton:hover {{
        background-color: {BLUE_HOVER};
    }}

    QPushButton:pressed {{
        background-color: {DARK_BLUE};
    }}

    QPushButton:disabled {{
        background-color: #B9C6D8;
        color: #EEF2F7;
    }}

    QPushButton#Secondary {{
        background-color: {LIGHT_BLUE};
        color: {DARK_BLUE};
    }}

    QPushButton#Secondary:hover {{
        background-color: #CFE0F6;
    }}

    QPushButton#Secondary:disabled {{
        background-color: #EEF2F7;
        color: #A5B2C4;
    }}

    QPushButton#Danger {{
        background-color: {RED};
    }}

    QPushButton#Danger:hover {{
        background-color: #A82724;
    }}

    QPushButton#Success {{
        background-color: {GREEN};
    }}

    QPushButton#Success:hover {{
        background-color: #166F46;
    }}

    QPushButton#Link {{
        background: transparent;
        color: {BLUE};
        padding: 2px;
        font-weight: bold;
        font-size: 13px;
    }}

    QPushButton#Link:hover {{
        color: {NAVY};
        text-decoration: underline;
    }}

    QPushButton#Chip {{
        background-color: white;
        color: {DARK_BLUE};
        border: 1px solid {BORDER};
        border-radius: 14px;
        padding: 5px 12px;
        font-size: 13px;
    }}

    QPushButton#Chip:hover {{
        background-color: {LIGHT_BLUE};
    }}

    QPushButton#Toggle {{
        background-color: white;
        color: {MUTED};
        border: 1px solid {BORDER};
        border-radius: 8px;
    }}

    QPushButton#Toggle:checked {{
        background-color: {BLUE};
        color: white;
        border: 1px solid {BLUE};
    }}

    /* ---------- Cards and labels ---------- */
    QFrame#Card {{
        background-color: white;
        border: 1px solid {BORDER};
        border-radius: 14px;
    }}

    QLabel#CardTitle {{
        font-size: 16px;
        font-weight: bold;
        color: {DARK_BLUE};
    }}

    QLabel#PageTitle {{
        font-size: 26px;
        font-weight: bold;
        color: {NAVY};
    }}

    QLabel#Muted {{
        color: {MUTED};
        font-size: 12px;
    }}

    QLabel#FieldCaption {{
        font-size: 13px;
        font-weight: bold;
        color: {DARK_BLUE};
    }}

    QLabel#FieldError {{
        color: {RED};
        font-size: 12px;
        font-weight: bold;
    }}

    /* ---------- Tables ---------- */
    QTableWidget {{
        background-color: white;
        alternate-background-color: #F7FAFE;
        border: 1px solid {BORDER};
        border-radius: 10px;
        gridline-color: transparent;
        selection-background-color: {LIGHT_BLUE};
        selection-color: {NAVY};
        outline: none;
    }}

    QTableWidget::item {{
        padding: 6px 8px;
        border-bottom: 1px solid #EDF2F9;
    }}

    QHeaderView::section {{
        background-color: {NAVY};
        color: white;
        padding: 10px 8px;
        border: none;
        font-weight: bold;
        font-size: 13px;
    }}

    QHeaderView::section:hover {{
        background-color: {DARK_BLUE};
    }}

    /* ---------- Tabs ---------- */
    QTabWidget::pane {{
        border: none;
        top: -1px;
    }}

    QTabBar::tab {{
        background-color: transparent;
        color: {MUTED};
        padding: 10px 22px;
        font-weight: bold;
        border-bottom: 3px solid transparent;
        margin-right: 6px;
    }}

    QTabBar::tab:selected {{
        color: {BLUE};
        border-bottom: 3px solid {BLUE};
    }}

    QTabBar::tab:hover:!selected {{
        color: {DARK_BLUE};
    }}

    /* ---------- Misc ---------- */
    QCheckBox {{
        spacing: 8px;
    }}

    QToolTip {{
        background-color: {NAVY};
        color: white;
        border: none;
        padding: 6px 8px;
        font-size: 12px;
    }}

    QScrollBar:vertical {{
        background: transparent;
        width: 10px;
        margin: 2px;
    }}

    QScrollBar::handle:vertical {{
        background: #C3D2E6;
        border-radius: 4px;
        min-height: 30px;
    }}

    QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{
        height: 0px;
    }}

    QMessageBox QLabel {{
        font-size: 14px;
    }}

    QMessageBox QPushButton {{
        min-width: 90px;
    }}
"""
