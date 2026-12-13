"""
Make_Icons.py
Creates every icon used by LocBank and saves it in the Icons folder.
Run it once with:  python Make_Icons.py
It also crops the empty margin around the logo so it fits nicely in the windows.
"""
import sys
from pathlib import Path

from PyQt6.QtCore import Qt, QPointF, QRectF
from PyQt6.QtGui import (
    QGuiApplication, QImage, QPainter, QColor, QPen, QPainterPath, QBrush
)

PROJECT = Path(__file__).parent
ICONS = PROJECT / "Icons"
SIZE = 128

GRAY = "#6B7C93"
NAVY = "#0A3A82"
BLUE = "#0A63D8"


# Creates an empty transparent canvas and a smooth painter for it.
def new_canvas():
    image = QImage(SIZE, SIZE, QImage.Format.Format_ARGB32)
    image.fill(Qt.GlobalColor.transparent)
    painter = QPainter(image)
    painter.setRenderHint(QPainter.RenderHint.Antialiasing)
    return image, painter


def pen(color, width=9):
    p = QPen(QColor(color), width)
    p.setCapStyle(Qt.PenCapStyle.RoundCap)
    p.setJoinStyle(Qt.PenJoinStyle.RoundJoin)
    return p


# Draws the almond shape of an eye.
def eye_outline(painter, color):
    path = QPainterPath()
    path.moveTo(10, 64)
    path.quadTo(64, 8, 118, 64)
    path.quadTo(64, 120, 10, 64)
    painter.setPen(pen(color))
    painter.setBrush(Qt.BrushStyle.NoBrush)
    painter.drawPath(path)


def draw_eye_open(painter):
    eye_outline(painter, GRAY)
    painter.setPen(Qt.PenStyle.NoPen)
    painter.setBrush(QColor(GRAY))
    painter.drawEllipse(QPointF(64, 64), 17, 17)


def draw_eye_closed(painter):
    eye_outline(painter, GRAY)
    painter.setPen(Qt.PenStyle.NoPen)
    painter.setBrush(QColor(GRAY))
    painter.drawEllipse(QPointF(64, 64), 17, 17)
    # The slash across the eye.
    painter.setPen(pen("#FFFFFF", 22))
    painter.drawLine(24, 108, 104, 20)
    painter.setPen(pen(GRAY, 9))
    painter.drawLine(24, 108, 104, 20)


def draw_person(painter, head_color, body_color, scale=1.0, dx=0, dy=0):
    painter.save()
    painter.translate(dx, dy)
    painter.scale(scale, scale)
    painter.setPen(Qt.PenStyle.NoPen)
    painter.setBrush(QColor(head_color))
    painter.drawEllipse(QPointF(64, 46), 20, 20)
    body = QPainterPath()
    body.moveTo(24, 112)
    body.quadTo(24, 74, 64, 74)
    body.quadTo(104, 74, 104, 112)
    body.closeSubpath()
    painter.setBrush(QColor(body_color))
    painter.drawPath(body)
    painter.restore()


def draw_admin(painter):
    # A shield with a person inside it.
    shield = QPainterPath()
    shield.moveTo(64, 8)
    shield.lineTo(112, 26)
    shield.lineTo(112, 62)
    shield.quadTo(112, 100, 64, 122)
    shield.quadTo(16, 100, 16, 62)
    shield.lineTo(16, 26)
    shield.closeSubpath()
    painter.setPen(Qt.PenStyle.NoPen)
    painter.setBrush(QColor(NAVY))
    painter.drawPath(shield)
    draw_person(painter, "#FFFFFF", "#FFFFFF", scale=0.56, dx=28, dy=18)


