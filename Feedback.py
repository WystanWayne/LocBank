"""
Feedback.py
Message boxes with one consistent look. Every window title is "LocBank".
"""
from PyQt6.QtWidgets import QMessageBox

WINDOW_TITLE = "LocBank"


def _box(parent, icon, heading, text):
    box = QMessageBox(parent)
    box.setWindowTitle(WINDOW_TITLE)
    box.setIcon(icon)
    box.setText(f"<b style='font-size:16px'>{heading}</b>")
    box.setInformativeText(text)
    return box


# Green "it worked" message.
def show_success(parent, text, heading="Success"):
    box = _box(parent, QMessageBox.Icon.Information, heading, text)
    box.exec()


# Neutral information.
def show_info(parent, text, heading="Information"):
    box = _box(parent, QMessageBox.Icon.Information, heading, text)
    box.exec()


# Something the user must fix or could not be done.
def show_error(parent, text, heading="Something went wrong"):
    box = _box(parent, QMessageBox.Icon.Warning, heading, text)
    box.exec()


# Asks the user to confirm. Returns True only when they press the yes button.
def confirm(parent, heading, text, yes_text="Confirm", danger=False):
    box = _box(parent, QMessageBox.Icon.Question, heading, text)

    yes_button = box.addButton(yes_text, QMessageBox.ButtonRole.AcceptRole)
    cancel_button = box.addButton("Cancel", QMessageBox.ButtonRole.RejectRole)
    yes_button.setObjectName("Danger" if danger else "")

    # Wide enough for the whole text, so labels are never cut off.
    for button in (yes_button, cancel_button):
        width = button.fontMetrics().horizontalAdvance(button.text()) + 60
        button.setMinimumWidth(max(width, 110))
    box.setDefaultButton(yes_button)

    box.exec()

    return box.clickedButton() is yes_button
