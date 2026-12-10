"""Phase 021, L1 : références par sous-style afro-cubain (son, cha-cha-chá, bolero, mambo, songo…).

Trois pièces, toutes pures (aucun accès disque) pour pouvoir être testées :

* **Classement** (`decide`) : une pièce MIDI entre dans un sous-style si **un seul** sous-style est désigné par
  son titre (ou par un tag Last.fm de score ≥ `TAG_MIN`), que son mètre est 4/4 ou 2/4 droit et que son tempo
  n'est pas en contradiction grossière avec le sous-style (`TEMPO_WINDOW`). Deux désignations différentes, un
  mot exclu (Boléro de Ravel, musique de jeu vidéo…), aucune désignation : la pièce est **rejetée** et le motif
  compté. Le genre « latin » seul, « salsa » (proxy du son, rangé à part) et « rumba » seul (flamenca, congolaise,
  de salon : trop ambigu) ne désignent aucun sous-style.
* **Clave** (`detect_clave`) : forme (son, rumba) et sens (3-2 / 2-3) de la clave jouée sur la percussion, par
  recouvrement exact (F1) des attaques d'un cycle de deux mesures de 16 pas avec les quatre gabarits. Le sens
  n'est lisible que **relativement à la première mesure du fichier** (la clave est un cycle de deux mesures : sans
  point de départ de phrase, 3-2 et 2-3 ne diffèrent que par la parité de la mesure) ; il est donc rapporté comme
  « convention de fichier », jamais comme vérité musicale.
* **Mesures propres au latin** (`LatinPercAcc`, `tumbao_stats`) : rôles de percussion latine (clave, cloche,
  güiro, maracas, bongo, conga, timbales…) par pas de 16, figures de cloche et de güiro, tumbao (attaques de basse
  sur le « et » de 2, le 4 et l'anticipation).

Ce que ce module ne fait pas : écrire un nom de style dans un moteur. Les sous-styles sont des étiquettes de
**sources** (principe VII : seules des statistiques sortent du labo).
"""

from __future__ import annotations

import re
import unicodedata
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from typing import Any, Iterable, Sequence

from .core import Note, Piece
from .measure import (
    MIN_PIECES_PATTERN,
    TOP_PATTERNS,
    grid_for,
    pattern_key,
    pcts,
    place,
    r,
    reliability,
    share,
)

SUB_STYLES = (
    "son",
    "cha_cha",
    "bolero",
    "mambo",
    "songo",
    "guajira",
    "guaracha",
    "timba",
    "mozambique",
    "rumba",
)
"""Sous-styles que le classement sait désigner (le profil pilote en retient cinq ; les autres sont mesurés si une source existe)."""

TAG_MIN = 50
"""Score Last.fm minimal (0-100) d'un tag de sous-style (plus strict que `lmd.TAG_MIN` : un tag social se trompe plus qu'un titre)."""

TEMPO_WINDOW: dict[str, tuple[float, float]] = {
    "son": (70.0, 200.0),
    "cha_cha": (90.0, 150.0),
    "bolero": (50.0, 125.0),
    "mambo": (100.0, 260.0),
    "songo": (80.0, 220.0),
    "guajira": (70.0, 200.0),
    "guaracha": (100.0, 260.0),
    "timba": (90.0, 220.0),
    "mozambique": (80.0, 200.0),
    "rumba": (70.0, 200.0),
}
"""Fenêtre de tempo (noires par minute du fichier) hors de laquelle un titre contredit le sous-style (règle de métier :
elle ne sert qu'à écarter une contradiction grossière, jamais à choisir entre deux sous-styles). Elle est large à dessein
parce que le comptage du tempo diffère d'un séquenceur à l'autre (voir le compte rendu, § tempo)."""

ACCEPTED_METERS = (4.0, 2.0)

_NONLETTER_BEFORE = r"(?<![a-z])"
_NONLETTER_AFTER = r"(?![a-z])"

