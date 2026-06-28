"""Skill tag chips."""

from __future__ import annotations

from PySide6.QtWidgets import QLabel, QWidget

from app.widgets.flow_layout import FlowLayout


class SkillTagsWidget(QWidget):
    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._layout = FlowLayout(self, spacing=6)
        self._layout.setContentsMargins(0, 0, 0, 0)

    def set_tags(self, tags: list[str], style: str = "blue", max_visible: int | None = None) -> None:
        while self._layout.count():
            item = self._layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        visible = tags if max_visible is None else tags[:max_visible]
        for tag in visible:
            label = QLabel(tag)
            label.setProperty("tagStyle", style)
            label.setObjectName("skillTag")
            label.setSizePolicy(label.sizePolicy().horizontalPolicy(), label.sizePolicy().verticalPolicy())
            self._layout.addWidget(label)

        if max_visible is not None and len(tags) > max_visible:
            more = QLabel(f"+{len(tags) - max_visible} more")
            more.setObjectName("skillTagMore")
            self._layout.addWidget(more)

        self.updateGeometry()

    def clear(self) -> None:
        self.set_tags([])
