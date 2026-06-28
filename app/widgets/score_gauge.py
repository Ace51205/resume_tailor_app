"""Circular ATS score gauge."""

from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtGui import QColor, QFont, QPainter, QPen
from PySide6.QtWidgets import QLabel, QVBoxLayout, QWidget


class ScoreGauge(QWidget):
    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._score = 0
        self._status = ""
        self.setMinimumSize(180, 200)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        self._status_label = QLabel("")
        self._status_label.setObjectName("scoreStatus")
        self._status_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addStretch()
        layout.addWidget(self._status_label)

    def set_score(self, score: int, status: str = "") -> None:
        self._score = max(0, min(100, score))
        self._status = status
        self._status_label.setText(status)
        self.update()

    def paintEvent(self, event) -> None:
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        size = min(self.width(), self.height() - 30)
        x = (self.width() - size) // 2
        y = 8
        rect = x, y, size, size

        track_pen = QPen(QColor("#E5E7EB"), 10)
        track_pen.setCapStyle(Qt.PenCapStyle.RoundCap)
        painter.setPen(track_pen)
        painter.drawArc(*rect, 0, 360 * 16)

        score_pen = QPen(QColor("#4F46E5"), 10)
        score_pen.setCapStyle(Qt.PenCapStyle.RoundCap)
        painter.setPen(score_pen)
        span = int(360 * 16 * self._score / 100)
        painter.drawArc(*rect, 90 * 16, -span)

        painter.setPen(QColor("#111827"))
        painter.setFont(QFont("Segoe UI", 10, QFont.Weight.Bold))
        painter.drawText(rect[0], rect[1] + rect[3] // 2 - 24, rect[2], 30, Qt.AlignmentFlag.AlignCenter, "ATS SCORE")

        painter.setFont(QFont("Segoe UI", 26, QFont.Weight.Bold))
        painter.drawText(rect[0], rect[1] + rect[3] // 2, rect[2], 40, Qt.AlignmentFlag.AlignCenter, f"{self._score}/100")

        painter.end()
