"""Réservoir de MIDI candidats au classement afro-cubain (021, L1) : LMD-matched, LMD clean, archives MIDI.

Chaque source rend des `Candidate` : la pièce normalisée (`Piece`, avec la percussion latine conservée), les textes
qui servent à la **désigner** (titre, artiste, nom de fichier : jamais écrits dans un JSON versionné) et les tags
Last.fm quand il y en a. Le classement lui-même est dans `..afrocuban.decide`.

* **LMD-matched** (CC BY 4.0, œuvres de provenance incertaine) : titre et artiste de la Million Song Dataset
  (`track_metadata.db`), tags Last.fm ; un MIDI par `TR…` (le mieux apparié, score ≥ 0,70, comme S1).
* **LMD clean** (même licence) : `Artiste/Titre.mid` dans le chemin ; les copies d'une même œuvre (`.1`, `.2`) sont
  des fichiers distincts conservés (empreinte SHA256 distincte).
* **Archives MIDI** (MIDIMAN Melody Kit et MIDI Collection, Internet Archive ; sites d'origine variés, droits des
  œuvres inconnus) : le nom du fichier est le titre ; un dossier `MidiStudio/Latin` est un indice de genre faible
  (rapporté, jamais suffisant).
"""

from __future__ import annotations

import hashlib
import json
import re
import sqlite3
import tarfile
from dataclasses import dataclass, field
from pathlib import Path
from typing import Iterator

from ...backing import drums as gmd_drums
from ..afrocuban import normalize, tag_labels, title_labels
from ..bank.rules import Decision
from ..core import Piece, meter_of, read_midi
from ..harmony import chart_spans
from . import lmd


@dataclass
class Candidate:
    source: str
    public_id: str  # identifiant versionnable : `TR…/md5`, ou empreinte SHA256 tronquée
    titles: tuple[str, ...]
    tags: dict[str, int] | None
    piece: Piece | None  # `None` : extraction refusée (mètre, tempo, durée, notes)
    sha256: str
    hints: tuple[str, ...] = field(default_factory=tuple)


def _extract(data: bytes, source: str, public_id: str) -> Piece | None:
    """Même extraction que S1 (`lmd.extract`) : mètre 2/4-12/8 constant, ≤ 3 changements de tempo, ≥ 16 mesures."""
    # Sélection de L1 conservée : l'extraction de L2 (`steady_tempo`) est plus souple que le critère d'origine (≤ 3 changements de
    # tempo, tempo du fichier) ; on rétablit ce critère pour que les décomptes de `afrocuban-l1-selection.json` ne dérivent pas.
    try:
        mid = read_midi(data)
    except Exception:  # noqa: BLE001 — fichier corrompu : écarté
        return None
    if mid.bpm is None or mid.tempo_changes() > 3:
        return None
    piece, _ = lmd.extract(data, public_id, lambda *_: Decision("pool", 1.0, "accepted"), bpm=mid.bpm)
    if piece is None:
        return None
    piece.source = source
    piece.pid = public_id
    piece.styles = []
    return piece


def title_meta(db: Path, tids: set[str]) -> dict[str, tuple[str, str]]:
    """(titre, artiste) de chaque `TR…` de `tids`, depuis `track_metadata.db` (Million Song Dataset)."""
    out: dict[str, tuple[str, str]] = {}
    con = sqlite3.connect(f"file:{db}?mode=ro", uri=True)
    try:
        for tid, title, artist in con.execute("select track_id, title, artist_name from songs"):
            if tid in tids:
                out[tid] = (title or "", artist or "")
    finally:
        con.close()
    return out


def _worth_parsing(titles: tuple[str, ...], tags: dict[str, int] | None) -> bool:
    for text in titles:
        subs, proxies, _ = title_labels(text)
        if subs or proxies:
            return True
    subs, proxies = tag_labels(tags or {})
    return bool(subs or proxies)


def lmd_matched(
    archive: Path, best: dict[str, tuple[str, float]], titles: dict[str, tuple[str, str]], tags: dict[str, dict[str, int]]
) -> Iterator[Candidate]:
    """Parcourt LMD-matched une fois ; seuls les `TR…` dont le titre, l'artiste ou un tag désigne un sous-style
    (ou un proxy) sont extraits."""
    wanted = {tid: md5 for tid, (md5, _) in best.items()}
    with tarfile.open(archive, "r|gz") as tar:
        for member in tar:
            if not member.isfile() or not member.name.endswith(".mid"):
                continue
            parts = member.name.split("/")
            tid, md5 = parts[-2], parts[-1][:-4]
            if wanted.get(tid) != md5:
                continue
            texts = tuple(titles.get(tid, ("", "")))
            tg = tags.get(tid, {})
            if not _worth_parsing(texts, tg):
                continue
            data = tar.extractfile(member).read()  # type: ignore[union-attr]
            pid = f"{tid}/{md5}"
            yield Candidate("lmd", pid, texts, tg, _extract(data, "lmd", pid), hashlib.sha256(data).hexdigest())


