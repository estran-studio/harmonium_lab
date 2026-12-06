"""Groove2Groove MIDI Dataset (Zenodo 3958000, CC BY-NC 4.0) : accompagnements Band-in-a-Box par style.

Rendus **synthétiques** de styles Band-in-a-Box (PG Music) sur grilles générées (corpus iRb) : basse,
comping (piano, guitares), batterie et cordes, 252 mesures par fichier après 2 mesures de décompte.
Les styles sont des motifs **écrits par des arrangeurs**, pas des performances jouées : preuve
de ce qu'un style *voulait dire* pour un logiciel d'accompagnement, **pas** d'un jeu humain. Étiquette
fiable (nom de style, genre BiaB, genres secondaires de `styles.tsv`) ; classement par `bank.rules`
(groupes `bn` = nom long, `pd` = genre BiaB et genres secondaires). Parties `train`, `val` et `test`
(styles disjoints) ; `itest` (mêmes styles que `train`) écarté. Version `fixed` (programmes corrects).
Un style = deux sous-styles A/B = deux fichiers ; « interprète » = identifiant du style BiaB.
**Tous les fichiers sont rendus à 120 BPM** (vérifié sur 7 297 fichiers) : le tempo du fichier ne dit rien du
style ; le classement et `Piece.bpm` utilisent le tempo nominal `Tempo` de `styles.tsv`, et le feel déclaré
`EvSw` (`sw8`/`sw16` = ternaire, `ev8`/`ev16` = droit) remplace le feel détecté.
"""

from __future__ import annotations

import csv
import io
import re
import tarfile
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from typing import Iterator

from ..bank.pool import cached_map
from ..bank.rules import Decision, Physical, Signals, decide, label_only, load_rules
from ..core import Piece
from .lmd import extract

PARTS = ("train", "val", "test")
COUNT_IN_BARS = 2
MIN_BARS = 12  # les fichiers val/test font 16 mesures après le décompte
NAME = re.compile(r"^(?P<chart>[^.]+)\.(?P<style>.+)_(?P<sub>[ab])\.mid$")


def _styles_table(tar_path: Path) -> dict[str, dict[str, str]]:
    with tarfile.open(tar_path, "r|gz") as tar:
        for member in tar:
            if member.name.endswith("/styles.tsv"):
                text = tar.extractfile(member).read().decode("utf-8")  # type: ignore[union-attr]
                return {r["Name"]: r for r in csv.DictReader(io.StringIO(text), delimiter="\t")}
    raise FileNotFoundError("styles.tsv absent de l'archive Groove2Groove")


def signals_of(row: dict[str, str]) -> Signals:
    others = [g.strip().lower() for g in row["Other Genres"].split(",") if g.strip()]
    return Signals(bn=row["Long Name"], pd=[row["Genre"].lower(), *others])


def _work(args):
    data, pid, sig, style, nominal_bpm, feel = args
    rules = load_rules()

    def decide_fn(phys: Physical, _text: str) -> Decision:
        return decide(sig, phys, rules)

    piece, row = extract(
        data,
        pid,
        decide_fn,
        source="groove2groove",
        skip_bars=COUNT_IN_BARS,
        performer=style,
        bpm=nominal_bpm,
        feel=feel,
        min_bars=MIN_BARS,
    )
    if piece is not None:
        piece.notes["biab_style"] = style
    return piece, row


def pieces(
    archive: Path,
    workers: int = 3,
    journal: list[dict] | None = None,
    counts: dict | None = None,
    cache: Path | None = None,
) -> Iterator[Piece]:
    rules = load_rules()
    table = _styles_table(archive)
    counts = counts if counts is not None else {}

    def candidates() -> Iterator[tuple]:
        with tarfile.open(archive, "r|gz") as tar:
            for member in tar:
                parts = member.name.split("/")
                if (
                    not member.isfile()
                    or len(parts) < 5
                    or parts[-3] not in PARTS
                    or parts[-2] != "fixed"
                ):
                    continue
                m = NAME.match(parts[-1])
                if not m or m["style"] not in table:
                    counts["unknown_style"] = counts.get("unknown_style", 0) + 1
                    continue
                counts["scanned"] = counts.get("scanned", 0) + 1
                sig = signals_of(table[m["style"]])
                scored = label_only(sig, rules)
                if not scored or max(v[0] for v in scored.values()) < rules["prefilter"]:
                    counts["no_label_signal"] = counts.get("no_label_signal", 0) + 1
                    continue
                yield (
                    tar.extractfile(member).read(),  # type: ignore[union-attr]
                    f"{parts[-3]}/{m['style']}_{m['sub']}/{m['chart']}",
                    sig,
                    m["style"],
                    float(table[m["style"]]["Tempo"]),
                    "ternary" if table[m["style"]]["EvSw"].startswith("sw") else "straight",
                )

    with ProcessPoolExecutor(workers) as pool:
        for piece, row in cached_map(pool, _work, candidates(), cache):
            counts["analysed"] = counts.get("analysed", 0) + 1
            if journal is not None:
                journal.append(row)
            if piece is not None:
                yield piece
