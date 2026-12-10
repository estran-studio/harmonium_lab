"""021/H1 : propositions de banques de boucles d'harmonie par sous-style afro-cubain (`references/styles/harmonie/propositions.json`).

Une **boucle** = exactement 16 mesures de 4 temps (contrainte du moteur, partie Grille), écrite en degrés relatifs à la tonique
(`I`, `bIII`, `V`…), suffixe de qualité au vocabulaire du moteur (`""` majeur, `m`, `7`, `maj7`, `m7`, `m7b5`, `6`, `dim7`, `sus`) et durée en mesures
(`:0.5` = deux accords dans une mesure). Une banque par sous-style, une boucle tirée à chaque chorus selon son `weight` ; un `part` dit si la boucle est
un **cuerpo** (la grille qui bouge), un **montuno** (vamp de 2 à 4 accords) ou `cuerpo+montuno` (8 mesures de chaque, dans cet ordre).

Les boucles viennent des statistiques de `references/styles/harmonie/afrocuban_<sous_style>.json` (suites fréquentes, mode, vamp, dominantes
secondaires) ; ce qui relève du métier faute de source est marqué `[INFERENCE]` dans `basis`. `check()` mesure la banque proposée avec les mêmes
fonctions que le corpus et le moteur pour la comparer à la référence.
"""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

from ..backing.chords import from_engine
from .core import ChordSpan, Piece
from .harmony_stats import HarmonyAcc, grid_from_piece

VERSION = "H1-1"
LOOP_BARS = 16
DEGREE = re.compile(r"^(?P<acc>[b#]?)(?P<num>VII|VI|IV|V|III|II|I)(?P<suffix>.*)$")
SEMITONE = {"I": 0, "II": 2, "III": 4, "IV": 5, "V": 7, "VI": 9, "VII": 11}


def rep(text: str, n: int) -> str:
    return " ".join([text] * n)


def parse_loop(text: str) -> list[tuple[str, str, float]]:
    """`"I:1 V7:1 IIm7:0.5 V7:0.5"` → [(degré, suffixe, mesures)]."""
    out = []
    for tok in text.split():
        name, bars = tok.rsplit(":", 1)
        m = DEGREE.match(name)
        if not m:
            raise ValueError(f"degré non analysé : {tok}")
        out.append((m["acc"] + m["num"], m["suffix"], float(bars)))
    return out


def root_of(degree: str) -> int:
    m = DEGREE.match(degree)
    assert m
    return (SEMITONE[m["num"]] + (1 if m["acc"] == "#" else -1 if m["acc"] == "b" else 0)) % 12