def lmd_clean(archive: Path) -> Iterator[Candidate]:
    """LMD clean : titre et artiste viennent du chemin `clean_midi/<Artiste>/<Titre>[.n].mid`."""
    with tarfile.open(archive, "r|gz") as tar:
        for member in tar:
            if not member.isfile() or not member.name.endswith(".mid"):
                continue
            parts = member.name.split("/")
            if len(parts) < 3:
                continue
            artist, stem = parts[-2], re.sub(r"\.\d+$", "", parts[-1][:-4])
            texts = (stem, artist)
            if not _worth_parsing(texts, None):
                continue
            data = tar.extractfile(member).read()  # type: ignore[union-attr]
            sha = hashlib.sha256(data).hexdigest()
            pid = f"clean/{sha[:16]}"
            yield Candidate("lmd_clean", pid, texts, None, _extract(data, "lmd_clean", pid), sha)


def midi_archives(root: Path) -> Iterator[Candidate]:
    """Archives MIDI : membres déjà en cache (`members.json` donne l'empreinte attendue de chacun, vérifiée avant lecture)."""
    members = json.loads((root / "members.json").read_text(encoding="utf-8"))
    seen: set[str] = set()
    for row in members:
        path = root / row["zip"].replace(".zip", "") / row["member"]
        data = path.read_bytes()
        sha = hashlib.sha256(data).hexdigest()
        if sha != row["sha256"]:
            raise ValueError(f"empreinte différente pour un membre de {row['zip']} : fichier refusé")
        if sha in seen:
            continue  # même fichier dans deux archives
        seen.add(sha)
        stem = Path(row["member"]).stem
        folder = row["member"].rsplit("/", 1)[0] if "/" in row["member"] else ""
        texts = (stem,)
        hints = ("dossier_latin",) if re.search(r"(^|/)latin(/|$)", folder, re.I) else ()
        pid = f"archive/{sha[:16]}"
        yield Candidate("midi_archives", pid, texts, None, _extract(data, "midi_archives", pid), sha, hints)


# --- GMD par sous-style -------------------------------------------------------------------------

GMD_SUBSTYLES = {
    "latin/brazilian-songo": ("songo", None),
    "afrocuban": ("son", "afrocuban_generique"),
    "afrocuban/rhumba": ("rumba", "rhumba_gmd"),
}
"""Style GMD → (sous-style, proxy). `afrocuban` seul est une étiquette générique (pas « son ») : proxy. `rhumba` est le mot
du batteur ; l'étiquette GMD n'est pas « rumba » au sens des sections de percussion. `afrocuban/bembe` (1 fichier, 6/8 usuel)
et `afrocuban/calypso` (Trinité) ne sont pas cubains au sens des sous-styles visés : non retenus."""


def gmd_pieces(archive: Path) -> Iterator[tuple[str, str | None, Piece]]:
    """(sous-style, proxy, pièce) des fichiers `beat` du GMD listés dans `GMD_SUBSTYLES` (batterie seule, Roland TD-11)."""
    import zipfile

    from ...backing.corpus_cache import open_verified

    open_verified(archive, gmd_drums.SOURCE_SHA256)
    with zipfile.ZipFile(archive) as z:
        for row in gmd_drums.parse_rows(gmd_drums.read_info_rows(z)):
            if row.beat_type != "beat" or row.style not in GMD_SUBSTYLES:
                continue
            mid = read_midi(z.read(f"groove/{row.path}"))
            meter = meter_of(mid)
            if meter is None:
                continue
            sub, proxy = GMD_SUBSTYLES[row.style]
            yield (
                sub,
                proxy,
                Piece(
                    source="gmd",
                    pid=row.ident,
                    styles=[],
                    bpm=float(row.bpm),
                    beats_per_bar=meter[0],
                    compound=meter[1],
                    drums=[n for t in mid.tracks for n in t.notes],
                    performer=row.drummer,
                    quantized=False,
                    notes={"gmd_style": row.style},
                ),
            )


# --- Groove2Groove (accompagnements synthétiques Band-in-a-Box, un style nommé par fichier) -------

G2G_ROOT = "groove2groove-data-v1.0.0"
G2G_COUNT_IN_BEATS = 8.0
"""Deux mesures de décompte au début de chaque fichier (README de l'archive) : retirées avant toute mesure."""


def g2g_styles(archive: Path) -> dict[str, dict[str, str]]:
    """`styles.tsv` de l'archive : nom du style Band-in-a-Box → ligne (`Long Name`, `Tempo`, `Genre`…)."""
    import csv
    import io

    with tarfile.open(archive, "r:gz") as tar:
        member = tar.extractfile(f"{G2G_ROOT}/styles.tsv")
        assert member is not None
        return {r["Name"]: r for r in csv.DictReader(io.StringIO(member.read().decode("utf-8")), delimiter="\t")}


