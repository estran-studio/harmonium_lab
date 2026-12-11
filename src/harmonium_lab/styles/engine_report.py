"""021/L3 : distance du généré à la banque de référence, style par style (`make styles-distance`).

    python -m harmonium_lab.styles.engine_report --refs references/styles --engine-dir ../harmonium \\
        --engine-bin ../harmonium/target/release/harmonium-cli --out references/styles-distance

Pour chaque `<refs>/*.json` qui porte un champ `profile` (les 13 styles d'E1 aujourd'hui ; tout fichier
ajouté ensuite à la banque est repris), le script :

1. rend `--seeds` graines × `--bars` mesures du profil par le CLI du moteur, hors ligne et sans audio
   (`--record-midi`, `--record-truth`), sous la grille par défaut du profil puis sous la grille
   utilisateur de training (`usergrid.py`, 8 mesures) ;
2. mesure ces graines avec les accumulateurs S1 (`engine_compare`) et, sous la grille par défaut seulement (sous une grille utilisateur la grille est
   celle de l'utilisateur), l'harmonie (`harmony_stats`, couche « harmonie » : les JSON de `<refs>/harmonie/` sont versés dans les sources de la référence) ;
3. compare, couche par couche, à chaque source admise de la référence (`engine_distance`) ;
4. écrit `<out>/<profil>.json` (un fichier par profil ; `<profil>__<style>.json` si plusieurs références
   de base visent le même profil) et `<out>/README.md` (synthèse, tableaux, écarts, champs du profil).

Sous-styles (plan 021) : une référence qui porte `engine_variants = {"groupe": "nom"}` (ou, à défaut, un `sub_style`
que `SUB_STYLE_GROUPS` associe à un groupe de session du moteur) n'est comparée qu'à des graines rendues avec
`harmonium-cli --export --force-variant groupe=nom` et n'entre pas dans la comparaison du profil sans variante.
Un `sub_style` sans variante moteur est ignoré par la distance et listé dans le rapport. Les sous-styles donnent aussi
une matrice « sous-style généré × référence de sous-style » (`<out>/sous_styles.json`). Un binaire qui refuse
`--force-variant` fait échouer ses sous-styles (message dans le rapport, code de sortie 3) sans arrêter les autres.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import subprocess
import sys
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from typing import Any

from .. import usergrid
from ..backing import chords as backing_chords
from . import engine_compare as ec
from . import engine_distance as ed
from . import engine_fields, harmony_stats, measure

GRIDS = ("default", "user")
GRID_LABELS = {"default": "grille par défaut du profil", "user": "grille utilisateur de training (8 mesures)"}
TOP_GAPS = 5
MAX_PER_FAMILY = 2
LAYER_ORDER = ed.LAYERS
LAG_NUMBERS = (1, 2, 4, 8)

# Groupe de session du moteur qui expose les sous-styles d'un profil, pour les références qui ne portent pas
# `engine_variants` (les mesures de la banque ne sont pas modifiées). Nom de la variante = `sub_style` de la référence.
SUB_STYLE_GROUPS = {"gmd_afrocuban": ("sous_style", ("son", "cha_cha", "bolero", "mambo", "songo"))}
BASELINE_SUB_STYLE = "son"          # critère 021 : chaque sous-style généré plus proche de sa référence que de celle-ci
DEFAULT_ROW = "défaut (sans variante)"
Variants = tuple[tuple[str, str], ...]


def bin_label(metric_key: str, index: int) -> str:
    """Nom de la case d'un vecteur : retard (répétition), sinon pas de la grille."""
    return f"retard {LAG_NUMBERS[index]}" if "repetition" in metric_key else f"pas {index}"


# ── Entrées ────────────────────────────────────────────────────────────────────────────────────

def attach_harmony(ref: dict[str, Any], harmony: dict[str, Any]) -> None:
    """Verse dans `ref["sources"][source]["harmony"]` le résumé d'harmonie des sources de référence de `harmonie/<style>.json`
    (palier choisi par `harmony_stats.reference_keys` : accords annotés avant inférés, direct avant proxy ; jamais un témoin ni une source sans
    durée d'accord). Une source absente de la banque S1 est créée avec sa seule couche « harmonie » (sa fiabilité et son proxy viennent d'elle)."""
    keys, _ = harmony_stats.reference_keys(harmony)
    for key in keys:
        h = harmony["sources"][key]
        src = ref["sources"].setdefault(key, {"source": h["source"], "proxy": h["group"] if h["role"] == "proxy" else None, "license": h.get("license")})
        src["harmony"] = h


def load_refs(refs_dir: Path) -> dict[str, dict[str, Any]]:
    """Références de la banque : `{nom de fichier sans .json: json}` pour chaque fichier qui nomme un profil et des sources ;
    la couche « harmonie » vient de `<refs_dir>/harmonie/<même nom>.json` quand il existe (021/H1)."""
    refs = {}
    for path in sorted(refs_dir.glob("*.json")):
        data = json.loads(path.read_text(encoding="utf-8"))
        if isinstance(data, dict) and "profile" in data and "sources" in data:
            data.setdefault("style", path.stem)
            harmony = refs_dir / "harmonie" / path.name
            if harmony.is_file():
                attach_harmony(data, json.loads(harmony.read_text(encoding="utf-8")))
            refs[path.stem] = data
    if not refs:
        raise SystemExit(f"aucune référence (JSON avec `profile` et `sources`) dans {refs_dir}")
    return refs


def engine_variants(ref: dict[str, Any]) -> Variants | None:
    """Variantes à imposer au moteur pour cette référence (`None` : référence du profil sans variante)."""
    declared = ref.get("engine_variants")
    if declared:
        return tuple(sorted((str(g), str(n)) for g, n in declared.items()))
    group = SUB_STYLE_GROUPS.get(ref["profile"])
    if group and ref.get("sub_style") in group[1]:
        return ((group[0], ref["sub_style"]),)
    return None


def variant_name(variants: Variants) -> str:
    return "+".join(n for _, n in variants)


