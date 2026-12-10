"""021/H1 : harmonie de la banque et du moteur (`make harmony-measures`).

    python -m harmonium_lab.styles.harmony_report reference [--cache …]          # grilles → references/styles/harmonie/<style>.json
    python -m harmonium_lab.styles.harmony_report engine --engine-dir ../harmonium --engine-bin …   # moteur → harmonie/moteur/<clé>.json
    python -m harmonium_lab.styles.harmony_report readme                            # tableaux → harmonie/README.md

`reference` lit les résumés de `harmony_sources` (hors dépôt) et n'écrit que des statistiques : sources séparées, jamais sommées ;
chaque source dit son **rôle** (`reference`, `proxy`, `control`) et la fiabilité de **son étiquette de style**. Un jeu **témoin** (grilles
Groove2Groove, GuitarSet : même grille pour tous les styles) est mesuré à part : il ne sert jamais de cible.

`engine` rend `--seeds` graines × `--bars` mesures de chaque profil sans grille utilisateur (`--record-truth` : `measure.chord_changes`),
avec `--force-variant` pour les sous-styles, et les mesure par **la même fonction** (`harmony_stats.HarmonyAcc`).
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import statistics
import subprocess
import sys
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from typing import Any

from ..backing.corpus_cache import ROOT
from . import engine_compare as ec
from .build import EXTRA_PROFILES, SOURCES, STYLE_PROFILE
from .engine_report import SUB_STYLE_GROUPS, engine_meta
from .harmony_sources import DEFAULT_CACHE, read_grids
from .harmony_stats import RELIABILITY_RULE, Grid, HarmonyAcc, grid_from_piece, to_events

OUT = ROOT / "references" / "styles" / "harmonie"
VERSION = "H1-1"
CONTROL_SOURCES = ("guitarset", "groove2groove", "g2g_charts")
# Plafond de fiabilité par source : accords inférés des MIDI d'amateurs, étiquettes d'artiste.
CAP = {"lmd": "juste", "lmd_clean": "juste", "midi_archives": "juste", "xmidi": "juste", "pdmx": "juste", "midicaps": "juste",
       "dubroom": "juste", "rwc": "juste", "mckenzie": "juste", "chordonomicon": "juste"}
LICENSE = {
    "wjazzd": SOURCES["wjazzd"]["license"], "pop909": SOURCES["pop909"]["license"], "guitarset": SOURCES["guitarset"]["license"],
    "filobass": SOURCES["filobass"]["license"], "lmd": SOURCES["lmd"]["license"], "xmidi": SOURCES["xmidi"]["license"],
    "pdmx": SOURCES["pdmx"]["license"], "midicaps": SOURCES["midicaps"]["license"], "dubroom": SOURCES["dubroom"]["license"],
    "rwc": SOURCES["rwc"]["license"], "mckenzie": "droits réservés à l'auteur (statistiques seules)",
    "lmd_clean": "CC-BY-4.0 (compilation ; droits des œuvres non garantis)", "midi_archives": "inconnue (statistiques seules)",
    "groove2groove": "CC-BY-NC-4.0 (README de l'archive ; Zenodo 3958000)",
    "chordonomicon": "CC-BY-NC-4.0 (Hugging Face ailsntua/Chordonomicon ; accords d'amateurs, statistiques seules)",
}
LABEL = {
    "wjazzd": "native : `rhythmfeel` du solo (SWING, BALLAD, LATIN, FUNK) et mètre 3/4 : bonne",
    "pop909": "aucune étiquette de style : tout le corpus est « pop » chinoise : moyenne",
    "filobass": "morceaux de jazz (standards) : bonne pour le swing",
    "guitarset": "style du protocole d'enregistrement, mais **les mêmes trois grilles pour les cinq styles** : aucune information d'harmonie propre au style",
    "groove2groove": "nom de style Band-in-a-Box, mais **grilles tirées au hasard** (4 par style en `train`, 60 en `val`/`test`/`itest`, chaque grille jouée dans ~5 styles) : aucune information d'harmonie propre au style",
    "lmd": "règle de vote `bank/rules.json` sur tags Last.fm et titres : moyenne",
    "lmd_clean": "titre : moyenne", "midi_archives": "titre : moyenne", "xmidi": "genre du jeu de données (6 genres) : faible",
    "pdmx": "genre de la partition (MuseScore) : faible", "midicaps": "légendes automatiques : faible", "dubroom": "dossier de reggae : bonne",
    "rwc": "genre RWC : bonne mais 100 morceaux", "mckenzie": "recueils de standards : moyenne",
    "chordonomicon": "tags Spotify **de l'artiste** (pas de la chanson) ou genre principal du jeu de données : faible à moyenne",
}
PROXY_GROUPS = {"latin_jazz", "funk_jazz", "singer_songwriter", "jazz", "salsa", "tag:salsa", "tag:blues", "tag:electric blues", "tag:texas blues",
                "tag:chicago blues", "tag:jazz blues", "genre:jazz", "tag:forro", "tag:vintage jazz", "tag:bebop", "tag:hard bop", "tag:cool jazz"}

# Métriques de tête (README, couche « harmonie » de la distance) : clé, libellé, chemin dans le résumé.
HEADLINE = (
    ("changes_per_bar", "changements d'accord par mesure (médiane)", "rhythm.changes_per_bar.p50"),
    ("distinct_16", "accords distincts sur 16 mesures (médiane)", "distinct_chords.per_16.p50"),
    ("distinct_32", "accords distincts sur 32 mesures (médiane)", "distinct_chords.per_32.p50"),
    ("vamp_share", "part de fenêtres de 8 mesures en vamp (≤ 2 accords)", "vamp.window_share"),
    ("seventh_share", "part de temps en accords de septième", "qualities.seventh_share"),
    ("dominant_share", "part d'accords de dominante", "harmony.dominant_chord_share"),
    ("secondary_dominant", "part de dominantes secondaires", "harmony.secondary_dominant_share"),
    ("chromatic_roots", "part de temps sur des racines hors gamme", "harmony.chromatic_root_share"),
    ("minor_mode", "part de pièces en mode mineur", "mode.minor"),
    ("repeat_8", "répétition de l'accord à 8 mesures", "sections.repeat_at_lag.8"),
    ("repeat_16", "répétition de l'accord à 16 mesures", "sections.repeat_at_lag.16"),
)


def dig(d: Any, path: str) -> Any:
    for key in path.split("."):
        if not isinstance(d, dict) or d.get(key) is None:
            return None
        d = d[key]
    return d


# ── Référence ───────────────────────────────────────────────────────────────────────────────────

def role_of(source: str, group: str | None) -> str:
    if source in CONTROL_SOURCES:
        return "control"
    return "proxy" if group in PROXY_GROUPS else "reference"


def source_key(g: Grid) -> str:
    return f"{g.source}:{g.group}" if g.group else g.source


def build_reference(cache: Path, out: Path) -> dict[str, dict[str, Any]]:
    accs: dict[str, dict[str, HarmonyAcc]] = defaultdict(lambda: defaultdict(HarmonyAcc))
    kinds: dict[tuple[str, str], tuple[str, str | None]] = {}
    control = defaultdict(HarmonyAcc)
    available: dict[str, dict[str, int]] = {}
    for path in sorted(cache.glob("*.jsonl")):
        meta, rows = read_grids(path)
        if path.stem == "chordonomicon":
            available = meta.get("available", {})
        for g in rows:
            if g.style == "g2g_charts":
                control["g2g_charts"].add(g)
                continue
            if g.source == "guitarset":
                control["guitarset"].add(g)   # les mêmes grilles pour tous les styles : un seul témoin, jamais une cible
            accs[g.style][source_key(g)].add(g)
            kinds[(g.style, source_key(g))] = (g.source, g.group)
    written: dict[str, dict[str, Any]] = {}
    for style, by_source in sorted(accs.items()):
        profile = STYLE_PROFILE.get(style) or EXTRA_PROFILES.get(style)
        sources: dict[str, Any] = {}
        for key, acc in sorted(by_source.items()):
            source, group = kinds[(style, key)]
            summary = acc.summary(cap=CAP.get(source))
            if summary is None:
                continue
            summary["source"], summary["group"] = source, group
            summary["role"] = role_of(source, group)
            summary["label_reliability"] = LABEL.get(source, "")
            summary["license"] = LICENSE.get(source, "")
            if source == "chordonomicon" and group:
                summary["songs_available"] = available.get(f"{style}|{group}")
            sources[key] = summary
        if not sources:
            continue
        direct = [s for s in sources.values() if s["role"] == "reference" and s["kind"] == "timed"]
        limits = []
        if not any(s["reliability"] in ("assez", "juste") for s in direct):
            limits.append("rythme harmonique : aucune source directe temporelle assez fiable ; les valeurs de durée ne sont pas une cible")
        if all(s["role"] == "control" for s in sources.values()):
            limits.append("seules des sources témoins (même grille pour tous les styles) : aucune harmonie propre au style n'est mesurée")
        data = {"style": style, **({"profile": profile} if profile else {}), "version": VERSION, "reliability_rule": RELIABILITY_RULE,
                "sources": sources, "limits": limits}
        out.mkdir(parents=True, exist_ok=True)
        (out / f"{style}.json").write_text(json.dumps(data, ensure_ascii=False, indent=1, sort_keys=False) + "\n", encoding="utf-8")
        written[style] = data
    witness = {k: v.summary() for k, v in control.items() if v.pieces}
    (out / "temoins.json").write_text(json.dumps({
        "version": VERSION,
        "note": "grilles qui ne dépendent pas du style : Groove2Groove `charts/` (2 400 grilles ; chaque style Band-in-a-Box en reçoit 4 ou 60 au hasard) "
                "et GuitarSet (trois progressions jouées dans les cinq styles). Ce que **n'importe quel** style « voit » ; jamais une cible.",
        "sources": witness}, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    return written


# ── Moteur ──────────────────────────────────────────────────────────────────────────────────────

def engine_targets(engine_dir: Path) -> list[tuple[str, str, tuple[tuple[str, str], ...]]]:
    """(clé, profil, variantes) : chaque profil de la banque sans variante, puis chaque sous-style exposé."""
    seen: dict[str, str] = {}
    for style, profile in {**STYLE_PROFILE, **EXTRA_PROFILES}.items():
        if (engine_dir / "profiles" / profile / "profile.toml").is_file():
            seen.setdefault(profile, style)
    targets = [(profile, profile, ()) for profile in sorted(seen)]
    for profile, (group, names) in sorted(SUB_STYLE_GROUPS.items()):
        for name in names:
            targets.append((f"{profile}__{name}", profile, ((group, name),)))
    return targets


def _engine_job(args: tuple) -> tuple[str, dict[str, Any]]:
    key, profile, variants, engine_bin, engine_dir, seeds, bars, work = args
    engine_bin, engine_dir, work = Path(engine_bin), Path(engine_dir), Path(work)
    profile_dir = engine_dir / "profiles" / profile
    h = hashlib.sha1(engine_bin.read_bytes())
    for p in sorted(x for x in profile_dir.rglob("*") if x.is_file()):
        h.update(str(p.relative_to(profile_dir)).encode())
        h.update(p.read_bytes())
    h.update(repr(variants).encode())
    run_dir = work / h.hexdigest()[:16]
    acc, acc_events = HarmonyAcc(), HarmonyAcc()
    tonic_ok = tonic_n = 0
    for seed in range(1, seeds + 1):
        run = ec.run_engine(engine_bin, engine_dir, profile_dir, seed, bars, run_dir, key, variants=variants)
        piece, _ = ec.piece_from_run(run, key)
        truth = json.loads(run.truth.read_text(encoding="utf-8"))
        first = next(e for e in truth["measures"] if e["bar"] == 1)["measure"]
        hint = ((first["chord_root_pc"] - first["chord_root_offset"]) % 12, None)
        g = grid_from_piece(piece, key, key_hint=hint)
        if g is None:
            continue
        g.performer = f"seed{seed}"
        acc.add(g)
        acc_events.add(to_events(g))
    return key, {"profile": profile, "variants": dict(variants), "seeds": seeds, "bars": bars, "timed": acc.summary(), "events": acc_events.summary()}


def measure_engine(engine_dir: Path, engine_bin: Path, out: Path, seeds: int, bars: int, work: Path, jobs: int) -> dict[str, Any]:
    targets = engine_targets(engine_dir)
    tasks = [(k, p, v, str(engine_bin), str(engine_dir), seeds, bars, str(work)) for k, p, v in targets]
    results: dict[str, Any] = {}
    with ProcessPoolExecutor(jobs) as pool:
        for key, res in pool.map(_engine_job, tasks):
            results[key] = res
    meta = engine_meta(engine_dir, engine_bin)
    (out / "moteur").mkdir(parents=True, exist_ok=True)
    for key, res in results.items():
        (out / "moteur" / f"{key}.json").write_text(
            json.dumps({"version": VERSION, "engine": meta, **res}, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    return results


# ── Comparaison ─────────────────────────────────────────────────────────────────────────────────

def reference_value(data: dict[str, Any], path: str, kind: str = "timed") -> tuple[float | None, int]:
    """Médiane, sur les sources directes (à défaut proxys) assez ou juste fiables du bon type, de la valeur ; nombre de sources."""
    def pick(roles: tuple[str, ...]) -> list[float]:
        return [v for s in data["sources"].values()
                if s["role"] in roles and s["kind"] == kind and s["reliability"] in ("assez", "juste")
                and (v := dig(s, path)) is not None]
    vals = pick(("reference",)) or pick(("proxy",))
    return (statistics.median(vals) if vals else None), len(vals)


def fmt(x: Any) -> str:
    if x is None:
        return "—"
    if isinstance(x, float):
        return f"{x:.2f}".rstrip("0").rstrip(".") if abs(x) >= 1 else f"{x:.2f}"
    return str(x)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    r_ = sub.add_parser("reference")
    r_.add_argument("--cache", type=Path, default=DEFAULT_CACHE)
    r_.add_argument("--out", type=Path, default=OUT)
    e = sub.add_parser("engine")
    e.add_argument("--engine-dir", type=Path, required=True)
    e.add_argument("--engine-bin", type=Path, required=True)
    e.add_argument("--out", type=Path, default=OUT)
    e.add_argument("--seeds", type=int, default=16)
    e.add_argument("--bars", type=int, default=48)
    e.add_argument("--work-dir", type=Path, default=ROOT / "target" / "harmony_engine")
    e.add_argument("--jobs", type=int, default=4)
    args = ap.parse_args(argv)
    if args.cmd == "reference":
        res = build_reference(args.cache, args.out)
        print(f"H1: {len(res)} styles écrits dans {args.out}")
    elif args.cmd == "engine":
        res = measure_engine(args.engine_dir, args.engine_bin, args.out, args.seeds, args.bars, args.work_dir, args.jobs)
        print(f"H1: {len(res)} profils/sous-styles du moteur mesurés")
    return 0


if __name__ == "__main__":
    sys.exit(main())
