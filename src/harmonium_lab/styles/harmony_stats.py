"""021/H1 : mesures d'harmonie (grille d'accords) par style, relatives à la tonique.

Une **grille** (`Grid`) est la suite d'accords d'une pièce : soit *temporelle* (début et fin en temps de noire, mesures de
`beats_per_bar` temps), soit une suite d'*événements* d'accord sans durée (Chordonomicon : la durée d'un accord n'y est pas
écrite). `HarmonyAcc` verse des grilles et rend un JSON d'agrégats ; **aucune grille d'œuvre n'en sort** : seulement des
comptes, des parts, des centiles et des progressions génériques de 2 à 4 accords vues dans au moins deux pièces
(principe VII de la constitution). La même fonction mesure le corpus et le moteur (`harmony_report`).

Conventions (toutes déclarées dans le JSON de sortie, champ `conventions`) :

- **Identité d'accord** : (fondamentale, qualité) avec qualité parmi `maj min dom dim hdim aug sus power` ; la septième
  (`sev` : 0 aucune, 1 mineure, 2 majeure) ne sert qu'à la distribution des qualités. `C`, `C6`, `Cmaj7` sont le même
  accord pour le rythme harmonique et les accords distincts (les accords **inférés** des MIDI d'amateurs hésitent entre eux).
- **Normalisation** : les accords adjacents de même identité sont fusionnés ; un accord plus court qu'un temps est absorbé par
  le précédent (bruit de l'inférence par fenêtres, jamais un changement d'harmonie).
- **Tonique** : estimée par la même fonction pour toutes les sources (`estimate_key`, corrélation du profil de classes de hauteur
  des accords avec les profils de Krumhansl, plus un bonus pour la fondamentale du premier et du dernier accord) ; les degrés
  sont relatifs à la tonique du mode (mineur : la tonique mineure). L'accord annoté des sources (POP909 : `key_audio`)
  sert à mesurer l'erreur de l'estimateur, jamais à remplacer son résultat.
- **Une pièce, une voix** : les agrégats sont des moyennes de parts *par pièce* (une longue pièce ne pèse pas plus
  qu'une courte) ; les centiles sont des centiles de valeurs par pièce.
"""

from __future__ import annotations

import hashlib
import math
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from typing import Any, Iterable, Sequence

from ..backing._util import percentiles as _percentiles
from ..backing.chords import Chord
from .core import ChordSpan

QUALITIES = ("maj", "min", "dom", "dim", "hdim", "aug", "sus", "power")
FAMILY_SUFFIX = {"maj": "", "min": "m", "dom": "7", "dim": "°", "hdim": "ø", "aug": "+", "sus": "sus", "power": "5"}
# Qualité détaillée (distribution des qualités) : famille + septième écrite.
CLASSES = ("maj", "maj7", "min", "min7", "minmaj7", "dom", "dim", "hdim", "aug", "sus", "power")
ROMAN = ("I", "bII", "II", "bIII", "III", "IV", "bV", "V", "bVI", "VI", "bVII", "VII")
MAJOR_SCALE = frozenset((0, 2, 4, 5, 7, 9, 11))
MINOR_SCALE = frozenset((0, 2, 3, 5, 7, 8, 10, 11))  # naturelle + sensible (accord de dominante / sensible harmoniques)
WINDOWS = (16, 32)
VAMP_WINDOW = 8
VAMP_MAX_CHORDS = 2
LAGS = (2, 4, 8, 16, 32)
PERIODS = (1, 2, 3, 4, 6, 8, 12, 16, 24, 32, 48)
PERIOD_MIN_MATCH = 0.9
MIN_PIECES_PROGRESSION = 2
TOP_PROGRESSIONS = 10
ROUND = 4
# Bornes du rythme harmonique, en mesures par accord (sous-mesure, 1, 2, 4, 8, 16 et plus).
RHYTHM_BINS = ((0.0, 0.75, "demi_mesure"), (0.75, 1.5, "1"), (1.5, 3.0, "2"), (3.0, 6.0, "4"), (6.0, 12.0, "8"), (12.0, 1e9, "16_et_plus"))
SHORT_SPAN_BEATS = 1.0  # accord plus court : absorbé

