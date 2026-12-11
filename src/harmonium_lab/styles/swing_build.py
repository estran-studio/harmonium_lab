"""021, G3 : références de `wjazzd_swing` par classe de tempo (sous-styles du groupe `sous_style`).

Usage : `python -m harmonium_lab.styles.swing_build` (caches vérifiés avant lecture) ; `make swing-measures`.

Entrée : les pièces de la banque classées `swing` (mêmes sources, mêmes règles que `references/styles/swing.json`, tranches
reprenables de `corpus/<source>/raw/shards/`), réparties **par tempo de la pièce** en quatre classes :

| classe       | tempo (BPM) | variante moteur `sous_style` |
|--------------|-------------|------------------------------|
| `slow`       | 90 à < 120  | `slow`                       |
| `medium`     | 120 à < 145 | `medium`                     |
| `medium_up`  | 145 à < 190 | `medium_up`                  |
| `up_tempo`   | ≥ 190       | `up_tempo`                   |

Bornes = celles des classes de tempo du profil (B1 : lent 100-118, medium 122-142, medium-up 148-186, up 192-265), prises à
mi-chemin des plages de graine ; sous 90 BPM (plage du profil : 90 à 285) la pièce est hors profil (`wjazzd_ballad` : 44 à 84 BPM) et
n'entre dans aucune classe (WJazzD en compte 29 ; ils tiraient la médiane de la classe lente à 82 BPM). Tempo de la pièce : celui du fichier (JTD, WJazzD : tempo moyen annoté ; MIDI : tempo du fichier),
tempo NOMINAL du style pour Groove2Groove (les fichiers y sont rendus à 120 BPM). **XMIDI est écartée** : son tempo vaut 119-120
presque partout (valeur par défaut des fichiers), il ne sépare aucune classe. Les sources restent séparées (`sources.<id>`),
jamais sommées ; seules des statistiques agrégées sortent (principe VII).

Sortie versionnée : `references/styles/swing_<classe>.json` (schéma des autres références, plus `sub_style`, `profile`,
`engine_variants`, `tempo_class`) et `references/styles/swing-classes-tempo.json` (effectifs par source et classe).
"""

from __future__ import annotations

import argparse
import json
from collections import defaultdict
from typing import Any, Iterable

from ..backing.corpus_cache import ROOT, write_json
from . import build as s1
from .core import Piece, attacks, detect_feel
from .harmony import infer_chords
from .measure import RELIABILITY_RULE, drum_role
from .sources import filobass, gmd, groove2groove, guitarset, jtd, lmd, mckenzie, pdmx, rwc, wjazzd

PROFILE = "wjazzd_swing"
VERSION = "G3-021-1"
OUT = ROOT / "references" / "styles"
#: (nom, borne basse incluse, borne haute exclue) en BPM.
CLASSES: list[tuple[str, float, float]] = [
    ("slow", 90.0, 120.0),
    ("medium", 120.0, 145.0),
    ("medium_up", 145.0, 190.0),
    ("up_tempo", 190.0, 10_000.0),
]
#: Sources dont le tempo ne sépare rien (valeur par défaut des fichiers).
EXCLUDED = {"xmidi": "tempo 119-120 presque partout (défaut des fichiers) : ne sépare aucune classe"}
SOURCE_ORDER = ("wjazzd", "filobass", "jtd", "gmd", "rwc", "guitarset", "mckenzie", "groove2groove", "lmd", "pdmx")


def class_of(bpm: float) -> str | None:
    """Classe du tempo, `None` sous la plage du profil (90 BPM)."""
    return next((n for n, lo, hi in CLASSES if lo <= bpm < hi), None)


def source_pieces(source: str, workers: int) -> Iterable[Piece]:
    shards = ROOT / "corpus" / source / "raw" / "shards"
    if source == "wjazzd":
        return wjazzd.pieces(s1.path_of(source))
    if source == "filobass":
        return filobass.pieces(s1.path_of(source))
    if source == "jtd":
        return jtd.pieces(s1.path_of(source))
    if source == "gmd":
        return gmd.pieces(s1.path_of(source))
    if source == "rwc":
        return rwc.pieces(s1.path_of(source))
    if source == "guitarset":
        return guitarset.pieces(s1.path_of(source))
    if source == "mckenzie":
        raw = ROOT / "corpus" / "mckenzie" / "raw"
        rows = mckenzie.fetch_all(raw, ROOT / "corpus" / "mckenzie" / "manifest.jsonl", True)
        return mckenzie.pieces(raw, rows, journal=[])
    if source == "groove2groove":
        return groove2groove.pieces(s1.path_of(source), workers=workers, journal=[], counts={}, cache=shards)
    if source == "pdmx":
        return pdmx.pieces(s1.path_of(source), ROOT / "corpus" / "pdmx" / "raw" / "mid.tar.gz", workers=workers, journal=[], counts={}, cache=shards)
    if source == "lmd":
        msd = s1.bank_labels.load_msd_labels(ROOT / "corpus" / "msd-genres" / "raw", ROOT / "corpus" / "lmd" / "raw" / "match_scores.json",
                                             lmd.MIN_MATCH_SCORE, lmd.PER_SONG)
        return lmd.pieces(s1.path_of(source), msd, workers=workers, limit=None, journal=[], counts={}, cache=shards)
    raise ValueError(source)


