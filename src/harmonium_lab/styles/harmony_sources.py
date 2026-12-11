"""021/H1 : grilles d'accords des sources, par style et sous-style, versées dans un cache de *résumés* hors dépôt.

    python -m harmonium_lab.styles.harmony_sources --cache ~/orca/harmonium-cache/harmony [--only wjazzd pop909 …]

Chaque source écrit `<cache>/<source>.jsonl` (une ligne par pièce : style, mètre, accords en degrés absolus — pas de titre,
pas de paroles, pas d'audio) ; le fichier est écrit à côté puis renommé : un arrêt ne laisse jamais de source à moitié écrite,
et une source déjà écrite n'est pas recalculée (`--force`). Ce cache n'entre pas dans le dépôt (principe VII) ; `harmony_report`
le lit et ne publie que des statistiques.

Sources, avec la nature de leurs accords :

| source | accords | étiquette de style |
|---|---|---|
| wjazzd, guitarset, pop909, filobass | **annotés** (accord au temps) | native (rhythmfeel, style de session, genre) |
| lmd, xmidi, midicaps, pdmx, mckenzie, dubroom, rwc | **inférés** (gabarits par demi-mesure) | règle de vote `bank/rules.json` (déjà utilisée par S1) |
| pool afro-cubain (lmd, lmd_clean, midi_archives) | **inférés** | règle L1 `afrocuban.decide` (sous-styles) |
| groove2groove (pool afro-cubain) | **grille ABC écrite pour la tâche** : tirée au hasard, **indépendante du style** (témoin) | nom de style Band-in-a-Box |
| chordonomicon | **annotés par des amateurs**, sans durée (événements d'accord) | tags Spotify de l'artiste (peu fiable) |
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import os
import re
import sys
import zipfile
from collections import Counter
from pathlib import Path
from typing import Any, Iterable, Iterator

from ..backing.corpus_cache import ROOT
from .core import Piece
from .harmony import infer_chords
from .harmony_stats import Grid, grid_from_piece

VERSION = "H1-1"
DEFAULT_CACHE = Path(os.environ.get("HARMONY_CACHE", Path.home() / "orca" / "harmonium-cache" / "harmony"))
# Sources lues par `styles.build` (S1) : le style de chaque pièce vient de la banque (`Piece.styles`).
S1_SOURCES = ("wjazzd", "guitarset", "pop909", "filobass", "dubroom", "rwc", "mckenzie", "pdmx", "xmidi", "midicaps", "lmd")
CHORDONOMICON = ROOT / "corpus" / "chordonomicon" / "raw" / "chordonomicon_v2.csv"   # lien vers ~/orca/harmonium-cache/chordonomicon/
CHORDONOMICON_URL = "https://huggingface.co/datasets/ailsntua/Chordonomicon/resolve/main/chordonomicon_v2.csv"
CHORDONOMICON_SHA256 = "9d2f4ccdc876a4e816712f128e4772b2af558c2a2923cce5be3a0364fbad9a8d"
CHORDONOMICON_CAP = 2500   # chansons par (style, groupe), tirées par empreinte de l'identifiant (déterministe)


# ── Écriture atomique ───────────────────────────────────────────────────────────────────────────

def write_grids(path: Path, grids: Iterable[Grid], meta: dict[str, Any]) -> int:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".jsonl.tmp")
    n = 0
    with tmp.open("w", encoding="utf-8") as f:
        f.write(json.dumps({"version": VERSION, **meta}, ensure_ascii=False) + "\n")
        for g in grids:
            f.write(json.dumps(g.to_json(), ensure_ascii=False) + "\n")
            n += 1
    tmp.replace(path)
    return n


def read_grids(path: Path) -> tuple[dict[str, Any], Iterator[Grid]]:
    f = path.open(encoding="utf-8")
    meta = json.loads(f.readline())

    def rows() -> Iterator[Grid]:
        with f:
            for line in f:
                yield Grid.from_json(json.loads(line))

    return meta, rows()


# ── Sources de la banque S1 ─────────────────────────────────────────────────────────────────────

def _style_group(style: str) -> tuple[str, str | None] | None:
    """(style de la banque, proxy) ; `None` si le style n'a pas de JSON de banque (ou est afro-cubain : voir le pool L1)."""
    from .build import ALL_STYLES, PROXIES

    if style == "afrocuban":
        return None  # le classement par sous-style (L1) fait foi
    mapped = PROXIES.get(style, style)
    return (mapped, style if style in PROXIES else None) if mapped in ALL_STYLES else None


