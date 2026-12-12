"""021/L4 — pièces de référence de la banque, rendues avec la même chaîne que le moteur.

Entrée : les journaux de classement de la banque (`references/styles/afrocuban-l1-classification.jsonl` pour les cinq
sous-styles afro-cubains ; `corpus/<source>/classification.jsonl` de L2 pour bossa, samba, baiao, reggae), les pièces
normalisées (`Piece` : basse, comping, batterie en temps de noire ; **jamais la mélodie** : la banque ne l'extrait pas) lues
dans le cache de L2 (`corpus/<source>/raw/shards`) ou, pour les sources que L2 n'a pas mises en cache, dans l'archive
d'origine (`corpus/<source>/raw`).

Sortie : un MIDI par pièce, 32 mesures, trois canaux — comme le moteur : accords sur 1, basse sur 2, batterie et percussions
sur 9 — avec les **programmes et contrôleurs du moteur** pour ce (profil, sous-style) : timbre égal.
"""

from __future__ import annotations

import glob
import hashlib
import io
import json
import pickle
import tarfile
from dataclasses import dataclass
from pathlib import Path

import mido

from ..backing.corpus_cache import ROOT
from ..styles.core import Piece
from .targets import CH_BASS, CH_CHORDS, CH_DRUMS, Target

L1_LOG = ROOT / "references" / "styles" / "afrocuban-l1-classification.jsonl"
MIN_CONFIDENCE = 0.90
FALLBACK_CONFIDENCE = 0.80
MAX_REFS = 16
MIN_BARS = 16
RENDER_BARS = 32


@dataclass(frozen=True)
class RefRow:
    source: str  # source d'origine (`groove2groove`, `lmd`, `midi_archives`…)
    id: str  # identifiant de la banque (celui du journal)
    detail: str  # style d'éditeur / sous-style, pour la dispersion
    confidence: float | None


def corpus_dir(source: str) -> Path:
    return ROOT / "corpus" / source / "raw"


# ── Sélection ─────────────────────────────────────────────────────────────────────────────────────

def _l1_rows(sub: str) -> list[RefRow]:
    rows = []
    for line in L1_LOG.read_text(encoding="utf-8").splitlines():
        r = json.loads(line)
        if r.get("verdict") != "accepte" or r.get("sub_style") != sub or r.get("proxy"):
            continue
        if r.get("beats_per_bar") not in (4.0, 4) or (r.get("bars") or 0) < MIN_BARS or not {"bass", "drums"} <= set(r["roles"]):
            continue
        hint = next((h for h in r.get("hints", []) if h.startswith("style:")), r["id"])  # style d'éditeur ; sinon la pièce elle-même
        rows.append(RefRow(r["source"], r["id"], hint, None))
    return rows


def _l2_rows(style: str, min_conf: float) -> list[RefRow]:
    rows = []
    for path in sorted(glob.glob(str(ROOT / "corpus" / "*" / "classification.jsonl"))):
        for line in Path(path).read_text(encoding="utf-8").splitlines():
            r = json.loads(line)
            if r.get("reason") == "accepted" and r.get("style") == style and (r.get("confidence") or 0) >= min_conf and r.get("meter") == "4/4":
                detail = r["id"].split("/")[1] if r["source"] == "groove2groove" else r["id"]  # style d'éditeur, sinon la pièce
                rows.append(RefRow(r["source"], r["id"], detail, float(r["confidence"])))
    return rows


def _country_sub_rows(sub: str) -> list[RefRow]:
    """Pièces Groove2Groove d'un sous-groupe country (021/N1, P4) : celles que L2 a acceptées dans `country_bluegrass`, dont le style
    d'éditeur est dans `biab_styles` de `references/styles/country_<sous-groupe>_straight.json`. Aucun seuil de confiance : le groupe
    est défini par le nom du style de l'éditeur, non par le vote de L2 (la confiance de C_VINCE est 0,60, celle de C_VINCE2 0,96)."""
    names = set(json.loads((ROOT / "references" / "styles" / f"country_{sub}_straight.json").read_text(encoding="utf-8"))["biab_styles"])
    rows = []
    for line in (ROOT / "corpus" / "groove2groove" / "classification.jsonl").read_text(encoding="utf-8").splitlines():
        r = json.loads(line)
        if r.get("reason") != "accepted" or r.get("style") != "country_bluegrass" or r.get("meter") != "4/4" or r.get("feel") != "straight":
            continue
        style = r["id"].split("/")[1].rsplit("_", 1)[0]
        if style in names:
            rows.append(RefRow("groove2groove", r["id"], style, float(r["confidence"])))
    return rows