def split_refs(refs: dict[str, dict[str, Any]]) -> tuple[dict[str, dict[str, Any]], dict[str, tuple[dict[str, Any], Variants]], list[dict[str, str]]]:
    """(références de profil, références de sous-style avec leurs variantes, sous-styles sans variante moteur)."""
    base: dict[str, dict[str, Any]] = {}
    subs: dict[str, tuple[dict[str, Any], Variants]] = {}
    ignored: list[dict[str, str]] = []
    for stem, ref in refs.items():
        variants = engine_variants(ref)
        if variants:
            subs[stem] = (ref, variants)
        elif ref.get("sub_style"):
            ignored.append({"style": stem, "sub_style": ref["sub_style"], "profile": ref["profile"]})
        else:
            base[stem] = ref
    return base, subs, ignored


def wanted_styles(base: dict[str, dict[str, Any]], subs: dict[str, tuple[dict[str, Any], Variants]],
                  base_all: dict[str, dict[str, Any]]) -> dict[tuple[str, Variants], str]:
    """`(profil, variantes)` → nom de style passé aux accumulateurs, pour chaque jeu de graines à rendre."""
    wanted: dict[tuple[str, Variants], str] = {}
    for style, ref in base.items():
        wanted.setdefault((ref["profile"], ()), style)
    for stem, (ref, variants) in subs.items():
        wanted.setdefault((ref["profile"], variants), stem)
        wanted.setdefault((ref["profile"], ()), next((s for s, r in base_all.items() if r["profile"] == ref["profile"]), stem))
    return wanted


def engine_meta(engine_dir: Path, engine_bin: Path) -> dict[str, Any]:
    def git(*args: str) -> str:
        proc = subprocess.run(["git", "-C", str(engine_dir), *args], capture_output=True, text=True)
        return proc.stdout.strip() if proc.returncode == 0 else ""
    tuning = None
    path = engine_dir / "harmonium_core" / "src" / "tuning.rs"
    if path.is_file():
        m = re.search(r"pub const TUNING_VERSION: u32 = (\d+);", path.read_text(encoding="utf-8"))
        tuning = int(m.group(1)) if m else None
    return {"commit": git("rev-parse", "--short", "HEAD"), "working_tree_dirty": bool(git("status", "--porcelain", "--untracked-files=no")),
            "tuning_version": tuning, "binary": str(engine_bin)}


# ── Rendu et mesure d'un (profil, grille) ───────────────────────────────────────────────────────

def render_key(engine_bin: Path, profile_dir: Path, grid: str, variants: Variants = ()) -> str:
    """Empreinte de ce qui change un MIDI rendu : binaire, fichiers du profil, grille, variantes. Ni le nombre de graines ni
    le code de mesure n'y entrent : rendre plus de graines (ou mesurer autrement) réutilise les graines déjà rendues."""
    h = hashlib.sha1()
    h.update(engine_bin.read_bytes())
    for path in sorted(p for p in profile_dir.rglob("*") if p.is_file()):
        h.update(str(path.relative_to(profile_dir)).encode())
        h.update(path.read_bytes())
    h.update(f"{grid}:{variants!r}".encode())
    return h.hexdigest()[:16]


def cache_key(engine_bin: Path, profile_dir: Path, grid: str, seeds: int, bars: int, variants: Variants = ()) -> str:
    """Empreinte de tout ce qui change la mesure : rendu, nombre de graines et de mesures, mesures S1 et leur adaptation."""
    h = hashlib.sha1(render_key(engine_bin, profile_dir, grid, variants).encode())
    for module in (ec, usergrid, measure, backing_chords, harmony_stats):
        h.update(Path(module.__file__).read_bytes())
    h.update(f"{seeds}:{bars}".encode())
    return h.hexdigest()[:16]


# ── Un air complet ─────────────────────────────────────────────────────────────────────────────

AIR_PROBE_BARS = (64, 256, 1024)   # mesures demandées à l'export de sondage (la vérité terrain en publie davantage, jamais moins)


def air_from_truth(truth: dict[str, Any]) -> int | None:
    """Longueur d'un air en mesures, lue sur la vérité terrain : la mesure où `position.tune_index` change pour la première
    fois ouvre l'air suivant (`None` : l'export s'arrête avant la fin du premier air). L'export MIDI s'arrête à la fin du
    premier air, quel que soit `--bars` : demander plus de mesures que l'air ne rend rien de plus, que des mesures vides."""
    measures = truth["measures"]
    first = measures[0]
    tune = first["measure"]["position"]["tune_index"]
    for entry in measures:
        if entry["measure"]["position"]["tune_index"] != tune:
            return entry["bar"] - first["bar"]
    return None


def air_bars(profile: str, grid: str, profile_dir: Path, engine_bin: Path, engine_dir: Path, work: Path) -> int:
    """Mesures d'un air complet du profil sous cette grille, mesurées sur la vérité terrain de la graine 1 (sans variante :
    un sous-style ne change ni la forme ni le nombre de chorus). Le profil de la grille utilisateur compte ses propres
    mesures (une partie de 8 mesures × les chorus de `arrangement.toml`). Résultat gardé dans `<travail>/air/`.
    À appeler hors des processus parallèles (les sondages de deux appels simultanés se réécriraient)."""
    if grid == "user":
        dst = work / "usergrid" / f"{profile}_air"
        usergrid.make_profile(profile_dir, dst)
        profile_dir = dst
    key = render_key(engine_bin, profile_dir, grid)
    cached = work / "air" / f"{profile}_{grid}_{key}.json"
    if cached.is_file():
        return int(json.loads(cached.read_text(encoding="utf-8"))["bars"])
    for probe in AIR_PROBE_BARS:
        run = ec.run_engine(engine_bin, engine_dir, profile_dir, 1, probe, work / "air-probe" / key, f"{profile}_{grid}")
        bars = air_from_truth(json.loads(run.truth.read_text(encoding="utf-8")))
        if bars:
            cached.parent.mkdir(parents=True, exist_ok=True)
            cached.write_text(json.dumps({"bars": bars}), encoding="utf-8")
            return bars
    raise RuntimeError(f"{profile} ({grid}) : aucune fin d'air dans les {AIR_PROBE_BARS[-1]} premières mesures de la vérité terrain")