def _s1_pieces(source: str, workers: int) -> Iterator[Piece]:
    from . import build as b
    from .bank import labels as bank_labels
    from .sources import dubroom, filobass, groove2groove, guitarset, lmd, mckenzie, midicaps, pdmx, pop909, rwc, wjazzd, xmidi

    args = argparse.Namespace(limit=None, offline=True, workers=workers)
    archive = b.path_of(source) if source != "mckenzie" else None
    shards = b.shards_of(source, args) if source != "mckenzie" else None
    if source == "wjazzd":
        yield from wjazzd.pieces(archive)
    elif source == "filobass":
        yield from filobass.pieces(archive)
    elif source == "guitarset":
        yield from guitarset.pieces(archive)
    elif source == "pop909":
        yield from pop909.pieces(archive)
    elif source == "dubroom":
        yield from dubroom.pieces(archive)
    elif source == "rwc":
        yield from rwc.pieces(archive)
    elif source == "mckenzie":
        raw = ROOT / "corpus" / "mckenzie" / "raw"
        manifest = ROOT / "corpus" / "mckenzie" / "manifest.jsonl"
        rows = mckenzie.fetch_all(raw, manifest, True)
        yield from mckenzie.pieces(raw, rows, journal=[])
    elif source == "xmidi":
        yield from xmidi.pieces(archive, workers=workers, journal=[], counts={}, cache=shards)
    elif source == "pdmx":
        yield from pdmx.pieces(archive, ROOT / "corpus" / "pdmx" / "raw" / "mid.tar.gz", workers=workers, journal=[], counts={}, cache=shards)
    elif source in ("lmd", "midicaps"):
        msd = bank_labels.load_msd_labels(ROOT / "corpus" / "msd-genres" / "raw", ROOT / "corpus" / "lmd" / "raw" / "match_scores.json",
                                          lmd.MIN_MATCH_SCORE, lmd.PER_SONG)
        if source == "lmd":
            yield from lmd.pieces(archive, msd, workers=workers, journal=[], counts={}, cache=shards)
        else:
            matched = {md5 for lst in msd.matches.values() for md5, _ in lst}
            yield from midicaps.pieces(archive, midicaps.load_captions(ROOT / "corpus" / "midicaps" / "raw" / "train.json"), matched,
                                       workers=workers, journal=[], counts={}, cache=shards)
    else:
        raise ValueError(source)


def _pop909_keys() -> dict[str, tuple[int, str]]:
    """Tonique et mode annotés (`key_audio.txt`, la tonalité couvrant le plus de temps) : sert seulement à mesurer l'estimateur."""
    from ..backing.chords import note_pc
    from .build import path_of

    out: dict[str, tuple[int, str]] = {}
    with zipfile.ZipFile(path_of("pop909")) as z:
        for name in z.namelist():
            m = re.match(r"^POP909/(\d{3})/key_audio\.txt$", name)
            if not m:
                continue
            best: tuple[float, str] | None = None
            for line in z.read(name).decode().splitlines():
                parts = line.split("\t")
                if len(parts) == 3 and parts[2] != "N" and ":" in parts[2]:
                    d = float(parts[1]) - float(parts[0])
                    if best is None or d > best[0]:
                        best = (d, parts[2])
            if best:
                root, mode = best[1].split(":")
                out[m.group(1)] = (note_pc(root[0].upper() + root[1:]), "major" if mode.startswith("maj") else "minor")
    return out


