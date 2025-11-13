"""Celery tasks that simulate lightweight financial analytics workloads."""
from __future__ import annotations

from typing import List

from celery import shared_task


@shared_task(name="financial.calculate_moving_average")
def moving_average_task(prices: List[float], window: int = 10) -> float:
    """Calculate a simple moving average for the provided prices."""
    if window <= 0:
        raise ValueError("window must be positive")
    if len(prices) < window:
        raise ValueError("series shorter than window")
    return sum(prices[-window:]) / window


@shared_task(name="financial.calculate_volatility")
def volatility_task(prices: List[float]) -> float:
    """Compute a naive volatility metric (standard deviation)."""
    mean = sum(prices) / len(prices)
    variance = sum((p - mean) ** 2 for p in prices) / len(prices)
    return variance ** 0.5
