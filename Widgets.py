"""
Widgets.py
Small reusable interface pieces shared by every screen:
password box with eye icon, form field with red error text,
gradient background, avatar, status badge, sortable table item, etc.
"""
from PyQt6.QtWidgets import (
    QWidget, QLabel, QLineEdit, QVBoxLayout, QFrame, QGridLayout,
    QTableWidget, QTableWidgetItem, QHeaderView, QDoubleSpinBox, QSizePolicy
)
from PyQt6.QtGui import (
    QPainter, QColor, QLinearGradient, QPixmap, QPainterPath, QImage, QPen
)
from PyQt6.QtCore import Qt, QRectF, QPointF

import Theme
from Validation import get_password_requirements


# Makes Qt re-read the stylesheet after a property changed.
def repolish(widget):
    widget.style().unpolish(widget)
    widget.style().polish(widget)
    widget.update()


# PASSWORD BOX WITH EYE ICON
class PasswordField(QLineEdit):

    # A line edit with a show/hide eye icon inside the box.
    def __init__(self, placeholder=""):
        super().__init__()

        self.setPlaceholderText(placeholder)
        self.setEchoMode(QLineEdit.EchoMode.Password)

        self.eye_action = self.addAction(
            Theme.icon("eye_closed"),
            QLineEdit.ActionPosition.TrailingPosition
        )
        self.eye_action.setToolTip("Show password")
        self.eye_action.triggered.connect(self.toggle_visibility)

    # Switches between hidden dots and readable text.
    def toggle_visibility(self):
        if self.echoMode() == QLineEdit.EchoMode.Password:
            self.setEchoMode(QLineEdit.EchoMode.Normal)
            self.eye_action.setIcon(Theme.icon("eye_open"))
            self.eye_action.setToolTip("Hide password")
        else:
            self.hide_password()

    def hide_password(self):
        self.setEchoMode(QLineEdit.EchoMode.Password)
        self.eye_action.setIcon(Theme.icon("eye_closed"))
        self.eye_action.setToolTip("Show password")


# FORM FIELD (caption + input + red error text underneath)
class FormField(QWidget):

    # Wraps one input. The red error line is always reserved, so showing or
    # hiding an error never moves the other widgets.
    def __init__(self, caption, input_widget=None, placeholder="",
                 password=False):
        super().__init__()

        if input_widget is None:
            input_widget = (
                PasswordField(placeholder) if password else QLineEdit()
            )

            if not password:
                input_widget.setPlaceholderText(placeholder)

        self.input = input_widget
        self.input.setMinimumHeight(40)

        layout = QVBoxLayout()
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(4)

        if caption:
            caption_label = QLabel(caption)
            caption_label.setObjectName("FieldCaption")
            layout.addWidget(caption_label)

        self.error_label = QLabel("")
        self.error_label.setObjectName("FieldError")
        self.error_label.setWordWrap(True)
        self.error_label.setMinimumHeight(16)

        layout.addWidget(self.input)
        layout.addWidget(self.error_label)
        self.setLayout(layout)

        # Typing or choosing something clears the error automatically.
        for signal_name in ("textChanged", "valueChanged",
                            "currentIndexChanged"):
            signal = getattr(self.input, signal_name, None)

            if signal is not None:
                signal.connect(lambda *_: self.clear_error())

    # Places a layout (for example a "+ Link" button) directly under the
    # input, above the red error line.
    def add_below_input(self, extra_layout):
        self.layout().insertLayout(self.layout().count() - 1, extra_layout)

    def set_error(self, message, focus=True):
        self.error_label.setText(message)
        self.input.setProperty("invalid", True)
        repolish(self.input)

        if focus:
            self.input.setFocus()

    def clear_error(self):
        if self.error_label.text() != "":
            self.error_label.setText("")

        if self.input.property("invalid"):
            self.input.setProperty("invalid", False)
            repolish(self.input)

    def text(self):
        return self.input.text().strip()

    def clear(self):
        self.input.clear()
        self.clear_error()