def collect_s1(source: str, cache: Path, workers: int, force: bool) -> int | None:
    out = cache / f"{source}.jsonl"
    if out.is_file() and not force:
        return None
    keys = _pop909_keys() if source == "pop909" else {}
    seen: Counter[str] = Counter()

    def grids() -> Iterator[Grid]:
        for p in _s1_pieces(source, workers):
            if source in ("dubroom", "rwc") and p.chords is None and p.comp and p.bass:
                p.chords = infer_chords(p, p.comp, bass=p.bass)
                p.chords_inferred = bool(p.chords)
            elif p.chords is None and p.comp and p.bass and source in ("xmidi", "pdmx", "midicaps", "mckenzie"):
                p.chords = infer_chords(p, p.comp, bass=p.bass)
                p.chords_inferred = bool(p.chords)
            for st in p.styles:
                sg = _style_group(st)
                if sg is None:
                    seen["sans_style_de_banque"] += 1
                    continue
                g = grid_from_piece(p, sg[0], group=sg[1], key_hint=keys.get(p.pid))
                if g is None:
                    seen["sans_accord"] += 1
                    continue
                seen[sg[0]] += 1
                yield g

    n = write_grids(out, grids(), {"source": source, "pieces_by_style": None})
    print(f"H1: {source}: {n} grilles ; {dict(seen)}", flush=True)
    return n


# ── Pool afro-cubain (sous-styles, règle L1) ────────────────────────────────────────────────────

def collect_pool(cache: Path, force: bool) -> int | None:
    from . import afrocuban_build as ab

    out = cache / "afrocuban_pool.jsonl"
    if out.is_file() and not force:
        return None
    collected: list[Grid] = []

    def observe(key: tuple[str, str, str | None], piece: Piece) -> None:
        sub, source, proxy = key
        g = grid_from_piece(piece, f"afrocuban_{sub}", group=proxy)
        if g is not None:
            g.source = source
            collected.append(g)

    ab.classify_pool(observer=observe)
    n = write_grids(out, collected, {"source": "afrocuban_pool", "streams": ["lmd", "lmd_clean", "midi_archives", "groove2groove"]})
    print(f"H1: pool afro-cubain: {n} grilles", flush=True)
    return n


# ── Chordonomicon ───────────────────────────────────────────────────────────────────────────────

_ROOT = re.compile(r"^([A-G])(sus|s|b)?(.*)$")
_PC = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}


def parse_chordonomicon(tok: str) -> tuple[int, str, int] | None:
    """`Fs7`, `Amin`, `Cmaj7`, `Dno3d`, `Esus4`… → (fondamentale, qualité, septième) ; `s` = dièse (`Fs`), `sus` jamais pris pour un dièse."""
    m = _ROOT.match(tok.split("/")[0])
    if not m:
        return None
    letter, acc, rest = m.groups()
    if acc == "sus":
        rest, acc = "sus" + rest, None
    root = (_PC[letter] + (1 if acc == "s" else -1 if acc == "b" else 0)) % 12
    if rest.startswith("min"):
        body = rest[3:]
        if "b5" in body and ("7" in body or "9" in body or "11" in body):
            return root, "hdim", 1
        sev = 2 if body.startswith("maj") else 1 if re.match(r"(7|9|11|13)", body) else 0
        return root, "min", sev
    if rest.startswith("dim"):
        return root, "dim", 1 if rest[3:].startswith(("7", "9")) else 0
    if rest.startswith("aug"):
        return root, "aug", 2 if "maj" in rest else 1 if rest[3:].startswith(("7", "9")) else 0
    if rest == "no3d":
        return root, "power", 0
    if "sus" in rest:
        return root, "sus", 2 if rest.startswith("maj") else 1 if rest[0] in "79" else 0
    if rest.startswith("maj"):
        return root, "maj", 2
    if rest.startswith(("7", "9", "11", "13")):
        return root, "dom", 1
    if rest == "" or rest.startswith(("add", "6", "5")):
        return root, "maj", 0
    return None