# Profils de Krumhansl et Kessler (1982).
KK_MAJOR = (6.35, 2.23, 3.48, 2.33, 4.38, 4.09, 2.52, 5.19, 2.39, 3.66, 2.29, 2.88)
KK_MINOR = (6.33, 2.68, 3.52, 5.38, 2.60, 3.53, 2.54, 4.75, 3.98, 2.69, 3.34, 3.17)
TONES = {
    "maj": (0, 4, 7), "min": (0, 3, 7), "dom": (0, 4, 7, 10), "dim": (0, 3, 6), "hdim": (0, 3, 6, 10),
    "aug": (0, 4, 8), "sus": (0, 5, 7), "power": (0, 7),
}

RELIABILITY_RULE = {
    "assez": "≥ 8 grilles distinctes, ≥ 3 interprètes (ou interprète inconnu), ≥ 300 mesures",
    "juste": "≥ 3 grilles distinctes et ≥ 60 mesures",
    "peu": "en dessous",
}


def r(x: float | None, d: int = ROUND) -> float | None:
    return None if x is None else round(float(x), d)


def share(a: float, b: float) -> float | None:
    return round(a / b, ROUND) if b else None


# ── Représentation ──────────────────────────────────────────────────────────────────────────────

# (début, fin, fondamentale, qualité, septième) : début et fin en temps de noire (événements : indices).
Span = tuple[float, float, int, str, int]


def seventh_of(chord: Chord) -> int:
    rel = {(t - chord.root) % 12 for t in chord.tones}
    if chord.quality == "dom":
        return 1
    return 2 if 11 in rel else 1 if 10 in rel else 0


def class_of(quality: str, sev: int) -> str:
    """Qualité détaillée d'un accord : `maj`, `maj7`, `min`, `min7`, `minmaj7`, `dom`, `dim`, `hdim`, `aug`, `sus`, `power`."""
    if quality == "maj":
        return "maj7" if sev == 2 else "maj"
    if quality == "min":
        return "minmaj7" if sev == 2 else "min7" if sev == 1 else "min"
    return quality


@dataclass
class Grid:
    """La grille d'une pièce, en mémoire seulement (le cache d'un corpus garde ces champs hors dépôt)."""

    source: str
    pid: str
    style: str                      # identifiant de style de la banque (`afrocuban_son`, `bossa`…)
    spans: list[Span]
    beats_per_bar: float = 4.0
    n_bars: int | None = None
    kind: str = "timed"             # `timed` | `events`
    performer: str | None = None
    inferred: bool = False
    key_hint: tuple[int, str] | None = None   # (tonique, mode) annotés par la source, pour mesurer l'estimateur
    sections: list[tuple[str, int, int]] = field(default_factory=list)  # (étiquette, premier événement, dernier + 1)
    group: str | None = None         # sous-source (proxy : `singer_songwriter`, `salsa`…)

    def to_json(self) -> dict[str, Any]:
        d: dict[str, Any] = {"src": self.source, "pid": self.pid, "style": self.style, "kind": self.kind, "bpb": self.beats_per_bar,
                             "bars": self.n_bars, "perf": self.performer, "inf": self.inferred, "group": self.group,
                             "spans": [[round(a, 4), round(b, 4), c, q, s] for a, b, c, q, s in self.spans]}
        if self.key_hint:
            d["key"] = list(self.key_hint)
        if self.sections:
            d["sec"] = [list(s) for s in self.sections]
        return d

    @staticmethod
    def from_json(d: dict[str, Any]) -> "Grid":
        return Grid(d["src"], d["pid"], d["style"], [(a, b, c, q, s) for a, b, c, q, s in d["spans"]], d["bpb"], d["bars"], d["kind"],
                    d.get("perf"), d.get("inf", False), tuple(d["key"]) if d.get("key") else None,
                    [tuple(s) for s in d.get("sec", [])], d.get("group"))