def prepare(source: str, p: Piece) -> None:
    """Même préparation que `build.measure_all.ingest` (accords inférés, détection du feel)."""
    if source in ("dubroom", "rwc") and p.chords is None and p.comp and p.bass:
        p.chords = infer_chords(p, p.comp, bass=p.bass)
        p.chords_inferred = bool(p.chords)
    if p.feel is None:
        onsets = ([n.on for n in p.drums if drum_role(n.pitch) in ("hat_closed", "ride", "hat_open")] if p.drums
                  else [a[0].on for a in attacks(p.comp)] if p.comp else [n.on for n in p.bass])
        p.feel = detect_feel(onsets)[0]


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--workers", type=int, default=3)
    ap.add_argument("--only", action="append", help="limiter à une source (développement : n'écrit pas de JSON)")
    args = ap.parse_args()
    sources = args.only or list(SOURCE_ORDER)
    accs: dict[str, dict[str, s1.Acc]] = defaultdict(lambda: defaultdict(s1.Acc))
    songs: dict[tuple[str, str], set[str]] = defaultdict(set)
    confs: dict[tuple[str, str], list[float]] = defaultdict(list)
    counts: dict[str, dict[str, int]] = defaultdict(lambda: defaultdict(int))
    for source in sources:
        print(f"G3: {source}", flush=True)
        for p in source_pieces(source, args.workers):
            proxy = source == "guitarset"
            if proxy:
                if "jazz" not in p.styles:
                    continue
            elif "swing" not in p.styles:
                continue
            if not p.bpm:
                counts[source]["sans_tempo"] += 1
                continue
            prepare(source, p)
            cls = class_of(p.bpm)
            if cls is None:
                counts[source]["sous_90_bpm"] += 1
                continue
            group = f"{source}:jazz" if proxy else source
            accs[cls][group].add(p)
            counts[source][cls] += 1
            songs[(cls, group)].add(p.pid.split("/")[0] if source == "lmd" else p.performer or p.pid)
            if "confidence" in p.notes:
                confs[(cls, group)].append(float(p.notes["confidence"]))
    print(json.dumps({k: dict(v) for k, v in counts.items()}, ensure_ascii=False), flush=True)
    if args.only:
        return
    for name, lo, hi in CLASSES:
        stats: dict[str, Any] = {}
        for group, acc in sorted(accs[name].items()):
            src = group.split(":")[0]
            s = acc.summary(src)
            if not s:
                continue
            s["source"] = src
            s["proxy"] = group.split(":", 1)[1] if ":" in group else None
            s["license"] = s1.meta_of(src)["license"]
            s["archive_sha256"] = s1.meta_of(src)["sha256"]
            bank: dict[str, Any] = {"songs": len(songs[(name, group)]),
                                    "classification": "règle de vote rules.json" if src in s1.CLASSIFIED else "étiquette native de la source"}
            cs = sorted(confs[(name, group)])
            if cs:
                bank["confidence"] = {"min": cs[0], "median": cs[len(cs) // 2], "mean": sum(cs) / len(cs),
                                      "share_ge_0_8": sum(c >= 0.8 for c in cs) / len(cs)}
            s["bank"] = bank
            stats[group] = s
        data = {
            "style": f"swing_{name}",
            "profile": PROFILE,
            "sub_style": name,
            "engine_variants": {"sous_style": name},
            "tier": "candidat",
            "tempo_class": {"name": name, "min_bpm": lo, "max_bpm": None if hi >= 10_000 else hi,
                            "rule": "tempo de la pièce (nominal du style pour groove2groove)"},
            "sources": stats,
            "version": VERSION,
            "reliability_rule": RELIABILITY_RULE,
            "excluded_sources": EXCLUDED,
            "limits": [
                "mêmes sources et même classement que `swing.json`, réparties par tempo de pièce ; effectifs par classe dans `swing-classes-tempo.json`",
                "WJazzD : hauteurs de basse au temps seulement ; JTD : piano (comping et solo non séparés) ; batterie : GMD (kit électronique), sources MIDI séquencées",
            ],
        }
        write_json(OUT / f"swing_{name}.json", data)
    summary = {"version": VERSION, "classes": [{"name": n, "min_bpm": lo, "max_bpm": None if hi >= 10_000 else hi} for n, lo, hi in CLASSES],
               "pieces_par_source": {s: dict(c) for s, c in counts.items()}, "ecartees": EXCLUDED}
    write_json(OUT / "swing-classes-tempo.json", summary)


if __name__ == "__main__":
    main()