PROPOSALS: dict[str, dict[str, Any]] = {
    "bolero": {
        "basis": [
            "Chordonomicon `bolero` (1 518 chansons) et `bolero mexicano` (612) : V7→I dans 53–69 % des chansons, IIm-V7-I 29–44 %, I-I7-IV (V7/IV) 23–31 %, I-V7-I-V7 16–25 %, "
            "mineur 22–29 %, dominantes secondaires 8,5–10 % des accords, dominantes 28–34 %, iv mineur 3 %, 6 accords distincts sur 16 changements, quasi aucun vamp (3 %)",
            "MIDI d'amateurs (4 pièces `lmd`, 4 `midi_archives`) : accords inférés, biaisés : ordre de grandeur seulement",
            "[INFERENCE] un accord par mesure (boléro lent, 68–100) avec ii-V en demi-mesures aux cadences ; aucune source temporelle ne le prouve",
        ],
        "loops": [
            ("bolero_maj_iiV", "major", "cuerpo", 0.35, "I:1 VIm:1 IIm7:1 V7:1 I:1 I7:1 IV:1 IVm:1 I:1 VIm:1 IIm7:1 V7:1 I:1 IIm7:0.5 V7:0.5 I:1 V7:1"),
            ("bolero_maj_shuttle", "major", "cuerpo", 0.25, "I:1 V7:1 I:1 V7:1 I:1 I7:1 IV:1 IVm:1 I:1 V7:1 I:1 VI7:1 IIm7:1 V7:1 I:1 V7:1"),
            ("bolero_maj_II7", "major", "cuerpo", 0.15, "I:1 I:1 II7:1 V7:1 I:1 VIm:1 II7:1 V7:1 I:1 I7:1 IV:1 IVm:1 I:1 V7:1 I:1 V7:1"),
            ("bolero_min", "minor", "cuerpo", 0.25, "Im:1 Im:1 V7:1 Im:1 IVm:1 IVm:1 Im:1 V7:1 Im:1 IVm:1 Im:1 V7:1 Im:1 bVI:1 IIm7b5:1 V7:1"),
        ],
    },
    "son": {
        "basis": [
            "Chordonomicon `son cubano` (32) et `son cubano clasico` (7) : V7-I 44 %, I-V7 38 %, I-V7-I 38 %, V7-I-V7-I 31 %, V7-Im 31 %, Im-IVm 57 % (clásico), mineur 37 % (clásico 71 %), "
            "dominantes 24–26 %, vamp 14–23 % des fenêtres de 8 événements ; `salsa` (269, proxy) : IV-V-I 33 %, I-IV-V 17 %, mineur 36 %",
            "MIDI `salsa` des archives (7, accords inférés) : 4 pièces sur 7 finissent sur un vamp (corps puis vamp), 8 accords distincts sur 16 mesures (inférence bruitée)",
            "[INFERENCE] montuno = alternance I–V7 ou I–IV–V7–IV à une mesure par accord (métier ; la banque ne l'écrit pas en grille) ; part de montuno fixée au-dessus du mesuré "
            "(~0,3 de fenêtres en vamp contre 0,14–0,23) parce qu'une grille d'amateur abrège le montuno ; à trancher à l'écoute",
        ],
        "loops": [
            ("son_maj_cuerpo", "major", "cuerpo", 0.32, "I:1 V7:1 I:1 V7:1 I:1 I7:1 IV:1 V7:1 I:1 VIm:1 IIm7:1 V7:1 I:1 IV:1 V7:1 I:1"),
            ("son_maj_cuerpo_montuno", "major", "cuerpo+montuno", 0.20, "I:1 V7:1 I:1 V7:1 I:1 I7:1 IV:1 V7:1 " + rep("I:1 IV:1 V7:1 IV:1", 2)),
            ("son_maj_montuno", "major", "montuno", 0.08, rep("I:1 IV:1 V7:1 IV:1", 4)),
            ("son_min_cuerpo", "minor", "cuerpo", 0.20, "Im:1 V7:1 Im:1 V7:1 Im:1 IVm:1 V7:1 Im:1 Im:1 bVI:1 IIm7b5:1 V7:1 Im:1 IVm:1 V7:1 Im:1"),
            ("son_min_cuerpo_montuno", "minor", "cuerpo+montuno", 0.14, "Im:1 IVm:1 V7:1 Im:1 Im:1 bVI:1 V7:1 V7:1 " + rep("Im:1 IVm:1 V7:1 Im:1", 2)),
            ("son_min_montuno", "minor", "montuno", 0.06, rep("Im:1 V7:1", 8)),
        ],
    },
    "cha_cha": {
        "basis": [
            "Chordonomicon `cha-cha-cha` (7 chansons : `peu`) : Im-V7-Im 43 %, IVm-V7-Im 43 %, Im-I7-IVm 43 %, mineur 43 % ; MIDI `midi_archives` (10 pièces, inférés) : Im-IV7-Im-IV7 30 % (vamp dorien), "
            "mineur 40 %, 19 % de fenêtres en vamp, forme de 32 mesures dans 20 % des pièces",
            "[INFERENCE] la banque majeure n'a aucune source propre (la mesure ne dit rien du cha-cha majeur) : boléro léger, gardée à 60 % de poids ; à écouter",
        ],
        "loops": [
            ("cha_min_cuerpo", "minor", "cuerpo", 0.22, "Im:1 Im:1 IVm:1 V7:1 Im:1 Im:1 I7:1 IVm:1 Im:1 V7:1 Im:1 Im:1 IVm:1 V7:1 Im:1 V7:1"),
            ("cha_min_montuno_dorien", "minor", "montuno", 0.08, rep("Im:1 IV7:1", 8)),
            ("cha_min_cuerpo_montuno", "minor", "cuerpo+montuno", 0.10, "Im:1 IVm:1 V7:1 Im:1 Im:1 I7:1 IVm:1 V7:1 " + rep("Im:1 IV7:1", 4)),
            ("cha_maj_cuerpo", "major", "cuerpo", 0.35, "I:1 I:1 IV:1 V7:1 I:1 VIm:1 IIm7:1 V7:1 I:1 I7:1 IV:1 IVm:1 I:1 V7:1 I:1 V7:1"),
            ("cha_maj_cuerpo_montuno", "major", "cuerpo+montuno", 0.25, "I:1 VIm:1 IIm7:1 V7:1 I:1 I7:1 IV:1 V7:1 " + rep("I:1 IV:1 V7:1 IV:1", 2)),
        ],
    },
    "mambo": {
        "basis": [
            "Chordonomicon `mambo` (31 chansons) : mineur 45 %, V-Im 23 %, Im-bVII 29 %, V7-I 32 %, Im-IVm 32 %, Im-bVII-Im et bVII-bVI-V-Im (cadence andalouse) 6–10 %, vamp 10 % des fenêtres de 8 événements",
            "MIDI `midi_archives` (6 pièces, accords inférés) : 83 % de pièces qui alternent corps et vamp, 34 % de fenêtres en vamp, mineur 33 %, IVm-bVII7 et bVI-Isus fréquents",
            "[INFERENCE] vamps à deux accords (Im–bVII, I–IV) : le mambo d'orchestre répète un riff sur deux accords entre les chorus de cuivres",
        ],
        "loops": [
            ("mambo_min_cuerpo", "minor", "cuerpo", 0.20, "Im:2 bVII:1 bVI:1 V7:2 Im:2 IVm:1 V7:1 Im:1 bVII:1 bVI:1 V7:1 Im:1 V7:1"),
            ("mambo_min_montuno", "minor", "montuno", 0.15, rep("Im:1 bVII:1", 8)),
            ("mambo_min_cuerpo_montuno", "minor", "cuerpo+montuno", 0.10, "Im:1 IVm:1 V7:1 Im:1 Im:1 bVII:1 bVI:1 V7:1 " + rep("Im:1 bVII:1", 4)),
            ("mambo_maj_cuerpo", "major", "cuerpo", 0.25, "I:1 V7:1 I:1 V7:1 I:1 IV:1 I:1 V7:1 I:1 I7:1 IV:1 IVm:1 I:1 IIm7:1 V7:1 I:1"),
            ("mambo_maj_montuno", "major", "montuno", 0.10, rep("I:1 IV:1", 8)),
            ("mambo_maj_cuerpo_montuno", "major", "cuerpo+montuno", 0.20, "I:1 V7:1 I:1 V7:1 I:1 I7:1 IV:1 V7:1 " + rep("I:1 IV:1 V7:1 IV:1", 2)),
        ],
    },
}
# Aucune source propre : le songo reprend la banque du son (décision conservatrice, notée) ; guajira, guaracha, timba, rumba, mozambique n'ont pas
# de variante moteur et pas de source temporelle.
ALIASES = {"songo": ("son", "Aucune source d'harmonie propre au songo (Groove2Groove seul : grilles indépendantes du style) : banque du son, [INFERENCE]")}