def spans_of(chords: Sequence[ChordSpan]) -> list[Span]:
    return [(c.start, c.end, c.chord.root, c.chord.quality, seventh_of(c.chord)) for c in chords]


def grid_from_piece(piece: Any, style: str, group: str | None = None, key_hint: tuple[int, str] | None = None) -> Grid | None:
    """`Piece` (corpus ou moteur) → `Grid` ; `None` sans accord."""
    if not piece.chords:
        return None
    spans = spans_of(piece.chords)
    n_bars = piece.n_bars or int(math.ceil(max(s[1] for s in spans) / piece.beats_per_bar - 1e-9))
    return Grid(piece.source, piece.pid, style, spans, float(piece.beats_per_bar), n_bars, "timed", piece.performer,
                bool(piece.chords_inferred), key_hint, group=group)


# ── Normalisation ───────────────────────────────────────────────────────────────────────────────

def normalise(grid: Grid) -> list[Span]:
    """Accords adjacents de même identité fusionnés ; accords plus courts qu'un temps absorbés par le précédent."""
    spans = sorted(grid.spans, key=lambda s: (s[0], s[1]))
    out: list[Span] = []
    for start, end, root, quality, sev in spans:
        if grid.kind == "timed" and end - start < SHORT_SPAN_BEATS - 1e-9 and out and abs(out[-1][1] - start) < 1e-6:
            a, _, c, q, s_ = out[-1]
            out[-1] = (a, end, c, q, s_)
            continue
        if out and out[-1][2] == root and out[-1][3] == quality and abs(out[-1][1] - start) < 1e-6:
            a, _, c, q, s_ = out[-1]
            out[-1] = (a, end, c, q, max(s_, sev))
            continue
        out.append((start, end, root, quality, sev))
    return out


def to_events(grid: Grid) -> Grid:
    """Vue « événements » d'une grille temporelle : un accord par changement d'accord, sans durée (comparable à Chordonomicon)."""
    spans = normalise(grid)
    events = [(float(i), float(i + 1), c, q, s) for i, (_, _, c, q, s) in enumerate(spans)]
    return Grid(grid.source, grid.pid, grid.style, events, 1.0, len(events), "events", grid.performer, grid.inferred, grid.key_hint)


def unit(grid: Grid) -> float:
    """Longueur d'une « mesure » : `beats_per_bar` pour une grille temporelle, 1 pour une suite d'événements."""
    return grid.beats_per_bar if grid.kind == "timed" else 1.0


def bar_sequence(spans: Sequence[Span], unit_len: float, n_bars: int) -> list[tuple[int, str] | None]:
    """Identité de l'accord qui couvre le plus de temps dans chaque mesure ; `None` sans accord (ou moins d'un demi-mesure)."""
    seq: list[tuple[int, str] | None] = []
    j = 0
    for b in range(n_bars):
        lo, hi = b * unit_len, (b + 1) * unit_len
        cover: dict[tuple[int, str], float] = {}
        while j < len(spans) and spans[j][1] <= lo + 1e-9:
            j += 1
        k = j
        while k < len(spans) and spans[k][0] < hi - 1e-9:
            overlap = min(hi, spans[k][1]) - max(lo, spans[k][0])
            if overlap > 0:
                key = (spans[k][2], spans[k][3])
                cover[key] = cover.get(key, 0.0) + overlap
            k += 1
        best = max(cover.items(), key=lambda kv: (kv[1], -kv[0][0])) if cover else None
        seq.append(best[0] if best and best[1] >= unit_len / 2 - 1e-9 else None)
    return seq


# ── Tonique ─────────────────────────────────────────────────────────────────────────────────────

def _pearson(a: Sequence[float], b: Sequence[float]) -> float:
    ma, mb = sum(a) / len(a), sum(b) / len(b)
    num = sum((x - ma) * (y - mb) for x, y in zip(a, b))
    den = math.sqrt(sum((x - ma) ** 2 for x in a) * sum((y - mb) ** 2 for y in b))
    return num / den if den else 0.0


