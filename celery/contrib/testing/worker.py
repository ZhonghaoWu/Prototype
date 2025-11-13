"""Context manager that spins a background worker thread."""
from __future__ import annotations

from contextlib import contextmanager

from ...app import Celery, Worker


@contextmanager
def start_worker(app: Celery, pool: str = "solo", loglevel: str = "INFO"):
    worker = Worker(app, loglevel=loglevel)
    worker.start()
    try:
        yield worker
    finally:
        worker.stop()
        worker.join()