def candidates(target: Target) -> list[RefRow]:
    if target.ref_label.startswith("afrocuban:"):
        return _l1_rows(target.ref_label.split(":", 1)[1])
    if target.ref_label.startswith("country_sub:"):
        return _country_sub_rows(target.ref_label.split(":", 1)[1])
    rows = _l2_rows(target.ref_label, MIN_CONFIDENCE)
    if len({r.source for r in rows}) < 2 or len(rows) < 8:  # banque trop étroite : on descend le seuil, et on le dit
        rows = _l2_rows(target.ref_label, FALLBACK_CONFIDENCE)
    return rows


def select(rows: list[RefRow], n: int = MAX_REFS, min_n: int = 8) -> list[RefRow]:
    """`n` pièces au plus, déterministes : tourniquet entre sources, au plus `per_detail` pièces par style d'éditeur ou par
    interprète (aucun style Band-in-a-Box ne domine ; `per_detail` monte de 2 à 4 seulement si la banque a moins de `min_n`
    pièces sinon), ordre de chaque groupe par empreinte de l'identifiant."""
    def h(r: RefRow) -> str:
        return hashlib.sha1(r.id.encode()).hexdigest()

    picked: list[RefRow] = []
    for per_detail in (2, 3, 4):
        by_source: dict[str, list[RefRow]] = {}
        taken: dict[tuple[str, str], int] = {}
        for r in sorted(rows, key=h):
            if taken.get((r.source, r.detail), 0) >= per_detail:
                continue
            taken[(r.source, r.detail)] = taken.get((r.source, r.detail), 0) + 1
            by_source.setdefault(r.source, []).append(r)
        picked = []
        sources = sorted(by_source, key=lambda s: (s == "groove2groove", s))  # sources humaines d'abord dans le tourniquet
        while len(picked) < n and any(by_source.values()):
            for s in sources:
                if by_source[s] and len(picked) < n:
                    picked.append(by_source[s].pop(0))
        if len(picked) >= min_n:
            break
    return picked


# ── Lecture des pièces ────────────────────────────────────────────────────────────────────────────

def _g2g_l2_id(row_id: str) -> str:
    """`g2g/<split>/<chart>.<style>_<sub>` (L1) → `<split>/<style>_<sub>/<chart>` (L2)."""
    if not row_id.startswith("g2g/"):
        return row_id
    _, split, rest = row_id.split("/", 2)
    chart, style = rest.split(".", 1)
    return f"{split}/{style}/{chart}"


def _from_shards(source: str, wanted: dict[str, str]) -> dict[str, Piece]:
    """Pièces de L2 du cache de tranches. `wanted` : id de la tranche → id de la banque."""
    found: dict[str, Piece] = {}
    for path in sorted(glob.glob(str(corpus_dir(source) / "shards" / "shard-*.pkl"))):
        with open(path, "rb") as fh:
            _, results = pickle.load(fh)
        for piece, _row in results:
            if piece is not None and piece.pid in wanted:
                found[wanted[piece.pid]] = piece
        del results
        if len(found) == len(wanted):
            break
    return found


def _from_archives(rows: list[RefRow]) -> dict[str, Piece]:
    """Sources que L2 ne met pas en cache : même extraction que L1 (`latin_pool._extract`)."""
    from ..styles.sources import latin_pool

    found: dict[str, Piece] = {}
    arch = [r for r in rows if r.source == "midi_archives"]
    if arch:
        root = corpus_dir("midi-archives")
        members = json.loads((root / "members.json").read_text(encoding="utf-8"))
        by_sha16 = {m["sha256"][:16]: m for m in members}
        for r in arch:
            m = by_sha16.get(r.id.split("/", 1)[1])
            if m is None:
                continue
            data = (root / m["zip"].replace(".zip", "") / m["member"]).read_bytes()
            piece = latin_pool._extract(data, "midi_archives", r.id)
            if piece is not None:
                found[r.id] = piece
    lmd_rows = {r.id: r for r in rows if r.source == "lmd"}
    if lmd_rows:
        wanted = {tuple(i.split("/")): i for i in lmd_rows}
        with tarfile.open(corpus_dir("lmd") / "lmd_matched.tar.gz", "r|gz") as tar:
            for member in tar:
                if not member.isfile() or not member.name.endswith(".mid"):
                    continue
                parts = member.name.split("/")
                key = (parts[-2], parts[-1][:-4])
                if key in wanted:
                    data = tar.extractfile(member).read()  # type: ignore[union-attr]
                    piece = latin_pool._extract(data, "lmd", wanted[key])
                    if piece is not None:
                        found[wanted[key]] = piece
    clean_rows = {r.id.split("/", 1)[1]: r.id for r in rows if r.source == "lmd_clean"}
    if clean_rows:
        with tarfile.open(corpus_dir("lmd-clean") / "clean_midi.tar.gz", "r|gz") as tar:
            for member in tar:
                if not member.isfile() or not member.name.endswith(".mid"):
                    continue
                data = tar.extractfile(member).read()  # type: ignore[union-attr]
                sha16 = hashlib.sha256(data).hexdigest()[:16]
                if sha16 in clean_rows:
                    piece = latin_pool._extract(data, "lmd_clean", clean_rows[sha16])
                    if piece is not None:
                        found[clean_rows[sha16]] = piece
    return found