def chordonomicon_styles(main_genre: str, genres: set[str]) -> list[tuple[str, str]]:
    """(style de la banque, groupe) d'après les tags Spotify de l'artiste (peu fiable : un artiste, pas une chanson)."""
    out: list[tuple[str, str]] = []
    for tag, style in (("son cubano", "afrocuban_son"), ("son cubano clasico", "afrocuban_son"), ("salsa", "afrocuban_son"),
                       ("cha-cha-cha", "afrocuban_cha_cha"), ("bolero", "afrocuban_bolero"), ("bolero mexicano", "afrocuban_bolero"),
                       ("mambo", "afrocuban_mambo"), ("guaracha", "afrocuban_guaracha"), ("timba", "afrocuban_timba"),
                       ("bossa nova", "bossa"), ("samba", "samba"), ("baiao", "baiao"), ("forro", "baiao"),
                       ("funk", "funk"), ("swing", "swing"), ("vintage jazz", "swing"), ("bebop", "swing"), ("hard bop", "swing"),
                       ("cool jazz", "swing"), ("blues", "blues_shuffle"), ("electric blues", "blues_shuffle"),
                       ("texas blues", "blues_shuffle"), ("chicago blues", "blues_shuffle"), ("jazz blues", "blues_shuffle")):
        if tag in genres:
            out.append((style, f"tag:{tag}"))
    for genre, style in (("pop", "pop"), ("rock", "rock"), ("soul", "soul"), ("reggae", "reggae"), ("country", "country_bluegrass"), ("jazz", "swing")):
        if main_genre == genre:
            out.append((style, f"genre:{genre}"))
    return out


def collect_chordonomicon(cache: Path, force: bool) -> int | None:
    out = cache / "chordonomicon.jsonl"
    if out.is_file() and not force:
        return None
    if not CHORDONOMICON.is_file():
        raise SystemExit(f"Chordonomicon absent : télécharger {CHORDONOMICON_URL} (264 Mo, CC-BY-NC-4.0) dans {CHORDONOMICON.parent}/ (lien vers le cache)")
    if hashlib.sha256(CHORDONOMICON.read_bytes()).hexdigest() != CHORDONOMICON_SHA256:
        raise SystemExit(f"Chordonomicon : SHA256 différent de l'épinglé ({CHORDONOMICON_SHA256}) : {CHORDONOMICON}")
    csv.field_size_limit(10**9)
    chosen: dict[tuple[str, str], list[tuple[str, dict[str, Any]]]] = {}
    with CHORDONOMICON.open(encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f):
            genres = set(re.findall(r"'([^']*)'", row["genres"]))
            for style, group in chordonomicon_styles(row["main_genre"], genres):
                chosen.setdefault((style, group), []).append((row["id"], row))
    unparsed: Counter[str] = Counter()

    def grids() -> Iterator[Grid]:
        for (style, group), rows in sorted(chosen.items()):
            rows.sort(key=lambda r: hashlib.sha1(f"{style}{group}{r[0]}".encode()).hexdigest())
            for rid, row in rows[:CHORDONOMICON_CAP]:
                spans, sections, current = [], [], None
                for tok in row["chords"].split():
                    if tok.startswith("<"):
                        if current is not None:
                            sections.append((current[0], current[1], len(spans)))
                        current = (re.sub(r"_\d+>", ">", tok).strip("<>"), len(spans))
                        continue
                    chord = parse_chordonomicon(tok)
                    if chord is None:
                        unparsed[tok] += 1
                        continue
                    i = len(spans)
                    spans.append((float(i), float(i + 1), chord[0], chord[1], chord[2]))
                if current is not None:
                    sections.append((current[0], current[1], len(spans)))
                if len(spans) >= 8:
                    yield Grid("chordonomicon", rid, style, spans, 1.0, len(spans), "events", f"artist:{row['artist_id']}", False,
                               sections=sections, group=group)

    n = write_grids(out, grids(), {"source": "chordonomicon", "cap_per_style_group": CHORDONOMICON_CAP,
                                   "unparsed_tokens": sum(unparsed.values()), "unparsed_top": unparsed.most_common(10),
                                   "available": {f"{s}|{g}": len(v) for (s, g), v in sorted(chosen.items())}})
    print(f"H1: chordonomicon: {n} grilles ; {sum(unparsed.values())} jetons non lus {unparsed.most_common(5)}", flush=True)
    return n


