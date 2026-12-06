"""IEMP Cuban Son & Salsa (Poole, Tarsitani, Clayton 2019) : onsets par instrument d'un septette réel.

Cinq interprétations enregistrées en studio (Open University, 2009) par le groupe Asere, avec pour chacune les
onsets (clave, basse, guitare espagnole, tres, bongo, cloche, cajón, conga, trompette) **placés sur 16 positions
par cycle de clave** (une position = une croche, un cycle = deux mesures de 4/4 = huit noires), la section
(`Son` couplets, `Montuno` coro et improvisations) et la position des cinq coups de clave. Source de **rythmes**
réels : ni hauteur ni vélocité (seulement le niveau de crête de l'enveloppe), et les triolets, flams et roulements
sont exclus de l'annotation (documentation de l'archive).

Licence : CC BY-NC-ND 4.0 (OSF `sfxa2`) : usage interne, statistiques seules, aucune annotation redistribuée
(principe VII). Un seul groupe : la diversité de style reste « juste » au mieux.
"""

from __future__ import annotations

import csv
import statistics
from collections import Counter, defaultdict
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from ...backing.corpus_cache import open_verified
from ..measure import MIN_PIECES_PATTERN, TOP_PATTERNS, pcts, r, share

OSF_NODE = "https://osf.io/sfxa2/"
LICENSE = "CC-BY-NC-ND-4.0"
LICENSE_URL = "https://osf.io/sfxa2/files/osfstorage (license.txt)"

# (nom de fichier dans le cache, SHA256 publié par OSF)
FILES: dict[int, dict[str, str]] = {
    1: {
        "onsets": "Annotations/Song_1/CSS_Song1_Onsets_Selected.csv",
        "onsets_sha256": "a287d212d99129dd77fc8167db550984dcb62d6df95d865b850fe68bc15e31d6",
        "metre": "Annotations/Song_1/CSS_Song1_Metre.csv",
        "metre_sha256": "39729f61cf0d82ba7b0e34041d0cb2c940ea9f14ec4942d89fd14f5464267508",
    },
    2: {
        "onsets": "Annotations/Song_2/CSS_Song2_Onsets_Selected.csv",
        "onsets_sha256": "aa91948d7c7bef32b978391d9de4a763e3977f2f13abdf30de96302e4014fc59",
        "metre": "Annotations/Song_2/CSS_Song2_Metre.csv",
        "metre_sha256": "7c388497b9df9f00bcc490bf22bb49302a71bc3b6058fc165b4bb9dae6698e69",
    },
    3: {
        "onsets": "Annotations/Song_3/CSS_Song3_Onsets_Selected.csv",
        "onsets_sha256": "2a923db3d8512df03b21f55c364e4dd96a099553b800df878d2d60c530b4d607",
        "metre": "Annotations/Song_3/CSS_Song3_Metre.csv",
        "metre_sha256": "187d3c9e86fc1039c554e125cd217ce47e1fcef144f84700d551f1bcd8ddca9c",
    },
    4: {
        "onsets": "Annotations/Song_4/CSS_Song4_Onsets_Selected.csv",
        "onsets_sha256": "0320988983eca4b5a88bb726920bbd7704368a346a34d8c32dd3513720a75089",
        "metre": "Annotations/Song_4/CSS_Song4_Metre.csv",
        "metre_sha256": "a0c419367ef5804c8278115102076c2a3b1f85070d36f7b70f742af678c42d43",
    },
    5: {
        "onsets": "Annotations/Song_5/CSS_Song5_Onsets_Selected.csv",
        "onsets_sha256": "68656a6b40620ec7af9ef3f68b694c958d5692123fa9072e980ef0c97eec3fb1",
        "metre": "Annotations/Song_5/CSS_Song5_Metre.csv",
        "metre_sha256": "2df4d3278e498b6ffe33f328a16e85364f61dc2dc0477cb6d0bde7f1599bd836",
    },
}
DOC_FILES = {
    "license.txt": "8b2b4fca8f0c047531dbdd4eecef75cef9d4c7454784780260f46640fe34c1aa",
    "CSS_Files_and_Metadata.pdf": "9917ae2343c9037bf03650201986ff612bde1ff4b79ee3ee7b4f078e87542526",
    "CSS_Documentation.pdf": "1208da2b7feb55c2aea0113139b0dac5368be501298ada57ecfb20f17f7bec73",
}

# Métadonnées de `CSS_Files_and_Metadata.pdf` (genre et clave déclarés par les curateurs). Pas de titres ici (principe VII).
DOCUMENTED = {
    1: {"genre": "Son", "clave": "2:3 son"},
    2: {"genre": "Son", "clave": "3:2 son"},
    3: {"genre": "Rumba/Salsa", "clave": "3:2 rumba"},
    4: {"genre": "Son", "clave": "2:3 son"},
    5: {"genre": "Son", "clave": "2:3 son"},
}

