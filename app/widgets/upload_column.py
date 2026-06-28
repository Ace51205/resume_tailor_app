"""Column 1 — Upload Resume."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (
    QFileDialog,
    QFrame,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QScrollArea,
    QSizePolicy,
    QVBoxLayout,
    QWidget,
)

from app.widgets.accordion import AccordionSection
from app.widgets.skill_tags import SkillTagsWidget


class DropZone(QFrame):
    file_dropped = Signal(str)

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setObjectName("dropZone")
        self.setAcceptDrops(True)
        self.setMinimumHeight(130)

        layout = QVBoxLayout(self)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        icon = QLabel("☁")
        icon.setObjectName("dropIcon")
        icon.setAlignment(Qt.AlignmentFlag.AlignCenter)
        hint = QLabel("Drag & drop your resume here")
        hint.setObjectName("dropHint")
        hint.setAlignment(Qt.AlignmentFlag.AlignCenter)
        sub = QLabel("Supports PDF, DOCX")
        sub.setObjectName("dropSub")
        sub.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._browse = QPushButton("Browse Files")
        self._browse.setObjectName("primaryButton")
        self._browse.clicked.connect(self._browse_file)

        layout.addWidget(icon)
        layout.addWidget(hint)
        layout.addWidget(sub)
        layout.addWidget(self._browse, alignment=Qt.AlignmentFlag.AlignCenter)

    def set_enabled(self, enabled: bool) -> None:
        self._browse.setEnabled(enabled)
        self.setEnabled(enabled)

    def dragEnterEvent(self, event) -> None:
        if event.mimeData().hasUrls():
            event.acceptProposedAction()

    def dropEvent(self, event) -> None:
        for url in event.mimeData().urls():
            path = url.toLocalFile()
            if path.lower().endswith((".pdf", ".docx")):
                self.file_dropped.emit(path)
                break

    def _browse_file(self) -> None:
        path, _ = QFileDialog.getOpenFileName(
            self,
            "Open Resume",
            "",
            "Resumes (*.pdf *.docx)",
        )
        if path:
            self.file_dropped.emit(path)


class UploadColumn(QFrame):
    resume_uploaded = Signal(str)
    resume_parsed = Signal(object)
    parse_error = Signal(str)
    cleared = Signal()

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setObjectName("workflowColumn")
        self._file_path = ""
        self._parsed_data: dict[str, Any] | None = None

        root = QVBoxLayout(self)
        root.setContentsMargins(16, 16, 16, 16)
        root.setSpacing(12)

        title = QLabel("1. Upload Resume")
        title.setObjectName("columnTitle")
        root.addWidget(title)

        self._drop = DropZone()
        self._drop.file_dropped.connect(self._on_file_selected)
        root.addWidget(self._drop)

        self._file_card = QFrame()
        self._file_card.setObjectName("fileCard")
        self._file_card.setVisible(False)
        file_row = QHBoxLayout(self._file_card)
        file_row.setContentsMargins(12, 10, 12, 10)
        self._file_icon = QLabel("📄")
        self._file_name = QLabel()
        self._file_name.setObjectName("fileName")
        self._file_size = QLabel()
        self._file_size.setObjectName("fileMeta")
        self._file_check = QLabel("…")
        self._file_check.setObjectName("fileMeta")
        meta_col = QVBoxLayout()
        meta_col.addWidget(self._file_name)
        meta_col.addWidget(self._file_size)
        file_row.addWidget(self._file_icon)
        file_row.addLayout(meta_col, stretch=1)
        file_row.addWidget(self._file_check)
        root.addWidget(self._file_card)

        parsed_header = QHBoxLayout()
        parsed_title = QLabel("Parsed Resume")
        parsed_title.setObjectName("sectionTitle")
        self._status_badge = QLabel("Pending")
        self._status_badge.setObjectName("statusBadgePending")
        parsed_header.addWidget(parsed_title)
        parsed_header.addStretch()
        parsed_header.addWidget(self._status_badge)
        root.addLayout(parsed_header)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setObjectName("columnScroll")
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)

        self._parsed_host = QWidget()
        parsed_layout = QVBoxLayout(self._parsed_host)
        parsed_layout.setContentsMargins(0, 0, 4, 0)
        parsed_layout.setSpacing(8)

        self._contact = AccordionSection("Contact / Name", expanded=True)
        self._contact_body = QLabel()
        self._contact_body.setWordWrap(True)
        self._contact_body.setObjectName("bodyText")
        self._contact.set_content_widget(self._contact_body)

        self._skills_section = AccordionSection("Skills", expanded=True)
        self._skills_tags = SkillTagsWidget()
        self._skills_section.set_content_widget(self._skills_tags)

        self._exp_section = AccordionSection("Experience", expanded=True)
        self._exp_body = QWidget()
        self._exp_layout = QVBoxLayout(self._exp_body)
        self._exp_layout.setContentsMargins(0, 0, 0, 0)
        self._exp_layout.setSpacing(10)
        self._exp_section.set_content_widget(self._exp_body)

        self._edu_section = AccordionSection("Education", expanded=False)
        self._edu_body = QLabel()
        self._edu_body.setWordWrap(True)
        self._edu_body.setObjectName("bodyText")
        self._edu_section.set_content_widget(self._edu_body)

        self._proj_section = AccordionSection("Projects", expanded=False)
        self._proj_body = QLabel()
        self._proj_body.setWordWrap(True)
        self._proj_body.setObjectName("bodyText")
        self._proj_section.set_content_widget(self._proj_body)

        for section in (
            self._contact,
            self._skills_section,
            self._exp_section,
            self._edu_section,
            self._proj_section,
        ):
            parsed_layout.addWidget(section)

        parsed_layout.addStretch()
        scroll.setWidget(self._parsed_host)
        scroll.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        root.addWidget(scroll, stretch=1)

        self._clear_btn = QPushButton("Clear All")
        self._clear_btn.setObjectName("ghostButton")
        self._clear_btn.clicked.connect(self.clear_all)
        root.addWidget(self._clear_btn, alignment=Qt.AlignmentFlag.AlignLeft)

        self._set_empty_state()

    def _on_file_selected(self, path: str) -> None:
        self._file_path = path
        file_path = Path(path)
        size_kb = max(1, file_path.stat().st_size // 1024)
        self._file_name.setText(file_path.name)
        self._file_size.setText(f"{size_kb} KB")
        self._file_card.setVisible(True)
        self._file_check.setText("…")
        self._set_parsing_state(True)
        self._set_status("Parsing…", "statusBadgePending")
        self.resume_uploaded.emit(path)

    def set_parsing(self) -> None:
        self._set_parsing_state(True)
        self._set_status("Parsing…", "statusBadgePending")

    def display_parsed(self, data: dict[str, Any], cached: bool = False, elapsed_ms: float = 0) -> None:
        self._parsed_data = data
        self._set_parsing_state(False)
        self._file_check.setText("✓")
        self._file_check.setObjectName("fileCheck")
        self._file_check.style().unpolish(self._file_check)
        self._file_check.style().polish(self._file_check)

        name = data.get("name", "")
        self._contact_body.setText(name or "—")

        skills = data.get("skills", [])
        self._skills_section.set_title(f"Skills ({len(skills)})")
        self._skills_tags.set_tags(skills, style="blue", max_visible=12)

        while self._exp_layout.count():
            item = self._exp_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        experience = data.get("experience", [])
        for job in experience:
            block = QLabel()
            block.setObjectName("bodyText")
            block.setWordWrap(True)
            block.setTextFormat(Qt.TextFormat.RichText)
            bullets = job.get("bullets") or []
            bullet_text = "<br>".join(f"• {b}" for b in bullets)
            dates = ""
            if job.get("start_date") or job.get("end_date"):
                dates = f"{job.get('start_date', '')} – {job.get('end_date', '')}".strip(" –")
            block.setText(
                f"<b>{job.get('title', '')}</b> — {job.get('company', '')}<br>"
                f"<span style='color:#6B7280'>{dates}</span>"
                + (f"<br>{bullet_text}" if bullet_text else "")
            )
            self._exp_layout.addWidget(block)

        self._exp_section.set_title(f"Experience ({len(experience)})")

        education = data.get("education", [])
        self._edu_section.set_title(f"Education ({len(education)})")
        self._edu_body.setText("\n".join(education) if education else "—")

        projects = data.get("projects", [])
        self._proj_section.set_title(f"Projects ({len(projects)})")
        self._proj_body.setText("\n".join(projects) if projects else "—")

        cache_note = " (cached)" if cached else ""
        ms_note = f" · {elapsed_ms:.0f}ms" if elapsed_ms else ""
        self._set_status(f"Parsed Successfully{cache_note}{ms_note}", "statusBadgeSuccess")
        self.resume_parsed.emit(data)

    def display_error(self, message: str) -> None:
        self._set_parsing_state(False)
        self._file_check.setText("✗")
        self._set_status("Parse Failed", "statusBadgePending")
        self.parse_error.emit(message)

    def clear_all(self) -> None:
        self._file_path = ""
        self._parsed_data = None
        self._file_card.setVisible(False)
        self._set_parsing_state(False)
        self._set_empty_state()
        self.cleared.emit()

    def _set_parsing_state(self, parsing: bool) -> None:
        self._drop.set_enabled(not parsing)
        self._clear_btn.setEnabled(not parsing)

    def _set_status(self, text: str, object_name: str) -> None:
        self._status_badge.setText(text)
        self._status_badge.setObjectName(object_name)
        self._status_badge.style().unpolish(self._status_badge)
        self._status_badge.style().polish(self._status_badge)

    def _set_empty_state(self) -> None:
        self._contact_body.setText("—")
        self._skills_tags.clear()
        self._edu_body.setText("—")
        self._proj_body.setText("—")
        while self._exp_layout.count():
            item = self._exp_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()
        self._skills_section.set_title("Skills")
        self._exp_section.set_title("Experience")
        self._edu_section.set_title("Education")
        self._proj_section.set_title("Projects")
        self._set_status("Pending", "statusBadgePending")

    @property
    def has_resume(self) -> bool:
        return bool(self._file_path)

    @property
    def parsed_data(self) -> dict[str, Any] | None:
        return self._parsed_data
