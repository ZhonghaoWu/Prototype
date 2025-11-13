"""Utilities for generating dummy financial price series for queue demos."""
from __future__ import annotations

import random
from typing import List


def generate_price_series(length: int = 200, start: float = 100.0) -> List[float]:
    price = start
    series: List[float] = []
    for _ in range(length):
        price += random.uniform(-1.5, 1.5)
        series.append(round(price, 4))
    return series
