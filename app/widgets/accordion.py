"""Collapsible accordion section."""

from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QFrame, QHBoxLayout, QLabel, QPushButton, QVBoxLayout, QWidget


class AccordionSection(QFrame):
    def __init__(
        self,
        title: str,
        parent: QWidget | None = None,
        expanded: bool = False,
    ) -> None:
        super().__init__(parent)
        self.setObjectName("accordionSection")
        self._expanded = expanded

        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        header = QFrame()
        header.setObjectName("accordionHeader")
        header_row = QHBoxLayout(header)
        header_row.setContentsMargins(12, 10, 12, 10)

        self._toggle = QPushButton()
        self._toggle.setObjectName("accordionToggle")
        self._toggle.setFixedSize(22, 22)
        self._toggle.setCursor(Qt.CursorShape.PointingHandCursor)
        self._toggle.clicked.connect(self.toggle)

        self._title = QLabel(title)
        self._title.setObjectName("accordionTitle")

        header_row.addWidget(self._toggle)
        header_row.addWidget(self._title, stretch=1)

        self._body = QFrame()
        self._body.setObjectName("accordionBody")
        self._body_layout = QVBoxLayout(self._body)
        self._body_layout.setContentsMargins(14, 4, 14, 12)
        self._body_layout.setSpacing(8)

        root.addWidget(header)
        root.addWidget(self._body)
        self._update_state()

    def set_content_widget(self, widget: QWidget) -> None:
        while self._body_layout.count():
            item = self._body_layout.takeAt(0)
            if item.widget():
                item.widget().setParent(None)
        self._body_layout.addWidget(widget)

    def set_title(self, title: str) -> None:
        self._title.setText(title)

    def set_expanded(self, expanded: bool) -> None:
        self._expanded = expanded
        self._update_state()

    def toggle(self) -> None:
        self.set_expanded(not self._expanded)

    def _update_state(self) -> None:
        self._body.setVisible(self._expanded)
        self._toggle.setText("▼" if self._expanded else "▶")
