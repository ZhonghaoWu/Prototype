"""Simple worker that drains the in-memory queue."""
from __future__ import annotations

from queue import Empty
from threading import Event, Thread
from typing import Iterable, Sequence

from .queue import Queue


class SimpleWorker(Thread):
    def __init__(self, queues: Sequence[Queue]) -> None:
        super().__init__(daemon=True)
        self.queues = list(queues)
        self._stop_event = Event()

    def work(self, burst: bool = False, logging_level: str = "INFO") -> None:
        self.start()
        if burst:
            self.join()
        else:  # pragma: no cover - not used in tests
            try:
                while self.is_alive():
                    self.join(timeout=0.5)
            except KeyboardInterrupt:  # pragma: no cover - manual stop
                self._stop_event.set()

    def run(self) -> None:
        while not self._stop_event.is_set():
            idle = True
            for queue in self.queues:
                try:
                    job = queue._queue.get(timeout=0.1)
                except Empty:
                    continue
                idle = False
                try:
                    job.perform()
                finally:
                    queue._queue.task_done()
            if idle:
                break