def bars_arg(text: str) -> int | str:
    return text if text == "air" else int(text)


def resolve_bars(requested: int | str, profile: str, grid: str, profile_dir: Path, engine_bin: Path, engine_dir: Path, work: Path) -> int:
    """`--bars` : un nombre de mesures, ou `air` (longueur d'un air complet du profil sous cette grille, `air_bars`)."""
    return requested if isinstance(requested, int) else air_bars(profile, grid, profile_dir, engine_bin, engine_dir, work)


def render_runs(profile: str, variants: Variants, grid: str, profile_dir: Path, engine_bin: Path, engine_dir: Path, seeds: int,
                bars: int, work: Path) -> list[ec.Run]:
    """Graines 1 à `seeds` du profil (variantes imposées, grille donnée), rendues ou lues du cache. Erreur d'export : `RuntimeError`."""
    tag = f"{profile}{'__' + variant_name(variants) if variants else ''}_{grid}"
    if grid == "user":
        dst = work / "usergrid" / tag   # un dossier par tâche : des tâches parallèles du même profil ne se réécrivent pas
        usergrid.make_profile(profile_dir, dst)
        profile_dir = dst
    key = render_key(engine_bin, profile_dir, grid, variants)
    return [ec.run_engine(engine_bin, engine_dir, profile_dir, seed, bars, work / "runs" / key, tag, variants=variants)
            for seed in range(1, seeds + 1)]


def measure_job(args: tuple) -> tuple[str, Variants, str, dict[str, Any]]:
    """Processus fils : rend et mesure un profil (avec ses variantes imposées) sous une grille ; renvoie résumé,
    compteurs, tempos, infos. Résultat en cache (`<travail>/measured/`) tant que binaire, profil, variantes
    et code de mesure sont inchangés ; les MIDI sont rangés par l'empreinte du rendu (un binaire recompilé ne réutilise
    jamais d'ancien MIDI). Un export refusé avec des variantes imposées renvoie `{"error": message}` ; sans variante,
    l'erreur remonte."""
    profile, variants, grid, profile_dir, style, engine_bin, engine_dir, seeds, bars, work = args
    engine_bin, engine_dir, work, profile_dir = Path(engine_bin), Path(engine_dir), Path(work), Path(profile_dir)
    tag = f"{profile}{'__' + variant_name(variants) if variants else ''}_{grid}"
    used_dir = work / "usergrid" / tag if grid == "user" else profile_dir
    if grid == "user":
        usergrid.make_profile(profile_dir, used_dir)
    key = cache_key(engine_bin, used_dir, grid, seeds, bars, variants)
    cached = work / "measured" / f"{tag}_{key}.json"
    if cached.is_file():
        return profile, variants, grid, json.loads(cached.read_text(encoding="utf-8"))
    try:
        runs = render_runs(profile, variants, grid, profile_dir, engine_bin, engine_dir, seeds, bars, work)
    except RuntimeError as exc:
        if not variants:
            raise
        return profile, variants, grid, {"error": str(exc)}
    measured = ec.measure_runs(runs, style, harmony=grid == "default")
    extra = measured.extra()
    extra["counters"] = {k: dict(v) for k, v in extra["counters"].items()}
    result = {"summary": measured.summary(), "extra": extra, "infos": measured.infos}
    cached.parent.mkdir(parents=True, exist_ok=True)
    cached.write_text(json.dumps(result), encoding="utf-8")
    return profile, variants, grid, result


def unparsed_chords(infos: list[dict[str, Any]]) -> dict[str, Any]:
    """Accords du moteur que `from_engine` n'a pas su lire (par qualité) : doit rester nul, voir `check_chords_parsed`."""
    qualities: dict[str, int] = defaultdict(int)
    for i in infos:
        for q, n in i.get("chords_unparsed_qualities", {}).items():
            qualities[q] += n
    return {"count": sum(i.get("chords_unparsed", 0) for i in infos), "qualities": dict(sorted(qualities.items()))}


def check_chords_parsed(measured: dict[tuple[str, Variants, str], Any]) -> None:
    """Échec si un accord publié par le moteur n'a pas été lu : les degrés seraient jugés contre le mauvais accord."""
    bad = {(p, g): unparsed_chords(m["infos"]) for (p, _, g), m in measured.items() if unparsed_chords(m["infos"])["count"]}
    if bad:
        lines = [f"  {p} ({g}) : {u['count']} accords, qualités {', '.join(u['qualities']) or '?'}" for (p, g), u in sorted(bad.items())]
        raise SystemExit("accords du moteur non analysés par backing/chords.py::from_engine (rapport non écrit) :\n" + "\n".join(lines))


def unmapped_report(infos: list[dict[str, Any]]) -> dict[str, Any]:
    pitches: dict[int, int] = defaultdict(int)
    hits = unmapped = 0
    for i in infos:
        hits += i["drum_hits"]
        unmapped += i["unmapped_hits"]
        for p, n in i["unmapped_pitches"].items():
            pitches[int(p)] += n
    return {"drum_hits": hits, "unmapped_hits": unmapped,
            "unmapped_share": round(unmapped / hits, 4) if hits else None,
            "unmapped_pitches": {str(p): n for p, n in sorted(pitches.items(), key=lambda kv: -kv[1])}}


# ── Écarts ─────────────────────────────────────────────────────────────────────────────────────

def pick_top_gaps(results: dict[str, ed.MetricResult]) -> list[ed.MetricResult]:
    """Les écarts les plus grands, au plus `MAX_PER_FAMILY` par (couche, famille) pour ne pas répéter un même défaut."""
    ranked = sorted((r for r in results.values() if r.mean_gap() is not None), key=lambda r: -r.mean_raw_gap())
    chosen: list[ed.MetricResult] = []
    taken: dict[tuple[str, str], int] = defaultdict(int)
    for r in ranked:
        k = (r.metric.layer, r.metric.family)
        if taken[k] >= MAX_PER_FAMILY:
            continue
        taken[k] += 1
        chosen.append(r)
        if len(chosen) == TOP_GAPS:
            break
    return chosen


