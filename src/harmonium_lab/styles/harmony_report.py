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
from .harmony_stats import RELIABILITY_RULE, Grid, HarmonyAcc, grid_from_piece, reference_keys, to_events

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
# Étiquette d'un groupe quand elle diffère de celle de la source (021/G1).
GROUP_LABEL = {
    ("wjazzd", "blues"): "native : champ `composition_info.template` = « Blues » de la composition (forme de douze mesures) ; blues de jazz (bebop, hard bop, "
                         "trad) : bonne pour la forme et les accords (annotés au temps), moyenne pour le jeu en shuffle",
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
            summary["label_reliability"] = GROUP_LABEL.get((source, group), LABEL.get(source, ""))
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


def measure_engine(engine_dir: Path, engine_bin: Path, out: Path, seeds: int, bars: int, work: Path, jobs: int,
                   only: list[str] | None = None, extra_variants: list[str] | None = None) -> dict[str, Any]:
    targets = [t for t in engine_targets(engine_dir) if not only or t[0] in only]
    for spec in extra_variants or []:   # `profil:groupe=nom` : une variante imposée, mesurée comme un sous-style (021/G1 : groupe `grille`)
        profile, _, variant = spec.partition(":")
        group, _, name = variant.partition("=")
        targets.append((f"{profile}__{name}", profile, ((group, name),)))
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
    """Médiane, sur les sources du palier de référence (`harmony_stats.reference_keys`), de la valeur ; nombre de sources."""
    keys, _ = reference_keys(data, kind)
    vals = [v for k in keys if (v := dig(data["sources"][k], path)) is not None]
    return (statistics.median(vals), len(vals)) if vals else (None, 0)


def reference_tier(data: dict[str, Any], kind: str = "timed") -> str:
    return reference_keys(data, kind)[1]


def fmt(x: Any) -> str:
    if x is None:
        return "—"
    if isinstance(x, float):
        return f"{x:.2f}".rstrip("0").rstrip(".") if abs(x) >= 1 else f"{x:.2f}"
    return str(x)


# ── Biais de l'inférence ────────────────────────────────────────────────────────────────────────

def measure_inference_bias(out: Path, n: int = 80) -> dict[str, Any]:
    """Ce que l'inférence par gabarits (accords des MIDI d'amateurs) change à la mesure, sur Groove2Groove où la grille ABC est la vérité.

    Les mêmes `n` pièces sont mesurées avec leurs accords exacts puis avec les accords inférés de leurs notes (`harmony.infer_chords`) ;
    l'écart des médianes est le biais à retrancher à toute valeur d'une source à accords inférés (borné : un MIDI de Band-in-a-Box est plus
    net qu'un MIDI d'amateur)."""
    import copy
    import itertools

    from ..backing.corpus_cache import open_verified
    from . import afrocuban_build as ab
    from .harmony import infer_chords
    from .harmony_stats import measure_piece
    from .sources import latin_pool

    archive = open_verified(ab.raw("groove2groove") / ab.G2G_ARCHIVE, ab.G2G_SHA256)
    rows: list[tuple[Any, Any]] = []
    for cand in itertools.islice(latin_pool.groove2groove(archive, latin_pool.g2g_styles(archive)), 600):
        piece = cand.piece
        if piece is None or not piece.chords or not piece.comp or not piece.bass:
            continue
        exact = grid_from_piece(piece, "x")
        inferred_piece = copy.copy(piece)
        inferred_piece.chords = infer_chords(inferred_piece, inferred_piece.comp, bass=inferred_piece.bass)
        inferred = grid_from_piece(inferred_piece, "x")
        if exact is None or inferred is None:
            continue
        a, b = measure_piece(exact), measure_piece(inferred)
        if a is not None and b is not None:
            rows.append((a, b))
        if len(rows) >= n:
            break

    def med(get: Any) -> tuple[float | None, float | None]:
        xs = [(get(a), get(b)) for a, b in rows if get(a) is not None and get(b) is not None]
        return (round(statistics.median(x for x, _ in xs), 4), round(statistics.median(y for _, y in xs), 4)) if xs else (None, None)

    metrics = {
        "changes_per_bar": lambda m: m.changes_per_bar,
        "distinct_per_16": lambda m: m.distinct.get(16),
        "dominant_share": lambda m: m.dominant_share,
        "tonic_time_share": lambda m: m.degrees.get(0, 0.0) / sum(m.degrees.values()),
        "seventh_share": lambda m: sum(v for k, v in m.classes.items() if k in ("maj7", "min7", "minmaj7", "dom")) / sum(m.classes.values()),
    }
    result = {"version": VERSION, "pieces": len(rows),
              "note": "Groove2Groove : grille ABC (exacte) contre accords inférés des notes de la même pièce ; médianes par pièce",
              "medians": {k: dict(zip(("exact", "inferred"), med(g))) for k, g in metrics.items()}}
    out.mkdir(parents=True, exist_ok=True)
    (out / "biais-inference.json").write_text(json.dumps(result, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    return result


# ── Écarts et README ────────────────────────────────────────────────────────────────────────────

GAP_CAP = 4.0
SCALE_FLOOR = 0.1
EVENT_METRICS = ("distinct_16", "distinct_32", "vamp_share", "seventh_share", "dominant_share", "secondary_dominant", "chromatic_roots",
                 "minor_mode", "repeat_8", "repeat_16")


def load_dir(path: Path) -> dict[str, dict[str, Any]]:
    return {p.stem: json.loads(p.read_text(encoding="utf-8")) for p in sorted(path.glob("*.json"))} if path.is_dir() else {}


def engine_key(style: str) -> str | None:
    if style.startswith("afrocuban_"):
        return f"{STYLE_PROFILE['afrocuban']}__{style.split('_', 1)[1]}"
    return STYLE_PROFILE.get(style) or EXTRA_PROFILES.get(style)


def scales(refs: dict[str, dict[str, Any]]) -> dict[str, float | None]:
    """Échelle d'une métrique : écart type, entre les styles de la banque, de sa valeur (médiane des sources directes) ; plancher 10 % de la
    valeur typique : la règle de `engine_distance.compute_scales` pour les grandeurs scalaires."""
    out: dict[str, float | None] = {}
    for key, _, path in HEADLINE:
        vals = [v for ref in refs.values() if (v := reference_value(ref, path)[0]) is not None]
        if len(vals) < 3:
            out[key] = None
            continue
        floor = SCALE_FLOOR * sum(abs(v) for v in vals) / len(vals)
        out[key] = max(statistics.pstdev(vals), floor) or None
    return out


def gaps_for(ref: dict[str, Any], engine: dict[str, Any], sc: dict[str, float | None]) -> dict[str, float | None]:
    out: dict[str, float | None] = {}
    for key, _, path in HEADLINE:
        rv, _n = reference_value(ref, path)
        ev = dig(engine["timed"], path) if engine.get("timed") else None
        out[key] = None if rv is None or ev is None or not sc.get(key) else min(GAP_CAP, abs(ev - rv) / sc[key])
    return out


def harmony_distance(gaps: dict[str, float | None]) -> float | None:
    v = [g for g in gaps.values() if g is not None]
    return sum(v) / len(v) if v else None


def short(key: str) -> str:
    return key.replace("chordonomicon:", "chordo:").replace("tag:", "").replace("genre:", "g:")


def loop_text(chords: list[dict[str, Any]]) -> str:
    """Boucle en mesures séparées par `·` : `Im×2` = deux mesures, `IIm7+V7` = deux accords dans une mesure."""
    bars: list[str] = []
    pending: list[str] = []
    fill = 0.0
    for c in chords:
        name = f"{c['degree']}{c['quality']}"
        if c["bars"] >= 1:
            bars.append(name + (f"×{c['bars']:g}" if c["bars"] != 1 else ""))
            continue
        pending.append(name)
        fill += c["bars"]
        if fill >= 1 - 1e-9:
            bars.append("+".join(pending))
            pending, fill = [], 0.0
    return " · ".join(bars)


def render_proposals(w: Any, data: dict[str, Any], refs: dict[str, dict[str, Any]]) -> None:
    w("## 5. Propositions de banques de boucles (sous-styles afro-cubains)\n")
    w("Source de vérité : `propositions.json` (écrit par `src/harmonium_lab/styles/harmony_proposals.py`, qui refuse une boucle ≠ 16 mesures ou des poids ≠ 1). "
      f"Chaque boucle fait exactement {data['bars_per_loop']} mesures de {data['beats_per_bar']} temps ; une boucle est tirée à chaque chorus selon son poids. "
      "Degrés relatifs à la tonique du mode ; `·` sépare les mesures, `×n` = n mesures sur l'accord, `IIm7+V7` = les deux moitiés d'une mesure. "
      "`cuerpo+montuno` = 8 mesures de cuerpo puis 8 de montuno. **Ces banques sont des propositions dérivées des statistiques, pas des mesures** : "
      "ce qui vient du métier faute de source est marqué `[INFERENCE]`, et les poids de structure restent à trancher à l'écoute.\n")
    for name, sub in data["sub_styles"].items():
        w(f"### {name}\n")
        for line in sub["basis"]:
            w(f"- {line}")
        if "same_bank_as" in sub:
            w(f"\nBanque : celle du `{sub['same_bank_as']}`.\n")
            continue
        w(f"\nPoids par mode : majeur {sub['mode_weights']['major']:.2f}, mineur {sub['mode_weights']['minor']:.2f} ; "
          f"par structure : cuerpo {sub['part_weights']['cuerpo']:.2f}, cuerpo+montuno {sub['part_weights']['cuerpo+montuno']:.2f}, montuno {sub['part_weights']['montuno']:.2f}.\n")
        w("| boucle | mode | structure | poids | 16 mesures |\n|---|---|---|---:|---|")
        for l in sub["loops"]:
            w(f"| `{l['id']}` | {l['mode']} | {l['part']} | {l['weight']:.2f} | {loop_text(l['chords'])} |")
        ref = refs.get(f"afrocuban_{name}")
        w("\nBanque proposée mesurée comme le corpus (48 mesures = la boucle trois fois, répétée selon le poids) contre la référence :\n")
        w("| mesure | banque proposée | réf. temporelle (médiane) | réf. événements (médiane) | moteur actuel |\n|---|---:|---:|---:|---:|")
        eng_path = Path(__file__).resolve().parents[3] / "references" / "styles" / "harmonie" / "moteur" / f"{STYLE_PROFILE['afrocuban']}__{name}.json"
        eng = json.loads(eng_path.read_text(encoding="utf-8")) if eng_path.is_file() else None
        for key_, label, path in HEADLINE:
            rt = reference_value(ref, path)[0] if ref else None
            ev = [v for s_ in (ref or {"sources": {}})["sources"].values() if s_["role"] != "control" and s_["kind"] == "events" and s_["pieces"] >= 6
                  and (v := dig(s_, path)) is not None] if key_ in EVENT_METRICS else []
            w(f"| {label} | {fmt(sub['measured'].get(key_))} | {fmt(rt)} | {fmt(statistics.median(ev)) if ev else '—'} | {fmt(dig(eng['timed'], path)) if eng else '—'} |")
        w("")
    w("Limites : la mesure « vamp » (≤ 2 accords sur 8 mesures) ne voit pas un montuno à trois accords (I–IV–V7–IV) : la part de montuno se lit dans les poids de structure. "
      "Le mode de la banque proposée est lu par le même estimateur de tonique que le corpus (il lit parfois mineur un montuno Im–bVII, d'où 0,30–0,34 mesuré pour 0,40–0,45 écrit).\n")


def render_g1(w: Any, out: Path, refs: dict[str, dict[str, Any]], engines: dict[str, dict[str, Any]]) -> None:
    """§ 6 : funk et blues (021/G1) : forme du blues (WJazzD annoté) et vamps du funk, avec le moteur mesuré."""
    formes_path = out / "formes_blues.json"
    funk, blues = refs.get("funk"), refs.get("blues_shuffle")
    if not (formes_path.is_file() and funk and blues):
        return
    formes = json.loads(formes_path.read_text(encoding="utf-8"))
    w("## 6. Funk et blues : forme et vamps (021/G1)\n")
    w("### Blues : la référence devient WJazzD « Blues » (annoté)\n")
    w("`wjazzd:blues` : solos dont la composition porte le gabarit natif « Blues » (`composition_info.template`), en 4/4 ; accords **annotés au temps**. "
      "C'est un blues de jazz (bebop, hard bop, trad), pas un shuffle de Chicago : la forme et les accords y sont mesurés, pas le jeu. Il passe devant "
      "LMD (accords **inférés**, 26 pièces) par la règle du palier (accord annoté avant inféré, § 1) ; LMD reste dans le fichier. Constat de mesure : "
      "LMD donne 46 % de temps en septièmes, 18 % de dominantes et 3 % de dominantes secondaires, **WJazzD 90 %, 73 % et 22 %** : un blues est en accords "
      "de septième de dominante (Open Music Theory : « in a standard 12-bar blues, all chords are dominant seventh chords »), les MIDI d'amateurs "
      "les lisent en triades. Les écarts à LMD sur ces trois mesures étaient un défaut de la **mesure**, pas du profil.\n")
    eng = engines.get("gmd_blues_shuffle")
    ref = blues["sources"].get("wjazzd:blues")
    if ref and eng:
        w("| mesure | WJazzD blues | moteur |\n|---|---:|---:|")
        for _, label, path in HEADLINE:
            w(f"| {label} | {fmt(dig(ref, path))} | {fmt(dig(eng['timed'], path))} |")
        w("")
    w(f"Formes de douze mesures ({formes['compositions']} compositions, {formes['choruses']} choruses ; unité = la composition ; "
      f"fiabilité `{formes['reliability']}`) : part des compositions pour chaque trait.\n")
    w("| trait | part |\n|---|---:|")
    for key, text in formes["feature_definitions"].items():
        w(f"| {text} | {fmt(formes['feature_shares'].get(key))} |")
    w("")
    w("Accord le plus joué à chaque mesure (part des compositions ; `a / b` = deux moitiés de mesure) :\n")
    w("| mesure | accords |\n|---|---|")
    for bar, chords in formes["bars"].items():
        w(f"| {bar} | " + ", ".join(f"{k} ({fmt(v)})" for k, v in chords.items()) + " |")
    w("")
    w("Limites : blues de jazz ; WJazzD est une base de solos, un blues joué par seize solistes compte pour une composition ; le mineur y est rare (8 %) "
      "contre 14 à 28 % des chansons étiquetées blues de Chordonomicon (événements, § 2) : la part de blues mineurs de la banque du profil est un arbitrage de métier entre les deux.\n")
    w("### Funk : la part de vamp\n")
    w("Le vamp (≤ 2 accords sur une fenêtre de huit mesures) est une **forme du funk** : il n'est pas retiré, il est pesé. Mesuré par source :\n")
    w("| source | accords | pièces | fenêtres en vamp | pièces au moins à moitié en vamp | changements/mesure |\n|---|---|---:|---:|---:|---:|")
    for k, src in funk["sources"].items():
        if src["role"] == "control" or src["kind"] != "timed":
            continue
        v = src.get("vamp", {})
        w(f"| `{short(k)}` | {'inférés' if src['chords_inferred_share'] else 'annotés'} | {src['pieces']} | {fmt(v.get('window_share'))} | "
          f"{fmt(v.get('pieces_half_or_more'))} | {fmt(dig(src, 'rhythm.changes_per_bar.p50'))} |")
    eng = engines.get("gmd_funk")
    if eng:
        v = eng["timed"].get("vamp", {})
        w(f"| **moteur** | écrits | {eng['seeds']} graines | {fmt(v.get('window_share'))} | {fmt(v.get('pieces_half_or_more'))} | "
          f"{fmt(dig(eng['timed'], 'rhythm.changes_per_bar.p50'))} |")
    w("\nLes sources se contredisent (0,21 à 0,68) : WJazzD FUNK est du jazz-funk (Miles Davis électrique, vamps longs), LMD, PDMX et RWC des MIDI d'amateurs "
      "à accords inférés (le rythme harmonique y est surestimé d'environ 13 % : § 4), Chordonomicon donne des événements sans durée (les répétitions y sont fusionnées : "
      "le vamp s'y voit à peine, 0,10). Un vamp à deux accords peut alterner à la mesure : WJazzD FUNK a 68 % de fenêtres en vamp **et** 1,0 changement d'accord par mesure ; "
      "la part de vamp ne dit donc pas que l'harmonie reste immobile.\n")
    w("### Sources cherchées pour le funk et le blues (021/G1)\n")
    w("| source | verdict |\n|---|---|")
    w("| WJazzD, gabarit « Blues » et `rhythmfeel` FUNK | retenue : accords annotés au temps (ODbL + DbCL) ; blues de jazz et jazz-funk, donc forme et accords, pas le shuffle |")
    w("| Chordonomicon, tags `blues`, `chicago blues`, `texas blues`, `electric blues`, `jazz blues`, `funk` | déjà là (§ 2) : événements sans durée ; les accords répétés y sont fusionnés, le vamp et la durée d'un accord ne s'y lisent pas ; "
      "étiquette = genre de l'**artiste** (la part de sections à ≤ 2 accords distincts est de 14,5 % pour `funk`, 11 % pour soul et rock : l'étiquette ne sépare presque rien) |")
    w("| McGill Billboard 2.0 (CC0, 890 titres, accords au temps) | **écartée** : aucune étiquette de genre ; l'artiste ne dit pas le style d'une chanson et `musicbrainz.org/robots.txt` interdit `/ws` aux robots : pas d'étiquetage par cette voie |")
    w("| Katz, « Harmonic Syntax of the Twelve-Bar Blues Form » (Music Perception 35, 2017 ; 12 mesures du Real Book) | **inaccessible** (HTTP 403 du dépôt de l'université, pas de contournement) ; la forme du blues est lue dans WJazzD et dans la documentation ci-dessous |")
    w("| Open Music Theory, « Blues Harmony » (CC BY-SA 4.0) | règle de métier citée : forme de base I (4) IV (2) I (2) V IV I (2), changement rapide, retournement, blues de seize mesures, blues mineur (i et iv mineurs, ii-V ou bVI-V au lieu de V-IV-I), blues de jazz (ii-V, III-VI-II-V) |")
    w("| forum iReal Pro | interdit aux robots (`robots.txt`), non utilisé |\n")


def render_readme(out: Path) -> str:
    refs = {k: v for k, v in load_dir(out).items() if k != "temoins" and "sources" in v}
    engines = load_dir(out / "moteur")
    witness = json.loads((out / "temoins.json").read_text(encoding="utf-8")) if (out / "temoins.json").is_file() else {}
    bias = json.loads((out / "biais-inference.json").read_text(encoding="utf-8")) if (out / "biais-inference.json").is_file() else None
    base_refs = {k: v for k, v in refs.items() if not k.startswith("afrocuban_")}
    sc = scales(refs)
    meta = next(iter(engines.values()))["engine"] if engines else {}
    L: list[str] = []
    w = L.append
    w("# Harmonie par style et sous-style (021/H1)\n")
    w("Grilles d'accords **relatives à la tonique** : rythme harmonique, accords distincts, vamp, sections, progressions de 2 à 4 accords, qualités, "
      "dominantes secondaires, emprunts, mode, répétition. Mesures : `src/harmonium_lab/styles/harmony_stats.py` (la **même fonction** pour le corpus et le moteur) ; "
      "sources : `harmony_sources.py` ; ce fichier est écrit par `make harmony-measures` (`harmony_report.py readme`).\n")
    w(f"Moteur mesuré : commit `{meta.get('commit', '?')}`, `TUNING_VERSION` {meta.get('tuning_version', '?')}, "
      "16 graines × 48 mesures, **profil sans grille utilisateur**, sous-styles par `--force-variant sous_style=…`, `--record-truth` (`measure.chord_changes`). "
      "Aucune grille d'œuvre n'est versionnée (principe VII) : statistiques, centiles et suites génériques de ≤ 4 accords vues dans ≥ 2 pièces.\n")
    constats = out / "constats.md"
    if constats.is_file():
        w(constats.read_text(encoding="utf-8").rstrip() + "\n")
    w("## 1. Lire les chiffres\n")
    w("- **Source séparée, jamais sommée.** Chaque colonne est une source ; la « référence » est la **médiane** de ses sources directes (à défaut ses proxys) "
      "de fiabilité assez ou juste, de type *temporel* (accords avec durée). Une valeur d'une source à accords **inférés** (MIDI d'amateurs) est biaisée (§ 4).\n"
      "- **Fiabilité** (même esprit que S1) : `assez` ≥ 8 grilles **distinctes**, ≥ 3 interprètes, ≥ 300 mesures ; `juste` ≥ 3 grilles et ≥ 60 mesures ; `peu` en dessous. "
      "On compte les grilles distinctes, pas les pièces : GuitarSet a 180 pièces et 3 grilles. Plafond `juste` pour les accords inférés et les étiquettes d'artiste.\n"
      "- **Rôle** : `reference` (étiquette directe), `proxy` (étiquette voisine : `latin_jazz` de WJazzD pour la bossa, `salsa` pour le son, `blues` pour le blues_shuffle, `jazz` pour le swing), "
      "`control` (la grille ne dépend pas du style).\n"
      "- **Chordonomicon** donne des *événements d'accord* sans durée : ni rythme harmonique ni mesures ; « 16 accords distincts » y veut dire 16 changements consécutifs. "
      "Le moteur y est comparé par sa **vue événements** (un accord par changement).\n"
      "- **Écart** = |moteur − référence| / échelle, échelle = écart type entre les styles de la valeur de référence (plancher 10 % de la valeur typique), plafonné à 4 : "
      "la règle de `engine_distance` (1,0 = aussi loin que deux styles de la banque l'un de l'autre).\n")
    w("### Sources\n")
    w("| source | accords | étiquette de style | licence | rôle |\n|---|---|---|---|---|")
    nature = {"wjazzd": "annotés (au temps)", "pop909": "annotés (au temps)", "guitarset": "annotés (jam)", "filobass": "annotés", "groove2groove": "grille ABC écrite pour la tâche",
              "chordonomicon": "annotés par des amateurs, sans durée"}
    for name in sorted(LABEL):
        role = "témoin" if name in CONTROL_SOURCES else "référence / proxy"
        w(f"| {name} | {nature.get(name, 'inférés des notes (gabarits par demi-mesure)')} | {LABEL[name]} | {LICENSE.get(name, '')} | {role} |")
    w("\nNon retenues : **forum iReal Pro** (`robots.txt` : `Disallow` pour `ClaudeBot`, `anthropic-ai`, `Claude-Web` et signal de contenu `ai-train=no` ; même règle que Full Partituras en L1 : "
      "pas de contournement), **ChoCo** (standards et corpus de pop sans étiquette de style : rien que WJazzD n'apporte déjà), **MidiCaps** (résumé d'accords sans ordre : la légende ne porte pas la grille ; "
      "la source reste ici pour ses MIDI inférés), **JTD** (aucun accord), **Wikifonia** (service fermé : aucune copie libre trouvée), **Chordonomicon** est retenu mais ses chansons sont des grilles d'amateurs (Ultimate Guitar) étiquetées par l'artiste (Spotify) : pas de durée, pas de fiabilité `assez`.\n")
    if witness:
        w("### Témoins : ce que « n'importe quel style » donne\n")
        w("Les grilles de Groove2Groove (`charts/`, 2 400 grilles ; chaque style Band-in-a-Box en reçoit 4 ou 60 **tirées au hasard**, une grille jouée dans ~5 styles) et les trois progressions de GuitarSet (jouées dans les cinq styles) "
          "ne portent **aucune harmonie propre au style**. Elles servent de point de comparaison de la mesure, jamais de cible.\n")
        w("| témoin | grilles | changements/mesure (p50) | accords distincts /16 (p50) | vamp | septièmes | dominantes secondaires | mineur |\n|---|---:|---:|---:|---:|---:|---:|---:|")
        for name, s in witness["sources"].items():
            w(f"| {name} | {s['distinct_grids']} | {fmt(dig(s, 'rhythm.changes_per_bar.p50'))} | {fmt(dig(s, 'distinct_chords.per_16.p50'))} | {fmt(dig(s, 'vamp.window_share'))} | "
              f"{fmt(dig(s, 'qualities.seventh_share'))} | {fmt(dig(s, 'harmony.secondary_dominant_share'))} | {fmt(dig(s, 'mode.minor'))} |")
        w("")
    w("## 2. Moteur et référence, style par style\n")
    w("`réf.` = médiane des sources directes temporelles (n entre parenthèses). Le tableau d'un style donne ensuite la valeur de chaque source.\n")
    summary: list[tuple[str, float | None, str]] = []
    for style, ref in sorted(base_refs.items()):
        key = engine_key(style)
        eng = engines.get(key) if key else None
        w(f"### {style}" + (f" — profil `{key}`" if key else " — pas de profil moteur"))
        tsrc = {k: s for k, s in ref["sources"].items() if s["kind"] == "timed" and s["role"] != "control"}
        esrc = {k: s for k, s in ref["sources"].items() if s["kind"] == "events"}
        w("Sources : " + " ; ".join(f"`{short(k)}` ({s['role']}, {s['reliability']}, {s['pieces']} pièces / {s['distinct_grids']} grilles)" for k, s in ref["sources"].items() if s["role"] != "control") + "\n")
        gaps = gaps_for(ref, eng, sc) if eng else {}
        if eng and tsrc:
            names = list(tsrc)
            w(f"Référence : sources {reference_tier(ref)}.\n")
            w("| mesure | moteur | réf. (n) | écart | " + " | ".join(f"`{short(n)}`" for n in names) + " |")
            w("|---|---:|---:|---:|" + "---:|" * len(names))
            for key_, label, path in HEADLINE:
                rv, n = reference_value(ref, path)
                w(f"| {label} | {fmt(dig(eng['timed'], path))} | {fmt(rv)} ({n}) | {fmt(gaps.get(key_))} | " + " | ".join(fmt(dig(tsrc[k], path)) for k in names) + " |")
            d = harmony_distance(gaps)
            summary.append((style, d, f"{sum(1 for s in tsrc.values() if s['reliability'] in ('assez', 'juste'))} sources temporelles"))
            w(f"\nÉcart d'harmonie moyen : **{fmt(d)}**.\n")
        elif eng:
            summary.append((style, None, "aucune source temporelle"))
        if eng and esrc:
            names = list(esrc)
            w("En événements d'accord (sans durée ; moteur = changements d'accord) :\n")
            w("| mesure | moteur | " + " | ".join(f"`{short(n)}`" for n in names) + " |\n|---|---:|" + "---:|" * len(names))
            for key_, label, path in HEADLINE:
                if key_ in EVENT_METRICS:
                    w(f"| {label} | {fmt(dig(eng['events'], path))} | " + " | ".join(fmt(dig(esrc[k], path)) for k in names) + " |")
            w("")
    for style, ref in sorted(refs.items()):
        key = engine_key(style)
        if style.startswith("afrocuban_") and key in engines and reference_value(ref, HEADLINE[0][2])[0] is not None:
            summary.append((style, harmony_distance(gaps_for(ref, engines[key], sc)), f"référence {reference_tier(ref)}"))
    w("### Synthèse : écart d'harmonie du moteur par style\n")
    w("| style | écart moyen | sources |\n|---|---:|---|")
    for style, d, note in sorted(summary, key=lambda x: (-1 if x[1] is None else -x[1], x[0])):
        w(f"| {style} | {fmt(d)} | {note} |")
    w("")
    w("## 3. Afro-cubain : le moteur donne la même harmonie aux cinq sous-styles\n")
    sub_engines = {k: v for k, v in engines.items() if k.startswith(f"{STYLE_PROFILE['afrocuban']}__")}
    if sub_engines:
        w("| mesure | " + " | ".join(k.split("__")[1] for k in sorted(sub_engines)) + " |\n|---|" + "---:|" * len(sub_engines))
        for _, label, path in HEADLINE:
            w(f"| {label} | " + " | ".join(fmt(dig(sub_engines[k]["timed"], path)) for k in sorted(sub_engines)) + " |")
        w("")
    for sub in ("son", "bolero", "cha_cha", "mambo", "songo", "guajira", "guaracha", "timba"):
        ref = refs.get(f"afrocuban_{sub}")
        if not ref:
            continue
        eng = engines.get(f"{STYLE_PROFILE['afrocuban']}__{sub}") if sub in ("son", "bolero", "cha_cha", "mambo", "songo") else None
        w(f"### afrocuban_{sub}\n")
        srcs = {k: s for k, s in ref["sources"].items() if s["role"] != "control"}
        if not srcs:
            w("Aucune source directe : seules des grilles témoins (indépendantes du style).\n")
            continue
        t = {k: s for k, s in srcs.items() if s["kind"] == "timed"}
        e = {k: s for k, s in srcs.items() if s["kind"] == "events"}
        if t:
            w("| mesure | moteur | " + " | ".join(f"`{short(n)}`" for n in t) + " |\n|---|---:|" + "---:|" * len(t))
            w("| fiabilité | | " + " | ".join(f"{s['reliability']} ({s['pieces']} p.)" for s in t.values()) + " |")
            for _, label, path in HEADLINE:
                w(f"| {label} | {fmt(dig(eng['timed'], path)) if eng else '—'} | " + " | ".join(fmt(dig(s, path)) for s in t.values()) + " |")
            w("")
        if e:
            w("Événements d'accord (sans durée) :\n")
            w("| mesure | moteur | " + " | ".join(f"`{short(n)}`" for n in e) + " |\n|---|---:|" + "---:|" * len(e))
            w("| fiabilité | | " + " | ".join(f"{s['reliability']} ({s['pieces']} p.)" for s in e.values()) + " |")
            for key_, label, path in HEADLINE:
                if key_ in EVENT_METRICS:
                    w(f"| {label} | {fmt(dig(eng['events'], path)) if eng else '—'} | " + " | ".join(fmt(dig(s, path)) for s in e.values()) + " |")
            w("")
        w("Suites les plus fréquentes (degrés relatifs à la tonique ; `m` mineur, `7` dominante, `ø` demi-diminué, `°` diminué ; fréquence = part moyenne par pièce) :\n")
        w("| source | 2 accords | 3 accords | 4 accords |\n|---|---|---|---|")
        for k, s in srcs.items():
            if s["pieces"] < 6:
                continue
            cells = [", ".join(f"{r['chords']} ({fmt(r['frequency'])})" for r in s["progressions"][n][:4]) for n in "234"]
            w(f"| `{short(k)}` | " + " | ".join(cells) + " |")
        w("")
    if bias:
        w("## 4. Ce que l'inférence des accords change (biais de mesure)\n")
        w(f"Sur {bias['pieces']} pièces de Groove2Groove, la grille ABC est la vérité ; les mêmes pièces mesurées avec les accords **inférés** de leurs notes (la chaîne des MIDI d'amateurs) donnent :\n")
        w("| mesure | grille exacte | accords inférés |\n|---|---:|---:|")
        for k, v in bias["medians"].items():
            w(f"| {k} | {fmt(v['exact'])} | {fmt(v['inferred'])} |")
        w("\nLes sources à accords inférés surestiment les changements d'accord et sous-estiment les dominantes et la tonique : leurs valeurs sont des ordres de grandeur, jamais une cible exacte. "
          "Les JSON de la banque ne sont pas corrigés du biais (aucune correction n'est inventée) ; il est publié ici et dans `biais-inference.json`.\n")
    proposals = out / "propositions.json"
    if proposals.is_file():
        render_proposals(w, json.loads(proposals.read_text(encoding="utf-8")), refs)
    render_g1(w, out, refs, engines)
    return "\n".join(L).rstrip() + "\n"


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
    e.add_argument("--only", action="append", help="clé de profil à mesurer seulement (ex. gmd_funk), répétable")
    e.add_argument("--variant", action="append", help="mesure en plus une variante imposée `profil:groupe=nom` (ex. gmd_funk:grille=vamp), répétable")
    b = sub.add_parser("bias")
    b.add_argument("--out", type=Path, default=OUT)
    b.add_argument("--pieces", type=int, default=80)
    m = sub.add_parser("readme")
    m.add_argument("--out", type=Path, default=OUT)
    args = ap.parse_args(argv)
    if args.cmd == "bias":
        res = measure_inference_bias(args.out, args.pieces)
        print(f"H1: biais de l'inférence sur {res['pieces']} pièces : {res['medians']}")
    elif args.cmd == "readme":
        (args.out / "README.md").write_text(render_readme(args.out), encoding="utf-8")
        print(f"H1: {args.out / 'README.md'}")
    elif args.cmd == "reference":
        res = build_reference(args.cache, args.out)
        print(f"H1: {len(res)} styles écrits dans {args.out}")
    elif args.cmd == "engine":
        res = measure_engine(args.engine_dir, args.engine_bin, args.out, args.seeds, args.bars, args.work_dir, args.jobs, args.only, args.variant)
        print(f"H1: {len(res)} profils/sous-styles du moteur mesurés")
    return 0


if __name__ == "__main__":
    sys.exit(main())
