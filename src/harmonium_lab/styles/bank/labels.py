"""Étiquettes externes d'un morceau MSD (021/L2) : tagtraum CD1/CD2/CD2C, AllMusic MAGD/MASD, Last.fm, titre.

Seuls des jetons de genre sont conservés en mémoire ; rien de ceci n'est versionné au-delà des effectifs
et des identifiants de classement. Licences (recherche, usage non commercial) : voir `corpus/msd-genres`.
"""

from __future__ import annotations

import json
import sqlite3
import zipfile
from dataclasses import dataclass, field
from pathlib import Path

from .rules import Signals

TAGTRAUM_FILES = ("msd_tagtraum_cd1.cls.zip", "msd_tagtraum_cd2.cls.zip", "msd_tagtraum_cd2c.cls.zip")


def _cls_lines(text: str):
    for line in text.splitlines():
        if line.startswith("#") or not line.strip():
            continue
        yield line.split("\t")


def load_tagtraum(path: Path) -> dict[str, set[str]]:
    with zipfile.ZipFile(path) as z:
        name = next(n for n in z.namelist() if n.endswith(".cls"))
        return {p[0]: {g.lower() for g in p[1:]} for p in _cls_lines(z.read(name).decode())}


def load_cls(path: Path) -> dict[str, set[str]]:
    out: dict[str, set[str]] = {}
    for p in _cls_lines(path.read_text()):
        out.setdefault(p[0], set()).update(g.strip().lower() for g in p[1:])
    return out


def load_titles(path: Path, wanted: set[str]) -> dict[str, str]:
    """Titre MSD (`unique_tracks.txt`) des morceaux demandés."""
    out: dict[str, str] = {}
    with path.open(encoding="utf-8", errors="replace") as f:
        for line in f:
            parts = line.rstrip("\n").split("<SEP>")
            if len(parts) >= 4 and parts[0] in wanted:
                out[parts[0]] = parts[3]
    return out


def load_lastfm(path: Path, wanted: set[str]) -> dict[str, dict[str, int]]:
    out: dict[str, dict[str, int]] = {}
    con = sqlite3.connect(f"file:{path}?mode=ro", uri=True)
    try:
        tids = {row[0]: row[1] for row in con.execute("select rowid, tid from tids")}
        tags = {row[0]: row[1] for row in con.execute("select rowid, tag from tags")}
        keep = {rid for rid, tid in tids.items() if tid in wanted}
        for tid_id, tag_id, val in con.execute("select tid, tag, val from tid_tag"):
            if tid_id in keep:
                out.setdefault(tids[tid_id], {})[tags[tag_id].lower()] = int(val)
    finally:
        con.close()
    return out


def load_matches(path: Path, min_score: float, per_song: int) -> dict[str, list[tuple[str, float]]]:
    """`TR…` -> jusqu'à `per_song` MIDI (md5, score) de score ≥ `min_score`, meilleurs d'abord."""
    scores = json.loads(path.read_text())
    out: dict[str, list[tuple[str, float]]] = {}
    for tid, cands in scores.items():
        ranked = sorted(
            ((md5, s) for md5, s in cands.items() if s >= min_score), key=lambda kv: (-kv[1], kv[0])
        )[:per_song]
        if ranked:
            out[tid] = ranked
    return out


@dataclass
class MsdLabels:
    """Étiquettes par `TR…` ; construit en une passe pour l'ensemble des morceaux appariés."""

    cd: tuple[dict[str, set[str]], dict[str, set[str]], dict[str, set[str]]]
    magd: dict[str, set[str]]
    masd: dict[str, set[str]]
    lastfm: dict[str, dict[str, int]]
    titles: dict[str, str]
    matches: dict[str, list[tuple[str, float]]] = field(default_factory=dict)

    def signals(self, tid: str) -> Signals:
        tt: dict[str, int] = {}
        for cd in self.cd:
            for g in cd.get(tid, ()):
                tt[g] = tt.get(g, 0) + 1
        return Signals(
            tt=tt,
            aa_magd=set(self.magd.get(tid, ())),
            aa_masd=set(self.masd.get(tid, ())),
            lf=self.lastfm.get(tid, {}),
            ti=self.titles.get(tid, ""),
        )


def load_msd_labels(raw: Path, lmd_scores: Path, min_score: float, per_song: int) -> MsdLabels:
    matches = load_matches(lmd_scores, min_score, per_song)
    wanted = set(matches)
    return MsdLabels(
        cd=tuple(load_tagtraum(raw / f) for f in TAGTRAUM_FILES),  # type: ignore[arg-type]
        magd=load_cls(raw / "msd-MAGD-genreAssignment.cls"),
        masd=load_cls(raw / "msd-MASD-styleAssignment.cls"),
        lastfm=load_lastfm(raw / "lastfm_tags.db", wanted),
        titles=load_titles(raw / "unique_tracks.txt", wanted),
        matches=matches,
    )