def jsonable(x: Any) -> Any:
    if isinstance(x, tuple):
        return [jsonable(v) for v in x]
    if isinstance(x, list):
        return [jsonable(v) for v in x]
    if isinstance(x, dict):
        return {str(k): jsonable(v) for k, v in x.items()}
    if isinstance(x, float):
        return round(x, 4)
    return x


def metric_rows(results: dict[str, ed.MetricResult], scales: dict[str, Any]) -> list[dict[str, Any]]:
    rows = []
    for key, res in results.items():
        if not res.per_source:
            continue
        m = res.metric
        rows.append({
            "key": key, "layer": m.layer, "family": m.family, "label": m.label, "kind": m.kind, "unit": m.unit,
            "generated": jsonable(res.generated),
            "scale": scales[key]["scale"], "scale_basis": scales[key]["basis"],
            "mean_gap": None if res.mean_gap() is None else round(res.mean_gap(), 4),
            "mean_gap_uncapped": None if res.mean_raw_gap() is None else round(res.mean_raw_gap(), 4),
            "note": res.note,
            "sources": {sid: {"value": jsonable(v["value"]), "distance": None if v["distance"] is None else round(v["distance"], 4),
                              "gap": None if v["gap"] is None else round(v["gap"], 4),
                              "gap_uncapped": None if v.get("gap_raw") is None else round(v["gap_raw"], 4)}
                        for sid, v in res.per_source.items()},
        })
    return rows


def gap_detail(res: ed.MetricResult) -> dict[str, Any]:
    """Chiffres lisibles d'un écart : valeur générée, cible de la source la plus proche, autres sources."""
    m = res.metric
    scored = {sid: v for sid, v in res.per_source.items() if v["gap"] is not None}
    nearest = min(scored, key=lambda s: scored[s]["gap_raw"])
    v = scored[nearest]
    detail: dict[str, Any] = {"metric": m.key, "label": m.label, "layer": m.layer, "family": m.family, "unit": m.unit,
                              "mean_gap": round(res.mean_raw_gap(), 3), "nearest_source": nearest,
                              "gap_vs_nearest": round(v["gap_raw"], 3)}
    if m.kind in ("scalar", "share"):
        detail["generated"] = round(float(v["generated"]), 4)
        detail["target"] = round(float(v["value"]), 4)
        detail["targets_by_source"] = {s: round(float(x["value"]), 4) for s, x in scored.items()}
    elif m.kind == "vec":
        (_, gen), (label, ref) = v["generated"], v["value"]
        order = sorted(range(len(gen)), key=lambda i: -abs(gen[i] - ref[i]))[:3]
        detail["bins"] = [{"index": bin_label(m.key, i), "generated": round(gen[i], 3), "target": round(ref[i], 3)} for i in order]
        detail["grid"] = label
        detail["distance"] = round(v["distance"], 4)
    else:
        gen, ref = v["generated"], v["value"]
        keys = sorted(set(gen) | set(ref), key=lambda k: -abs(gen.get(k, 0) - ref.get(k, 0)))[:3]
        detail["bins"] = [{"index": f"classe {k}", "generated": round(gen.get(k, 0.0), 3), "target": round(ref.get(k, 0.0), 3)} for k in keys]
        detail["distance"] = round(v["distance"], 4)
    return detail


def analyse(ref: dict[str, Any], measured: dict[str, Any], scales: dict[str, Any], profile_dir: Path) -> dict[str, Any]:
    cmp = ed.compare_style(ref, measured["summary"], measured["extra"], scales, ed.pair_value)
    loaded = engine_fields.load_profile(profile_dir)
    top = []
    for res in pick_top_gaps(cmp["results"]):
        d = gap_detail(res)
        d["profile_fields"] = engine_fields.fields_for(res.metric.key, loaded)
        top.append(d)
    layers = cmp["layers"]
    values = [layers[l]["distance"] for l in LAYER_ORDER if layers[l]["distance"] is not None]
    return {
        "distance": sum(values) / len(values) if values else None,
        "layers": {l: {"distance": None if layers[l]["distance"] is None else round(layers[l]["distance"], 4),
                       "proxy_only": layers[l]["proxy_only"], "sources": layers[l]["sources"],
                       "per_source": {s: {"distance": round(v["distance"], 4), "metrics": v["metrics"],
                                          "families": {k: round(x, 4) for k, x in v["families"].items()}}
                                      for s, v in layers[l]["per_source"].items()}}
                   for l in LAYER_ORDER},
        "top_gaps": top,
        "metrics": metric_rows(cmp["results"], scales),
        "generated_summary": jsonable(measured["summary"]),
        "seeds": [{"bpm": round(i["bpm"], 2), "feel": i["feel"]} for i in measured["infos"]],
        "percussion_not_measured": unmapped_report(measured["infos"]),
        "chords_unparsed": unparsed_chords(measured["infos"]),
    }


# ── Rapport ────────────────────────────────────────────────────────────────────────────────────

def fr(x: float | None, digits: int | None = None) -> str:
    if x is None:
        return "—"
    if digits is None:
        digits = 0 if abs(x) >= 100 else 1 if abs(x) >= 10 else 2
    return f"{x:.{digits}f}".replace(".", ",")


def cell(row: dict[str, Any], sid: str) -> str:
    v = row["sources"].get(sid)
    if v is None:
        return "—"
    if row["kind"] in ("scalar", "share"):
        return fr(v["value"])
    return f"d {fr(v['distance'])}" if v["distance"] is not None else "grille ≠"


def gen_cell(row: dict[str, Any]) -> str:
    g = row["generated"]
    if row["kind"] in ("scalar", "share"):
        return fr(g)
    return "distribution" if row["kind"] == "dist" else "vecteur"