TITLE_RULES: dict[str, str] = {
    "cha_cha": rf"{_NONLETTER_BEFORE}cha ?cha(?: ?cha)?{_NONLETTER_AFTER}",
    "bolero": rf"{_NONLETTER_BEFORE}boleros?{_NONLETTER_AFTER}",
    "mambo": rf"{_NONLETTER_BEFORE}mambo{_NONLETTER_AFTER}",
    "songo": rf"{_NONLETTER_BEFORE}songo{_NONLETTER_AFTER}",
    "guajira": r"guajira|guarjira",
    "guaracha": r"guaracha",
    "timba": rf"{_NONLETTER_BEFORE}timba{_NONLETTER_AFTER}",
    "mozambique": rf"{_NONLETTER_BEFORE}mozambique{_NONLETTER_AFTER}",
    "son": rf"son montuno|son cubano|^son (?:medium|slow)|{_NONLETTER_BEFORE}montuno{_NONLETTER_AFTER}",
    "rumba": r"guaguanc",
}
"""Motifs de titre (texte normalisé par `normalize`). `rumba` seul n'en fait pas partie : voir `AMBIGUOUS_TITLE`."""

PROXY_TITLE_RULES = {"salsa": rf"{_NONLETTER_BEFORE}salsa{_NONLETTER_AFTER}"}
"""Désignation d'un proxy (rangé à part, jamais pris pour un sous-style)."""

AMBIGUOUS_TITLE = {"rumba": rf"{_NONLETTER_BEFORE}rumba{_NONLETTER_AFTER}"}
"""Mots trop ambigus pour désigner un sous-style (rumba flamenca, congolaise, de salon…) : la pièce est rejetée."""

EXCLUDED_TOKENS = re.compile(
    r"ravel|chocobo|pokemon|final fantasy|ff[0-9]+|national anthem|anthem|mozambique (?:channel|strait)"
    r"|mambo n(?:o|um\w*)? ?5|lou bega|mucho mambo|mambo chillum|mambo house|paparizou"
)
"""Mots qui annulent la désignation : Boléro de Ravel, musique de jeu vidéo, hymne national ; et, pour « mambo » (021/P3), les
œuvres de variété ou de danse qui portent le mot sans être un mambo : « Mambo No. 5 » et les titres de Lou Bega (1999 : pop ; l'œuvre et
ses reprises faisaient six pièces de LMD, de LMD clean et des archives), « (Mucho Mambo) Sway » (Shaft : remix dance), « Mambo »
(Helena Paparizou : pop grecque), « mambo house » (house), « Mambo Chillum » (nom d'artiste, titre « Intro »). Règle de métier :
le titre seul ne dit pas le genre d'un titre de variété ; chaque exclusion est un titre ou un nom précis, pas un genre."""

TAG_RULES = {
    "cha cha": "cha_cha",
    "cha cha cha": "cha_cha",
    "chacha": "cha_cha",
    "cha-cha": "cha_cha",
    "bolero": "bolero",
    "boleros": "bolero",
    "mambo": "mambo",
    "son cubano": "son",
    "son montuno": "son",
    "songo": "songo",
    "guajira": "guajira",
    "guaracha": "guaracha",
    "timba": "timba",
    "guaguanco": "rumba",
}
PROXY_TAGS = {"salsa": "salsa"}
"""Tags Last.fm (minuscules, tels quels) → sous-style ou proxy."""


def normalize(text: str) -> str:
    """Minuscules, sans accents, ponctuation → espace : « Cha-Cha-Chá_4 » → « cha cha cha 4 »."""
    folded = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", " ", folded.lower()).strip()


@dataclass(frozen=True)
class Decision:
    """Verdict de classement d'une pièce. `sub_style` est `None` si rejetée ; `proxy` pour un proxy (salsa)."""

    sub_style: str | None
    proxy: str | None
    tier: str | None  # "title" | "tag" | "title+tag"
    rule: str  # motif du verdict (accepté ou rejeté), stable : sert de clé de comptage
    evidence: tuple[str, ...] = ()


