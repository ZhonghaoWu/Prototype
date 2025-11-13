"""Celery app configuration and helpers for financial analytics tasks."""
from __future__ import annotations

from celery import Celery
from celery.decorators import set_default_app


def create_celery_app() -> Celery:
    """Create and configure the Celery application instance."""
    app = Celery(
        "financial_tasks",
        broker="redis://localhost:6379/0",
        backend="redis://localhost:6379/0",
        include=["celery_app.tasks"],
    )
    app.conf.update(
        task_serializer="json",
        accept_content=["json"],
        result_serializer="json",
        task_acks_late=True,
        worker_prefetch_multiplier=1,
        timezone="UTC",
        enable_utc=True,
    )
    return app


app = create_celery_app()
set_default_app(app)