def detail_text(d: dict[str, Any]) -> str:
    unit = f" {d['unit']}" if d["unit"] and d["unit"] != "part" else ""
    if "target" in d:
        others = ", ".join(f"{s} {fr(t)}" for s, t in d["targets_by_source"].items())
        return (f"généré {fr(d['generated'])}{unit}, cible {fr(d['target'])}{unit} ({d['nearest_source']}) ; "
                f"valeur par source : {others}")
    bins = "; ".join(f"{b['index']} : généré {fr(b['generated'])} pour cible {fr(b['target'])}" for b in d["bins"])
    return f"écart moyen {fr(d['distance'])} vs {d['nearest_source']} ; plus grands écarts : {bins}"


def bars_text(meta: dict[str, Any]) -> str:
    if meta["bars"] != "air":
        return f"{meta['bars']} mesures"
    by_grid = meta["bars_by_grid"]
    return "un air complet (" + ", ".join(f"{k} : {n} mesures" for k, n in sorted(by_grid.items())) + ")"


def render_readme(styles: dict[str, dict[str, Any]], meta: dict[str, Any], sub: dict[str, Any] | None = None) -> str:
    out: list[str] = []
    w = out.append
    w("# Distance du généré à la banque de référence (021, L3)\n")
    w(f"Moteur `{meta['engine']['commit']}` (`TUNING_VERSION` {meta['engine']['tuning_version']}), "
      f"{meta['seeds']} graines × {bars_text(meta)} par profil, hors ligne et sans audio ; banque : `{meta['refs']}` "
      f"({', '.join(sorted({r['version'] for r in meta['ref_versions'].values()}))}). "
      "Lecture, constats et recommandations : [`LECTURE.md`](LECTURE.md).\n")
    if meta.get("note"):
        w(meta["note"] + "\n")
    w("## Reproduire\n")
    w("```sh\nmake styles-distance ENGINE_DIR=../harmonium ENGINE_BIN=../harmonium/target/release/harmonium-cli\n"
      "# banque agrandie : STYLES_REFS=references/styles-plus  (tout JSON avec `profile` et `sources` est repris)\n"
      "# sous-styles : un moteur dont le CLI connaît `--force-variant` (ENGINE_DIR=<worktree du moteur>, ENGINE_BIN=<son harmonium-cli>)\n```\n")
    w("Rien n'est écrit hors de `target/styles_distance/` (MIDI et vérités terrain, gitignorés) et de ce dossier. "
      "Le code est dans `src/harmonium_lab/styles/engine_{compare,distance,fields,report}.py` : les graines passent par "
      "**les mêmes accumulateurs S1** (`BassAcc`, `CompAcc`, `DrumAcc`, `SyncAcc`, détection de feel et grille par pièce) "
      "que les corpus, donc les chiffres sont comparables terme à terme.\n")
    w("## Méthode\n")
    w("- **Écart** d'une métrique à une source = |généré − référence| / échelle, plafonné à 4. L'échelle vient de la banque : "
      "écart type, entre styles, de la valeur de chaque style (grandeurs scalaires, plancher 10 % de la valeur typique) ; distance médiane entre styles pris deux à "
      "deux (distributions, vecteurs). **1,0 = aussi loin que deux styles différents de la banque l'un de l'autre.** "
      "Distribution : variation totale ; vecteur (probabilités par pas, répétition 1/2/4/8) : écart absolu moyen, comparable seulement "
      "à grille égale (sinon `grille ≠`). Parts de couverture (motifs, empilements) : échelle fixe 0,25.")
    w("- **Couche** = moyenne de ses familles (rythme, degrés, registre, durée, vélocité, répétition…), chaque famille = moyenne de ses "
      "métriques. **Distance d'une couche à un style** = moyenne, sur les sources admises, de la distance à chaque source : les sources "
      "ne sont jamais sommées dans une même statistique, chaque colonne des tableaux est une source.")
    w("- **Sources admises** pour une couche : directes (pas de proxy) de fiabilité `assez` ou `juste` ; à défaut, les proxys "
      "(`proxy_only` dans le JSON). Micro-timing d'une source séquencée et mise en place d'une source non informative : écartés.")
    w("- **Mise en place, tempo, swing** : tempo (médiane, et part des graines dans la plage p10–p90 de la source), position de la "
      "croche retardée, part de pièces en grille ternaire (même détection que les corpus), écart à la grille par couche et par rôle "
      "de batterie, basse − grosse caisse, comping − caisse claire.")
    w("- **Percussion non mesurée** : les hauteurs sans rôle dans le GMD (shaker, triangle, agogô, tambourin, güiro…) ne sont pas "
      "comparables à une référence ; leur part est donnée par style (`percussion_not_measured` du JSON, colonne « perc. hors rôles »).")
    w("- Limites de la banque héritées de S1 (`references/styles/README.md`) : LMD, RWC et Dubroom sont des MIDI séquencés ou amateurs "
      "(mise en place écartée), WJazzD n'a ni attaques ni durées (basse : hauteurs seulement), les degrés de LMD/Dubroom sont calculés "
      "sur un accord inféré (circulaire).\n")

    # Synthèse
    w("## Synthèse globale\n")
    w("Distance moyenne des couches mesurées (basse, comping, batterie, mise en place, harmonie), grille par défaut ; du plus éloigné au plus proche. "
      "« 1,0 » = l'écart typique entre deux styles de la banque.\n")
    ranked = sorted(styles.items(), key=lambda kv: -(kv[1]["grids"]["default"]["distance"] or 0))
    w("| rang | style | profil | " + " | ".join(ed.LAYER_LABELS[l] for l in LAYER_ORDER)
      + " | **moyenne** (couches mesurées) | grille utilisateur | perc. hors rôles | plus grand écart (grille par défaut) |")
    w("|---" * (7 + len(LAYER_ORDER)) + "|")
    for rank, (style, data) in enumerate(ranked, 1):
        g = data["grids"]["default"]
        u = data["grids"]["user"]
        top = g["top_gaps"][0] if g["top_gaps"] else None
        w(f"| {rank} | `{style}` | `{data['profile']}` | " + " | ".join(
            fr(g["layers"][l]["distance"]) + ("*" if g["layers"][l]["proxy_only"] else "") for l in LAYER_ORDER)
          + f" | **{fr(g['distance'])}**" + ("" if sum(g['layers'][l]['distance'] is not None for l in LAYER_ORDER) == len(LAYER_ORDER)
                                              else f" ({sum(g['layers'][l]['distance'] is not None for l in LAYER_ORDER)}/{len(LAYER_ORDER)})")
          + f" | {fr(u['distance'])} | {fr(100 * (g['percussion_not_measured']['unmapped_share'] or 0), 0)} % | "
          + (f"{ed.LAYER_LABELS[top['layer']]} : {top['label']}" if top else "—") + " |")
    w("\n`*` : couche sans source directe admise, mesurée contre un proxy.\n")
    layer_means = {l: [d["grids"]["default"]["layers"][l]["distance"] for d in styles.values()
                       if d["grids"]["default"]["layers"][l]["distance"] is not None] for l in LAYER_ORDER}
    w("Distance moyenne par couche sur les styles : " + " ; ".join(
        f"{ed.LAYER_LABELS[l]} {fr(sum(v) / len(v))}" for l, v in layer_means.items() if v) + ".\n")
    if sub is not None and (sub["profiles"] or sub["ignored"] or sub["failures"]):
        render_sub_styles(w, sub)

    for style, data in sorted(styles.items(), key=lambda kv: -(kv[1]["grids"]["default"]["distance"] or 0)):
        render_style(w, style, data)
    for style, data in sub["styles"].items() if sub is not None else ():
        render_style(w, style, data)
    return "\n".join(out) + "\n"


