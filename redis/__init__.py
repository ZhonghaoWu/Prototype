"""Very small Redis stub so the RQ prototype can run offline."""
from __future__ import annotations


class Redis:
    def __init__(self) -> None:
        self._storage = {}

    def ping(self) -> bool:  # pragma: no cover - diagnostic helper
        return True