def _drop_count_in(piece: Piece) -> None:
    """Retire le décompte et recale les notes sur la première mesure de jeu ; le tempo du fichier (120 partout) est
    remplacé par celui du style (`styles.tsv`) par l'appelant."""
    from ..core import Note

    def shift(notes: list[Note]) -> list[Note]:
        return [Note(n.on - G2G_COUNT_IN_BEATS, n.dur, n.pitch, n.vel) for n in notes if n.on >= G2G_COUNT_IN_BEATS - 1e-6]

    piece.bass, piece.comp, piece.drums = shift(piece.bass), shift(piece.comp), shift(piece.drums)
    if piece.n_bars is not None:
        piece.n_bars = max(piece.n_bars - int(G2G_COUNT_IN_BEATS // piece.beats_per_bar), 0)


MAX_SMALL_SPLIT_FILES = 16
"""Plafond de fichiers (16 mesures chacun) pris pour un style absent de `train` : 256 mesures, l'ordre de `train`."""


def _chart_member(split: str, chart: str) -> str:
    """Grille ABC d'un MIDI : `itest` est généré depuis les grilles de `test`."""
    return f"{G2G_ROOT}/charts/{'test' if split == 'itest' else split}/abc/{chart}.abc"


def _g2g_charts(archive: Path, members: set[str]) -> dict[str, str]:
    """Texte des grilles d'accords ABC demandées (un seul passage sur l'archive)."""
    out: dict[str, str] = {}
    with tarfile.open(archive, "r|gz") as tar:
        for member in tar:
            if member.isfile() and member.name in members:
                out[member.name] = tar.extractfile(member).read().decode("utf-8")  # type: ignore[union-attr]
                if len(out) == len(members):
                    break
    missing = members - set(out)
    if missing:
        raise ValueError(f"grille d'accords absente de l'archive Groove2Groove : {sorted(missing)[:3]}")
    return out


def groove2groove(archive: Path, styles: dict[str, dict[str, str]]) -> Iterator[Candidate]:
    """Fichiers `fixed/` des styles dont le nom long désigne un sous-style (`decide` le tranche ensuite).

    Le MIDI est une **sortie de Band-in-a-Box** sur une grille d'accords écrite pour la tâche (pas une interprétation) :
    le style est celui de l'éditeur (PG Music), le tempo celui du style (`styles.tsv`). Chaque style existe en deux
    sous-styles `a` et `b` (sections A et B) : fichiers distincts.

    **Équilibre.** `train` donne, pour chaque style, les mêmes quatre fichiers de 252 mesures ; `val`, `test` et `itest` en
    donnent 60 de 16 mesures à quelques styles seulement, qui dominerait les motifs « vus dans ≥ 2 pièces ». Un fichier de
    ces trois splits n'est donc pris que pour un style **absent de `train`**, et au plus `MAX_SMALL_SPLIT_FILES` (ordre du
    nom de fichier : déterministe).
    """
    pattern = re.compile(rf"{G2G_ROOT}/midi/(train|val|test|itest)/fixed/(.+?)\.(.+)_([ab])\.mid$")
    named = {name: row for name, row in styles.items() if any(title_labels(row["Long Name"])[:2])}
    with tarfile.open(archive, "r:gz") as tar:
        names = tar.getnames()
    in_train = {m.group(3) for n in names if (m := pattern.match(n)) and m.group(1) == "train"}
    allowed: set[str] = set()
    small: dict[str, list[str]] = {}
    for n in sorted(names):
        m = pattern.match(n)
        if not m or m.group(3) not in named:
            continue
        if m.group(1) == "train":
            allowed.add(n)
        elif m.group(3) not in in_train:
            small.setdefault(m.group(3), []).append(n)
    for files in small.values():
        allowed.update(files[:MAX_SMALL_SPLIT_FILES])
    charts = _g2g_charts(archive, {_chart_member(pattern.match(n).group(1), pattern.match(n).group(2)) for n in allowed})  # type: ignore[union-attr]
    with tarfile.open(archive, "r|gz") as tar:
        for member in tar:
            if not member.isfile() or member.name not in allowed:
                continue
            m = pattern.match(member.name)
            assert m is not None
            split, chart, style, sub = m.groups()
            row = named[style]
            data = tar.extractfile(member).read()  # type: ignore[union-attr]
            sha = hashlib.sha256(data).hexdigest()
            pid = f"g2g/{split}/{chart}.{style}_{sub}"
            piece = _extract(data, "groove2groove", pid)
            if piece is not None:
                _drop_count_in(piece)
                piece.bpm = float(row["Tempo"])
                piece.performer = "Band-in-a-Box"
                piece.notes["biab_style"] = style
                piece.quantized = True
                spans, unparsed = chart_spans(charts[_chart_member(split, chart)])
                piece.chords, piece.chords_inferred = spans, False  # accords de la grille : connus, pas inférés
                if unparsed:
                    piece.notes["chart_unparsed"] = str(unparsed)
            yield Candidate("groove2groove", pid, (row["Long Name"],), None, piece, sha, (f"style:{style}", f"substyle:{sub}", f"split:{split}"))