def render_style(w: Any, style: str, data: dict[str, Any]) -> None:
    g = data["grids"]["default"]
    u = data["grids"]["user"]
    forced = data.get("engine_variants")
    w(f"\n## `{style}` — profil `{data['profile']}`" + (f", variante imposée {', '.join(f'`{g}={n}`' for g, n in forced.items())}" if forced else "") + "\n")
    w(f"Distance moyenne **{fr(g['distance'])}** (grille par défaut), {fr(u['distance'])} (grille utilisateur). "
      f"Tempos générés {fr(min(s['bpm'] for s in g['seeds']), 0)}–{fr(max(s['bpm'] for s in g['seeds']), 0)} BPM, "
      f"{sum(1 for s in g['seeds'] if s['feel'] == 'ternary')} graines sur {len(g['seeds'])} détectées ternaires. "
      f"Percussion hors rôles GMD : {fr(100 * (g['percussion_not_measured']['unmapped_share'] or 0), 0)} % des coups"
      + (f" (hauteurs {', '.join(g['percussion_not_measured']['unmapped_pitches'])})" if g["percussion_not_measured"]["unmapped_pitches"] else "")
      + f". Accords du moteur non analysés : {g['chords_unparsed']['count']}.\n")
    w("### Distance par couche et par source\n")
    sources = sorted({s for l in LAYER_ORDER for s in g["layers"][l]["sources"]})
    w("| couche | " + " | ".join(f"`{s}`" for s in sources) + " | couche | grille utilisateur |")
    w("|---|" + "---|" * (len(sources) + 2))
    for l in LAYER_ORDER:
        lay = g["layers"][l]
        w(f"| {ed.LAYER_LABELS[l]} | " + " | ".join(
            fr(lay["per_source"][s]["distance"]) + f" ({lay['per_source'][s]['metrics']})" if s in lay["per_source"] else "—"
            for s in sources) + f" | **{fr(lay['distance'])}**{'*' if lay['proxy_only'] else ''} | {fr(u['layers'][l]['distance'])} |")
    w("\nEntre parenthèses : nombre de métriques comparées à cette source.\n")
    w("### Les plus grands écarts\n")
    for i, d in enumerate(g["top_gaps"], 1):
        w(f"{i}. **{ed.LAYER_LABELS[d['layer']]} — {d['label']}** (écart : {fr(d['mean_gap'])} × l'écart typique entre deux styles) : {detail_text(d)}.")
        fields = d["profile_fields"]
        if fields:
            w("   Réglé par : " + " ; ".join(f"`harmonium/profiles/{data['profile']}/{f['file']}` → `{f['field']}` ({f['value']})" for f in fields) + ".")
    if u["top_gaps"]:
        w("\nGrille utilisateur, plus grands écarts : " + " ; ".join(
            f"{ed.LAYER_LABELS[d['layer']]} — {d['label']} ({fr(d['mean_gap'])})" for d in u["top_gaps"]) + ".")
    w("\n### Métriques : généré et références (grille par défaut)\n")
    w("Cellules : valeur de la source ; `d x` = distance de la distribution ou du vecteur au généré ; « écart » = moyenne des écarts normalisés sur les sources.\n")
    for l in LAYER_ORDER:
        rows = [r for r in g["metrics"] if r["layer"] == l]
        if not rows:
            continue
        srcs = g["layers"][l]["sources"]
        w(f"\n**{ed.LAYER_LABELS[l]}**\n")
        w("| métrique | généré | " + " | ".join(f"`{s}`" for s in srcs) + " | écart |")
        w("|---|---|" + "---|" * (len(srcs) + 1))
        for r in rows:
            unit = f" ({r['unit']})" if r["unit"] and r["unit"] != "part" else ""
            w(f"| {r['label']}{unit} | {gen_cell(r)} | " + " | ".join(cell(r, s) for s in srcs) + f" | {fr(r['mean_gap'])} |")


# ── Sous-styles : matrice généré × référence ────────────────────────────────────────────────────

