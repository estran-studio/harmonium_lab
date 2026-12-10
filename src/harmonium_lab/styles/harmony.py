"""Accords des sources : Harte (GuitarSet, POP909), grilles ABC de Groove2Groove, inférence par gabarits pour les MIDI sans annotation."""

from __future__ import annotations

import re
from typing import Sequence

from ..backing.chords import Chord, from_engine, note_pc
from .core import ChordSpan, Note, Piece

_HARTE = re.compile(
    r"^(?P<root>[A-G][b#]*)(?::(?P<q>[^/(]*))?(?P<ext>\([^)]*\))?(?:/(?P<bass>[^ ]+))?$"
)

_QUALITY = {
    "": "",
    "maj": "",
    "min": "m",
    "m": "m",
    "7": "7",
    "maj7": "maj7",
    "min7": "m7",
    "dim": "dim",
    "dim7": "dim7",
    "hdim7": "m7b5",
    "hdim": "m7b5",
    "aug": "aug",
    "sus4": "sus4",
    "sus2": "sus2",
    "maj6": "6",
    "min6": "m6",
    "9": "9",
    "maj9": "maj9",
    "min9": "m9",
    "11": "11",
    "13": "13",
    "min11": "m11",
    "min13": "m13",
    "minmaj7": "mMaj7",
    "sus": "sus4",
    "5": "",
}


def parse_harte(symbol: str) -> Chord | None:
    """Symbole Harte → `Chord` ; `N`, `X` et les symboles hors grammaire donnent `None` (jamais devinés)."""
    symbol = symbol.strip()
    if symbol in ("N", "X", "", "N.C."):
        return None
    match = _HARTE.match(symbol)
    if match is None:
        return None
    root = note_pc(match["root"])
    quality = match["q"] if match["q"] is not None else ""
    suffix = _QUALITY.get(quality)
    if suffix is None:
        return None
    ext = match["ext"] or ""
    bass = root
    if match["bass"] and re.fullmatch(r"[A-G][b#]*", match["bass"]):
        bass = note_pc(match["bass"])
    try:
        # Parenthèses : seules les altérations de quinte et de neuvième usuelles sont gardées.
        alts = "".join(re.findall(r"[b#](?:5|9|11|13)", ext))
        return from_engine(root, bass, suffix + alts, is_minor=False)
    except Exception:  # noqa: BLE001 — symbole non analysé : compté par l'appelant
        return None


# --- Grilles d'accords de Groove2Groove (ABC) -------------------------------------------------------
# Chaque MIDI de Groove2Groove est la sortie d'un style Band-in-a-Box sur une grille écrite pour la tâche
# (`charts/<split>/abc/<grille>.abc`, `L:1/8`, `M:4/4`, accords entre guillemets suivis d'un silence `zN`) : les accords sont
# connus. L'inférence par gabarits n'y retrouve la fondamentale de la basse au premier temps que dans 60 % des cas, alors que la basse
# joue la fondamentale de la grille dans 100 % des mesures de la pièce vérifiée (021/P3) : les mesures qui dépendent de l'accord
# (degrés de la basse, voicing du comping, approche, arrivée) y lisaient le bruit de l'inférence, identique d'un style à l'autre.

_CHART_SYMBOL = re.compile(r"^[\^_<>@]*(?P<root>[A-G][b#]?)(?P<suffix>[^/.]*)\.*(?:/(?P<bass>[A-G][b#]?))?$")
_CHART_TOKEN = re.compile(r'"([^"]*)"|z(\d*)')


def parse_chart_symbol(symbol: str) -> Chord | None:
    """Symbole de grille Band-in-a-Box (`Cmaj7`, `G7sus`, `Em7b5`, `A7...`) → `Chord` ; `None` s'il n'est pas analysé."""
    match = _CHART_SYMBOL.match(symbol.strip())
    if match is None:
        return None
    suffix = re.sub(r"sus(?![24])", "sus4", match["suffix"]).replace("69", "6/9")
    root = note_pc(match["root"])
    bass = note_pc(match["bass"]) if match["bass"] else root
    try:
        return from_engine(root, bass, suffix)
    except Exception:  # noqa: BLE001 — suffixe hors grammaire : compté par l'appelant
        return None