def estimate_key(spans: Sequence[Span]) -> tuple[int, str, float]:
    """(tonique, `major`|`minor`, confiance) d'une suite d'accords.

    Corrélation du profil de classes de hauteur (durée × notes d'accord, fondamentale pesant plus) avec les 24 profils de
    Krumhansl ; bonus de 0,10 par fondamentale de premier / dernier accord égale à la tonique, et 0,15 × la part de temps sur
    des accords de fondamentale la tonique dont la tierce est celle du mode (départage relatif majeur / mineur)."""
    profile = [0.0] * 12
    total = 0.0
    for start, end, root, quality, sev in spans:
        d = max(end - start, 1e-6)
        total += d
        for i, t in enumerate(TONES[quality]):
            profile[(root + t) % 12] += d * (1.0 if t == 0 else 0.6)
        if sev == 2:
            profile[(root + 11) % 12] += d * 0.5
    if not total:
        return 0, "major", 0.0
    first, last = spans[0], spans[-1]
    best = (-9.0, 0, "major")
    for mode, kk in (("major", KK_MAJOR), ("minor", KK_MINOR)):
        for tonic in range(12):
            rotated = [kk[(i - tonic) % 12] for i in range(12)]
            score = _pearson(profile, rotated)
            on_tonic = sum(max(e - s, 0.0) for s, e, c, q, _ in spans
                           if c == tonic and (q in ("maj", "dom", "sus", "power") if mode == "major" else q in ("min", "dim", "hdim", "sus", "power")))
            score += 0.10 * (first[2] == tonic) + 0.10 * (last[2] == tonic) + 0.15 * on_tonic / total
            if score > best[0]:
                best = (score, tonic, mode)
    return best[1], best[2], r(best[0]) or 0.0


# ── Mesures d'une pièce ─────────────────────────────────────────────────────────────────────────

def token(span: Span, tonic: int) -> str:
    return f"{ROMAN[(span[2] - tonic) % 12]}{FAMILY_SUFFIX[span[3]]}"


def resolves_down_fifth(a: Span, b: Span) -> bool:
    return (b[2] - a[2]) % 12 == 5


@dataclass
class PieceMeasure:
    """Ce qu'une pièce verse aux agrégats (aucune suite de chiffres de la pièce n'en sort)."""

    n_bars: int
    mode: str
    tonic: int
    key_score: float
    changes_per_bar: float | None
    chord_bars: list[float]               # durée de chaque accord, en mesures
    distinct: dict[int, float]            # fenêtre → nombre moyen d'accords distincts
    vamp_share: float | None
    vamp_pattern: str | None
    vamp_tail_bars: int
    body_before_tail_bars: int
    repeat_lag: dict[int, float | None]
    period: int | None | str
    classes: Counter                      # durée par qualité détaillée
    degrees: Counter                      # durée par degré (0..11)
    degree_quality: Counter               # durée par (degré, famille)
    dominant_share: float | None
    secondary_dominant_share: float | None
    tritone_sub_share: float | None
    ii_v_share: float | None
    borrowed: dict[str, float]
    chromatic_share: float | None
    ngrams: dict[int, Counter]
    grid_hash: str
    section_repeat: float | None = None


def _windows(seq: Sequence[Any], size: int) -> list[Sequence[Any]]:
    return [seq[i:i + size] for i in range(0, len(seq) - size + 1, size)]


def _distinct(window: Sequence[Any]) -> int:
    return len({c for c in window if c is not None})


