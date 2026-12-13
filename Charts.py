import math

from PyQt6.QtWidgets import QWidget
from PyQt6.QtGui import (
    QPainter, QColor, QPen, QFont, QLinearGradient
)
from PyQt6.QtCore import Qt, QRectF

import Theme

IN_TOP, IN_BOTTOM = QColor("#2D8CFF"), QColor("#0A4FB8")
OUT_TOP, OUT_BOTTOM = QColor("#FFC46B"), QColor("#E08A00")


# Rounds a number up to a clean value for the top of the chart.
def nice_ceiling(peak):
    magnitude = 10 ** math.floor(math.log10(peak))

    for factor in (1, 2, 4, 8, 10):
        if factor * magnitude >= peak:
            return factor * magnitude

    return 10 * magnitude


# Shortens large numbers for the axis labels (1500 -> 1.5K).
def short(value):
    if value >= 1000000:
        return f"{value / 1000000:.1f}M".replace(".0M", "M")

    if value >= 1000:
        return f"{value / 1000:.1f}K".replace(".0K", "K")

    return f"{value:.0f}"



class ActivityChart(QWidget):

    # Draws grouped bars for money in and money out per month.
    # Move the mouse over a month to see its exact amounts.
    def __init__(self):
        super().__init__()

        # List of (month label, money in, money out).
        self.data = []
        self.hover_index = -1

        self.setMinimumHeight(240)
        self.setMouseTracking(True)


    def set_data(self, data):
        self.data = data
        self.update()


    # The rectangle where the bars are drawn.
    def plot_area(self):
        return QRectF(52, 40, self.width() - 52 - 14, self.height() - 40 - 30)


    def mouseMoveEvent(self, event):
        plot = self.plot_area()
        index = -1

        if self.data and plot.left() <= event.position().x() <= plot.right():
            group_width = plot.width() / len(self.data)
            index = int((event.position().x() - plot.left()) // group_width)

        if index != self.hover_index:
            self.hover_index = index
            self.update()


    def leaveEvent(self, event):
        self.hover_index = -1
        self.update()


    def paintEvent(self, event):

        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setFont(QFont("Segoe UI", 9))

        plot = self.plot_area()
        muted = QColor(Theme.MUTED)

        self.draw_legend(painter, muted)

        peak = max([max(i, o) for _, i, o in self.data] + [0])

        if peak <= 0:
            painter.setPen(muted)
            painter.drawText(
                plot, Qt.AlignmentFlag.AlignCenter,
                "No activity in the last 6 months"
            )
            return

        ceiling = nice_ceiling(peak)

        self.draw_grid(painter, plot, ceiling, muted)
        self.draw_bars(painter, plot, ceiling, muted)

        if self.hover_index >= 0:
            self.draw_tooltip(painter, plot)


    def draw_legend(self, painter, muted):
        painter.setPen(Qt.PenStyle.NoPen)

        for x, color, text in ((52, IN_TOP, "Money In"),
                               (146, OUT_BOTTOM, "Money Out")):
            painter.setBrush(color)
            painter.drawRoundedRect(QRectF(x, 12, 12, 12), 3, 3)
            painter.setPen(muted)
            painter.drawText(
                QRectF(x + 18, 8, 72, 20),
                Qt.AlignmentFlag.AlignVCenter, text
            )
            painter.setPen(Qt.PenStyle.NoPen)


    def draw_grid(self, painter, plot, ceiling, muted):

        for step in range(5):
            y = plot.bottom() - plot.height() * step / 4

            pen = QPen(QColor("#E3EAF4"), 1)

            if step > 0:
                pen.setStyle(Qt.PenStyle.DashLine)

            painter.setPen(pen)
            painter.drawLine(int(plot.left()), int(y), int(plot.right()), int(y))

            painter.setPen(muted)
            painter.drawText(
                QRectF(0, y - 9, plot.left() - 8, 18),
                Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter,
                short(ceiling * step / 4)
            )


    def draw_bars(self, painter, plot, ceiling, muted):

        group_width = plot.width() / len(self.data)
        bar_width = min(group_width * 0.26, 30)

        for index, (label, money_in, money_out) in enumerate(self.data):

            center = plot.left() + group_width * (index + 0.5)

            # Soft highlight behind the month under the mouse.
            if index == self.hover_index:
                painter.setPen(Qt.PenStyle.NoPen)
                painter.setBrush(QColor(10, 99, 216, 18))
                painter.drawRoundedRect(
                    QRectF(center - group_width / 2 + 4, plot.top() - 6,
                           group_width - 8, plot.height() + 6), 8, 8
                )

            for offset, value, top, bottom in (
                (-bar_width - 1, money_in, IN_TOP, IN_BOTTOM),
                (1, money_out, OUT_TOP, OUT_BOTTOM)
            ):
                height = plot.height() * value / ceiling

                if height <= 0:
                    continue

                rect = QRectF(
                    center + offset, plot.bottom() - height, bar_width, height
                )
                gradient = QLinearGradient(rect.topLeft(), rect.bottomLeft())
                gradient.setColorAt(0, top)
                gradient.setColorAt(1, bottom)

                # The bar is drawn slightly too tall and clipped at the axis,
                # so only the top corners look rounded.
                rect.setHeight(rect.height() + 6)

                painter.save()
                painter.setClipRect(QRectF(0, 0, self.width(), plot.bottom()))
                painter.setPen(Qt.PenStyle.NoPen)
                painter.setBrush(gradient)
                painter.drawRoundedRect(rect, 5, 5)
                painter.restore()

            font = painter.font()
            font.setBold(index == len(self.data) - 1)
            painter.setFont(font)

            painter.setPen(
                QColor(Theme.NAVY) if index == len(self.data) - 1 else muted
            )
            painter.drawText(
                QRectF(center - group_width / 2, plot.bottom() + 6,
                       group_width, 18),
                Qt.AlignmentFlag.AlignCenter, label
            )

            font.setBold(False)
            painter.setFont(font)


    def draw_tooltip(self, painter, plot):

        label, money_in, money_out = self.data[self.hover_index]

        lines = [label, f"In:  ₱{money_in:,.2f}", f"Out: ₱{money_out:,.2f}"]
        box_width, box_height = 160, 66

        group_width = plot.width() / len(self.data)
        center = plot.left() + group_width * (self.hover_index + 0.5)

        x = min(max(center - box_width / 2, 4), self.width() - box_width - 4)
        box = QRectF(x, 4, box_width, box_height)

        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QColor(Theme.NAVY))
        painter.drawRoundedRect(box, 8, 8)

        painter.setPen(QColor("white"))

        for number, text in enumerate(lines):
            font = painter.font()
            font.setBold(number == 0)
            painter.setFont(font)
            painter.drawText(
                QRectF(box.left() + 12, box.top() + 6 + number * 18,
                       box_width - 20, 18),
                Qt.AlignmentFlag.AlignVCenter, text
            )

        font = painter.font()
        font.setBold(False)
        painter.setFont(font)