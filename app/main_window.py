"""Main application window."""

from __future__ import annotations

from pathlib import Path

from PySide6.QtWidgets import (
    QFrame,
    QHBoxLayout,
    QMainWindow,
    QMessageBox,
    QPushButton,
    QStatusBar,
    QVBoxLayout,
    QWidget,
)

from app.config import AppConfig
from app.worker import ParseWorker, start_worker
from app.widgets.jd_column import JobDescriptionColumn
from app.widgets.results_column import ResultsColumn
from app.widgets.step_indicator import StepIndicator
from app.widgets.upload_column import UploadColumn

STYLESHEET_PATH = Path(__file__).resolve().parent / "styles" / "theme.qss"


class MainWindow(QMainWindow):
    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle("Resume Tailor")
        self.resize(1440, 900)
        self.setMinimumSize(1200, 760)
        self._dark_mode = False
        self._current_step = 0
        self._config = AppConfig.load()
        self._parse_thread = None

        self._load_styles()
        self._build_ui()
        self._connect_signals()

    def _load_styles(self) -> None:
        if STYLESHEET_PATH.exists():
            self.setStyleSheet(STYLESHEET_PATH.read_text(encoding="utf-8"))

    def _build_ui(self) -> None:
        central = QWidget()
        central.setObjectName("centralRoot")
        self.setCentralWidget(central)

        root = QVBoxLayout(central)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        top_bar = QFrame()
        top_bar.setObjectName("topBar")
        top_bar.setFixedHeight(64)
        top_row = QHBoxLayout(top_bar)
        top_row.setContentsMargins(20, 0, 20, 0)

        self._steps = StepIndicator()
        top_row.addStretch()
        top_row.addWidget(self._steps)
        top_row.addStretch()

        theme_btn = QPushButton("☀")
        theme_btn.setObjectName("iconButton")
        theme_btn.setToolTip("Toggle theme")
        theme_btn.clicked.connect(self._toggle_theme)

        top_row.addWidget(theme_btn)
        root.addWidget(top_bar)

        columns = QHBoxLayout()
        columns.setContentsMargins(16, 16, 16, 16)
        columns.setSpacing(14)

        self._upload = UploadColumn()
        self._jd = JobDescriptionColumn()
        self._results = ResultsColumn()

        columns.addWidget(self._upload, stretch=1)
        columns.addWidget(self._jd, stretch=1)
        columns.addWidget(self._results, stretch=1)
        root.addLayout(columns, stretch=1)

        status = QStatusBar()
        self.setStatusBar(status)
        status.showMessage("Ready — upload a resume to begin.")

    def _connect_signals(self) -> None:
        self._upload.resume_uploaded.connect(self._start_parse)
        self._upload.resume_parsed.connect(lambda _: self._set_step(0))
        self._upload.parse_error.connect(self._on_parse_error)
        self._upload.cleared.connect(self._on_cleared)

        self._jd.jd_parsed.connect(lambda: self._set_step(1))
        self._jd.analyze_requested.connect(self._on_analyze)

        self._results.download_requested.connect(
            lambda path: self.statusBar().showMessage(f"Save path selected: {path}", 4000)
        )

    def _start_parse(self, path: str) -> None:
        self.statusBar().showMessage(f"Parsing {Path(path).name}…")
        worker = ParseWorker(path, self._config)
        worker.stage.connect(lambda msg: self.statusBar().showMessage(msg))
        worker.finished.connect(self._on_parse_finished)
        worker.error.connect(self._on_parse_worker_error)
        self._parse_thread = start_worker(worker)

    def _on_parse_finished(self, result: object) -> None:
        from parser.pipeline import PipelineResult

        if not isinstance(result, PipelineResult):
            return
        self._upload.display_parsed(
            result.resume,
            cached=result.cached,
            elapsed_ms=result.elapsed_ms,
        )
        cache_note = "cache hit" if result.cached else "fresh parse"
        self.statusBar().showMessage(
            f"Parse complete ({cache_note}, {result.elapsed_ms:.0f}ms)",
            5000,
        )
        self._parse_thread = None

    def _on_parse_worker_error(self, message: str) -> None:
        self._upload.display_error(message)
        QMessageBox.critical(self, "Parse failed", message)
        self.statusBar().showMessage("Parse failed.", 5000)
        self._parse_thread = None

    def _on_parse_error(self, message: str) -> None:
        self.statusBar().showMessage("Parse failed.", 5000)

    def _on_cleared(self) -> None:
        self._jd.reset()
        self._results.reset()
        self._set_step(0)
        self.statusBar().showMessage("Cleared. Upload a new resume to begin.", 4000)

    def _on_analyze(self) -> None:
        if not self._upload.has_resume:
            QMessageBox.warning(self, "Resume required", "Please upload a resume first.")
            return
        if self._upload.parsed_data is None:
            QMessageBox.warning(self, "Parsing incomplete", "Wait for resume parsing to finish.")
            return
        if not self._jd.is_parsed:
            QMessageBox.warning(self, "Job description required", "Click Parse JD first.")
            return

        self._results.show_results()
        self._set_step(2)
        self.statusBar().showMessage("Analysis complete — review results and download.", 5000)

    def _set_step(self, index: int) -> None:
        self._current_step = index
        self._steps.set_step(index)

    def _set_dark_mode(self, enabled: bool) -> None:
        self._dark_mode = enabled
        self.setProperty("dark", enabled)
        self.centralWidget().setProperty("dark", enabled)
        self.style().unpolish(self)
        self.style().polish(self)
        self.centralWidget().style().unpolish(self.centralWidget())
        self.centralWidget().style().polish(self.centralWidget())

    def _toggle_theme(self) -> None:
        self._set_dark_mode(not self._dark_mode)
