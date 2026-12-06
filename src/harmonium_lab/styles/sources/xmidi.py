"""XMIDI (108 023 MIDI, 11 émotions × 6 genres, Google Drive ; licence non publiée : statistiques seules).

Nom de fichier `XMIDI_<émotion>_<genre>_<id>.midi` ; genres : rock, pop, country, jazz, classical, traditional.
Genre **grossier**, d'origine scrapée (aucun recouvrement avec Lakh : 0 md5 commun sur les 20 000
premiers fichiers vérifiés). Un seul groupe d'étiquette (`xg`, p = 0,60) : la pièce n'est retenue que si
mètre, tempo et feel sont tous compatibles. `classical` et `traditional` ne sont pas utilisés. Échantillon
stratifié déterministe (`rules.json` › `sampling.xmidi`) pour borner le calcul ; le jazz est pris en entier.
"""

from __future__ import annotations

import hashlib
import re
import zipfile
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from typing import Iterator

from ..bank.pool import cached_map
from ..bank.rules import Decision, Physical, Signals, decide, load_rules
from ..core import Piece
from .lmd import extract

NAME = re.compile(r"^XMIDI_(?P<emotion>[^_]+)_(?P<genre>[^_]+)_(?P<id>[^.]+)\.midi?$")


def kept(name: str, fraction: float) -> bool:
    return int(hashlib.sha256(name.encode()).hexdigest()[:8], 16) / 2**32 < fraction


def _work(args):
    data, pid, genre = args
    rules = load_rules()
    sig = Signals(xg=genre)

    def decide_fn(phys: Physical, _text: str) -> Decision:
        return decide(sig, phys, rules)

    return extract(data, pid, decide_fn, source="xmidi")


def pieces(
    archive: Path,
    workers: int = 3,
    journal: list[dict] | None = None,
    counts: dict | None = None,
    cache: Path | None = None,
) -> Iterator[Piece]:
    rules = load_rules()
    keep = rules["sampling"]["xmidi"]
    counts = counts if counts is not None else {}

    def candidates() -> Iterator[tuple]:
        with zipfile.ZipFile(archive) as z:
            for info in sorted(z.infolist(), key=lambda i: i.filename):
                m = NAME.match(info.filename.split("/")[-1])
                if not m:
                    continue
                counts["scanned"] = counts.get("scanned", 0) + 1
                genre = m["genre"]
                fraction = keep.get(genre)
                if fraction is None:
                    counts["genre_not_used"] = counts.get("genre_not_used", 0) + 1
                    continue
                if not kept(info.filename, fraction):
                    counts["not_sampled"] = counts.get("not_sampled", 0) + 1
                    continue
                yield (z.read(info), f"{genre}/{m['id']}", genre)

    with ProcessPoolExecutor(workers) as pool:
        for piece, row in cached_map(pool, _work, candidates(), cache):
            counts["analysed"] = counts.get("analysed", 0) + 1
            if journal is not None:
                journal.append(row)
            if piece is not None:
                yield piece
