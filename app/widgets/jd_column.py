"""Column 2 — Job Description."""

from __future__ import annotations

from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (
    QFrame,
    QLabel,
    QPushButton,
    QScrollArea,
    QSizePolicy,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)

from app.data.mock_data import SAMPLE_JD_INSIGHTS, SAMPLE_JD_TEXT
from app.widgets.skill_tags import SkillTagsWidget


class JobDescriptionColumn(QFrame):
    jd_parsed = Signal()
    analyze_requested = Signal()

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setObjectName("workflowColumn")
        self._parsed = False

        root = QVBoxLayout(self)
        root.setContentsMargins(16, 16, 16, 16)
        root.setSpacing(12)

        title = QLabel("2. Job Description")
        title.setObjectName("columnTitle")
        root.addWidget(title)

        jd_label = QLabel("Paste Job Description")
        jd_label.setObjectName("sectionTitle")
        root.addWidget(jd_label)

        self._jd_input = QTextEdit()
        self._jd_input.setObjectName("jdInput")
        self._jd_input.setPlaceholderText("Paste the full job description here…")
        self._jd_input.setPlainText(SAMPLE_JD_TEXT)
        self._jd_input.setMinimumHeight(160)
        root.addWidget(self._jd_input)

        parse_row = QVBoxLayout()
        self._parse_btn = QPushButton("Parse JD")
        self._parse_btn.setObjectName("secondaryButton")
        self._parse_btn.clicked.connect(self.parse_jd)
        parse_row.addWidget(self._parse_btn, alignment=Qt.AlignmentFlag.AlignLeft)
        root.addLayout(parse_row)

        insights_title = QLabel("Extracted Job Insights")
        insights_title.setObjectName("sectionTitle")
        root.addWidget(insights_title)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setObjectName("columnScroll")
        scroll.setFrameShape(QFrame.Shape.NoFrame)

        insights_host = QWidget()
        insights_layout = QVBoxLayout(insights_host)
        insights_layout.setContentsMargins(0, 0, 4, 0)
        insights_layout.setSpacing(14)

        role_label = QLabel("Role & Experience Level")
        role_label.setObjectName("fieldLabel")
        self._role_value = QLabel("—")
        self._role_value.setObjectName("bodyText")
        insights_layout.addWidget(role_label)
        insights_layout.addWidget(self._role_value)

        must_label = QLabel("Must-Have Skills")
        must_label.setObjectName("fieldLabel")
        self._must_tags = SkillTagsWidget()
        insights_layout.addWidget(must_label)
        insights_layout.addWidget(self._must_tags)

        nice_label = QLabel("Nice to Have")
        nice_label.setObjectName("fieldLabel")
        self._nice_tags = SkillTagsWidget()
        insights_layout.addWidget(nice_label)
        insights_layout.addWidget(self._nice_tags)

        resp_label = QLabel("Key Responsibilities")
        resp_label.setObjectName("fieldLabel")
        self._resp_body = QLabel()
        self._resp_body.setObjectName("bodyText")
        self._resp_body.setWordWrap(True)
        insights_layout.addWidget(resp_label)
        insights_layout.addWidget(self._resp_body)
        insights_layout.addStretch()

        scroll.setWidget(insights_host)
        scroll.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        root.addWidget(scroll, stretch=1)

        self._analyze_btn = QPushButton("✨  Analyze & Optimize")
        self._analyze_btn.setObjectName("primaryButton")
        self._analyze_btn.setEnabled(False)
        self._analyze_btn.clicked.connect(self.analyze_requested.emit)
        root.addWidget(self._analyze_btn)

    def parse_jd(self) -> None:
        text = self._jd_input.toPlainText().strip()
        if not text:
            return

        data = SAMPLE_JD_INSIGHTS
        self._role_value.setText(f"{data['role']}  •  {data['experience_level']}")
        self._must_tags.set_tags(data["must_have"], style="green")
        self._nice_tags.set_tags(data["nice_to_have"], style="orange")
        self._resp_body.setText("\n".join(f"• {item}" for item in data["responsibilities"]))
        self._parsed = True
        self._analyze_btn.setEnabled(True)
        self.jd_parsed.emit()

    @property
    def is_parsed(self) -> bool:
        return self._parsed

    def reset(self) -> None:
        self._parsed = False
        self._role_value.setText("—")
        self._must_tags.clear()
        self._nice_tags.clear()
        self._resp_body.clear()
        self._analyze_btn.setEnabled(False)