INSTRUMENTS = ("Clave", "Bass", "Guitar", "Tres", "Bongo", "Bell", "Cajon", "Conga", "Trumpet")
PEAK = {
    "Clave": "Cl_Peak",
    "Bass": "Bs_Peak",
    "Guitar": "Gt_Peak",
    "Tres": "Tr_Peak",
    "Bongo": "Bn_Peak",
    "Bell": "Bl_Peak",
    "Cajon": "Cj_Peak",
    "Conga": "Cn_Peak",
    "Trumpet": "Tm_Peak",
}
CYCLE = 16
BEATS_PER_CYCLE = 8.0
"""Un cycle de clave = deux mesures de 4/4 = 8 noires (16 croches)."""

# Positions de croche (0-15) des cinq coups de clave dans l'orientation 3-2 : la rotation de 8 donne le 2-3.
CLAVE_EIGHTHS = {
    "son_three_two": (0, 3, 6, 10, 12),
    "rumba_three_two": (0, 3, 7, 10, 12),
}


@dataclass
class Song:
    number: int
    cycles: list[dict[str, Any]]  # par cycle : section, clave_positions, onsets {instrument: set[position]}, peaks
    cycle_seconds: list[float]
    form: str
    direction: str  # d'après les positions annotées de la clave


def _num(text: str) -> float | None:
    text = text.strip()
    if not text or text.upper() == "NA":
        return None
    try:
        return float(text)
    except ValueError:
        return None


def load_song(root: Path, number: int) -> Song:
    """Lit un morceau (SHA256 vérifié avant lecture) et rend ses cycles complets de 16 positions."""
    meta = FILES[number]
    onsets = open_verified(root / meta["onsets"], meta["onsets_sha256"])
    metre = open_verified(root / meta["metre"], meta["metre_sha256"])
    cycles: dict[int, dict[str, Any]] = {}
    with onsets.open(newline="", encoding="utf-8-sig") as stream:
        for row in csv.DictReader(stream):
            cycle, sd = (int(x) for x in row["Label SD"].split("|"))
            c = cycles.setdefault(
                cycle,
                {"section": row["Section"], "clave_positions": set(), "onsets": defaultdict(set), "peaks": defaultdict(list), "n": 0},
            )
            pos = sd - 1
            c["n"] += 1
            if row["Clave_?"] != "N":
                c["clave_positions"].add(pos)
            for name in INSTRUMENTS:
                key = name if name != "Bass" else "Bass "
                if row.get(key, "").strip():
                    c["onsets"][name].add(pos)
                    peak = _num(row.get(PEAK[name], ""))
                    if peak is not None:
                        c["peaks"][name].append(peak)
    kept = [c for _, c in sorted(cycles.items()) if c["n"] == CYCLE]
    times: list[float] = []
    with metre.open(newline="", encoding="utf-8-sig") as stream:
        values = [float(row["Time"]) for row in csv.DictReader(stream)]
    times = [b - a for a, b in zip(values, values[1:])]
    clave_pos = Counter(p for c in kept for p in c["clave_positions"])
    positions = tuple(sorted(p for p, n in clave_pos.items() if n >= 0.9 * len(kept)))
    three_two = {name: set(pos) for name, pos in CLAVE_EIGHTHS.items()}
    rotated = {name.replace("three_two", "two_three"): {(p + 8) % 16 for p in pos} for name, pos in CLAVE_EIGHTHS.items()}
    form, direction = "inconnue", "inconnu"
    for name, pos in {**three_two, **rotated}.items():
        if set(positions) == pos:
            form, _, direction = name.partition("_")
    return Song(number, kept, times, form, direction)


def aligned(positions: set[int], direction: str) -> set[int]:
    """Positions ramenées à l'orientation 3-2 (rotation de 8 croches pour un cycle 2-3)."""
    if direction == "two_three":
        return {(p + 8) % 16 for p in positions}
    return set(positions)


def key_of(positions: set[int]) -> str:
    return "".join("x" if i in positions else "." for i in range(CYCLE))