def title_labels(text: str) -> tuple[set[str], set[str], bool]:
    """(sous-styles désignés, proxys désignés, mot exclu présent) pour un titre ou un nom d'artiste."""
    norm = normalize(text)
    if EXCLUDED_TOKENS.search(norm):
        return set(), set(), True
    subs = {name for name, rx in TITLE_RULES.items() if re.search(rx, norm)}
    proxies = {name for name, rx in PROXY_TITLE_RULES.items() if re.search(rx, norm)}
    if re.search(AMBIGUOUS_TITLE["rumba"], norm) and "rumba" not in subs:
        proxies.add("rumba_ambigu")
    return subs, proxies, False


def tag_labels(tags: dict[str, int]) -> tuple[set[str], set[str]]:
    """(sous-styles, proxys) désignés par les tags Last.fm de score ≥ `TAG_MIN`."""
    subs: set[str] = set()
    proxies: set[str] = set()
    for tag, score in tags.items():
        if score < TAG_MIN:
            continue
        key = tag.strip().lower()
        if key in TAG_RULES:
            subs.add(TAG_RULES[key])
        if key in PROXY_TAGS:
            proxies.add(PROXY_TAGS[key])
    return subs, proxies


def decide(
    title_texts: Sequence[str],
    tags: dict[str, int] | None,
    beats_per_bar: float,
    compound: bool,
    bpm: float | None,
    check_tempo: bool = True,
) -> Decision:
    """Verdict de classement. `title_texts` : titre (et artiste, album) ; `tags` : tags Last.fm ou `None`.

    Règle explicite, dans l'ordre : mot exclu → rejet ; désignations (titre ∪ tag) : zéro ou plusieurs sous-styles
    différents → rejet (« aucune » / « conflit ») sauf proxy seul (salsa) ; mètre hors 4/4 et 2/4 droits → rejet ;
    tempo hors de `TEMPO_WINDOW[sous-style]` → rejet (sauf `check_tempo=False` : le tempo d'un style d'éditeur est un
    attribut de conception, pas une preuve d'étiquette) ; sinon accepté avec le niveau de preuve (`title`, `tag` ou
    `title+tag`).
    """
    title_subs: set[str] = set()
    title_proxies: set[str] = set()
    excluded = False
    for text in title_texts:
        subs, proxies, bad = title_labels(text)
        title_subs |= subs
        title_proxies |= proxies
        excluded = excluded or bad
    if excluded:
        return Decision(None, None, None, "mot_exclu")
    tag_subs, tag_proxies = tag_labels(tags or {})
    subs = title_subs | tag_subs
    proxies = (title_proxies | tag_proxies) - {"rumba_ambigu"}
    if subs and "rumba_ambigu" in title_proxies:
        return Decision(None, None, None, "conflit", (*sorted(subs), "rumba_ambigu"))
    if len(subs) > 1:
        return Decision(None, None, None, "conflit", tuple(sorted(subs)))
    four = beats_per_bar in ACCEPTED_METERS and not compound
    if not subs:
        if proxies:
            if not four:
                return Decision(None, None, None, "proxy_metre")
            return Decision(None, sorted(proxies)[0], "title" if title_proxies else "tag", "proxy")
        if "rumba_ambigu" in title_proxies:
            return Decision(None, None, None, "rumba_ambigu")
        return Decision(None, None, None, "aucune_designation")
    sub = next(iter(subs))
    if not four:
        return Decision(None, None, None, "metre", (sub,))
    lo, hi = TEMPO_WINDOW[sub]
    if check_tempo and (bpm is None or not (lo <= bpm <= hi)):
        return Decision(None, None, None, "tempo", (sub,))
    tier = "title+tag" if sub in title_subs and sub in tag_subs else ("title" if sub in title_subs else "tag")
    return Decision(sub, None, tier, "accepte", (sub,))


# --- Clave ------------------------------------------------------------------------------------

