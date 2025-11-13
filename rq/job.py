"""In-memory representation of a queued job."""
from __future__ import annotations

import time
from dataclasses import dataclass, field
from typing import Any, Callable
from uuid import uuid4


@dataclass
class Job:
    func: Callable[..., Any]
    args: tuple[Any, ...]
    kwargs: dict[str, Any]
    id: str = field(default_factory=lambda: str(uuid4()))
    enqueued_at: float = field(default_factory=time.time)
    result: Any | None = None
    _finished: bool = False

    def perform(self) -> Any:
        self.result = self.func(*self.args, **self.kwargs)
        self._finished = True
        return self.result

    @property
    def is_finished(self) -> bool:
        return self._finished

    def refresh(self) -> None:
        """Compatibility no-op."""
        return None