# ── Groove2Groove : tout le stock de grilles (témoin) ──────────────────────────────────────────

def collect_g2g_charts(cache: Path, force: bool) -> int | None:
    """Les 1 200 + 600 grilles d'`charts/` (jamais associées à un style : chaque style en reçoit 4 ou 60 au hasard)."""
    from .harmony import chart_spans
    from .sources.latin_pool import G2G_ROOT  # noqa: F401

    out = cache / "g2g_charts.jsonl"
    if out.is_file() and not force:
        return None
    import tarfile

    archive = ROOT / "corpus" / "groove2groove" / "raw" / "groove2groove-data-v1.0.0.tar.gz"

    def grids() -> Iterator[Grid]:
        with tarfile.open(archive, "r|gz") as tar:
            for member in tar:
                parts = member.name.split("/")
                if not member.isfile() or "charts" not in parts or parts[-2] != "abc" or not parts[-1].endswith(".abc"):
                    continue
                spans, _ = chart_spans(tar.extractfile(member).read().decode("utf-8"))  # type: ignore[union-attr]
                if spans:
                    g = grid_from_piece(Piece(source="groove2groove", pid=f"{parts[-3]}/{parts[-1][:-4]}", styles=["g2g_charts"], bpm=None,
                                              beats_per_bar=4.0, chords=spans), "g2g_charts")
                    if g:
                        yield g

    n = write_grids(out, grids(), {"source": "g2g_charts"})
    print(f"H1: grilles Groove2Groove : {n}", flush=True)
    return n


def collect_wjazzd_blues(cache: Path, force: bool) -> int | None:
    """021/G1 : les solos de WJazzD dont la **composition** a le gabarit « Blues » (champ natif `composition_info.template`), en 4/4 : accords annotés au
    temps, grille d'un blues de jazz (forme de douze mesures, retournements, ii-V). Source séparée `wjazzd:blues`, style `blues_shuffle`, groupe `blues`."""
    from ..backing import wjazzd as wj
    from .sources import wjazzd

    out = cache / "wjazzd_blues.jsonl"
    if out.is_file() and not force:
        return None
    con = wj.open_db(wj.RAW_DB)
    try:
        melids = {str(r[0]) for r in con.execute("select s.melid from solo_info s join composition_info c using(compid) where c.template = 'Blues'")}
    finally:
        con.close()

    def grids() -> Iterator[Grid]:
        for piece in wjazzd.pieces():
            if piece.pid in melids and piece.beats_per_bar == 4.0:
                g = grid_from_piece(piece, "blues_shuffle", group="blues")
                if g is not None:
                    yield g

    n = write_grids(out, grids(), {"source": "wjazzd", "group": "blues", "selection": "composition_info.template = 'Blues', 4/4"})
    print(f"G1: WJazzD blues : {n} grilles", flush=True)
    return n


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--cache", type=Path, default=DEFAULT_CACHE)
    ap.add_argument("--only", nargs="*", default=None, help=f"parmi {', '.join((*S1_SOURCES, 'pool', 'chordonomicon', 'g2g_charts', 'wjazzd_blues'))}")
    ap.add_argument("--workers", type=int, default=2)
    ap.add_argument("--force", action="store_true")
    args = ap.parse_args(argv)
    todo = args.only or [*S1_SOURCES, "pool", "chordonomicon", "g2g_charts", "wjazzd_blues"]
    for name in todo:
        if name == "pool":
            collect_pool(args.cache, args.force)
        elif name == "chordonomicon":
            collect_chordonomicon(args.cache, args.force)
        elif name == "g2g_charts":
            collect_g2g_charts(args.cache, args.force)
        elif name == "wjazzd_blues":
            collect_wjazzd_blues(args.cache, args.force)
        elif name in S1_SOURCES:
            collect_s1(name, args.cache, args.workers, args.force)
        else:
            ap.error(f"source inconnue : {name}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
