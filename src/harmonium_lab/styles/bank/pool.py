"""Exécution parallèle à mémoire bornée : au plus `window` tâches en vol (les MIDI sont lus en flux)."""

from __future__ import annotations

from collections import deque
from concurrent.futures import Executor, Future
from typing import Callable, Iterable, Iterator, TypeVar

T = TypeVar("T")
R = TypeVar("R")


def bounded_map(
    pool: Executor, fn: Callable[[T], R], items: Iterable[T], window: int = 32
) -> Iterator[R]:
    """Comme `pool.map`, ordre conservé, sans consommer tout `items` d'avance."""
    pending: deque[Future[R]] = deque()
    for item in items:
        pending.append(pool.submit(fn, item))
        if len(pending) >= window:
            yield pending.popleft().result()
    while pending:
        yield pending.popleft().result()