CLAVE_TEMPLATES: dict[str, frozenset[int]] = {
    "son_three_two": frozenset({0, 6, 12, 20, 24}),
    "son_two_three": frozenset({4, 8, 16, 22, 28}),
    "rumba_three_two": frozenset({0, 6, 14, 20, 24}),
    "rumba_two_three": frozenset({4, 8, 16, 22, 30}),
}
"""Gabarits de clave sur deux mesures de 16 pas (positions 0-31 en doubles croches ; une position IEMP en croche × 2)."""

CLAVE_TEMPLATES_ONE_BAR: dict[str, frozenset[int]] = {
    "son_three_two": frozenset({0, 3, 6, 10, 12}),
    "son_two_three": frozenset({2, 4, 8, 11, 14}),
    "rumba_three_two": frozenset({0, 3, 7, 10, 12}),
    "rumba_two_three": frozenset({2, 4, 8, 11, 15}),
}
"""Mêmes claves écrites sur **une** mesure de 16 pas (une position = une croche du cycle : le style compte la clave au double
du tempo). Les styles d'éditeur de mambo et de guaguancó la jouent ainsi."""

CLAVE_PITCHES = (75, (76, 77), (37,))
"""Hauteurs GM cherchées dans l'ordre : claves (75), puis wood-blocks (76, 77), puis cross-stick (37)."""

MIN_CLAVE_HITS = 24
MIN_CLAVE_F1 = 0.75
MIN_CLAVE_CYCLES = 6


@dataclass(frozen=True)
class Clave:
    form: str  # "son" | "rumba"
    direction: str  # "three_two" | "two_three" (convention de fichier : 3-2 si la mesure à trois coups est la 1ʳᵉ de chaque paire)
    f1: float
    cycles: int
    pitches: tuple[int, ...]
    bars_per_cycle: int = 2

    @property
    def key(self) -> str:
        """`son_two_three`, ou `son_two_three_1bar` pour une clave sur une seule mesure."""
        return f"{self.form}_{self.direction}" + ("_1bar" if self.bars_per_cycle == 1 else "")


def _f1(played: set[int], template: frozenset[int]) -> tuple[int, int, int]:
    tp = len(played & template)
    return tp, len(played - template), len(template - played)


