"""Decorator helpers mimicking Celery's API surface."""
from __future__ import annotations

from typing import Callable

from .app import Celery, Task

_default_app: Celery | None = None


def set_default_app(app: Celery) -> None:
    global _default_app
    _default_app = app


def shared_task(func: Callable | None = None, *, name: str | None = None) -> Callable:
    def decorator(target: Callable) -> Task:
        if _default_app is None:
            raise RuntimeError("shared_task used before Celery app was initialized")
        return _default_app.task(name=name)(target)

    if func is not None:
        return decorator(func)
    return decorator
