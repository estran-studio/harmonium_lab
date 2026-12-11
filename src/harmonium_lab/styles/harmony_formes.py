"""021/G1 : formes de blues de douze mesures, mesurées sur les accords annotés de WJazzD (`make harmony-formes`).

    python -m harmonium_lab.styles.harmony_formes [--out references/styles/harmonie/formes_blues.json]

Source : les solos de WJazzD dont la **composition** porte le gabarit « Blues » (`composition_info.template`, champ natif), en 4/4, forme `A12` : un chorus
= douze mesures consécutives du solo (`beats.chorus_id`), l'accord de chaque temps est celui de la base (annoté, pas inféré). Les degrés sont relatifs à
la tonique annotée de la pièce (`solo_info.key`).

Unité statistique : **la composition** (un blues joué par seize solistes ne pèse pas seize fois : la valeur d'une composition est la moyenne de ses
choruses). Aucune grille d'œuvre n'est versionnée (principe VII) : seulement, mesure par mesure, la part des compositions pour chaque accord, et des
parts de traits de forme (changement rapide, retournement, ii-V). Les compositions de WJazzD sont des blues de jazz : le tableau dit la forme, pas le
jeu en shuffle ; les blues de Chicago ou du Texas ne sont mesurés qu'en événements d'accord (Chordonomicon, `harmonie/blues_shuffle.json`).
"""

from __future__ import annotations

import argparse
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any, Sequence

from ..backing import wjazzd as wj
from ..backing.chords import ChordParseError, parse_wjazzd
from ..backing.corpus_cache import ROOT
from .harmony_stats import FAMILY_SUFFIX, ROMAN, ROUND

OUT = ROOT / "references" / "styles" / "harmonie" / "formes_blues.json"
VERSION = "G1-1"
BARS = 12
PC = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}

# Un « accord de mesure » est un couple (degré romain, famille de qualité) ; une mesure est la suite de ses deux moitiés (un seul élément si elles sont égales).
Chord = tuple[str, str]
Bar = tuple[Chord | None, ...]


def tonic_of(key: str | None) -> int | None:
    """`F-maj`, `Bb-blues`, `C-min` → classe de hauteur de la tonique ; `None` si la clé est vide ou inconnue."""
    if not key:
        return None
    name = key.split("-")[0]
    if not name or name[0] not in PC:
        return None
    return (PC[name[0]] + (1 if "#" in name[1:] else -1 if "b" in name[1:] else 0)) % 12


def bar_tokens(beats: Sequence[tuple[int, str | None]], tonic: int, cache: dict[str, Any]) -> Bar:
    """Accord de chaque moitié de mesure (temps 1-2, temps 3-4) : l'accord le plus joué de la moitié ; deux moitiés égales = une."""
    halves: list[Chord | None] = []
    for part in (beats[:2], beats[2:]):
        seq: list[Chord | None] = []
        for _beat, sym in part:
            if not sym or sym == "NC":
                seq.append(None)
                continue
            if sym not in cache:
                try:
                    cache[sym] = parse_wjazzd(sym)
                except ChordParseError:
                    cache[sym] = None
            c = cache[sym]
            seq.append(None if c is None else (ROMAN[(c.root - tonic) % 12], FAMILY_SUFFIX.get(c.quality, "?")))
        halves.append(max(set(seq), key=seq.count) if seq else None)
    return (halves[0],) if halves[0] == halves[1] else (halves[0], halves[1])


def name(c: Chord | None) -> str:
    return "?" if c is None else c[0] + c[1]


def first(bar: Bar) -> Chord | None:
    return bar[0]


def last(bar: Bar) -> Chord | None:
    return bar[-1]


def is_dom(c: Chord | None, degree: str) -> bool:
    return c is not None and c[0] == degree and c[1] in ("7", "sus", "")


def features(bars: Sequence[Bar]) -> dict[str, bool]:
    """Traits de forme d'un chorus de douze mesures. Règles écrites telles : voir la docstring de chaque trait."""
    b = list(bars)
    tonic_minor = first(b[0]) is not None and first(b[0])[1] in ("m", "ø")
    quick = first(b[1]) is not None and first(b[1])[0] == "IV"
    # mesure 4 : la tonique reste (I) ou un ii-V qui conduit au IV (IIm / V7 en moitiés)
    b4_moves = len(b[3]) == 2 or (first(b[3]) is not None and first(b[3])[0] != "I")
    # mesures 9-10 : ii-V (IIm puis V7) contre V7-IV7 (forme de base), le reste
    ii_v = first(b[8]) is not None and first(b[8])[0] == "II" and first(b[8])[1] in ("m", "ø")
    v_iv = first(b[8]) is not None and first(b[8])[0] == "V" and first(b[9]) is not None and first(b[9])[0] == "IV"
    # mesures 11-12 : retournement = V (ou ii-V) à la mesure 12 ; sinon la tonique se pose
    turn12 = any(c is not None and c[0] == "V" for c in b[11]) or any(c is not None and c[0] == "II" for c in b[11])
    two_v = len(b[11]) == 2
    b8_moves = len(b[7]) == 2 or (first(b[7]) is not None and first(b[7])[0] != "I")
    return {"minor": tonic_minor, "quick_change": quick, "bar4_moves": b4_moves, "bar8_moves": b8_moves, "ii_V_bars_9_10": ii_v,
            "V_IV_bars_9_10": v_iv, "turnaround_bar_12": turn12, "ii_V_in_bar_12": two_v and turn12,
            "VI7_before_ii": any(c is not None and c[0] == "VI" and c[1] == "7" for c in b[7])}


