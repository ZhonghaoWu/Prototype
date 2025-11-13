"""RQ jobs that mirror the Celery financial analytics tasks."""
from __future__ import annotations

from typing import List


def moving_average_job(prices: List[float], window: int = 10) -> float:
    """Simple moving average identical to the Celery implementation."""
    if window <= 0:
        raise ValueError("window must be positive")
    if len(prices) < window:
        raise ValueError("series shorter than window")
    return sum(prices[-window:]) / window


def volatility_job(prices: List[float]) -> float:
    """Naive volatility metric to emulate a heavier calculation."""
    mean = sum(prices) / len(prices)
    variance = sum((p - mean) ** 2 for p in prices) / len(prices)
    return variance ** 0.5
