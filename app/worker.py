"""Background worker for non-blocking resume parsing."""

from __future__ import annotations

import asyncio
import traceback

from PySide6.QtCore import QObject, QThread, Signal

from app.config import AppConfig
from parser.pipeline import PipelineConfig, parse_resume


class ParseWorker(QObject):
    finished = Signal(object)
    error = Signal(str)
    stage = Signal(str)

    def __init__(self, file_path: str, app_config: AppConfig) -> None:
        super().__init__()
        self._file_path = file_path
        self._app_config = app_config

    def run(self) -> None:
        try:
            self.stage.emit("Extracting text…")

            async def _parse():
                self.stage.emit("Detecting sections…")
                config = PipelineConfig(
                    llm=self._app_config.to_llm_config(),
                    use_cache=self._app_config.use_cache,
                )
                self.stage.emit("Calling LLM (single pass)…")
                return await parse_resume(self._file_path, config)

            result = asyncio.run(_parse())
            self.finished.emit(result)
        except Exception:
            self.error.emit(traceback.format_exc())


def start_worker(worker: QObject) -> QThread:
    thread = QThread()
    worker.moveToThread(thread)
    thread.started.connect(worker.run)
    worker.finished.connect(thread.quit)
    worker.error.connect(thread.quit)
    thread.start()
    return thread