# Creates a money box (₱prefix, 2 decimals).
def make_amount_input(maximum=1000000.00):
    box = QDoubleSpinBox()
    box.setPrefix("₱")
    box.setDecimals(2)
    box.setRange(0.00, maximum)
    box.setSingleStep(100.00)
    box.setGroupSeparatorShown(True)
    box.setButtonSymbols(QDoubleSpinBox.ButtonSymbols.NoButtons)
    return box


# PASSWORD REQUIREMENT CHECKLIST
class PasswordRequirements(QWidget):

    # Shows which password rules are already satisfied.
    def __init__(self, with_match=True):
        super().__init__()

        self.with_match = with_match
        self.labels = []

        names = [text for text, _ in get_password_requirements("")]

        if with_match:
            names.append("Passwords match")

        layout = QGridLayout()
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setHorizontalSpacing(16)
        layout.setVerticalSpacing(2)

        for index, name in enumerate(names):
            label = QLabel(name)
            self.labels.append((label, name))
            layout.addWidget(label, index // 2, index % 2)

        self.setLayout(layout)
        self.update_state("", "")

    def update_state(self, password, confirm):

        results = [passed for _, passed in get_password_requirements(password)]

        if self.with_match:
            results.append(password != "" and password == confirm)

        for (label, name), passed in zip(self.labels, results):

            if passed:
                label.setText("✓  " + name)
                color = Theme.GREEN
            elif password == "" and confirm == "":
                label.setText("○  " + name)
                color = Theme.MUTED
            else:
                label.setText("✗  " + name)
                color = Theme.RED

            label.setStyleSheet(f"color: {color}; font-size: 12px;")


# GRADIENT BACKGROUND
class GradientBackground(QWidget):

    # A window background with a blue gradient and soft decorative circles.
    def paintEvent(self, event):

        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        width, height = self.width(), self.height()

        gradient = QLinearGradient(0, 0, width, height)
        gradient.setColorAt(0.0, QColor(Theme.NAVY))
        gradient.setColorAt(0.55, QColor(Theme.DARK_BLUE))
        gradient.setColorAt(1.0, QColor(Theme.BLUE))
        painter.fillRect(self.rect(), gradient)

        painter.setPen(Qt.PenStyle.NoPen)

        # Filled soft circles.
        for x, y, radius, alpha in (
            (0.08, 0.15, 150, 22), (0.92, 0.88, 210, 20),
            (0.85, 0.10, 90, 18), (0.12, 0.90, 110, 16),
        ):
            painter.setBrush(QColor(255, 255, 255, alpha))
            painter.drawEllipse(
                QPointF(width * x, height * y), radius, radius
            )

        # Thin rings.
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.setPen(QPen(QColor(255, 255, 255, 40), 2))

        for x, y, radius in ((0.08, 0.15, 215), (0.92, 0.88, 285),
                             (0.5, 1.15, 330)):
            painter.drawEllipse(
                QPointF(width * x, height * y), radius, radius
            )


# CARDS AND LABELS
# Creates a white rounded card. Returns (card, its vertical layout).
def make_card(title=None, margins=(20, 16, 20, 16), spacing=10):

    card = QFrame()
    card.setObjectName("Card")

    layout = QVBoxLayout()
    layout.setContentsMargins(*margins)
    layout.setSpacing(spacing)

    if title:
        title_label = QLabel(title)
        title_label.setObjectName("CardTitle")
        layout.addWidget(title_label)

    card.setLayout(layout)

    return card, layout


# Creates a small statistic tile. Returns (card, value label).
def make_stat_card(title, color):
    card, layout = make_card(margins=(18, 14, 18, 14), spacing=2)

    caption = QLabel(title.upper())
    caption.setObjectName("Muted")
    caption.setStyleSheet("font-size: 11px; font-weight: bold; letter-spacing: 1px;")

    value = QLabel("0")
    value.setStyleSheet(f"font-size: 26px; font-weight: bold; color: {color};")

    layout.addWidget(caption)
    layout.addWidget(value)

    return card, value


# Creates a search box with a magnifier icon inside.
def make_search_box(placeholder):
    box = QLineEdit()
    box.setPlaceholderText(placeholder)
    box.setClearButtonEnabled(True)
    box.addAction(Theme.icon("search"), QLineEdit.ActionPosition.LeadingPosition)
    box.setMinimumHeight(40)
    return box


# A label showing the LocBank logo at the given width.
def make_logo_label(width):
    label = QLabel()
    label.setPixmap(Theme.logo_pixmap(width))
    label.setAlignment(Qt.AlignmentFlag.AlignCenter)
    return label


# STATUS BADGE (Active = green, Inactive = red)
def status_color(status):
    return Theme.GREEN if status == "Active" else Theme.RED


class StatusBadge(QLabel):

    def __init__(self, status=""):
        super().__init__()
        self.set_status(status)

    def set_status(self, status):
        color = status_color(status)
        self.setText(f"●  {status}")
        self.setStyleSheet(
            f"color: {color}; background-color: {color}22;"
            "border-radius: 11px; padding: 3px 12px; font-weight: bold;"
            "font-size: 12px;"
        )
        self.setSizePolicy(QSizePolicy.Policy.Maximum,
                           QSizePolicy.Policy.Fixed)


# AVATAR (round profile picture)
def circular_pixmap(source, size):

    source = source.scaled(
        size, size,
        Qt.AspectRatioMode.KeepAspectRatioByExpanding,
        Qt.TransformationMode.SmoothTransformation
    )

    result = QPixmap(size, size)
    result.fill(Qt.GlobalColor.transparent)

    painter = QPainter(result)
    painter.setRenderHint(QPainter.RenderHint.Antialiasing)

    path = QPainterPath()
    path.addEllipse(QRectF(0, 0, size, size))
    painter.setClipPath(path)

    painter.drawPixmap(
        (size - source.width()) // 2, (size - source.height()) // 2, source
    )
    painter.end()

    return result


class AvatarLabel(QLabel):

    # Shows a profile photo, or the placeholder icon when there is none.
    def __init__(self, size=96):
        super().__init__()
        self.diameter = size
        self.setFixedSize(size, size)
        self.set_photo(None)

    def set_photo(self, path):

        photo = QPixmap(str(path)) if path else QPixmap()

        if photo.isNull():
            photo = Theme.pixmap("avatar")

        self.setPixmap(circular_pixmap(photo, self.diameter))


# Crops the picture to a centered square, shrinks it, and saves it as PNG.
# Returns True when the picture could be read and saved.
def save_profile_photo(source_path, destination_path, size=256):

    image = QImage(str(source_path))

    if image.isNull():
        return False

    side = min(image.width(), image.height())
    image = image.copy(
        (image.width() - side) // 2, (image.height() - side) // 2, side, side
    )
    image = image.scaled(
        size, size,
        Qt.AspectRatioMode.IgnoreAspectRatio,
        Qt.TransformationMode.SmoothTransformation
    )

    return image.save(str(destination_path), "PNG")


# TABLES
# A table item that sorts by a number/date instead of by its text.
class SortItem(QTableWidgetItem):

    def __init__(self, text, sort_value):
        super().__init__(text)
        self.sort_value = sort_value

    def __lt__(self, other):
        if isinstance(other, SortItem):
            return self.sort_value < other.sort_value

        return super().__lt__(other)


# Creates a read-only table with the shared look.
def make_table(headers, stretch=True):

    table = QTableWidget()
    table.setColumnCount(len(headers))
    table.setHorizontalHeaderLabels(headers)
    table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
    table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
    table.setSelectionMode(QTableWidget.SelectionMode.SingleSelection)
    table.setAlternatingRowColors(True)
    table.setShowGrid(False)
    table.verticalHeader().setVisible(False)
    table.verticalHeader().setDefaultSectionSize(40)
    table.horizontalHeader().setHighlightSections(False)

    if stretch:
        table.horizontalHeader().setSectionResizeMode(
            QHeaderView.ResizeMode.Stretch
        )

    return table


# Creates a table cell, optionally colored and/or right-aligned.
def make_cell(text, color=None, bold=False, right=False, sort_value=None):

    item = (
        SortItem(text, sort_value) if sort_value is not None
        else QTableWidgetItem(text)
    )

    if color:
        item.setForeground(QColor(color))

    if bold:
        font = item.font()
        font.setBold(True)
        item.setFont(font)

    if right:
        item.setTextAlignment(
            Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter
        )

    return item