def detect_clave(drums: Sequence[Note], beats_per_bar: float = 4.0) -> Clave | None:
    """Forme et sens de la clave jouée, ou `None` (pas de clave, pas assez de coups, recouvrement < `MIN_CLAVE_F1`).

    Les coups des hauteurs `CLAVE_PITCHES` (première famille ayant ≥ `MIN_CLAVE_HITS` coups) sont placés sur la grille de
    16 pas par mesure (arrondi à la double croche). Deux lectures sont tentées : cycle de **deux** mesures (positions 0-31 ;
    chaque paire 0-1, 2-3…) contre `CLAVE_TEMPLATES`, cycle d'**une** mesure (positions 0-15) contre
    `CLAVE_TEMPLATES_ONE_BAR`. Les gabarits sont exacts (un coup à une double croche près est une faute) ; celui qui
    maximise le F1 groupé sur les cycles non vides l'emporte (le cycle d'une mesure exige deux fois plus de cycles).
    """
    if beats_per_bar != 4.0:
        return None
    for family in CLAVE_PITCHES:
        pitches = (family,) if isinstance(family, int) else family
        hits = [n for n in drums if n.pitch in pitches and n.on >= 0]
        if len(hits) >= MIN_CLAVE_HITS:
            break
    else:
        return None
    best: tuple[float, str, int, int] | None = None
    for bars, templates in ((2, CLAVE_TEMPLATES), (1, CLAVE_TEMPLATES_ONE_BAR)):
        span = 16 * bars
        cycles: dict[int, set[int]] = defaultdict(set)
        for n in hits:
            pos = int(round(n.on * 4))
            cycles[pos // span].add(pos % span)
        cycles = {c: s for c, s in cycles.items() if len(s) >= 3}
        if len(cycles) < MIN_CLAVE_CYCLES * (3 - bars):
            continue
        for name, template in templates.items():
            tp = fp = fn = 0
            for played in cycles.values():
                a, b, c = _f1(played, template)
                tp, fp, fn = tp + a, fp + b, fn + c
            score = 2 * tp / (2 * tp + fp + fn) if tp else 0.0
            if best is None or score > best[0]:
                best = (score, name, bars, len(cycles))
    if best is None or best[0] < MIN_CLAVE_F1:
        return None
    form, _, direction = best[1].partition("_")
    return Clave(form, direction, round(best[0], 4), best[3], tuple(sorted(set(n.pitch for n in hits))), best[2])


# --- Percussion latine --------------------------------------------------------------------------

LATIN_ROLES: dict[int, str] = {
    75: "clave",
    76: "woodblock",
    77: "woodblock",
    56: "cowbell",
    73: "guiro",
    74: "guiro",
    70: "maracas",
    69: "cabasa",
    82: "shaker",
    54: "tambourine",
    60: "bongo",
    61: "bongo",
    62: "conga",
    63: "conga",
    64: "conga",
    65: "timbale",
    66: "timbale",
    67: "agogo",
    68: "agogo",
    80: "triangle",
    81: "triangle",
    37: "sidestick",
    35: "kick",
    36: "kick",
}
"""Hauteur GM (canal 10) → rôle de percussion latine. Les rôles de kit (caisse claire, charleston…) restent à `DrumAcc`."""

FIGURE_ROLES = ("cowbell", "guiro", "maracas", "bongo", "conga", "clave", "timbale")


def bar_figure(steps: set[int]) -> str:
    """Figure d'une mesure de 16 pas : `quarters`, `eighths`, `sixteenths`, `sparse` (≤ 2 coups) ou `other`."""
    n = len(steps)
    if n >= 10:
        return "sixteenths"
    if n >= 3 and steps <= {0, 4, 8, 12}:
        return "quarters"
    if n >= 6 and all(s % 2 == 0 for s in steps):
        return "eighths"
    if n <= 2:
        return "sparse"
    return "other"


class LatinPercAcc:
    """Percussions latines par rôle, sur la grille droite de 16 pas (les pièces ternaires/composées sont ignorées)."""

    def __init__(self) -> None:
        self.pieces: dict[str, set[str]] = defaultdict(set)
        self.bars: Counter[str] = Counter()
        self.hits: Counter[str] = Counter()
        self.step_hits: dict[str, list[int]] = defaultdict(lambda: [0] * 16)
        self.patterns: dict[str, Counter[str]] = defaultdict(Counter)
        self.who: dict[str, dict[str, set[str]]] = defaultdict(lambda: defaultdict(set))
        self.figures: dict[str, Counter[str]] = defaultdict(Counter)
        self.velocity: dict[str, list[int]] = defaultdict(list)
        self.pieces_seen: set[str] = set()

    def add(self, piece: Piece) -> bool:
        grid = grid_for(piece)
        if grid.steps != 16 or piece.compound:
            return False
        by_role: dict[str, dict[int, set[int]]] = defaultdict(lambda: defaultdict(set))
        for n in piece.drums:
            role = LATIN_ROLES.get(n.pitch)
            if role is None or n.on < 0:
                continue
            bar, step, _ = place(n.on, grid)
            by_role[role][bar].add(step)
            if n.vel is not None:
                self.velocity[role].append(n.vel)
        if not by_role:
            return False
        pid = f"{piece.source}:{piece.pid}"
        self.pieces_seen.add(pid)
        for role, bars in by_role.items():
            if sum(len(s) for s in bars.values()) < 8:
                continue
            self.pieces[role].add(pid)
            for steps in bars.values():
                self.bars[role] += 1
                self.hits[role] += len(steps)
                for s in steps:
                    self.step_hits[role][s] += 1
                key = pattern_key(steps, 16)
                self.patterns[role][key] += 1
                self.who[role][key].add(pid)
                if role in FIGURE_ROLES:
                    self.figures[role][bar_figure(steps)] += 1
        return True

    def summary(self) -> dict[str, Any]:
        out: dict[str, Any] = {"pieces_with_latin_percussion": len(self.pieces_seen), "roles": {}}
        for role in sorted(self.bars):
            n = self.bars[role]
            tops = []
            for key, count in self.patterns[role].most_common():
                if len(self.who[role][key]) < MIN_PIECES_PATTERN:
                    continue
                tops.append(
                    {"pattern": key, "bars": count, "share": share(count, n), "pieces": len(self.who[role][key])}
                )
                if len(tops) >= TOP_PATTERNS:
                    break
            fig_total = sum(self.figures[role].values())
            vel = self.velocity.get(role)
            out["roles"][role] = {
                "pieces": len(self.pieces[role]),
                "bars_with_hits": n,
                "hits_per_bar": r(self.hits[role] / n, 2),
                "step_probability": [share(h, n) for h in self.step_hits[role]],
                "figure_shares": {k: share(v, fig_total) for k, v in sorted(self.figures[role].items())}
                if fig_total
                else None,
                "patterns": tops,
                "velocity": {"mean": r(sum(vel) / len(vel), 1), "n": len(vel)} if vel else None,
            }
        return out


# --- Tumbao -------------------------------------------------------------------------------------


@dataclass
class TumbaoAcc:
    """Attaques de basse par pas de 16 d'une mesure droite : « et » de 2 (pas 6), 4 (pas 12), anticipation (pas 14)."""

    bars: int = 0
    pieces: set[str] = field(default_factory=set)
    beat_one: int = 0
    and_two: int = 0
    beat_four: int = 0
    core: int = 0  # pas 6 et pas 12 dans la même mesure
    and_four: int = 0
    anticipated: int = 0  # pas 14 présent et pas 0 absent à la mesure suivante
    next_known: int = 0

    def add(self, piece: Piece) -> bool:
        grid = grid_for(piece)
        if grid.steps != 16 or piece.compound or not piece.bass:
            return False
        bars: dict[int, set[int]] = defaultdict(set)
        for n in piece.bass:
            if n.on < 0:
                continue
            bar, step, _ = place(n.on, grid)
            bars[bar].add(step)
        if len(bars) < 8:
            return False
        self.pieces.add(f"{piece.source}:{piece.pid}")
        for bar, steps in bars.items():
            self.bars += 1
            self.beat_one += 0 in steps
            self.and_two += 6 in steps
            self.beat_four += 12 in steps
            self.core += (6 in steps) and (12 in steps)
            if 14 in steps:
                self.and_four += 1
                nxt = bars.get(bar + 1)
                if nxt is not None:
                    self.next_known += 1
                    self.anticipated += 0 not in nxt
        return True

    def summary(self) -> dict[str, Any]:
        return {
            "pieces": len(self.pieces),
            "bars_non_empty": self.bars,
            "attack_at_step": {
                "0_beat_one": share(self.beat_one, self.bars),
                "6_and_of_two": share(self.and_two, self.bars),
                "12_beat_four": share(self.beat_four, self.bars),
                "14_and_of_four": share(self.and_four, self.bars),
            },
            "core_6_and_12_share": share(self.core, self.bars),
            "anticipated_share": {
                "share_of_step14_bars": share(self.anticipated, self.next_known),
                "n": self.next_known,
                "note": "pas 14 joué et pas 0 absent à la mesure suivante : la basse arrive avant le temps 1 au lieu de le jouer",
            },
        }


def pooled_tempo(values: Iterable[float]) -> dict[str, Any]:
    """Effectif, moyenne, centiles 10/25/50/75/90 d'une série de tempos."""
    return pcts(list(values))


def source_reliability(n_pieces: int, n_performers: int | None, n_bars: int, cap: str | None = None) -> str:
    """Fiabilité de volume (`assez` / `juste` / `peu`, comme S1), plafonnée à `cap` si demandé."""
    level = reliability(n_pieces, n_performers, n_bars)
    order = {"peu": 0, "juste": 1, "assez": 2}
    if cap is not None and order[level] > order[cap]:
        return cap
    return level