def collect(db: Path = wj.RAW_DB) -> dict[str, list[tuple[tuple[Bar, ...], dict[str, bool]]]]:
    con = wj.open_db(db)
    out: dict[str, list] = defaultdict(list)
    try:
        solos = con.execute("select s.melid, s.compid, s.key, s.signature, c.form from solo_info s join composition_info c using(compid) where c.template = 'Blues'").fetchall()
        cache: dict[str, Any] = {}
        for melid, compid, key, sig, form in solos:
            tonic = tonic_of(key)
            if sig != "4/4" or form != "A12" or tonic is None:
                continue
            chorus: dict[int, dict[int, list[tuple[int, str | None]]]] = {}
            current = None
            for bar, beat, chord, cid in con.execute("select bar, beat, chord, chorus_id from beats where melid = ? order by beatid", (melid,)):
                if chord:
                    current = chord
                if cid <= 0 or bar <= 0:
                    continue
                chorus.setdefault(cid, {}).setdefault(bar, []).append((beat, current))
            for bars in chorus.values():
                if len(bars) == BARS:
                    toks = tuple(bar_tokens(bars[k], tonic, cache) for k in sorted(bars))
                    out[str(compid)].append((toks, features(toks)))
    finally:
        con.close()
    return out


def summarise(by_comp: dict[str, list]) -> dict[str, Any]:
    comps = len(by_comp)
    # Chaque composition vote pour la part de ses choruses : un blues joué par seize solistes pèse comme un autre.
    feat_keys = sorted(next(iter(by_comp.values()))[0][1])
    shares = {k: round(sum(sum(f[k] for _, f in v) / len(v) for v in by_comp.values()) / comps, ROUND) for k in feat_keys}
    per_bar: dict[str, dict[str, float]] = {}
    for bar in range(BARS):
        votes: Counter[str] = Counter()
        for v in by_comp.values():
            local: Counter[str] = Counter()
            for toks, _ in v:
                local[" / ".join(name(c) for c in toks[bar])] += 1
            for k, n in local.items():
                votes[k] += n / len(v)
        per_bar[str(bar + 1)] = {k: round(n / comps, ROUND) for k, n in votes.most_common(6) if n / comps >= 0.03}
    return {"version": VERSION, "source": "wjazzd", "licence": "ODbL-1.0 + DbCL-1.0 (Weimar Jazz Database, Jazzomat Research Project)",
            "selection": "composition_info.template = 'Blues', 4/4, forme A12, choruses de 12 mesures consécutives",
            "unit": "composition (moyenne de ses choruses)", "compositions": comps, "choruses": sum(len(v) for v in by_comp.values()),
            "reliability": "assez" if comps >= 8 else "juste",
            "limits": ["blues de jazz (bebop, hard bop, trad) : la forme, pas le shuffle de Chicago ou du Texas",
                       "tonique lue dans `solo_info.key` (la clé de signature, parfois fausse pour un blues : une composition sur 25 environ)"],
            "feature_definitions": {
                "minor": "l'accord de la mesure 1 est mineur",
                "quick_change": "mesure 2 sur le IV (changement rapide)",
                "bar4_moves": "la mesure 4 quitte la tonique ou change d'accord à mi-mesure (ii-V du IV, V7 du IV)",
                "bar8_moves": "la mesure 8 quitte la tonique ou change d'accord à mi-mesure (III-VI7, VI7, ii-V)",
                "VI7_before_ii": "un VI7 (dominante du ii) à la mesure 8",
                "ii_V_bars_9_10": "mesure 9 sur le IIm (ii-V jazz)",
                "V_IV_bars_9_10": "mesure 9 sur le V puis mesure 10 sur le IV (forme de base)",
                "turnaround_bar_12": "un V ou un II sur la mesure 12 (retournement)",
                "ii_V_in_bar_12": "mesure 12 en deux accords dont un V ou un II (ii-V de retournement)"},
            "feature_shares": shares, "bars": per_bar,
            "per_bar_note": "part des compositions dont la mesure n joue cet accord (degré + famille ; `a / b` = deux moitiés) ; accords à moins de 3 % omis"}


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", type=Path, default=OUT)
    args = ap.parse_args(argv)
    data = summarise(collect())
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"G1: {data['compositions']} compositions, {data['choruses']} choruses → {args.out}")
    print(json.dumps(data["feature_shares"], ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
