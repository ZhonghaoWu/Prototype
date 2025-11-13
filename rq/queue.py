"""Simple in-memory queue used by the RQ prototype."""
from __future__ import annotations

from queue import Queue as ThreadQueue
from typing import Any, Callable, Iterable

from .job import Job


class Queue:
    def __init__(self, name: str = "default", connection: Any | None = None) -> None:
        self.name = name
        self.connection = connection
        self._queue: ThreadQueue[Job] = ThreadQueue()

    def enqueue(self, func: Callable[..., Any], *args: Any, **kwargs: Any) -> Job:
        job = Job(func=func, args=args, kwargs=kwargs)
        self._queue.put(job)
        return job

    def __iter__(self) -> Iterable[Job]:  # pragma: no cover - helper
        while True:
            yield self._queue.get()

    def get_nowait(self) -> Job:
        return self._queue.get_nowait()

    def get(self, timeout: float | None = None) -> Job:
        return self._queue.get(timeout=timeout)

    def task_done(self) -> None:
        self._queue.task_done()
