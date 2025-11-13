"""A minimal Celery-inspired task queue used for offline prototyping."""
from __future__ import annotations

from .app import Celery, Task, AsyncResult
from .decorators import shared_task

__all__ = ["Celery", "Task", "AsyncResult", "shared_task"]