def load_pieces(rows: list[RefRow]) -> dict[str, Piece]:
    """`{id de la banque: Piece}` pour les lignes données ; une ligne introuvable est absente du résultat (jamais inventée)."""
    found: dict[str, Piece] = {}
    for source in sorted({r.source for r in rows}):
        sub = [r for r in rows if r.source == source]
        if source in ("groove2groove", "lmd", "midicaps", "pdmx", "xmidi") and (corpus_dir(source) / "shards").is_dir():
            wanted = {_g2g_l2_id(r.id): r.id for r in sub}
            found.update(_from_shards(source, wanted))
    missing = [r for r in rows if r.id not in found]
    if missing:
        found.update(_from_archives(missing))
    return found


# ── Pièce → MIDI ──────────────────────────────────────────────────────────────────────────────────

TICKS = 480


def best_window(piece: Piece, bars: int = RENDER_BARS) -> int:
    """Première mesure de la fenêtre de `bars` mesures la plus dense en notes (pas de 4 mesures) ; 0 si la pièce est plus courte."""
    bpb = piece.beats_per_bar
    n = piece.n_bars or int(max((n.on for n in piece.bass + piece.comp + piece.drums), default=0) // bpb) + 1
    if n <= bars:
        return 0
    counts = [0] * (n + 1)
    for note in piece.bass + piece.comp + piece.drums:
        counts[min(int(note.on // bpb), n)] += 1
    best, best_start = -1, 0
    for start in range(0, n - bars + 1, 4):
        total = sum(counts[start : start + bars])
        if total > best:
            best, best_start = total, start
    return best_start


def piece_to_midi(piece: Piece, setup: dict[int, dict[str, int]], bars: int = RENDER_BARS) -> bytes:
    """Les trois couches d'une pièce en MIDI : un canal par rôle, programmes et contrôleurs du moteur (`setup`).

    Fenêtre de `bars` mesures (`best_window`) ; une pièce plus courte est bouclée. Tempo = `piece.bpm` (celui du style pour
    Groove2Groove, dont tous les fichiers portent 120). Durées et vélocités de la pièce, inchangées.
    """
    bpb = piece.beats_per_bar
    span = bars * bpb
    start_bar = best_window(piece, bars)
    n_bars = piece.n_bars or int(max((n.on for n in piece.bass + piece.comp + piece.drums), default=0) // bpb) + 1
    length = min(n_bars - start_bar, bars) * bpb if n_bars - start_bar > 0 else span
    voices = ((CH_CHORDS, piece.comp), (CH_BASS, piece.bass), (CH_DRUMS, piece.drums))
    events: list[tuple[int, int, mido.Message]] = []  # (tick, ordre, message) : note_off avant note_on au même tick
    for channel, notes in voices:
        for loop in range(0, int(-(-span // length))):
            offset = loop * length
            for n in notes:
                t = n.on - start_bar * bpb
                if not 0 <= t < length:
                    continue
                on = round((t + offset) * TICKS)
                if on >= span * TICKS:
                    continue
                dur = n.dur if channel != CH_DRUMS else min(n.dur, 0.25)
                off = min(round((t + offset + max(dur, 0.05)) * TICKS), round(span * TICKS) + TICKS)
                vel = max(1, min(127, n.vel or 80))
                events.append((on, 1, mido.Message("note_on", channel=channel, note=n.pitch, velocity=vel)))
                events.append((off, 0, mido.Message("note_off", channel=channel, note=n.pitch, velocity=0)))
    events.sort(key=lambda e: (e[0], e[1]))
    track = mido.MidiTrack()
    track.append(mido.MetaMessage("set_tempo", tempo=mido.bpm2tempo(piece.bpm or 100.0), time=0))
    for channel, st in sorted(setup.items()):
        if channel not in (CH_BASS, CH_CHORDS, CH_DRUMS):
            continue
        for cc in (7, 10, 91):
            if f"cc{cc}" in st:
                track.append(mido.Message("control_change", channel=channel, control=cc, value=st[f"cc{cc}"], time=0))
        if "program" in st:
            track.append(mido.Message("program_change", channel=channel, program=st["program"], time=0))
    now = 0
    for tick, _, msg in events:
        track.append(msg.copy(time=tick - now))
        now = tick
    out = mido.MidiFile(type=0, ticks_per_beat=TICKS)
    out.tracks.append(track)
    buf = io.BytesIO()
    out.save(file=buf)
    return buf.getvalue()