def chart_spans(abc: str) -> tuple[list[ChordSpan], int]:
    """(accords, symboles non analysés) d'une grille ABC en 4/4, `L:1/8` : temps de noire depuis la première mesure jouée
    (après le décompte). Un symbole non analysé laisse un trou (le moteur de mesure ne devine pas)."""
    body = " ".join(line for line in abc.splitlines() if not re.match(r"^[A-Za-z]:", line))
    spans: list[ChordSpan] = []
    unparsed = 0
    pos, pending = 0.0, None
    for sym, rest in _CHART_TOKEN.findall(body):
        if sym:
            pending = sym
            continue
        length = int(rest or 1) / 2.0
        if pending is not None:
            chord = parse_chart_symbol(pending)
            if chord is None:
                unparsed += 1
            else:
                spans.append(ChordSpan(pos, pos + length, chord))
            pending = None
        pos += length
    return spans, unparsed


# Gabarits : (suffixe moteur, intervalles). Ordre = préférence à score égal (triades avant septièmes).
TEMPLATES: tuple[tuple[str, tuple[int, ...]], ...] = (
    ("", (0, 4, 7)),
    ("m", (0, 3, 7)),
    ("7", (0, 4, 7, 10)),
    ("m7", (0, 3, 7, 10)),
    ("maj7", (0, 4, 7, 11)),
    ("dim", (0, 3, 6)),
    ("sus4", (0, 5, 7)),
)
_NON_TONE = 0.55
_MIN_WEIGHT = 0.25
_SEVENTH_BONUS = 0.0


def infer_chords(
    piece: Piece,
    harmonic: Sequence[Note],
    window: float | None = None,
    bass: Sequence[Note] = (),
) -> list[ChordSpan] | None:
    """Accords par fenêtres (demi-mesure en 4/4, mesure sinon) d'après les notes harmoniques.

    Poids d'une note : durée plafonnée à 2 temps ; la basse compte pour moitié (elle désigne la
    fondamentale mais ne doit pas imposer sa propre analyse). Gabarit : somme des poids des notes
    d'accord moins `_NON_TONE` fois celle des autres. Aucune note : fenêtre sans accord (le
    précédent continue). Documenté comme **inféré** (`chords_inferred`).
    """
    bpb = piece.beats_per_bar
    window = window or (bpb / 2 if bpb == 4.0 else bpb)
    end = max((n.on + n.dur for n in list(harmonic) + list(bass)), default=0.0)
    n_win = int(end // window) + 1
    weights = [[0.0] * 12 for _ in range(n_win)]
    for note in harmonic:
        w = min(note.dur, 2.0) or 0.25
        idx = min(int(note.on // window), n_win - 1)
        weights[idx][note.pitch % 12] += w
    for note in bass:
        w = 0.5 * (min(note.dur, 2.0) or 0.25)
        idx = min(int(note.on // window), n_win - 1)
        weights[idx][note.pitch % 12] += w
    spans: list[ChordSpan] = []
    for i, wv in enumerate(weights):
        total = sum(wv)
        if total <= _MIN_WEIGHT:
            continue
        best, best_score = None, -1e9
        for root in range(12):
            for suffix, ivs in TEMPLATES:
                tones = {(root + iv) % 12 for iv in ivs}
                score = sum(wv[p] for p in tones) - _NON_TONE * sum(
                    wv[p] for p in range(12) if p not in tones
                )
                score -= (
                    0.02 * total * len(ivs)
                )  # préférence faible pour les accords simples
                if score > best_score:
                    best, best_score = (root, suffix), score
        if best is None:
            continue
        chord = from_engine(best[0], best[0], best[1])
        start, stop = i * window, (i + 1) * window
        if (
            spans
            and spans[-1].chord.root == chord.root
            and spans[-1].chord.quality == chord.quality
            and abs(spans[-1].end - start) < 1e-6
        ):
            spans[-1].end = stop
        else:
            spans.append(ChordSpan(start, stop, chord))
    # Remplit les trous : un accord continue jusqu'au suivant.
    for a, b in zip(spans, spans[1:]):
        a.end = b.start
    return spans or None