def expand(loops: list[tuple[str, str, str, float, str]]) -> list[dict[str, Any]]:
    out = []
    for lid, mode, part, weight, text in loops:
        chords = parse_loop(text)
        total = sum(b for _, _, b in chords)
        if abs(total - LOOP_BARS) > 1e-9:
            raise ValueError(f"{lid} : {total} mesures au lieu de {LOOP_BARS}")
        out.append({"id": lid, "mode": mode, "part": part, "weight": weight, "bars": LOOP_BARS,
                    "chords": [{"degree": d, "quality": q, "bars": b} for d, q, b in chords]})
    return out


def build() -> dict[str, Any]:
    subs: dict[str, Any] = {}
    for name, p in PROPOSALS.items():
        loops = expand(p["loops"])
        if abs(sum(l["weight"] for l in loops) - 1.0) > 1e-9:
            raise ValueError(f"{name} : poids ≠ 1")
        subs[name] = {"basis": p["basis"], "mode_weights": {m: round(sum(l["weight"] for l in loops if l["mode"] == m), 4) for m in ("major", "minor")},
                      "part_weights": {k: round(sum(l["weight"] for l in loops if l["part"] == k), 4) for k in ("cuerpo", "cuerpo+montuno", "montuno")},
                      "loops": loops}
    for alias, (source, note) in ALIASES.items():
        subs[alias] = {"same_bank_as": source, "basis": [note]}
    return {"version": VERSION, "bars_per_loop": LOOP_BARS, "beats_per_bar": 4,
            "conventions": "degrés relatifs à la tonique du mode (mineur : tonique mineure) ; qualité au vocabulaire du moteur ; `part` : cuerpo, montuno, ou cuerpo (8 mesures) puis montuno (8 mesures) ; "
                           "une boucle tirée à chaque chorus selon son poids",
            "sub_styles": subs}


def check(sub: dict[str, Any]) -> dict[str, Any]:
    """Mesures de la banque proposée (mêmes fonctions que le corpus) : une grille de 48 mesures (la boucle trois fois) par boucle, répétée selon son poids."""
    acc = HarmonyAcc()
    for loop in sub["loops"]:
        spans, t = [], 0.0
        for _ in range(3):
            for c in loop["chords"]:
                root = root_of(c["degree"])
                chord = from_engine(root, root, c["quality"], c["quality"].startswith("m") and not c["quality"].startswith("maj"))
                spans.append(ChordSpan(t, t + 4 * c["bars"], chord))
                t += 4 * c["bars"]
        piece = Piece(source="proposal", pid=loop["id"], styles=["x"], bpm=None, beats_per_bar=4.0, chords=spans, n_bars=48)
        g = grid_from_piece(piece, "x")
        for k in range(round(loop["weight"] * 100)):
            g.pid = f"{loop['id']}#{k}"
            acc.add(g)
    return acc.summary() or {}


def write(out: Path) -> dict[str, Any]:
    data = build()
    from .harmony_report import HEADLINE, dig

    for name, sub in data["sub_styles"].items():
        if "loops" in sub:
            summary = check(sub)
            sub["measured"] = {key: dig(summary, path) for key, _, path in HEADLINE} | {"sections": dig(summary, "sections.pattern")}
    out.write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    return data


if __name__ == "__main__":
    from .harmony_report import OUT

    write(OUT / "propositions.json")
