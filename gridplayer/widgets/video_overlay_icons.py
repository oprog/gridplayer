import math

from PyQt5.QtCore import QRect, Qt
from PyQt5.QtGui import QBrush, QColor, QPainter, QPainterPath, QPen


def draw_volume_on(rect, painter, color_fg, color_bg):
    draw_volume_off(rect, painter, color_fg, color_bg)

    painter.fillRect(
        rect.x() + 5 + 6 + 3, rect.y() + 6, 4, rect.height() - 12, color_fg
    )


def draw_volume_off(rect, painter, color_fg, color_bg):
    painter.setRenderHint(QPainter.Antialiasing, True)

    path = QPainterPath()

    path.moveTo(rect.x() + 5, round(rect.height() / 2) - 3)

    path.lineTo(rect.x() + 5 + 3, round(rect.height() / 2) - 3)
    path.lineTo(rect.x() + 5 + 6, 4)
    path.lineTo(rect.x() + 5 + 6, rect.height() - 4)
    path.lineTo(rect.x() + 5 + 3, round(rect.height() / 2) + 3)
    path.lineTo(rect.x() + 5, round(rect.height() / 2) + 3)

    path.lineTo(rect.x() + 5, round(rect.height() / 2) - 3)

    painter.setPen(Qt.NoPen)
    painter.fillPath(path, QBrush(color_fg))


def draw_play(rect, painter, color_fg, color_bg):
    painter.setRenderHint(QPainter.Antialiasing, True)

    path = QPainterPath()

    path.moveTo(rect.x() + 5, rect.y() + 4)
    path.lineTo(rect.width() - 5, round(rect.height() / 2))
    path.lineTo(rect.x() + 5, rect.height() - 4)
    path.lineTo(rect.x() + 5, rect.y() + 4)

    painter.setPen(Qt.NoPen)
    painter.fillPath(path, QBrush(color_fg))


def draw_next(rect, painter, color_fg, color_bg):
    painter.setRenderHint(QPainter.Antialiasing, True)

    path = QPainterPath()

    path.moveTo(rect.x() + 5, rect.y() + 4)
    path.lineTo(rect.x() + 14, round(rect.height() / 2))
    path.lineTo(rect.x() + 5, rect.height() - 4)
    path.lineTo(rect.x() + 5, rect.y() + 4)

    painter.setPen(Qt.NoPen)
    painter.fillPath(path, QBrush(color_fg))

    painter.fillRect(rect.x() + 15, rect.y() + 4, 3, rect.height() - 8, color_fg)


def draw_pause(rect, painter, color_fg, color_bg):
    painter.fillRect(rect.x() + 5, rect.y() + 4, 5, rect.height() - 8, color_fg)
    painter.fillRect(rect.width() - 5 - 5, rect.y() + 4, 5, rect.height() - 8, color_fg)


def draw_cross(rect, painter, color_fg, color_bg):
    painter.setRenderHint(QPainter.Antialiasing, True)
    painter.setPen(QPen(color_fg, 4))

    line_len = round(math.sqrt((rect.width() - 10) ** 2 + (rect.width() - 10) ** 2))

    painter.drawLine(
        rect.x() + 5,
        rect.y() + 5,
        rect.x() + line_len,
        rect.y() + line_len,
    )
    painter.drawLine(
        rect.x() + line_len,
        rect.y() + 5,
        rect.x() + 5,
        rect.y() + line_len,
    )


def draw_trash(rect, painter, color_fg, color_bg):
    # handle, lid
    painter.fillRect(rect.x() + 9, rect.y() + 3, 5, 2, color_fg)
    painter.fillRect(rect.x() + 5, rect.y() + 5, 13, 2, color_fg)

    # body
    body_height = rect.height() - 8 - 4
    painter.fillRect(rect.x() + 6, rect.y() + 8, 11, body_height, color_fg)

    # slits
    for slit_x in (8, 11, 14):
        painter.fillRect(rect.x() + slit_x, rect.y() + 10, 1, body_height - 4, color_bg)


def draw_flag(rect, painter, color_fg, color_bg):
    # pole
    painter.fillRect(rect.x() + 6, rect.y() + 3, 2, rect.height() - 6, color_fg)

    # banner with a notched fly end
    painter.setRenderHint(QPainter.Antialiasing, True)

    path = QPainterPath()

    path.moveTo(rect.x() + 8, rect.y() + 4)
    path.lineTo(rect.x() + 18, rect.y() + 4)
    path.lineTo(rect.x() + 15, rect.y() + 8)
    path.lineTo(rect.x() + 18, rect.y() + 12)
    path.lineTo(rect.x() + 8, rect.y() + 12)
    path.lineTo(rect.x() + 8, rect.y() + 4)

    painter.setPen(Qt.NoPen)
    painter.fillPath(path, QBrush(color_fg))


def draw_star(rect, painter, color_fg, color_bg):
    painter.setRenderHint(QPainter.Antialiasing, True)

    center_x = rect.x() + rect.width() / 2
    center_y = rect.y() + rect.height() / 2 + 0.5
    outer_r = min(rect.width(), rect.height()) / 2 - 3
    inner_r = outer_r * 0.45

    path = QPainterPath()

    # 10 vertices alternating outer/inner, first one pointing straight up
    for i in range(10):
        radius = outer_r if i % 2 == 0 else inner_r
        angle = math.radians(-90 + i * 36)
        x = center_x + radius * math.cos(angle)
        y = center_y + radius * math.sin(angle)

        if i == 0:
            path.moveTo(x, y)
        else:
            path.lineTo(x, y)

    path.closeSubpath()

    painter.setPen(Qt.NoPen)
    painter.fillPath(path, QBrush(color_fg))


def draw_spin_circle(
    rect: QRect, painter: QPainter, color_fg: QColor, color_bg: QColor, spin: int
):
    painter.setRenderHint(QPainter.Antialiasing, True)

    rect_spin = rect.adjusted(5, 5, -5, -5)

    painter.setPen(QPen(color_fg, 4))
    painter.drawArc(rect_spin, 0, 16 * 360)

    painter.setPen(QPen(color_bg, 2))
    painter.drawArc(rect_spin, -spin * 16, 16 * 90)
