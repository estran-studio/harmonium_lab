"""PDMX (Zenodo 15571083, partitions MuseScore du domaine public, CC0 / CC BY 4.0) : MIDI + genre déclaré.

`PDMX.csv` porte, par partition, les genres choisis par l'auteur sur MuseScore (`genres`), des étiquettes
libres (`tags`), le titre et les programmes GM des pistes (`tracks`). Étiquette **déclarative et
hétérogène** (171 276 partitions sans genre) : groupe `pd` (genres + étiquettes libres) et `ti`
(titre), jamais un genre fiable à lui seul. Sous-ensemble `no_license_conflict`. Les partitions sont des
arrangements d'amateurs (piano, ensembles) : seules celles qui ont une basse GM, une batterie ou un
comping polyphonique passent `lmd.extract`. Un MIDI par partition ; l'auteur n'est pas conservé.
"""

from __future__ import annotations

import csv
import re
import tarfile
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from typing import Iterator

from ..bank.pool import cached_map
from ..bank.rules import Decision, Physical, Signals, decide, label_only, load_rules
from ..core import Piece
from .lmd import extract

MIN_TRACKS = 2


def _tokens(text: str) -> list[str]:
    return [t for t in re.split(r"[-\s]+", text.lower()) if t and t != "na"]


def rows(csv_path: Path) -> Iterator[dict[str, str]]:
    csv.field_size_limit(10**9)
    with csv_path.open(newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            if row.get("subset:no_license_conflict") != "True":
                continue
            if int(row["n_tracks"] or 0) < MIN_TRACKS:
                continue
            yield row


def signals_of(row: dict[str, str]) -> Signals:
    return Signals(pd=[*_tokens(row["genres"]), *_tokens(row["tags"])], ti=row["title"])


def _work(args):
    data, pid, sig = args
    rules = load_rules()

    def decide_fn(phys: Physical, text: str) -> Decision:
        sig.mx = text
        return decide(sig, phys, rules)

    return extract(data, pid, decide_fn, source="pdmx")


def pieces(
    csv_path: Path,
    mid_archive: Path,
    workers: int = 3,
    journal: list[dict] | None = None,
    counts: dict | None = None,
    cache: Path | None = None,
) -> Iterator[Piece]:
    rules = load_rules()
    counts = counts if counts is not None else {}
    wanted: dict[str, tuple[str, Signals]] = {}
    for row in rows(csv_path):
        counts["scanned"] = counts.get("scanned", 0) + 1
        sig = signals_of(row)
        scored = label_only(sig, rules)
        if not scored or max(v[0] for v in scored.values()) < rules["prefilter"]:
            counts["no_label_signal"] = counts.get("no_label_signal", 0) + 1
            continue
        wanted[row["mid"].lstrip("./")] = (Path(row["mid"]).stem, sig)

    def candidates() -> Iterator[tuple]:
        with tarfile.open(mid_archive, "r|gz") as tar:
            for member in tar:
                key = member.name.lstrip("./")
                if not member.isfile() or key not in wanted:
                    continue
                pid, sig = wanted[key]
                yield (tar.extractfile(member).read(), pid, sig)  # type: ignore[union-attr]

    with ProcessPoolExecutor(workers) as pool:
        for piece, row in cached_map(pool, _work, candidates(), cache):
            counts["analysed"] = counts.get("analysed", 0) + 1
            if journal is not None:
                journal.append(row)
            if piece is not None:
                yield piece