def measure(songs: list[Song]) -> dict[str, Any]:
    """Agrégats rythmiques par instrument et par section ; aucune suite d'onsets d'un morceau n'est écrite."""
    out: dict[str, Any] = {
        "pieces": len(songs),
        "performers": 1,
        "performers_note": "un seul groupe (Asere), enregistré en une séance ; fiabilité de diversité plafonnée à « juste »",
        "grid": "cycle de clave de 16 croches (2 mesures de 4/4) ; position p = croche p ; pas moteur = 2·(p mod 8) dans la mesure p // 8",
        "per_song": [],
        "by_section": {},
        "clave": {},
    }
    per_section: dict[str, dict[str, list[Counter]]] = {}
    cycles_n: Counter[str] = Counter()
    pattern_counts: dict[tuple[str, str], Counter[str]] = defaultdict(Counter)
    pattern_who: dict[tuple[str, str], dict[str, set[int]]] = defaultdict(lambda: defaultdict(set))
    density: dict[tuple[str, str], list[int]] = defaultdict(list)
    peaks: dict[str, list[float]] = defaultdict(list)
    steps: dict[tuple[str, str], list[int]] = defaultdict(lambda: [0] * CYCLE)
    for song in songs:
        sec_counts = Counter(c["section"] for c in song.cycles)
        median = statistics.median(song.cycle_seconds) if song.cycle_seconds else None
        out["per_song"].append(
            {
                "song": song.number,
                "documented": DOCUMENTED[song.number],
                "annotated_clave_form": song.form,
                "annotated_clave_direction": song.direction,
                "cycles": len(song.cycles),
                "sections": dict(sorted(sec_counts.items())),
                "cycle_seconds_median": r(median, 3),
                "bpm_if_cycle_is_8_beats": r(60.0 * BEATS_PER_CYCLE / median, 1) if median else None,
                "bpm_if_cycle_is_4_beats": r(60.0 * 4 / median, 1) if median else None,
                "instruments_with_onsets": sorted({n for c in song.cycles for n in c["onsets"]}),
            }
        )
        for c in song.cycles:
            for section in (c["section"], "all"):
                cycles_n[section] += 1
                for name, pos in c["onsets"].items():
                    a = aligned(pos, song.direction)
                    k = (section, name)
                    for p in a:
                        steps[k][p] += 1
                    density[k].append(len(a))
                    key = key_of(a)
                    pattern_counts[k][key] += 1
                    pattern_who[k][key].add(song.number)
                    cycle_peaks = c["peaks"].get(name)
                    if cycle_peaks and section == "all":
                        peaks[name].extend(cycle_peaks)
    clave_counts = Counter((s.form, s.direction) for s in songs)
    out["clave"] = {
        "annotated_forms": {f"{form}_{direction}": n for (form, direction), n in sorted(clave_counts.items())},
        "template_eighths_three_two": {k: list(v) for k, v in CLAVE_EIGHTHS.items()},
        "note": (
            "Positions du gabarit lues dans `Clave_?` (coups « joués ou non »). Le sens annoté du morceau 4 (3-2) "
            "contredit la métadonnée de l'archive (2:3 son) : le cycle y commence sur l'autre côté de la clave ; "
            "les motifs sont alignés sur la clave annotée, donc sans effet sur les mesures."
        ),
    }
    # Instruments vus dans au moins deux morceaux (principe VII : motifs agrégés seulement).
    seen_by = Counter(n for s in songs for c in s.cycles for n in c["onsets"])
    for (section, name), hs in sorted(steps.items()):
        if len({s.number for s in songs if any(name in c["onsets"] for c in s.cycles)}) < MIN_PIECES_PATTERN:
            continue
        n = cycles_n[section]
        total = len(density[(section, name)])
        tops = []
        for key, count in pattern_counts[(section, name)].most_common():
            if len(pattern_who[(section, name)][key]) < MIN_PIECES_PATTERN:
                continue
            tops.append(
                {
                    "pattern": key,
                    "cycles": count,
                    "share": share(count, total),
                    "pieces": len(pattern_who[(section, name)][key]),
                }
            )
            if len(tops) >= TOP_PATTERNS:
                break
        out["by_section"].setdefault(section, {"cycles": n, "instruments": {}})["instruments"][name] = {
            "cycles_with_onsets": total,
            "onsets_per_cycle": pcts(density[(section, name)]),
            "step_probability_aligned_three_two": [share(h, total) for h in hs],
            "patterns_aligned_three_two": tops,
        }
    out["peak_level"] = {
        name: {**pcts(v), "note": "niveau de crête de l'enveloppe (échelle propre à chaque instrument), pas une vélocité MIDI"}
        for name, v in sorted(peaks.items())
        if v
    }
    out["tempo"] = {
        "cycle_seconds": pcts([s for song in songs for s in song.cycle_seconds if s > 0]),
        "note": "un cycle = deux mesures de 4/4 : BPM(noire) = 480 / durée du cycle ; en comptant à la blanche (4 temps par cycle) la moitié",
    }
    return out
