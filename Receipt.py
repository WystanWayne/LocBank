from PyQt6.QtWidgets import (
    QDialog, QLabel, QPushButton, QVBoxLayout, QHBoxLayout, QFrame,
    QGridLayout, QFileDialog
)
from PyQt6.QtGui import QImage, QPainter, QColor
from PyQt6.QtCore import Qt, QPoint

import Theme
import Feedback
from Validation import money
from Widgets import make_logo_label



class ReceiptDialog(QDialog):

    # Shows the receipt of one transaction. It can be saved as an image.
    def __init__(self, receipt, parent=None):
        super().__init__(parent)

        self.receipt = receipt

        self.setWindowTitle("LocBank")
        self.setFixedWidth(440)
        self.setStyleSheet("""
            QFrame#Paper {
                background-color: white;
                border: 1px solid #D5E1F1;
                border-radius: 14px;
            }
            QFrame#Paper QLabel { background: transparent; }
        """)

        self.create_layout()


    # Creates and arranges the receipt.
    def create_layout(self):

        receipt = self.receipt
        incoming = receipt["direction"] == "in"
        color = Theme.GREEN if incoming else Theme.RED
        sign = "+" if incoming else "-"

        outer = QVBoxLayout()
        outer.setContentsMargins(20, 20, 20, 20)
        outer.setSpacing(14)

        # The receipt paper (this part is saved as the image).
        self.paper = QFrame()
        self.paper.setObjectName("Paper")

        paper = QVBoxLayout()
        paper.setContentsMargins(28, 22, 28, 22)
        paper.setSpacing(6)

        paper.addWidget(make_logo_label(150))

        heading = QLabel("TRANSACTION RECEIPT")
        heading.setObjectName("Muted")
        heading.setAlignment(Qt.AlignmentFlag.AlignCenter)
        heading.setStyleSheet("letter-spacing: 2px; font-size: 11px;")
        paper.addWidget(heading)
        paper.addSpacing(8)

        status = QLabel("✓  " + receipt["status"])
        status.setAlignment(Qt.AlignmentFlag.AlignCenter)
        status.setStyleSheet(
            f"color: {Theme.GREEN}; font-weight: bold; font-size: 14px;"
        )
        paper.addWidget(status)

        amount = QLabel(f"{sign} {money(receipt['amount'])}")
        amount.setAlignment(Qt.AlignmentFlag.AlignCenter)
        amount.setStyleSheet(
            f"font-size: 32px; font-weight: bold; color: {color};"
        )
        paper.addWidget(amount)

        title = QLabel(receipt["title"])
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title.setStyleSheet(f"color: {Theme.MUTED}; font-size: 14px;")
        paper.addWidget(title)

        paper.addSpacing(6)
        paper.addWidget(self.divider())

        rows = [
            ("Reference No.", receipt["reference"]),
            ("Date and Time", receipt["date"]),
            ("Details", receipt["description"]),
        ]

        if receipt["note"]:
            rows.append(("Note", receipt["note"]))

        paper.addLayout(self.detail_grid(rows))
        paper.addWidget(self.divider())

        paper.addLayout(self.party_block(
            "FROM", receipt["from_name"], receipt["from_account"]
        ))
        paper.addSpacing(4)
        paper.addLayout(self.party_block(
            "TO", receipt["to_name"], receipt["to_account"]
        ))

        if receipt["balance_after"] is not None:
            paper.addWidget(self.divider())
            paper.addLayout(self.detail_grid([
                ("Balance After", money(receipt["balance_after"]))
            ]))

        paper.addWidget(self.divider())

        thanks = QLabel("Thank you for banking with LocBank.")
        thanks.setAlignment(Qt.AlignmentFlag.AlignCenter)
        thanks.setStyleSheet(f"color: {Theme.DARK_BLUE}; font-weight: bold;")

        tagline = QLabel("Banking Made Easy, Anytime, Anywhere")
        tagline.setObjectName("Muted")
        tagline.setAlignment(Qt.AlignmentFlag.AlignCenter)

        paper.addWidget(thanks)
        paper.addWidget(tagline)

        self.paper.setLayout(paper)
        outer.addWidget(self.paper)

        buttons = QHBoxLayout()

        self.save_button = QPushButton("Save as Image")
        self.save_button.setObjectName("Secondary")
        self.done_button = QPushButton("Done")

        buttons.addWidget(self.save_button)
        buttons.addWidget(self.done_button)
        outer.addLayout(buttons)

        self.setLayout(outer)

        self.save_button.clicked.connect(self.save_as_image)
        self.done_button.clicked.connect(self.accept)


    # Creates a dashed separator line.
    def divider(self):
        line = QFrame()
        line.setFixedHeight(10)
        line.setStyleSheet(
            "background: transparent; border: none;"
            "border-top: 1px dashed #B8C7D9; margin-top: 8px;"
        )
        return line


    # Creates a two-column grid of "label ... value" rows.
    def detail_grid(self, rows):
        grid = QGridLayout()
        grid.setHorizontalSpacing(14)
        grid.setVerticalSpacing(6)

        for number, (label_text, value_text) in enumerate(rows):
            label = QLabel(label_text)
            label.setObjectName("Muted")
            label.setAlignment(
                Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop
            )

            value = QLabel(str(value_text))
            value.setAlignment(
                Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignTop
            )
            value.setWordWrap(True)
            value.setStyleSheet("font-weight: bold;")

            grid.addWidget(label, number, 0)
            grid.addWidget(value, number, 1)

        grid.setColumnStretch(1, 1)
        return grid


    # One "FROM" or "TO" block with the account name and number.
    def party_block(self, caption, name, account):
        layout = QVBoxLayout()
        layout.setSpacing(1)

        caption_label = QLabel(caption)
        caption_label.setStyleSheet(
            f"color: {Theme.BLUE}; font-size: 11px; font-weight: bold;"
            "letter-spacing: 2px;"
        )

        name_label = QLabel(name or "-")
        name_label.setStyleSheet("font-size: 16px; font-weight: bold;")
        name_label.setWordWrap(True)

        layout.addWidget(caption_label)
        layout.addWidget(name_label)

        if account:
            account_label = QLabel(f"Account No. {account}")
            account_label.setObjectName("Muted")
            layout.addWidget(account_label)

        return layout


    # Saves the receipt as a PNG or JPEG picture.
    def save_as_image(self):

        path, _ = QFileDialog.getSaveFileName(
            self, "LocBank", f"{self.receipt['reference']}.png",
            "PNG Image (*.png);;JPEG Image (*.jpg)"
        )

        if not path:
            return

        if not path.lower().endswith((".png", ".jpg", ".jpeg")):
            path += ".png"

        # Draws the receipt at double size so the picture stays sharp.
        scale, margin = 2, 16
        size = self.paper.size()

        image = QImage(
            (size.width() + 2 * margin) * scale,
            (size.height() + 2 * margin) * scale,
            QImage.Format.Format_RGB32
        )
        image.fill(QColor("#E9F0FA"))

        painter = QPainter(image)
        painter.scale(scale, scale)
        self.paper.render(painter, QPoint(margin, margin))
        painter.end()

        if image.save(path):
            Feedback.show_success(
                self, "The receipt was saved as an image.", "Receipt Saved"
            )
        else:
            Feedback.show_error(
                self, "The receipt could not be saved. Please choose another "
                "location or file name."
            )