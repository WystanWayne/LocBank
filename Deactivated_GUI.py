from PyQt6.QtWidgets import QDialog, QLabel, QPushButton, QVBoxLayout, QHBoxLayout
from PyQt6.QtCore import Qt

import Theme
import Feedback
from Widgets import make_logo_label



class DeactivatedDialog(QDialog):

    # Shown at login when the customer's account was deactivated.
    # The customer can send a reactivation request to the administrator.
    def __init__(self, customer, requests, was_declined=False, parent=None):
        super().__init__(parent)

        self.customer = customer
        self.requests = requests

        self.setWindowTitle("LocBank")
        self.setFixedWidth(460)

        layout = QVBoxLayout()
        layout.setContentsMargins(34, 26, 34, 26)
        layout.setSpacing(8)

        layout.addWidget(make_logo_label(150))

        title = QLabel("Account Deactivated")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title.setStyleSheet(f"font-size: 23px; font-weight: bold; color: {Theme.RED};")
        layout.addWidget(title)

        text = (
            f"Hello, {customer.full_name}. Your account is currently "
            "deactivated, so you cannot sign in or use it.\n\n"
            "You can ask the administrator to reactivate it."
        )

        if was_declined:
            text += "\n\nYour previous request was declined."

        message = QLabel(text)
        message.setWordWrap(True)
        message.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(message)
        layout.addSpacing(10)

        self.pending = requests.has_pending(customer.customer_id, "Reactivation")

        self.request_button = QPushButton(
            "Request Pending" if self.pending else "Request Reactivation"
        )
        self.request_button.setFixedHeight(46)
        self.request_button.setEnabled(not self.pending)

        close = QPushButton("Close")
        close.setObjectName("Secondary")
        close.setFixedHeight(46)

        layout.addWidget(self.request_button)
        layout.addWidget(close)
        self.setLayout(layout)

        self.request_button.clicked.connect(self.send_request)
        close.clicked.connect(self.reject)


    def send_request(self):
        if not Feedback.confirm(
            self, "Request Reactivation",
            "Send a reactivation request to the administrator?", "Send Request"
        ):
            return

        result = self.requests.create_reactivation_request(self.customer.customer_id)

        if result.success:
            Feedback.show_success(self, result.message, "Request Sent")
            self.request_button.setText("Request Pending")
            self.request_button.setEnabled(False)
        else:
            Feedback.show_info(self, result.message, "Request Already Sent")
            