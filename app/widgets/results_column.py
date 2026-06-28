"""Column 3 — Results."""

from __future__ import annotations

from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (
    QFileDialog,
    QFrame,
    QHBoxLayout,
    QLabel,
    QMessageBox,
    QProgressBar,
    QPushButton,
    QScrollArea,
    QSizePolicy,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)

from app.data.mock_data import SAMPLE_RESULTS
from app.widgets.score_gauge import ScoreGauge
from app.widgets.skill_tags import SkillTagsWidget


class ResultsColumn(QFrame):
    download_requested = Signal(str)

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setObjectName("workflowColumn")
        self._has_results = False

        root = QVBoxLayout(self)
        root.setContentsMargins(16, 16, 16, 16)
        root.setSpacing(12)

        title = QLabel("3. Results")
        title.setObjectName("columnTitle")
        root.addWidget(title)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setObjectName("columnScroll")
        scroll.setFrameShape(QFrame.Shape.NoFrame)

        host = QWidget()
        layout = QVBoxLayout(host)
        layout.setContentsMargins(0, 0, 4, 0)
        layout.setSpacing(14)

        self._gauge = ScoreGauge()
        layout.addWidget(self._gauge, alignment=Qt.AlignmentFlag.AlignHCenter)

        breakdown_title = QLabel("Match Breakdown")
        breakdown_title.setObjectName("sectionTitle")
        layout.addWidget(breakdown_title)

        self._bars: dict[str, QProgressBar] = {}
        for label in ("Skills Match", "Experience Match", "Keyword Match", "Overall Match"):
            row = QVBoxLayout()
            row.setSpacing(4)
            lbl = QLabel(label)
            lbl.setObjectName("fieldLabel")
            bar = QProgressBar()
            bar.setObjectName("matchBar")
            bar.setRange(0, 100)
            bar.setValue(0)
            bar.setFormat("%p%")
            bar.setTextVisible(True)
            self._bars[label] = bar
            row.addWidget(lbl)
            row.addWidget(bar)
            layout.addLayout(row)

        missing_title = QLabel("Missing / Weak Skills")
        missing_title.setObjectName("sectionTitle")
        self._missing_tags = SkillTagsWidget()
        layout.addWidget(missing_title)
        layout.addWidget(self._missing_tags)

        preview_title = QLabel("Tailored Resume (Preview)")
        preview_title.setObjectName("sectionTitle")
        self._preview = QTextEdit()
        self._preview.setObjectName("previewBox")
        self._preview.setReadOnly(True)
        self._preview.setMinimumHeight(180)
        layout.addWidget(preview_title)
        layout.addWidget(self._preview)

        self._placeholder = QLabel("Upload a resume and run Analyze & Optimize to see results.")
        self._placeholder.setObjectName("placeholderText")
        self._placeholder.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._placeholder.setWordWrap(True)
        layout.addWidget(self._placeholder)

        layout.addStretch()
        scroll.setWidget(host)
        scroll.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        root.addWidget(scroll, stretch=1)

        btn_row = QHBoxLayout()
        self._docx_btn = QPushButton("Download DOCX")
        self._docx_btn.setObjectName("primaryButton")
        self._pdf_btn = QPushButton("Download PDF")
        self._pdf_btn.setObjectName("secondaryButton")
        self._docx_btn.setEnabled(False)
        self._pdf_btn.setEnabled(False)
        self._docx_btn.clicked.connect(lambda: self._download("docx"))
        self._pdf_btn.clicked.connect(lambda: self._download("pdf"))
        btn_row.addWidget(self._docx_btn)
        btn_row.addWidget(self._pdf_btn)
        root.addLayout(btn_row)

        self._set_empty_state()

    def show_results(self) -> None:
        data = SAMPLE_RESULTS
        self._gauge.set_score(data["ats_score"], data["status"])
        for label, value in data["breakdown"].items():
            if label in self._bars:
                self._bars[label].setValue(value)
        self._missing_tags.set_tags(data["missing_skills"], style="red")
        self._preview.setPlainText(data["preview"])
        self._placeholder.setVisible(False)
        self._has_results = True
        self._docx_btn.setEnabled(True)
        self._pdf_btn.setEnabled(True)

    def reset(self) -> None:
        self._set_empty_state()

    def _set_empty_state(self) -> None:
        self._gauge.set_score(0, "")
        for bar in self._bars.values():
            bar.setValue(0)
        self._missing_tags.clear()
        self._preview.clear()
        self._placeholder.setVisible(True)
        self._has_results = False
        self._docx_btn.setEnabled(False)
        self._pdf_btn.setEnabled(False)

    def _download(self, fmt: str) -> None:
        if not self._has_results:
            return
        path, _ = QFileDialog.getSaveFileName(
            self,
            f"Save as {fmt.upper()}",
            f"tailored_resume.{fmt}",
            f"{fmt.upper()} (*.{fmt})",
        )
        if path:
            QMessageBox.information(
                self,
                "Download",
                f"Export to {fmt.upper()} will be available in a future version.\n\nSelected path:\n{path}",
            )
            self.download_requested.emit(path)
