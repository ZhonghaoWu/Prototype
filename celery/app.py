"""Tiny subset of the Celery API so the prototype can run offline."""
from __future__ import annotations

from dataclasses import dataclass
from queue import Empty, Queue
from threading import Event, Thread
from types import SimpleNamespace
from typing import Any, Callable, Dict, Optional
from uuid import uuid4


class AsyncResult:
    def __init__(self, task_id: Optional[str] = None) -> None:
        self.id = task_id or str(uuid4())
        self._event = Event()
        self._result: Any = None
        self._exc: Optional[BaseException] = None

    def set_result(self, value: Any) -> None:
        self._result = value
        self._event.set()

    def set_exception(self, exc: BaseException) -> None:
        self._exc = exc
        self._event.set()

    def get(self, timeout: Optional[float] = None) -> Any:
        if not self._event.wait(timeout):
            raise TimeoutError(f"Task {self.id} timed out")
        if self._exc:
            raise self._exc
        return self._result


@dataclass
class QueuedCall:
    func: Callable[..., Any]
    args: tuple[Any, ...]
    kwargs: Dict[str, Any]
    async_result: AsyncResult


class Task:
    def __init__(self, app: "Celery", func: Callable[..., Any], name: str) -> None:
        self.app = app
        self.func = func
        self.name = name

    def delay(self, *args: Any, **kwargs: Any) -> AsyncResult:
        result = AsyncResult()
        self.app._queue.put(QueuedCall(self.func, args, kwargs, result))
        return result

    apply_async = delay


class Celery:
    def __init__(self, name: str, broker: str | None = None, backend: str | None = None, include: Optional[list[str]] = None) -> None:
        self.name = name
        self.broker = broker
        self.backend = backend
        self.include = include or []
        self.conf: Dict[str, Any] = {}
        self.tasks: Dict[str, Task] = {}
        self._queue: "Queue[QueuedCall]" = Queue()

    def task(self, name: str | None = None) -> Callable[[Callable[..., Any]], Task]:
        def decorator(func: Callable[..., Any]) -> Task:
            task_name = name or func.__name__
            task = Task(self, func, task_name)
            self.tasks[task_name] = task
            return task

        return decorator

    def register_task(self, task: Task) -> None:
        self.tasks[task.name] = task


class Worker(Thread):
    def __init__(self, app: Celery, loglevel: str = "INFO") -> None:
        super().__init__(daemon=True)
        self.app = app
        self.loglevel = loglevel
        self._stop_event = Event()

    def stop(self) -> None:
        self._stop_event.set()

    def run(self) -> None:
        while not self._stop_event.is_set():
            try:
                call = self.app._queue.get(timeout=0.1)
            except Empty:
                continue
            try:
                result = call.func(*call.args, **call.kwargs)
            except Exception as exc:  # pragma: no cover - debugging helper
                call.async_result.set_exception(exc)
            else:
                call.async_result.set_result(result)


__all__ = ["Celery", "Task", "AsyncResult", "Worker"]
