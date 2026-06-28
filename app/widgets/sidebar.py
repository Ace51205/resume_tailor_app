"""Left navigation sidebar."""

from __future__ import annotations

from PySide6.QtCore import Signal
from PySide6.QtWidgets import (
    QButtonGroup,
    QFrame,
    QLabel,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

NAV_ITEMS = [
    ("dashboard", "Dashboard", "▦"),
    ("resumes", "Resumes", "📄"),
    ("job_descriptions", "Job Descriptions", "💼"),
    ("history", "History", "🕐"),
    ("templates", "Templates", "📋"),
    ("settings", "Settings", "⚙"),
]


class Sidebar(QFrame):
    navigated = Signal(str)
    dark_mode_toggled = Signal(bool)
    upgrade_clicked = Signal()

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setObjectName("sidebar")
        self.setFixedWidth(220)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 20, 16, 16)
        layout.setSpacing(6)

        brand = QFrame()
        brand.setObjectName("sidebarBrand")
        brand_layout = QVBoxLayout(brand)
        brand_layout.setContentsMargins(4, 0, 4, 12)
        logo_row = QLabel("  A   Resume Tailor")
        logo_row.setObjectName("sidebarLogo")
        subtitle = QLabel("AI Resume Optimizer")
        subtitle.setObjectName("sidebarSubtitle")
        brand_layout.addWidget(logo_row)
        brand_layout.addWidget(subtitle)
        layout.addWidget(brand)

        self._group = QButtonGroup(self)
        self._group.setExclusive(True)
        self._buttons: dict[str, QPushButton] = {}

        for key, label, icon in NAV_ITEMS:
            btn = QPushButton(f"  {icon}   {label}")
            btn.setObjectName("navButton")
            btn.setCheckable(True)
            btn.setCursor(btn.cursor())
            btn.clicked.connect(lambda checked=False, k=key: self.navigated.emit(k))
            self._group.addButton(btn)
            self._buttons[key] = btn
            layout.addWidget(btn)

        self._buttons["dashboard"].setChecked(True)

        layout.addStretch()

        pro_card = QFrame()
        pro_card.setObjectName("proCard")
        pro_layout = QVBoxLayout(pro_card)
        pro_layout.setContentsMargins(14, 14, 14, 14)
        pro_title = QLabel("Pro Plan")
        pro_title.setObjectName("proTitle")
        pro_desc = QLabel("Unlock unlimited tailoring & premium templates.")
        pro_desc.setObjectName("proDesc")
        pro_desc.setWordWrap(True)
        upgrade_btn = QPushButton("Upgrade Now")
        upgrade_btn.setObjectName("upgradeButton")
        upgrade_btn.clicked.connect(self.upgrade_clicked.emit)
        pro_layout.addWidget(pro_title)
        pro_layout.addWidget(pro_desc)
        pro_layout.addWidget(upgrade_btn)
        layout.addWidget(pro_card)

        self._dark_btn = QPushButton("  🌙   Dark Mode")
        self._dark_btn.setObjectName("darkModeButton")
        self._dark_btn.setCheckable(True)
        self._dark_btn.toggled.connect(self.dark_mode_toggled.emit)
        layout.addWidget(self._dark_btn)

    def set_active(self, key: str) -> None:
        if key in self._buttons:
            self._buttons[key].setChecked(True)