def measure_piece(grid: Grid) -> PieceMeasure | None:
    spans = normalise(grid)
    if not spans:
        return None
    ulen = unit(grid)
    n_bars = grid.n_bars or int(math.ceil(spans[-1][1] / ulen - 1e-9))
    if n_bars < 1:
        return None
    tonic, mode, key_score = estimate_key(spans)
    seq = bar_sequence(spans, ulen, n_bars)
    total = sum(e - s for s, e, *_ in spans)
    if total <= 0:
        return None
    chord_bars = [(e - s) / ulen for s, e, *_ in spans]

    distinct = {}
    for size in WINDOWS:
        ws = _windows(seq, size)
        if ws:
            distinct[size] = sum(_distinct(w) for w in ws) / len(ws)
    vw = _windows(seq, VAMP_WINDOW)
    flags = ["V" if _distinct(w) <= VAMP_MAX_CHORDS else "B" for w in vw]
    vamp_share = flags.count("V") / len(flags) if flags else None
    tail = 0
    while tail < len(flags) and flags[len(flags) - 1 - tail] == "V":
        tail += 1
    body = 0
    if tail < len(flags):
        j = len(flags) - tail
        while j > 0 and flags[j - 1] == "B":
            body += 1
            j -= 1
    pattern = None
    if len(flags) >= 3:
        text = "".join(flags)
        if set(text) == {"V"}:
            pattern = "tout_vamp"
        elif set(text) == {"B"}:
            pattern = "sans_vamp"
        elif "VB" not in text and "B" in text and text.rstrip("V") != text:
            pattern = "corps_puis_vamp"
        elif "BV" not in text and text.lstrip("V") != text:
            pattern = "vamp_puis_corps"
        else:
            pattern = "alterne"

    def match(lag: int) -> float | None:
        pairs = [(seq[i], seq[i - lag]) for i in range(lag, len(seq)) if seq[i] is not None and seq[i - lag] is not None]
        return sum(a == b for a, b in pairs) / len(pairs) if len(pairs) >= 4 else None

    repeat = {lag: match(lag) for lag in LAGS if n_bars >= lag + 4}
    period: int | None | str = None
    for p in PERIODS:
        if n_bars < max(2 * p, p + 4):
            break
        m = match(p)
        if m is not None and m >= PERIOD_MIN_MATCH:
            period = "constant" if p == 1 else p
            break

    classes: Counter = Counter()
    degrees: Counter = Counter()
    deg_quality: Counter = Counter()
    scale = MAJOR_SCALE if mode == "major" else MINOR_SCALE
    chromatic = 0.0
    borrowed: dict[str, float] = defaultdict(float)
    for s, e, root, quality, sev in spans:
        d = e - s
        deg = (root - tonic) % 12
        classes[class_of(quality, sev)] += d
        degrees[deg] += d
        deg_quality[(deg, quality)] += d
        if deg not in scale:
            chromatic += d
        if mode == "major":
            if deg == 5 and quality in ("min", "hdim"):
                borrowed["iv_mineur"] += d
            if deg == 10 and quality in ("maj", "dom"):
                borrowed["bVII"] += d
            if deg == 8 and quality in ("maj", "dom"):
                borrowed["bVI"] += d
            if deg == 3 and quality in ("maj", "dom"):
                borrowed["bIII"] += d
        else:
            if deg == 7 and quality in ("maj", "dom"):
                borrowed["V_majeur"] += d
            if deg == 5 and quality in ("maj", "dom"):
                borrowed["IV_majeur"] += d

    n = len(spans)
    dom = sum(1 for sp in spans if sp[3] == "dom")
    secondary = tritone = ii_v = 0
    for i, sp in enumerate(spans):
        nxt = spans[i + 1] if i + 1 < n else None
        if sp[3] == "dom" and nxt is not None:
            deg = (sp[2] - tonic) % 12
            if resolves_down_fifth(sp, nxt) and deg != 7:
                secondary += 1
            if (nxt[2] - sp[2]) % 12 == 11:
                tritone += 1
        if sp[3] == "dom" and i > 0 and spans[i - 1][3] in ("min", "hdim") and (sp[2] - spans[i - 1][2]) % 12 == 5:
            ii_v += 1

    toks = [token(sp, tonic) for sp in spans]
    ngrams: dict[int, Counter] = {k: Counter(tuple(toks[i:i + k]) for i in range(len(toks) - k + 1)) for k in (2, 3, 4)}
    digest = hashlib.sha1(("|".join(toks[:48]) + f"#{mode}").encode()).hexdigest()[:12]
    return PieceMeasure(
        n_bars=n_bars, mode=mode, tonic=tonic, key_score=key_score, changes_per_bar=n / n_bars, chord_bars=chord_bars, distinct=distinct,
        vamp_share=vamp_share, vamp_pattern=pattern, vamp_tail_bars=tail * VAMP_WINDOW, body_before_tail_bars=body * VAMP_WINDOW,
        repeat_lag=repeat, period=period, classes=classes, degrees=degrees, degree_quality=deg_quality,
        dominant_share=dom / n, secondary_dominant_share=secondary / n, tritone_sub_share=tritone / n,
        ii_v_share=(ii_v / dom) if dom else None,
        borrowed={k: v / total for k, v in borrowed.items()}, chromatic_share=chromatic / total,
        ngrams=ngrams, grid_hash=digest)