def sub_matrix(profile: str, subs: dict[str, tuple[dict[str, Any], Variants]], measured: dict[tuple[str, Variants, str], Any],
               scales: dict[str, Any]) -> dict[str, Any]:
    """Lignes : graines rendues avec chaque variante imposée (+ le profil sans variante) ; colonnes : références de
    sous-style. Cellule : distance par couche (grille par défaut) et moyenne des couches mesurées."""
    columns = {variant_name(v): stem for stem, (ref, v) in subs.items() if ref["profile"] == profile}
    generated: dict[str, Any] = {variant_name(v): measured[(profile, v, "default")] for _, (ref, v) in subs.items()
                                 if ref["profile"] == profile and (profile, v, "default") in measured}
    if (profile, (), "default") in measured:
        generated[DEFAULT_ROW] = measured[(profile, (), "default")]
    rows: dict[str, dict[str, Any]] = {}
    for gname, m in generated.items():
        row = {}
        for cname, stem in columns.items():
            cmp = ed.compare_style(subs[stem][0], m["summary"], m["extra"], scales, ed.pair_value)
            layers = {l: cmp["layers"][l]["distance"] for l in LAYER_ORDER}
            vals = [v for v in layers.values() if v is not None]
            row[cname] = {"layers": {l: None if v is None else round(v, 4) for l, v in layers.items()},
                          "mean": round(sum(vals) / len(vals), 4) if vals else None}
        rows[gname] = row
    criterion: dict[str, Any] = {}
    for gname, row in rows.items():
        if gname in (DEFAULT_ROW, BASELINE_SUB_STYLE) or gname not in row or BASELINE_SUB_STYLE not in row:
            continue
        per = {}
        for part in (*LAYER_ORDER, "mean"):
            get = (lambda c: c["mean"]) if part == "mean" else (lambda c, p=part: c["layers"][p])
            own, base = get(row[gname]), get(row[BASELINE_SUB_STYLE])
            per[part] = None if own is None or base is None else {"own": own, BASELINE_SUB_STYLE: base, "closer": own < base}
        criterion[gname] = per
    return {"columns": columns, "rows": rows, "criterion": criterion}


def render_sub_styles(w: Any, sub: dict[str, Any]) -> None:
    w("## Sous-styles (variantes imposées au moteur)\n")
    w("Les références de sous-style (`engine_variants` ou `sub_style` associé à un groupe de session du moteur) ne sont comparées qu'à "
      "des graines rendues avec `--force-variant <groupe>=<nom>` ; elles n'entrent ni dans le classement ci-dessus ni dans les échelles "
      "(tirées des références de profil). Les distances sont celles de la grille par défaut, même échelle que le reste du rapport ; "
      "les sources de sous-style sont de fiabilité « juste » ou « peu » (voir `references/styles/afrocuban-sous-styles.md`).\n")
    for profile, m in sub["profiles"].items():
        cols = list(m["columns"])
        w(f"### Matrice sous-style généré × référence — `{profile}`\n")
        w("Lignes : graines rendues avec la variante imposée (et, en dernière ligne, le profil sans variante). Colonnes : références de sous-style. "
          "En gras : la référence la plus proche de la ligne.\n")
        for part in (*LAYER_ORDER, "mean"):
            title = "moyenne des couches mesurées" if part == "mean" else ed.LAYER_LABELS[part]
            w(f"**{title}**\n")
            w("| généré \\ référence | " + " | ".join(f"`{c}`" for c in cols) + " |")
            w("|---|" + "---|" * len(cols))
            for gname, row in m["rows"].items():
                vals = {c: (row[c]["mean"] if part == "mean" else row[c]["layers"][part]) for c in cols}
                present = [v for v in vals.values() if v is not None]
                best = min(present) if present else None
                w(f"| `{gname}` | " + " | ".join(
                    "—" if v is None else (f"**{fr(v)}**" if v == best else fr(v)) for v in vals.values()) + " |")
            w("")
        w(f"**Critère 021 : chaque sous-style généré est plus proche de sa référence que de celle du `{BASELINE_SUB_STYLE}`** "
          "(distance à sa référence < distance à la référence du `" + BASELINE_SUB_STYLE + "`)\n")
        w("| sous-style généré | " + " | ".join(ed.LAYER_LABELS[l] for l in LAYER_ORDER) + " | **moyenne** |")
        w("|---|" + "---|" * (len(LAYER_ORDER) + 1))
        for gname, per in m["criterion"].items():
            def mark(c: dict[str, Any] | None) -> str:
                return "—" if c is None else f"{'✓' if c['closer'] else '✗'} {fr(c['own'])} / {fr(c[BASELINE_SUB_STYLE])}"
            w(f"| `{gname}` | " + " | ".join(mark(per[l]) for l in (*LAYER_ORDER, "mean")) + " |")
        w("\nCellule : propre référence / référence du son. ✓ = plus proche de sa référence.\n")
    if sub["failures"]:
        w("### Sous-styles non mesurés (export refusé par le moteur)\n")
        for f in sub["failures"]:
            w(f"- `{f['style']}` (`{', '.join(f'{g}={n}' for g, n in f['engine_variants'])}`) : {f['error'].splitlines()[0]}")
        w("")
    if sub["ignored"]:
        w("### Sous-styles sans variante moteur (ignorés par la distance)\n")
        w("Références de la banque dont le `sub_style` n'est pas un choix du groupe de session du moteur : leurs mesures restent dans "
          "`references/styles/`, aucune distance n'est calculée. " + ", ".join(
              f"`{i['style']}`" for i in sub["ignored"]) + ".\n")


# ── Programme ──────────────────────────────────────────────────────────────────────────────────

