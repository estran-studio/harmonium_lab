"""Exécution parallèle à mémoire bornée : au plus `window` tâches en vol (les MIDI sont lus en flux)."""

from __future__ import annotations

import hashlib
import os
import pickle
from collections import deque
from concurrent.futures import Executor, Future
from itertools import islice
from pathlib import Path
from typing import Callable, Iterable, Iterator, TypeVar

from .rules import RULES_PATH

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


CACHE_VERSION = "1"


def _shard_key(shard: int) -> str:
    """Un résultat de classement n'est réutilisable que pour les mêmes règles et la même taille de tranche."""
    digest = hashlib.sha256(RULES_PATH.read_bytes()).hexdigest()
    return f"{CACHE_VERSION}:{shard}:{digest}"


def cached_map(
    pool: Executor,
    fn: Callable[[T], R],
    items: Iterable[T],
    cache: Path | None,
    shard: int = 1000,
    window: int = 32,
) -> Iterator[R]:
    """`bounded_map` reprenable : les résultats sont écrits par tranches de `shard` éléments dans `cache`.

    L'ordre de `items` doit être déterministe (ordre de l'archive, filtres fixes). Une tranche déjà
    écrite n'est pas recalculée ; changer `rules.json` invalide toutes les tranches. Écriture atomique :
    un arrêt en cours de calcul ne perd que la tranche en cours.
    """
    if cache is None:
        yield from bounded_map(pool, fn, items, window)
        return
    cache.mkdir(parents=True, exist_ok=True)
    key = _shard_key(shard)
    key_file = cache / "KEY"
    if not key_file.exists() or key_file.read_text() != key:
        for stale in cache.glob("shard-*.pkl"):
            stale.unlink()
        key_file.write_text(key)
    iterator = iter(items)
    index = 0
    while True:
        group = list(islice(iterator, shard))
        if not group:
            return
        path = cache / f"shard-{index:05d}.pkl"
        done: list[R] | None = None
        if path.exists():
            with path.open("rb") as fh:
                size, results = pickle.load(fh)
            if size == len(group):
                done = results
        if done is None:
            done = list(bounded_map(pool, fn, group, window))
            tmp = path.with_suffix(".tmp")
            with tmp.open("wb") as fh:
                pickle.dump((len(group), done), fh, protocol=pickle.HIGHEST_PROTOCOL)
            os.replace(tmp, path)
            print(f"S1: tranche {cache.name}/{index:05d} écrite ({len(group)})", flush=True)
        else:
            print(f"S1: tranche {cache.name}/{index:05d} reprise ({len(group)})", flush=True)
        del group
        yield from done
        index += 1
