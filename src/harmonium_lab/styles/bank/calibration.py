"""Calibration de l'étiquette faible MidiCaps contre les étiquettes MSD (021/L2).

Pour les MIDI à la fois dans MidiCaps et dans LMD-matched (score d'appariement ≥ 0,70), le genre tagtraum
(CD2C ; à défaut CD2) sert de référence. Précision = P(référence porte le genre | MidiCaps le prédit parmi
ses deux premiers), par genre prédit et par tranche de probabilité. Ce n'est pas une vérité terrain
(tagtraum est lui-même du vote social) : c'est une mesure d'accord entre deux sources indépendantes.
Écrit `references/styles/bank/calibration-midicaps.json` ; la précision par genre devient `groups.mc.by_genre`
de `rules.json` (arrondie à 0,05, plafonnée à 0,70).
"""

from __future__ import annotations

import json
from collections import defaultdict
from pathlib import Path

from ...backing.corpus_cache import ROOT, write_json
from . import labels as L
from .rules import load_rules
from ..sources import midicaps

# genre MidiCaps -> genre(s) tagtraum de référence (taxonomies différentes)
REFERENCE = {
    "jazz": {"jazz"},
    "reggae": {"reggae"},
    "country": {"country"},
    "blues": {"blues"},
    "latin": {"latin"},
    "hiphop": {"rap"},
    "rock": {"rock", "metal", "punk"},
    "pop": {"pop"},
    "electronic": {"electronic"},
}
BINS = ((0.0, 0.2), (0.2, 0.3), (0.3, 0.5), (0.5, 1.01))


def run() -> dict:
    raw = ROOT / "corpus" / "msd-genres" / "raw"
    msd = L.load_msd_labels(raw, ROOT / "corpus" / "lmd" / "raw" / "match_scores.json", 0.70, 3)
    caps = midicaps.load_captions(ROOT / "corpus" / "midicaps" / "raw" / "train.json")
    md5_tid = {md5: tid for tid, lst in msd.matches.items() for md5, _ in lst}
    cd2c = msd.cd[2]
    cd2 = msd.cd[1]
    stats: dict[str, dict] = {g: {"n": 0, "agree": 0, "bins": defaultdict(lambda: [0, 0])} for g in REFERENCE}
    n_joined = 0
    for md5, cap in caps.items():
        tid = md5_tid.get(md5)
        if tid is None:
            continue
        ref = cd2c.get(tid) or cd2.get(tid)
        if not ref:
            continue
        n_joined += 1
        for g, p in zip(cap["genre"], cap["prob"]):
            if g not in REFERENCE:
                continue
            ok = bool(ref & REFERENCE[g])
            s = stats[g]
            s["n"] += 1
            s["agree"] += ok
            for lo, hi in BINS:
                if lo <= p < hi:
                    b = s["bins"][f"{lo}-{min(hi, 1.0)}"]
                    b[0] += 1
                    b[1] += ok
    out = {"joined_midi": n_joined, "genres": {}}
    for g, s in stats.items():
        if not s["n"]:
            continue
        out["genres"][g] = {
            "predicted": s["n"],
            "precision_vs_tagtraum": round(s["agree"] / s["n"], 3),
            "by_probability": {k: {"n": v[0], "precision": round(v[1] / v[0], 3) if v[0] else None} for k, v in sorted(s["bins"].items())},
        }
    write_json(ROOT / "references" / "styles" / "bank" / "calibration-midicaps.json", out)
    return out


if __name__ == "__main__":
    print(json.dumps(run(), indent=1))