def event_sections(grid: Grid) -> float | None:
    """Parts des sections qui reprennent **exactement** une section plus ancienne de même étiquette (Chordonomicon)."""
    if not grid.sections:
        return None
    seen: dict[str, list[tuple]] = defaultdict(list)
    repeats = later = 0
    for label, a, b in grid.sections:
        body = tuple((s[2], s[3]) for s in grid.spans[a:b])
        if seen[label]:
            later += 1
            repeats += body in seen[label]
        seen[label].append(body)
    return repeats / later if later else None


# ── Agrégat ─────────────────────────────────────────────────────────────────────────────────────

def mean_of(values: Iterable[float | None]) -> float | None:
    v = [x for x in values if x is not None]
    return r(sum(v) / len(v)) if v else None


def pcts(values: Sequence[float], qs: Iterable[int] = (10, 25, 50, 75, 90)) -> dict[str, Any]:
    out: dict[str, Any] = {"n": len(values)}
    out.update(_percentiles(list(values), qs))
    if values:
        out["mean"] = round(sum(values) / len(values), ROUND)
    return out


def reliability(grids: int, performers: int | None, bars: int, cap: str | None = None) -> str:
    if grids >= 8 and bars >= 300 and (performers is None or performers >= 3):
        level = "assez"
    elif grids >= 3 and bars >= 60:
        level = "juste"
    else:
        level = "peu"
    order = ("peu", "juste", "assez")
    return level if cap is None or order.index(level) <= order.index(cap) else cap