def draw_bell(painter):
    body = QPainterPath()
    body.moveTo(24, 92)
    body.quadTo(40, 82, 40, 52)
    body.quadTo(40, 24, 64, 22)
    body.quadTo(88, 24, 88, 52)
    body.quadTo(88, 82, 104, 92)
    body.closeSubpath()
    painter.setPen(Qt.PenStyle.NoPen)
    painter.setBrush(QColor(NAVY))
    painter.drawPath(body)
    painter.drawEllipse(QPointF(64, 16), 7, 7)
    painter.drawChord(QRectF(50, 88, 28, 28), 180 * 16, 180 * 16)


def draw_avatar(painter):
    painter.setPen(Qt.PenStyle.NoPen)
    painter.setBrush(QColor("#DCE6F3"))
    painter.drawEllipse(QRectF(0, 0, SIZE, SIZE))
    painter.setClipPath(circle_path())
    draw_person(painter, "#8FA4BF", "#8FA4BF", scale=0.95, dx=3, dy=16)


def circle_path():
    path = QPainterPath()
    path.addEllipse(QRectF(0, 0, SIZE, SIZE))
    return path


def draw_search(painter):
    painter.setPen(pen(GRAY, 11))
    painter.setBrush(Qt.BrushStyle.NoBrush)
    painter.drawEllipse(QPointF(54, 54), 32, 32)
    painter.drawLine(78, 78, 110, 110)


def draw_deposit(painter, color=BLUE):
    painter.setPen(pen(color, 12))
    painter.drawLine(64, 12, 64, 78)
    painter.drawLine(36, 52, 64, 80)
    painter.drawLine(92, 52, 64, 80)
    painter.drawLine(18, 108, 110, 108)


def draw_transfer(painter, color=BLUE):
    painter.setPen(pen(color, 12))
    painter.drawLine(16, 44, 108, 44)
    painter.drawLine(84, 20, 110, 44)
    painter.drawLine(84, 68, 110, 44)
    painter.drawLine(112, 88, 20, 88)
    painter.drawLine(44, 64, 18, 88)
    painter.drawLine(44, 112, 18, 88)


def draw_arrow_down(painter):
    painter.setPen(pen(GRAY, 14))
    painter.drawLine(30, 46, 64, 80)
    painter.drawLine(98, 46, 64, 80)


ICON_DRAWERS = {
    "arrow_down": draw_arrow_down,
    "eye_open": draw_eye_open,
    "eye_closed": draw_eye_closed,
    "admin": draw_admin,
    "bell": draw_bell,
    "avatar": draw_avatar,
    "search": draw_search,
    "deposit": draw_deposit,
    "deposit_white": lambda p: draw_deposit(p, "#FFFFFF"),
    "transfer_white": lambda p: draw_transfer(p, "#FFFFFF"),
    "transfer": draw_transfer,
}


# Saves every icon as a PNG file.
def make_icons():
    ICONS.mkdir(exist_ok=True)

    for name, drawer in ICON_DRAWERS.items():
        image, painter = new_canvas()
        drawer(painter)
        painter.end()
        image.save(str(ICONS / f"{name}.png"))
        print("created", f"Icons/{name}.png")


# Removes the empty margin around the logo and saves it in the Icons folder.
def make_logo():
    source = PROJECT / "LocBank_Digital_Banking_Logo.png"

    if not source.exists():
        print("Logo file not found, skipped:", source.name)
        return

    image = QImage(str(source)).convertToFormat(QImage.Format.Format_ARGB32)
    left, top, right, bottom = image.width(), image.height(), 0, 0

    for y in range(image.height()):
        for x in range(image.width()):
            if image.pixelColor(x, y).alpha() > 12:
                left, right = min(left, x), max(right, x)
                top, bottom = min(top, y), max(bottom, y)

    margin = 12
    box = image.copy(
        max(left - margin, 0), max(top - margin, 0),
        min(right - left + 2 * margin, image.width()),
        min(bottom - top + 2 * margin, image.height())
    )
    box.save(str(ICONS / "LocBank_Logo.png"))
    print("created Icons/LocBank_Logo.png")


if __name__ == "__main__":
    app = QGuiApplication(sys.argv)
    make_icons()
    make_logo()