def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--refs", type=Path, default=Path("references/styles"), help="dossier des références (JSON par style)")
    ap.add_argument("--engine-dir", type=Path, default=Path("../harmonium"))
    ap.add_argument("--engine-bin", type=Path, default=None, help="harmonium-cli compilé (défaut : <moteur>/target/release/harmonium-cli)")
    ap.add_argument("--profiles-dir", type=Path, default=None, help="défaut : <moteur>/profiles")
    ap.add_argument("--seeds", type=int, default=16)
    ap.add_argument("--bars", type=bars_arg, default=48, help="mesures par graine, ou `air` : un air complet du profil, mesuré sur le moteur (défaut : 48)")
    ap.add_argument("--work-dir", type=Path, default=Path("target/styles_distance"))
    ap.add_argument("--out", type=Path, default=Path("references/styles-distance"))
    ap.add_argument("--only", action="append", help="référence(s) à traiter, par nom de fichier sans .json (défaut : toute la banque)")
    ap.add_argument("--jobs", type=int, default=3)
    ap.add_argument("--note-file", type=Path, default=None, help="texte Markdown ajouté en tête du rapport (ex. nature d'une variante de références)")
    args = ap.parse_args(argv)

    engine_dir = args.engine_dir.expanduser().resolve()
    engine_bin = (args.engine_bin or engine_dir / "target" / "release" / "harmonium-cli").expanduser().resolve()
    if not engine_bin.is_file():
        raise SystemExit(f"binaire introuvable : {engine_bin} (cargo build --release -p harmonium-cli)")
    profiles_dir = (args.profiles_dir or engine_dir / "profiles").expanduser().resolve()
    refs_all = load_refs(args.refs)
    base_all, subs_all, ignored_all = split_refs(refs_all)

    def chosen(stem: str) -> bool:
        return not args.only or stem in args.only
    base = {s: r for s, r in base_all.items() if chosen(s)}
    subs = {s: rv for s, rv in subs_all.items() if chosen(s)}
    ignored = [i for i in ignored_all if chosen(i["style"])]
    for style, ref in [*base.items(), *((s, rv[0]) for s, rv in subs.items())]:
        if not (profiles_dir / ref["profile"] / "profile.toml").is_file():
            raise SystemExit(f"{style} : profil `{ref['profile']}` introuvable dans {profiles_dir}")
    # Les échelles viennent des seules références de profil : ajouter des sous-styles ne déplace aucun chiffre existant.
    scales = ed.compute_scales(list(base_all.values()))
    work = args.work_dir.resolve()

    wanted = wanted_styles(base, subs, base_all)
    bars_of = {(prof, grid): resolve_bars(args.bars, prof, grid, profiles_dir / prof, engine_bin, engine_dir, work)
               for prof in sorted({p for p, _ in wanted}) for grid in GRIDS}
    jobs = [(prof, variants, grid, str(profiles_dir / prof), style, str(engine_bin), str(engine_dir), args.seeds, bars_of[(prof, grid)], str(work))
            for (prof, variants), style in wanted.items() for grid in GRIDS]
    measured: dict[tuple[str, Variants, str], Any] = {}
    errors: dict[tuple[str, Variants], str] = {}
    with ProcessPoolExecutor(max_workers=args.jobs) as pool:
        for profile, variants, grid, result in pool.map(measure_job, jobs):
            label = f"{profile}{' [' + ', '.join(f'{g}={n}' for g, n in variants) + ']' if variants else ''} ({grid})"
            if "error" in result:
                errors.setdefault((profile, variants), result["error"])
                print(f"ÉCHEC : {label} : {result['error'].splitlines()[0]}", file=sys.stderr, flush=True)
                continue
            measured[(profile, variants, grid)] = result
            print(f"mesuré : {label}", flush=True)

    check_chords_parsed(measured)
    meta = {"engine": engine_meta(engine_dir, engine_bin), "seeds": args.seeds, "bars": args.bars, "bars_by_grid": {f"{p}/{g}": n for (p, g), n in bars_of.items()},
            "refs": str(args.refs), "note": args.note_file.read_text(encoding="utf-8").strip() if args.note_file else None, "scale_note": "échelles tirées des références de profil de la banque (voir `scales`)",
            "ref_versions": {s: {"version": r.get("version", "?")} for s, r in refs_all.items()}}
    args.out.mkdir(parents=True, exist_ok=True)
    per_profile = defaultdict(list)
    for style, ref in base.items():
        per_profile[ref["profile"]].append(style)

    def write_style(style: str, ref: dict[str, Any], variants: Variants) -> dict[str, Any]:
        profile = ref["profile"]
        grids = {grid: analyse(ref, measured[(profile, variants, grid)], scales, profiles_dir / profile) for grid in GRIDS}
        data = {"style": style, "profile": profile, "grids": grids}
        if variants:
            data["engine_variants"] = dict(variants)
            name = f"{profile}__{variant_name(variants)}"
        else:
            name = profile if len(per_profile[profile]) == 1 else f"{profile}__{style}"
        doc = {"style": style, "profile": profile, "meta": meta, "version": "L3-021-2", "engine_variants": dict(variants) or None,
               "reference_sources": {sid: {"proxy": s.get("proxy"), "license": s.get("license")} for sid, s in ref["sources"].items()},
               "grids": grids, "scales": {k: v for k, v in scales.items()}}
        (args.out / f"{name}.json").write_text(json.dumps(jsonable(doc), ensure_ascii=False, indent=1, sort_keys=True) + "\n", encoding="utf-8")
        return data

    styles = {style: write_style(style, ref, ()) for style, ref in base.items()}
    sub_styles: dict[str, dict[str, Any]] = {}
    failures: list[dict[str, Any]] = []
    for stem, (ref, variants) in subs.items():
        if (ref["profile"], variants) in errors:
            failures.append({"style": stem, "engine_variants": [list(v) for v in variants], "error": errors[(ref["profile"], variants)]})
            continue
        sub_styles[stem] = write_style(stem, ref, variants)
    sub = {"profiles": {p: sub_matrix(p, subs, measured, scales) for p in sorted({r["profile"] for r, _ in subs.values()})},
           "ignored": ignored, "failures": failures, "styles": sub_styles}
    if sub["profiles"] or ignored or failures:
        doc = {"meta": meta, "baseline": BASELINE_SUB_STYLE, "profiles": sub["profiles"], "ignored": ignored, "failures": failures}
        (args.out / "sous_styles.json").write_text(json.dumps(jsonable(doc), ensure_ascii=False, indent=1, sort_keys=True) + "\n", encoding="utf-8")
    (args.out / "README.md").write_text(render_readme(styles, meta, sub), encoding="utf-8")
    print(f"écrit : {args.out}/README.md, {len(styles)} JSON de profil, {len(sub_styles)} de sous-style"
          + (f" ; {len(ignored)} sous-styles sans variante moteur ignorés : {', '.join(i['style'] for i in ignored)}" if ignored else ""), flush=True)
    if failures:
        print(f"{len(failures)} sous-style(s) non mesuré(s) : {', '.join(f['style'] for f in failures)}", file=sys.stderr, flush=True)
        return 3
    return 0


if __name__ == "__main__":
    sys.exit(main())
