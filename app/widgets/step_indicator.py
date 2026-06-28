"""Top workflow step indicator."""

from __future__ import annotations

from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import QFrame, QHBoxLayout, QLabel, QWidget


STEPS = ["Upload Resume", "Job Description", "Results"]


class StepIndicator(QFrame):
    step_clicked = Signal(int)

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setObjectName("stepIndicator")
        self._current = 0
        self._step_labels: list[QLabel] = []
        self._circle_labels: list[QLabel] = []

        row = QHBoxLayout(self)
        row.setContentsMargins(0, 0, 0, 0)
        row.addStretch()

        for index, name in enumerate(STEPS):
            if index > 0:
                line = QFrame()
                line.setObjectName("stepLine")
                line.setFixedWidth(80)
                line.setFixedHeight(2)
                row.addWidget(line)

            step_widget = QFrame()
            step_widget.setObjectName("stepItem")
            step_layout = QHBoxLayout(step_widget)
            step_layout.setContentsMargins(0, 0, 0, 0)
            step_layout.setSpacing(8)

            circle = QLabel(str(index + 1))
            circle.setObjectName("stepCircle")
            circle.setAlignment(Qt.AlignmentFlag.AlignCenter)
            circle.setFixedSize(28, 28)

            label = QLabel(name)
            label.setObjectName("stepLabel")

            self._circle_labels.append(circle)
            self._step_labels.append(label)
            step_layout.addWidget(circle)
            step_layout.addWidget(label)
            row.addWidget(step_widget)

        row.addStretch()
        self.set_step(0)

    def set_step(self, index: int) -> None:
        self._current = max(0, min(len(STEPS) - 1, index))
        for i, (circle, label) in enumerate(zip(self._circle_labels, self._step_labels)):
            active = i <= self._current
            circle.setProperty("active", active)
            label.setProperty("active", active)
            circle.style().unpolish(circle)
            circle.style().polish(circle)
            label.style().unpolish(label)
            label.style().polish(label)