class HarmonyAcc:
    """Un accumulateur par (style, source) : `add(grille)` puis `summary()`."""

    def __init__(self) -> None:
        self.pieces: list[PieceMeasure] = []
        self.grids: list[Grid] = []
        self.performers: set[str] = set()
        self.unknown_performer = False
        self.kinds: Counter = Counter()
        self.inferred = 0
        self.key_checks: list[tuple[int, str, int, str]] = []
        self.sections: list[float] = []
        self.dropped = 0

    def add(self, grid: Grid) -> None:
        m = measure_piece(grid)
        if m is None:
            self.dropped += 1
            return
        self.pieces.append(m)
        self.kinds[grid.kind] += 1
        self.inferred += grid.inferred
        if grid.performer:
            self.performers.add(grid.performer)
        else:
            self.unknown_performer = True
        if grid.key_hint:
            self.key_checks.append((m.tonic, m.mode, *grid.key_hint))
        s = event_sections(grid)
        if s is not None:
            self.sections.append(s)

    def summary(self, cap: str | None = None) -> dict[str, Any] | None:
        ps = self.pieces
        if not ps:
            return None
        timed = self.kinds.get("timed", 0) >= self.kinds.get("events", 0)
        distinct_grids = len({p.grid_hash for p in ps})
        bars = sum(p.n_bars for p in ps)
        out: dict[str, Any] = {
            "kind": "timed" if timed else "events",
            "pieces": len(ps),
            "distinct_grids": distinct_grids,
            "performers": None if self.unknown_performer else len(self.performers),
            "bars": bars,
            "chords_inferred_share": share(self.inferred, len(ps)),
            "reliability": reliability(distinct_grids, None if self.unknown_performer else len(self.performers), bars, cap),
        }
        out["mode"] = {"major": share(sum(p.mode == "major" for p in ps), len(ps)), "minor": share(sum(p.mode == "minor" for p in ps), len(ps)),
                       "key_score_median": r(sorted(p.key_score for p in ps)[len(ps) // 2])}
        if self.key_checks:
            n = len(self.key_checks)
            out["mode"]["estimator_vs_annotation"] = {
                "pieces": n,
                "tonic_and_mode": share(sum(t == a and m == b for t, m, a, b in self.key_checks), sum(b is not None for *_, b in self.key_checks)) if any(b is not None for *_, b in self.key_checks) else None,
                "tonic": share(sum(t == a for t, m, a, b in self.key_checks), n),
                "relative_confusion": share(sum(t != a and ((t + 3) % 12 == a and m == "minor" and b == "major" or (t - 3) % 12 == a and m == "major" and b == "minor")
                                                for t, m, a, b in self.key_checks), n)}
        unit_label = "mesures" if timed else "événements d'accord"
        rhythm_values = [b for p in ps for b in p.chord_bars]
        out["rhythm"] = {
            "unit": unit_label,
            "changes_per_bar": pcts([p.changes_per_bar for p in ps if p.changes_per_bar is not None]),
            "bars_per_chord_mean": mean_of(p.n_bars / max(len(p.chord_bars), 1) for p in ps),
            "chord_length_bars": {label: share(sum(lo <= b < hi for b in rhythm_values), len(rhythm_values)) for lo, hi, label in RHYTHM_BINS},
            "share_of_time_in_chords_ge_4_bars": mean_of(sum(b for b in p.chord_bars if b >= 3.0) / sum(p.chord_bars) for p in ps),
        } if timed else {"unit": unit_label, "note": "durée d'un accord non écrite dans cette source : aucun rythme harmonique"}
        out["distinct_chords"] = {f"per_{w}": pcts([p.distinct[w] for p in ps if w in p.distinct]) for w in WINDOWS}
        out["distinct_chords"]["unit"] = unit_label
        v = [p for p in ps if p.vamp_share is not None]
        out["vamp"] = {
            "definition": f"fenêtre de {VAMP_WINDOW} {unit_label} avec ≤ {VAMP_MAX_CHORDS} accords distincts",
            "window_share": mean_of(p.vamp_share for p in v),
            "pieces_half_or_more": share(sum(p.vamp_share >= 0.5 for p in v), len(v)),
            "pieces_with_vamp": share(sum(p.vamp_share > 0 for p in v), len(v)),
            "pieces": len(v),
        }
        pat = Counter(p.vamp_pattern for p in ps if p.vamp_pattern)
        tails = [p for p in ps if p.vamp_pattern == "corps_puis_vamp"]
        out["sections"] = {
            "pattern_pieces": sum(pat.values()),
            "pattern": {k: share(pat.get(k, 0), sum(pat.values())) for k in ("sans_vamp", "corps_puis_vamp", "vamp_puis_corps", "alterne", "tout_vamp")},
            "tail_vamp_bars": pcts([p.vamp_tail_bars for p in tails]) if tails else None,
            "body_before_tail_bars": pcts([p.body_before_tail_bars for p in tails]) if tails else None,
            "period": {str(k): share(sum(p.period == k for p in ps), len(ps)) for k in ("constant", *PERIODS[1:])} | {"aucune": share(sum(p.period is None for p in ps), len(ps))},
            "period_median_bars": (lambda xs: xs[len(xs) // 2] if xs else None)(sorted(p.period for p in ps if isinstance(p.period, int))),
            "repeat_at_lag": {str(l): mean_of(p.repeat_lag.get(l) for p in ps) for l in LAGS},
            "section_label_repeat": mean_of(self.sections) if self.sections else None,
        }
        total_class = {c: mean_of(p.classes.get(c, 0.0) / sum(p.classes.values()) for p in ps) for c in CLASSES}
        out["qualities"] = {
            "by_class": total_class,
            "seventh_share": r(sum((total_class[c] or 0) for c in ("maj7", "min7", "minmaj7", "dom"))),
            "triad_or_sixth_share": r(sum((total_class[c] or 0) for c in ("maj", "min", "dim", "aug", "sus", "power"))),
        }
        out["degrees"] = {ROMAN[d]: mean_of(p.degrees.get(d, 0.0) / sum(p.degrees.values()) for p in ps) for d in range(12)}
        dq: Counter = Counter()
        for p in ps:
            t = sum(p.degree_quality.values())
            for k, val in p.degree_quality.items():
                dq[k] += val / t / len(ps)
        out["degree_quality"] = {f"{ROMAN[d]}{FAMILY_SUFFIX[q]}": round(x, ROUND) for (d, q), x in dq.most_common(24)}
        borrowed_keys = sorted({k for p in ps for k in p.borrowed})
        major = [p for p in ps if p.mode == "major"]
        minor = [p for p in ps if p.mode == "minor"]
        out["harmony"] = {
            "dominant_chord_share": mean_of(p.dominant_share for p in ps),
            "secondary_dominant_share": mean_of(p.secondary_dominant_share for p in ps),
            "tritone_substitution_share": mean_of(p.tritone_sub_share for p in ps),
            "ii_V_share_of_dominants": mean_of(p.ii_v_share for p in ps),
            "chromatic_root_share": mean_of(p.chromatic_share for p in ps),
            "borrowed_major_mode": {k: mean_of(p.borrowed.get(k, 0.0) for p in major) for k in borrowed_keys if k in ("iv_mineur", "bVII", "bVI", "bIII")} if major else None,
            "borrowed_minor_mode": {k: mean_of(p.borrowed.get(k, 0.0) for p in minor) for k in borrowed_keys if k in ("V_majeur", "IV_majeur")} if minor else None,
            "definition": "dominante secondaire = accord de dominante (qualité dom) hors degré V suivi d'un accord une quinte plus bas (I7 → IV7 du blues compris) ; "
                          "emprunt = iv mineur, bVII, bVI, bIII en mode majeur (part du temps) ; en mineur, V majeur et IV majeur ; "
                          f"racines hors gamme = majeure, ou mineure naturelle + sensible",
        }
        prog: dict[str, Any] = {}
        for k in (2, 3, 4):
            cnt_pieces: Counter = Counter()
            freq: Counter = Counter()
            for p in ps:
                grams = p.ngrams[k]
                total_g = sum(grams.values())
                for g, c in grams.items():
                    cnt_pieces[g] += 1
                    freq[g] += c / total_g
            rows = [(g, cnt_pieces[g], freq[g]) for g in cnt_pieces if cnt_pieces[g] >= MIN_PIECES_PROGRESSION]
            rows.sort(key=lambda x: (-x[2], -x[1], x[0]))
            prog[str(k)] = [{"chords": "-".join(g), "piece_share": share(n_, len(ps)), "frequency": round(f / len(ps), ROUND)} for g, n_, f in rows[:TOP_PROGRESSIONS]]
        out["progressions"] = {"note": "suites de 2 à 4 accords (degrés + famille de qualité, accords adjacents distincts), vues dans ≥ 2 pièces ; "
                                       "frequency = part moyenne par pièce parmi ses suites de même longueur", **prog}
        return out


def reference_keys(data: dict[str, Any], kind: str = "timed") -> tuple[list[str], str]:
    """Sources d'un JSON de `references/styles/harmonie/` qui servent de référence, et leur palier.

    Paliers (la règle de S1 — le direct avant le proxy — et, ici, l'accord annoté avant l'accord inféré, biaisé) : direct annoté, direct inféré,
    proxy annoté, proxy inféré ; fiabilité `assez` ou `juste` ; jamais un témoin (grille indépendante du style). Le premier palier non vide l'emporte."""
    for role in ("reference", "proxy"):
        for inferred in (False, True):
            keys = [k for k, s in data["sources"].items()
                    if s["role"] == role and s["kind"] == kind and s["reliability"] in ("assez", "juste") and bool(s["chords_inferred_share"]) == inferred]
            if keys:
                return keys, f"{'direct' if role == 'reference' else 'proxy'}, {'inférés' if inferred else 'annotés'}"
    return [], "—"

