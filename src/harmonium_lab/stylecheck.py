"""021/L5 — règle d'acceptation d'un changement de profil, rejouée contre `main` (`make style-check`).

    python -m harmonium_lab.stylecheck --profile gmd_afrocuban --all-exposed \\
        --engine-dir ../harmonium --engine-bin ../harmonium/target/release/harmonium-cli

Pour un profil (et ses sous-styles imposés par `--force-variant`), le script rejoue le banc symbolique L3
(`styles.engine_report`) et le juge externe L4 (`judge`) avec le binaire **candidat** puis avec un binaire de **base**
(par défaut `main` du moteur, compilé dans un répertoire de build dédié du cache), compare, et applique la règle de
`specs/021-sous-styles/boucle-evaluation.md` §4 :

* L3 — pour chaque (sous-style, grille, couche) : le delta candidat − base de la distance au corpus (plus bas = mieux) est publié
  avec son intervalle à 90 % (bootstrap par graine, mêmes graines des deux côtés) et le plancher de bruit A/A de la base (deux
  moitiés disjointes de ses graines) ; échec seulement si la dégradation dépasse `L3_TOLERANCE` (0,05) **et** que l'intervalle
  exclut zéro (un écart de plus de 0,05 qui reste dans le bruit passe, avec une note). La moyenne des couches est indicative : elle
  ne peut dégrader de plus de 0,05 sans qu'une couche l'ait fait ;
* L4 — pour chaque cible du profil dont le verdict du juge est concluant **des deux côtés** : échec si P(cible) moyenne
  du candidat tombe **sous** l'intervalle à 90 % (bootstrap sur les graines) de la moyenne de la base ;
  « non concluant » ne bloque jamais (les références elles-mêmes ne sont pas reconnues : rien à conclure) ;
* un sous-style que le binaire de base ne sait pas rendre (nouveau dans le candidat) n'a pas de base : « sans base »,
  il ne bloque pas ; un sous-style que le **candidat** ne sait pas rendre bloque.

Sortie : tableau Markdown (avant / après / delta / verdict) sur la sortie standard et dans
`<out>/<profil>/README.md` ; code de sortie 0 (règle tenue), 1 (règle violée), 2 (usage, environnement).
Rien n'est joué : exports hors ligne, rendus fluidsynth en fichier (jamais de son).

Caches réutilisés : rendus des graines (`target/styles_distance/runs`, clé = binaire + profil + sous-style, indépendante du nombre
de graines), mesures L3 (`target/styles_distance/measured`, clé = binaire + profil + code de mesure), clips et
manifestes du juge (`target/judge/<commit>-<binaire>-p<profil>`, clips et pièces partagés entre binaires dans
`target/judge/_shared`, clé de clip = contenu du MIDI), et rapport de chaque côté (`<out>/cache/<profil>-<empreinte>.json`,
empreinte = binaire + dossier du profil + références + code du labo + paramètres) : relancer sans rien changer est immédiat,
et un binaire de base déjà évalué n'est jamais rejoué.
"""

from __future__ import annotations

import argparse
import contextlib
import fcntl
import hashlib
import json
import os
import shutil
import subprocess
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import numpy as np

from .styles import engine_distance as ed
from .styles import engine_report as er
from .styles import seed_resample as sr
from .judge.targets import BY_KEY, TARGETS

L3_TOLERANCE = 0.05  # dégradation maximale tolérée d'une distance L3 (échelle de `engine_distance`, 0 = identique au corpus)
DELTA_CI = 0.90  # niveau de l'intervalle bootstrap du delta L3
MIN_DRAWS = 20  # en dessous, pas d'intervalle fiable : la dégradation de plus de L3_TOLERANCE bloque
AA_TARGET = 0.03  # plancher de bruit A/A visé par les défauts (graines) : au-delà, le tableau le signale
L4_CI = 0.90  # niveau de l'intervalle de la moyenne de base
L4_DRAWS = 4000
EPS = 1e-9
DEFAULT_L3_SEEDS, DEFAULT_L3_BARS = 64, "air"   # `air` : un air complet du profil, mesuré sur le moteur (voir `engine_report.air_bars`)
DEFAULT_L4_SEEDS, DEFAULT_L4_BARS = 16, 32
GRID_SHORT = {"default": "défaut", "user": "utilisateur"}
MEAN = "mean"

Variants = er.Variants
_HERE = Path(__file__).resolve().parent


# ── Sélection ──────────────────────────────────────────────────────────────────────────────────

@dataclass(frozen=True)
class Plan:
    profile: str
    l3_stems: tuple[str, ...]  # références de la banque rejouées par L3 (profil, puis sous-styles choisis)
    l4_keys: tuple[str, ...]  # cibles du juge
    variants: tuple[Variants, ...]  # sous-styles choisis (pour l'en-tête)


def parse_variants(tokens: list[str]) -> list[Variants]:
    """`groupe=nom` ; `groupe=nom+autre=nom2` pour plusieurs variantes imposées ensemble."""
    out = []
    for tok in tokens:
        pairs = []
        for part in tok.split("+"):
            group, sep, name = part.partition("=")
            if not (sep and group and name):
                raise SystemExit(f"variante illisible : « {tok} » (attendu groupe=nom, ex. sous_style=bolero)")
            pairs.append((group, name))
        out.append(tuple(sorted(pairs)))
    return out


def variants_text(v: Variants) -> str:
    return "+".join(f"{g}={n}" for g, n in v)


def make_plan(profile: str, refs: dict[str, dict[str, Any]], selected: list[Variants], all_exposed: bool) -> Plan:
    """Le profil sans variante, plus les sous-styles demandés (`all_exposed` : tous ceux que la banque ou le juge connaissent)."""
    base, subs, _ = er.split_refs(refs)
    stems = [s for s, r in base.items() if r["profile"] == profile]
    targets = [t for t in TARGETS if t.profile == profile]
    exposed: set[Variants] = {v for r, v in subs.values() if r["profile"] == profile}
    exposed |= {(t.engine_variant,) for t in targets if t.engine_variant}
    unknown = [v for v in selected if v not in exposed]
    if unknown and not all_exposed:
        known = ", ".join(sorted(variants_text(v) for v in exposed)) or "aucun"
        raise SystemExit(f"{profile} : sous-style inconnu {', '.join(variants_text(v) for v in unknown)} (références ou cibles du juge ; connus : {known})")
    chosen = exposed if all_exposed else set(selected)
    stems += [s for s, (r, v) in subs.items() if r["profile"] == profile and v in chosen]
    keys = [t.key for t in targets if t.engine_variant is None or (t.engine_variant,) in chosen]
    if not stems and not keys:
        raise SystemExit(f"{profile} : ni référence L3 ni cible L4 pour cette sélection (références : {sorted(refs)} ; cibles : {sorted(BY_KEY)})")
    return Plan(profile, tuple(stems), tuple(keys), tuple(sorted(chosen)))


# ── Moteur de base ─────────────────────────────────────────────────────────────────────────────

def cache_root() -> Path:
    return Path(os.environ.get("HARMONIUM_STYLECHECK_CACHE", "~/orca/harmonium-cache/style-check")).expanduser()


def git(repo: Path, *args: str) -> str:
    proc = subprocess.run(["git", "-C", str(repo), *args], capture_output=True, text=True)
    if proc.returncode != 0:
        raise SystemExit(f"git {' '.join(args)} a échoué dans {repo} : {proc.stderr.strip()}")
    return proc.stdout.strip()


def ensure_base_checkout(engine_dir: Path, ref: str, dest: Path) -> str:
    """Extraction détachée de `ref` dans `dest` (worktree du dépôt du moteur : seuls les fichiers modifiés changent, la
    compilation reste incrémentale). Renvoie le commit."""
    commit = git(engine_dir, "rev-parse", "--verify", f"{ref}^{{commit}}")
    if not (dest / ".git").exists():
        dest.parent.mkdir(parents=True, exist_ok=True)
        git(engine_dir, "worktree", "add", "--detach", str(dest), commit)
    else:
        git(dest, "checkout", "--force", "--detach", commit)
    return commit


def build_base(dest: Path, target_dir: Path) -> Path:
    """`cargo build --release -p harmonium-cli` dans un répertoire de build dédié (jamais celui du candidat)."""
    env = {**os.environ, "CARGO_TARGET_DIR": str(target_dir)}
    print(f"compilation de la base dans {target_dir} …", file=sys.stderr, flush=True)
    proc = subprocess.run(["cargo", "build", "--release", "-p", "harmonium-cli"], cwd=dest, env=env, stdout=sys.stderr, stderr=sys.stderr)
    if proc.returncode != 0:
        raise SystemExit(f"cargo build de la base a échoué ({dest})")
    return target_dir / "release" / "harmonium-cli"


@dataclass(frozen=True)
class Side:
    label: str
    engine_dir: Path
    engine_bin: Path
    profiles_dir: Path


def resolve_base(args: argparse.Namespace, engine_dir: Path) -> Side:
    root = cache_root()
    root.mkdir(parents=True, exist_ok=True)
    with (root / "base-engine.lock").open("w") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)  # deux vérifications simultanées ne se disputent pas l'extraction ni la compilation
        if args.base_engine_dir:
            base_dir = args.base_engine_dir.expanduser().resolve()
        else:
            base_dir = root / "base-engine"
            commit = ensure_base_checkout(engine_dir, args.base_ref, base_dir)
            print(f"base : {args.base_ref} = {commit[:10]} dans {base_dir}", file=sys.stderr, flush=True)
        if args.base_engine_bin:
            base_bin = args.base_engine_bin.expanduser().resolve()
        else:
            base_bin = build_base(base_dir, root / "base-target")
    if not base_bin.is_file():
        raise SystemExit(f"binaire de base introuvable : {base_bin}")
    profiles = (args.base_profiles_dir or base_dir / "profiles").expanduser().resolve()
    return Side("base", base_dir, base_bin, profiles)


# ── Empreinte et rapports d'un côté ────────────────────────────────────────────────────────────

def tree_hash(root: Path, h: Any) -> None:
    for path in sorted(p for p in root.rglob("*") if p.is_file()):
        h.update(str(path.relative_to(root)).encode())
        h.update(path.read_bytes())


def code_files() -> list[Path]:
    styles = _HERE / "styles"
    judge = _HERE / "judge"
    return [Path(__file__), _HERE / "usergrid.py", _HERE / "backing" / "chords.py",
            *(styles / f for f in ("engine_report.py", "engine_distance.py", "engine_compare.py", "measure.py", "engine_fields.py",
                                   "seed_resample.py")),
            *(judge / f for f in ("analysis.py", "score.py", "targets.py", "audio.py", "refs.py", "run.py", "model.py"))]


def fingerprint(side: Side, plan: Plan, params: dict[str, Any], refs_dir: Path, soundfont: Path | None) -> str:
    """Tout ce qui change un chiffre du rapport : binaire, dossier du profil, références (L3 et L4), code du labo, paramètres."""
    h = hashlib.sha1()
    h.update(side.engine_bin.read_bytes())
    tree_hash(side.profiles_dir / plan.profile, h)
    for path in sorted(refs_dir.glob("*.json")):
        h.update(path.name.encode())
        h.update(path.read_bytes())
    l4_inputs = [_HERE.parents[1] / "references" / "styles" / "afrocuban-l1-classification.jsonl",
                 *sorted((_HERE.parents[1] / "corpus").glob("*/classification.jsonl"))]
    for path in l4_inputs:
        if path.is_file():
            h.update(str(path).encode())
            h.update(path.read_bytes())
    for path in code_files():
        h.update(path.read_bytes())
    if plan.l4_keys and soundfont is not None:
        h.update(soundfont.read_bytes())
    h.update(json.dumps({"plan": [plan.profile, plan.l3_stems, plan.l4_keys], "params": params}, sort_keys=True).encode())
    return h.hexdigest()[:16]


def read_l3(out_dir: Path, plan: Plan) -> dict[str, Any]:
    """Distances L3 d'une exécution de `engine_report`, normalisées : `{référence: {variants, error, grids: {grille: {mean, layers, bars}}}}`
    (`bars` : mesures par graine sous cette grille)."""
    scopes: dict[str, Any] = {}
    for path in sorted(out_dir.glob("*.json")):
        doc = json.loads(path.read_text(encoding="utf-8"))
        if path.name == "sous_styles.json":
            for f in doc.get("failures", []):
                scopes[f["style"]] = {"variants": dict(map(tuple, f["engine_variants"])), "error": f["error"], "grids": {}}
            continue
        bars_by_grid = doc["meta"]["bars_by_grid"]
        scopes[doc["style"]] = {
            "variants": doc.get("engine_variants"), "error": None,
            "grids": {g: {MEAN: gd["distance"], "layers": {l: v["distance"] for l, v in gd["layers"].items()},
                          "bars": bars_by_grid[f"{doc['profile']}/{g}"]} for g, gd in doc["grids"].items()},
        }
    for stem in plan.l3_stems:
        scopes.setdefault(stem, {"variants": None, "error": "non mesuré (aucun résultat de engine_report)", "grids": {}})
    return {"scopes": scopes}


def noise_jobs(side: Side, plan: Plan, scopes: dict[str, Any], *, refs_dir: Path, work_dir: Path, seeds: int) -> list[tuple]:
    """Un travail de rééchantillonnage par jeu de graines (profil, variantes imposées, grille) que servent les références mesurées du plan."""
    refs = er.load_refs(refs_dir)
    base_all, subs_all, _ = er.split_refs(refs)
    base = {s: r for s, r in base_all.items() if s in plan.l3_stems}
    subs = {s: rv for s, rv in subs_all.items() if s in plan.l3_stems}
    style_of = er.wanted_styles(base, subs, base_all)
    serving: dict[tuple[str, Variants], list[str]] = {}
    for stem, ref in base.items():
        serving.setdefault((ref["profile"], ()), []).append(stem)
    for stem, (ref, variants) in subs.items():
        serving.setdefault((ref["profile"], variants), []).append(stem)
    jobs = []
    for (profile, variants), stems in serving.items():
        stems = [s for s in stems if not scopes[s]["error"]]
        for grid in er.GRIDS:
            if stems:
                jobs.append((profile, variants, grid, str(side.profiles_dir / profile), style_of[(profile, variants)], str(side.engine_bin),
                             str(side.engine_dir), seeds, scopes[stems[0]]["grids"][grid]["bars"], str(work_dir), stems, str(refs_dir),
                             sr.DRAWS, sr.SPLITS))
    return jobs


def add_noise(side: Side, plan: Plan, l3: dict[str, Any], *, refs_dir: Path, work_dir: Path, seeds: int, jobs: int) -> None:
    """Ajoute à chaque (référence, grille) mesurée les tirages bootstrap (`boot`) et les partages A/A (`aa`) de ses graines."""
    scopes = l3["scopes"]
    todo = noise_jobs(side, plan, scopes, refs_dir=refs_dir, work_dir=work_dir, seeds=seeds)
    if not todo:
        return
    print(f"{side.label} : bruit d'échantillonnage ({len(todo)} jeux de graines × {sr.DRAWS} tirages, {sr.SPLITS} partages A/A)", file=sys.stderr, flush=True)
    with ProcessPoolExecutor(max_workers=jobs) as pool:
        for profile, variants, grid, result in pool.map(sr.noise_job, todo):
            if "error" in result:
                raise SystemExit(f"rééchantillonnage de {profile} {variants} ({grid}) : {result['error'].splitlines()[0]}")
            for stem, noise in result.items():
                got = scopes[stem]["grids"][grid]
                for layer, value in noise["full"].items():   # la fusion des graines doit redonner la distance de `engine_report`
                    expected = got[MEAN] if layer == MEAN else got["layers"].get(layer)
                    if (value is None) != (expected is None) or (value is not None and abs(value - expected) > 2e-3):
                        raise SystemExit(f"rééchantillonnage incohérent pour {stem} ({grid}, {layer}) : {value} contre {expected} mesuré")
                got["boot"], got["aa"] = noise["boot"], noise["aa"]


def collect_l3(side: Side, plan: Plan, *, refs_dir: Path, out_dir: Path, work_dir: Path, seeds: int, bars: int | str, jobs: int) -> dict[str, Any]:
    if not plan.l3_stems:
        return {"scopes": {}}
    shutil.rmtree(out_dir, ignore_errors=True)
    argv = ["--refs", str(refs_dir), "--engine-dir", str(side.engine_dir), "--engine-bin", str(side.engine_bin),
            "--profiles-dir", str(side.profiles_dir), "--seeds", str(seeds), "--bars", str(bars), "--jobs", str(jobs),
            "--work-dir", str(work_dir), "--out", str(out_dir)]
    for stem in plan.l3_stems:
        argv += ["--only", stem]
    with contextlib.redirect_stdout(sys.stderr):  # la sortie standard est réservée au tableau
        code = er.main(argv)
    if code not in (0, 3):  # 3 : sous-styles refusés par le binaire, dits dans sous_styles.json
        raise SystemExit(f"engine_report a échoué (code {code}) pour {side.label}")
    l3 = read_l3(out_dir, plan)
    add_noise(side, plan, l3, refs_dir=refs_dir, work_dir=work_dir, seeds=seeds, jobs=jobs)
    return l3


def judge_work_name(info: dict[str, Any], profile_hash: str, seeds: int, bars: int) -> str:
    extra = "" if (seeds, bars) == (DEFAULT_L4_SEEDS, DEFAULT_L4_BARS) else f"-s{seeds}b{bars}"
    return f"{info['commit']}-{info['binary_sha256'][:8]}-p{profile_hash[:8]}{extra}"


def share_cache(work: Path, root: Path) -> None:
    """Clips (clé = contenu du MIDI, banque, modèle) et pièces de référence ne dépendent pas du binaire : un seul dossier."""
    for name in ("clips", "pieces"):
        mine = work / name
        if not mine.exists():
            shared = root / "_shared" / name
            shared.mkdir(parents=True, exist_ok=True)
            work.mkdir(parents=True, exist_ok=True)
            mine.symlink_to(shared.resolve(), target_is_directory=True)


def collect_l4(side: Side, plan: Plan, *, soundfont: Path, work_root: Path, seeds: int, bars: int, abl_seeds: int, abl_refs: int) -> dict[str, Any]:
    if not plan.l4_keys:
        return {"targets": {}}
    from .judge import analysis, audio
    from .judge.model import Maest
    from .judge.run import manifest_path, run_target

    info = audio.engine_info(side.engine_dir, side.engine_bin)
    ph = hashlib.sha1()
    tree_hash(side.profiles_dir / plan.profile, ph)
    work = work_root / judge_work_name(info, ph.hexdigest(), seeds, bars)
    share_cache(work, work_root)
    (work / "engine.json").write_text(json.dumps(info, indent=1), encoding="utf-8")
    print(f"juge ({side.label}) : moteur {info['commit']} (TUNING {info['tuning_version']}), travail {work}", file=sys.stderr, flush=True)
    cache = None
    if any(not manifest_path(work, k).is_file() for k in plan.l4_keys):
        cache = audio.ClipCache(work, soundfont, Maest())
    errors: dict[str, str] = {}
    for key in plan.l4_keys:
        try:
            run_target(BY_KEY[key], engine_bin=side.engine_bin, engine_dir=side.engine_dir, soundfont=soundfont, work=work, cache=cache,
                       seeds=seeds, bars=bars, abl_seeds=abl_seeds, abl_refs=abl_refs, force=False,
                       log=lambda m: print(m, file=sys.stderr, flush=True), profile_dir=side.profiles_dir)
        except RuntimeError as exc:  # export refusé (variante inconnue du binaire, profil illisible)
            errors[key] = str(exc)
    manifests, labels = analysis.load_all(work)
    selected = {k: manifests[k] for k in plan.l4_keys if k in manifests}  # mêmes négatifs des deux côtés : ceux de la sélection
    targets: dict[str, Any] = {k: {"error": e} for k, e in errors.items()}
    for key in selected:
        res = analysis.analyse(work, selected[key], selected, labels)
        cal = res["calibration"] or {}
        targets[key] = {
            "error": None, "verdict": res["verdict"]["label"], "why": res["verdict"]["why"],
            "p_mean": res["engine"]["p_target"]["mean"], "p_per_seed": res["engine"]["p_target_per_seed"],
            "ratio": cal.get("ratio"), "ratio_ci90": cal.get("ratio_ci90"), "n_refs": res["references"]["n"],
        }
    return {"targets": targets}


def collect(side: Side, plan: Plan, opts: argparse.Namespace) -> dict[str, Any]:
    """Rapport L3 + L4 d'un côté, lu du cache si l'empreinte est déjà connue."""
    params = {"l3": [opts.l3_seeds, opts.l3_bars, sr.DRAWS, sr.SPLITS, sr.RESAMPLE_SEED],
              "l4": [opts.l4_seeds, opts.l4_bars, opts.ablation_seeds, opts.ablation_refs]}
    soundfont = opts.soundfont
    key = fingerprint(side, plan, params, opts.refs, soundfont)
    cached = opts.out / "cache" / f"{plan.profile}-{key}.json"
    if cached.is_file():
        print(f"{side.label} : rapport en cache {cached.name}", file=sys.stderr, flush=True)
        return json.loads(cached.read_text(encoding="utf-8"))
    started = time.monotonic()
    l3 = collect_l3(side, plan, refs_dir=opts.refs, out_dir=opts.out / plan.profile / f"l3-{side.label}", work_dir=opts.l3_work,
                    seeds=opts.l3_seeds, bars=opts.l3_bars, jobs=opts.jobs)
    l3_done = time.monotonic()
    report = {"key": key, "l3": l3,
              "l4": collect_l4(side, plan, soundfont=soundfont, work_root=opts.l4_work, seeds=opts.l4_seeds, bars=opts.l4_bars,
                               abl_seeds=opts.ablation_seeds, abl_refs=opts.ablation_refs)}
    print(f"{side.label} : L3 {l3_done - started:.0f} s, L4 {time.monotonic() - l3_done:.0f} s", file=sys.stderr, flush=True)
    cached.parent.mkdir(parents=True, exist_ok=True)
    tmp = cached.with_suffix(".tmp")
    tmp.write_text(json.dumps(report), encoding="utf-8")
    os.replace(tmp, cached)
    return report


# ── Règle d'acceptation (fonctions pures : testées sur des rapports factices) ──────────────────

def mean_interval(values: list[float], level: float = L4_CI, draws: int = L4_DRAWS, seed: int = 0) -> tuple[float, float]:
    """Intervalle bilatéral à `level` de la moyenne, par bootstrap des graines (déterministe)."""
    x = np.asarray(values, dtype=float)
    rng = np.random.default_rng(seed)
    boots = rng.choice(x, size=(draws, len(x))).mean(axis=1)
    lo, hi = np.quantile(boots, [(1 - level) / 2, 1 - (1 - level) / 2])
    return float(lo), float(hi)


def row(level: str, scope: str, grid: str, metric: str, before: float | None, after: float | None, verdict: str, *, blocking: bool,
        note: str = "", interval: tuple[float, float] | None = None, extra: dict[str, Any] | None = None) -> dict[str, Any]:
    delta = None if before is None or after is None else round(after - before, 4)
    return {"level": level, "scope": scope, "grid": grid, "metric": metric, "before": before, "after": after, "delta": delta,
            "verdict": verdict, "blocking": blocking, "note": note, "interval": interval, **(extra or {})}


def delta_interval(delta: float, base_boot: list[float | None], cand_boot: list[float | None],
                   level: float = DELTA_CI) -> tuple[float, float] | None:
    """Intervalle bilatéral à `level` du delta candidat − base, par bootstrap par graine : le tirage `i` rejoue les mêmes graines des
    deux côtés (`seed_resample.draw_plan`) ; la distribution des écarts est recentrée sur sa médiane (les tirages avec remise
    voient moins de graines distinctes que l'échantillon : un biais commun aux deux côtés ne doit pas décaler l'intervalle).
    `None` : moins de `MIN_DRAWS` tirages exploitables."""
    if len(base_boot) != len(cand_boot):
        raise ValueError(f"tirages bootstrap incompatibles : {len(base_boot)} (base) contre {len(cand_boot)} (candidat) : même nombre de graines et de tirages requis")
    diff = np.asarray(cand_boot, dtype=float) - np.asarray(base_boot, dtype=float)
    diff = diff[~np.isnan(diff)]
    if diff.size < MIN_DRAWS:
        return None
    lo, hi = np.quantile(diff - np.median(diff), [(1 - level) / 2, 1 - (1 - level) / 2])
    return round(delta + float(lo), 4), round(delta + float(hi), 4)


def aa_floor(aa: list[float | None]) -> float | None:
    """Plancher de bruit A/A : écart quadratique moyen entre les distances de deux moitiés disjointes des graines de la base
    (appariées par classe et par tempo : `seed_resample.draw_plan`)."""
    values = np.asarray([x for x in aa if x is not None], dtype=float)
    return round(float(np.sqrt(np.mean(values ** 2))), 4) if values.size else None


def l3_noise(bg: dict[str, Any], cg: dict[str, Any], metric: str, delta: float) -> tuple[tuple[float, float] | None, float | None]:
    """(intervalle à 90 % du delta, plancher A/A de la base) d'une couche ; `(None, None)` si un rapport n'a pas de tirages."""
    if metric not in (bg.get("boot") or {}) or metric not in (cg.get("boot") or {}):
        return None, None
    return delta_interval(delta, bg["boot"][metric], cg["boot"][metric]), aa_floor((bg.get("aa") or {}).get(metric, []))


def l3_row(scope: str, grid: str, metric: str, bg: dict[str, Any], cg: dict[str, Any], before: float, after: float, tol: float) -> dict[str, Any]:
    """Une couche mesurée des deux côtés. Échec seulement si la dégradation dépasse `tol` ET que l'intervalle à 90 % du delta exclut
    zéro ; sans tirages (rapport sans `boot`), aucun écart de plus de `tol` ne peut être attribué au bruit : il bloque."""
    delta = round(after - before, 4)
    ci, floor = l3_noise(bg, cg, metric, delta)
    extra = {"ci": ci, "floor": floor}
    if metric == MEAN:   # indicatif : une moyenne qui dégrade de plus de `tol` implique une couche qui l'a fait
        return row("L3", scope, grid, metric, before, after, "indicatif", blocking=False, extra=extra)
    if delta <= tol + EPS:
        return row("L3", scope, grid, metric, before, after, "passe", blocking=False, extra=extra)
    if ci is None:
        return row("L3", scope, grid, metric, before, after, "échoue", blocking=True, note="pas d'intervalle de bruit (tirages absents)", extra=extra)
    if ci[0] > EPS:
        return row("L3", scope, grid, metric, before, after, "échoue", blocking=True,
                   note=f"dégradation > {num(tol, 2)}, IC90 [{num(ci[0], 3, True)} ; {num(ci[1], 3, True)}] exclut zéro", extra=extra)
    return row("L3", scope, grid, metric, before, after, "passe", blocking=False,
               note=f"dégradation > {num(tol, 2)} dans le bruit : IC90 [{num(ci[0], 3, True)} ; {num(ci[1], 3, True)}] inclut zéro", extra=extra)


def compare_l3(base: dict[str, Any], cand: dict[str, Any], tol: float = L3_TOLERANCE) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    b_scopes, c_scopes = base.get("scopes", {}), cand.get("scopes", {})
    for scope in dict.fromkeys([*c_scopes, *b_scopes]):
        c, b = c_scopes.get(scope), b_scopes.get(scope)
        if c is None:
            rows.append(row("L3", scope, "—", "—", None, None, "échoue", blocking=True, note="absent du rapport du candidat"))
        elif c["error"]:
            rows.append(row("L3", scope, "—", "—", None, None, "échoue", blocking=True, note=f"candidat non mesuré : {c['error'].splitlines()[0]}"))
        elif b is None or b["error"]:
            why = "absent du rapport de base" if b is None else f"base non mesurée : {b['error'].splitlines()[0]}"
            rows.append(row("L3", scope, "—", "—", None, None, "sans base", blocking=False, note=why))
        else:
            for grid, cg in c["grids"].items():
                bg = b["grids"].get(grid)
                if bg is None:
                    rows.append(row("L3", scope, grid, "—", None, None, "sans base", blocking=False, note="grille absente de la base"))
                    continue
                for metric in (*er.LAYER_ORDER, MEAN):
                    after = cg[MEAN] if metric == MEAN else cg["layers"].get(metric)
                    before = bg[MEAN] if metric == MEAN else bg["layers"].get(metric)
                    if before is None and after is None:
                        continue
                    if after is None:
                        rows.append(row("L3", scope, grid, metric, before, None, "échoue", blocking=True, note="couche non mesurable avec le candidat"))
                    elif before is None:
                        rows.append(row("L3", scope, grid, metric, None, after, "sans base", blocking=False, note="couche absente de la base"))
                    else:
                        rows.append(l3_row(scope, grid, metric, bg, cg, before, after, tol))
    return rows


def compare_l4(base: dict[str, Any], cand: dict[str, Any]) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    b_targets, c_targets = base.get("targets", {}), cand.get("targets", {})
    for key in dict.fromkeys([*c_targets, *b_targets]):
        c, b = c_targets.get(key), b_targets.get(key)
        if c is None:
            rows.append(row("L4", key, "—", "P(cible)", None, None, "échoue", blocking=True, note="absent du rapport du candidat"))
        elif c.get("error"):
            rows.append(row("L4", key, "—", "P(cible)", None, None, "échoue", blocking=True, note=f"candidat non rendu : {c['error'].splitlines()[0][:160]}"))
        elif b is None or b.get("error"):
            why = "absent du rapport de base" if b is None else f"base non rendue : {b['error'].splitlines()[0][:160]}"
            rows.append(row("L4", key, "—", "P(cible)", None, c["p_mean"], "sans base", blocking=False, note=why,
                            extra={"judge": (None, c["verdict"])}))
        else:
            lo, hi = mean_interval(b["p_per_seed"])
            judge = (b["verdict"], c["verdict"])
            if "non concluant" in judge:
                which = "base" if judge[0] == "non concluant" else "candidat"
                rows.append(row("L4", key, "—", "P(cible)", b["p_mean"], c["p_mean"], "non concluant", blocking=False, interval=(lo, hi),
                                note=f"{which} : {(b if which == 'base' else c)['why'].split(' ; ')[0]}", extra={"judge": judge}))
                continue
            bad = c["p_mean"] < lo - EPS
            rows.append(row("L4", key, "—", "P(cible)", b["p_mean"], c["p_mean"], "échoue" if bad else "passe", blocking=bad, interval=(lo, hi),
                            note=f"sous l'intervalle à 90 % de la base [{pct(lo)} ; {pct(hi)}]" if bad else "", extra={"judge": judge}))
    return rows


def compare(base: dict[str, Any], cand: dict[str, Any], tol: float = L3_TOLERANCE) -> dict[str, Any]:
    rows = compare_l3(base["l3"], cand["l3"], tol) + compare_l4(base["l4"], cand["l4"])
    floors = [r for r in rows if r["level"] == "L3" and r["metric"] != MEAN and r.get("floor") is not None]
    worst = max(floors, key=lambda r: r["floor"], default=None)
    return {"ok": not any(r["blocking"] for r in rows), "rows": rows, "tolerance": tol,
            "floor_max": None if worst is None else {k: worst[k] for k in ("floor", "scope", "grid", "metric")}}


# ── Rapport ────────────────────────────────────────────────────────────────────────────────────

def num(x: float | None, digits: int = 3, signed: bool = False) -> str:
    if x is None:
        return "—"
    s = f"{x:+.{digits}f}" if signed else f"{x:.{digits}f}"
    return s.replace(".", ",")


def pct(x: float | None, signed: bool = False) -> str:
    if x is None:
        return "—"
    digits = 1 if abs(x) >= 0.001 else 2
    s = f"{100 * x:+.{digits}f}" if signed else f"{100 * x:.{digits}f}"
    return s.replace(".", ",") + " %"


def points(x: float | None) -> str:
    """Écart de probabilité en points de pourcentage."""
    return "—" if x is None else f"{100 * x:+.2f}".replace(".", ",") + " pt"


def layer_name(metric: str) -> str:
    return "moyenne des couches" if metric == MEAN else ed.LAYER_LABELS.get(metric, metric)


def scope_name(scope: str, plan_scopes: dict[str, Any]) -> str:
    v = (plan_scopes.get(scope) or {}).get("variants")
    return f"`{scope}` (`{variants_text(tuple(sorted(v.items())))}`)" if v else f"`{scope}`"


def bars_text(bars: int | str, plan_scopes: dict[str, Any]) -> str:
    """Mesures par graine : le nombre demandé, ou (`air`) la longueur de l'air de chaque grille, lue dans le rapport du candidat."""
    if bars != "air":
        return f"{bars} mesures"
    seen: dict[str, set[int]] = {}
    for scope in plan_scopes.values():
        for grid, g in scope["grids"].items():
            seen.setdefault(grid, set()).add(g["bars"])
    return "un air complet (" + ", ".join(f"{GRID_SHORT.get(g, g)} : {'/'.join(map(str, sorted(n)))} mesures" for g, n in sorted(seen.items())) + ")"


def render(plan: Plan, result: dict[str, Any], meta: dict[str, Any], cand_l3: dict[str, Any]) -> str:
    rows = result["rows"]
    l3 = [r for r in rows if r["level"] == "L3"]
    l4 = [r for r in rows if r["level"] == "L4"]
    bad = [r for r in rows if r["blocking"]]
    W: list[str] = []
    w = W.append
    w(f"# style-check `{plan.profile}` : {'**PASSE**' if result['ok'] else '**ÉCHOUE**'}\n")
    for label in ("candidat", "base"):
        m = meta[label]
        w(f"- **{label}** : moteur `{m['commit']}`{' (arbre modifié)' if m['working_tree_dirty'] else ''}, TUNING {m['tuning_version']}, "
          f"binaire `{m['binary']}`, profils `{m['profiles_dir']}`")
    w(f"- Sélection : profil sans variante{''.join(', sous-style `' + variants_text(v) + '`' for v in plan.variants)} ; "
      f"{len(plan.l3_stems)} référence(s) L3 ({', '.join(f'`{s}`' for s in plan.l3_stems) or '—'}), "
      f"{len(plan.l4_keys)} cible(s) L4 ({', '.join(f'`{k}`' for k in plan.l4_keys) or '—'}).")
    w(f"- Paramètres : L3 {meta['params']['l3'][0]} graines × {bars_text(meta['params']['l3'][1], cand_l3)} ; "
      f"L4 {meta['params']['l4'][0]} graines × {meta['params']['l4'][1]} mesures.")
    w(f"- Règle : L3, une distance au corpus (plus bas = mieux) qui augmente de plus de {num(result['tolerance'], 2)} **et** dont l'intervalle à "
      f"{int(100 * DELTA_CI)} % du delta (bootstrap par graine, mêmes graines des deux côtés) exclut zéro échoue ; "
      f"L4, P(cible) moyenne sous l'intervalle à {int(100 * L4_CI)} % de la moyenne de base échoue ; « non concluant » et « sans base » ne bloquent pas.")
    w(f"- Plancher de bruit A/A : écart quadratique moyen entre les distances de {sr.SPLITS} partages de la base en deux moitiés disjointes de graines, "
      f"appariées par feel, sous-style tiré et tempo comme le sont les graines rejouées des deux côtés (moitiés de {meta['params']['l3'][0] // 2} graines : plus bruitées que "
      f"l'échantillon entier, donc prudent). Visé : < {num(AA_TARGET, 2)}.")
    fm = result.get("floor_max")
    if fm:
        flag = "" if fm["floor"] < AA_TARGET else f" — **au-dessus de {num(AA_TARGET, 2)}** : un écart de cet ordre se confond avec le tirage des graines : seul l'intervalle du delta tranche (plus de graines, `L3_SEEDS`, le resserre lentement : la couche reste bruitée quand une métrique bascule d'une moitié à l'autre)"
        w(f"- Plancher le plus haut des couches : {num(fm['floor'])} ({fm['scope']} · {GRID_SHORT.get(fm['grid'], fm['grid'])} · {layer_name(fm['metric'])}){flag}.")
    w("")
    if bad:
        w("## Échecs\n")
        for r in bad:
            what = f"{r['scope']} · {GRID_SHORT.get(r['grid'], r['grid'])} · {layer_name(r['metric'])}" if r["level"] == "L3" else f"{r['scope']} · P(cible)"
            figures = f" : {num(r['before']) if r['level'] == 'L3' else pct(r['before'])} → {num(r['after']) if r['level'] == 'L3' else pct(r['after'])}" if r["delta"] is not None else ""
            w(f"- {r['level']} {what}{figures}{' — ' + r['note'] if r['note'] else ''}")
        w("")
    w("## L3 — distance au corpus de référence (plus bas = mieux)\n")
    if l3:
        w("| sous-style | grille | couche | avant | après | delta | IC90 du delta | plancher A/A | verdict |")
        w("|---|---|---|---:|---:|---:|---:|---:|---|")
        for r in l3:
            verdict = f"**{r['verdict']}**" if r["verdict"] == "échoue" else r["verdict"]
            note = f" ({r['note']})" if r["note"] else ""
            ci = "—" if not r.get("ci") else f"[{num(r['ci'][0], 3, True)} ; {num(r['ci'][1], 3, True)}]"
            floor = "—" if r.get("floor") is None else num(r["floor"]) + ("" if r["floor"] < AA_TARGET or r["metric"] == MEAN else " (> " + num(AA_TARGET, 2) + ")")
            w(f"| {scope_name(r['scope'], cand_l3)} | {GRID_SHORT.get(r['grid'], r['grid'])} | {layer_name(r['metric'])} | "
              f"{num(r['before'])} | {num(r['after'])} | {num(r['delta'], 3, True)} | {ci} | {floor} | {verdict}{note} |")
        w("")
    else:
        w("Aucune référence L3 pour cette sélection.\n")
    w("## L4 — juge externe : P(cible) moyenne (plus haut = mieux)\n")
    if l4:
        w("| cible | avant [IC90 de la base] | après | delta | juge avant → après | verdict |")
        w("|---|---:|---:|---:|---|---|")
        for r in l4:
            ci = f" [{pct(r['interval'][0])} ; {pct(r['interval'][1])}]" if r["interval"] else ""
            b, a = r.get("judge", (None, None))
            judge = f"{b or '—'} → {a or '—'}"
            verdict = f"**{r['verdict']}**" if r["verdict"] == "échoue" else r["verdict"]
            note = f" ({r['note']})" if r["note"] and r["verdict"] != "échoue" else ""   # l'intervalle est déjà dans la colonne et dans « Échecs »
            w(f"| `{r['scope']}` | {pct(r['before'])}{ci} | {pct(r['after'])} | {points(r['delta'])} | {judge} | {verdict}{note} |")
        w("")
    else:
        w("Aucune cible du juge pour cette sélection (le profil sans variante n'en a pas ; `--variant` / `--all-exposed` ajoute celles des sous-styles).\n")
    return "\n".join(W)


# ── Programme ──────────────────────────────────────────────────────────────────────────────────

def engine_meta(side: Side, params: dict[str, Any]) -> dict[str, Any]:
    m = er.engine_meta(side.engine_dir, side.engine_bin)
    return {**m, "profiles_dir": str(side.profiles_dir), "params": params}


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0], formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--profile", action="append", required=True, help="profil moteur (id) ; répétable")
    ap.add_argument("--variant", action="append", default=[], help="sous-style `groupe=nom` (ex. sous_style=mambo) ; répétable")
    ap.add_argument("--all-exposed", action="store_true", help="tous les sous-styles que la banque ou le juge connaissent pour le profil")
    ap.add_argument("--engine-dir", type=Path, default=Path("../harmonium"), help="moteur du candidat")
    ap.add_argument("--engine-bin", type=Path, default=None, help="harmonium-cli du candidat (défaut : <moteur>/target/release/harmonium-cli)")
    ap.add_argument("--profiles-dir", type=Path, default=None, help="profils du candidat (défaut : <moteur>/profiles)")
    ap.add_argument("--base-ref", default="main", help="référence git du moteur prise pour base (défaut : main)")
    ap.add_argument("--base-engine-dir", type=Path, default=None, help="extraction du moteur de base (défaut : worktree dédié du cache, à --base-ref)")
    ap.add_argument("--base-engine-bin", type=Path, default=None, help="harmonium-cli de la base (défaut : compilé dans un répertoire de build dédié)")
    ap.add_argument("--base-profiles-dir", type=Path, default=None, help="profils de la base (défaut : <extraction de base>/profiles)")
    ap.add_argument("--refs", type=Path, default=Path("references/styles"))
    ap.add_argument("--soundfont", type=Path, default=None, help="banque du rendu L4 (défaut : <moteur>/assets/GeneralUser-GS.sf2)")
    ap.add_argument("--out", type=Path, default=Path("target/style-check"))
    ap.add_argument("--l3-work", type=Path, default=Path("target/styles_distance"))
    ap.add_argument("--l4-work", type=Path, default=Path("target/judge"))
    ap.add_argument("--l3-seeds", type=int, default=DEFAULT_L3_SEEDS)
    ap.add_argument("--l3-bars", type=er.bars_arg, default=DEFAULT_L3_BARS, help="mesures par graine, ou `air` : un air complet du profil sous chaque grille (défaut)")
    ap.add_argument("--l4-seeds", type=int, default=DEFAULT_L4_SEEDS)
    ap.add_argument("--l4-bars", type=int, default=DEFAULT_L4_BARS)
    ap.add_argument("--ablation-seeds", type=int, default=8)
    ap.add_argument("--ablation-refs", type=int, default=8)
    ap.add_argument("--jobs", type=int, default=3)
    opts = ap.parse_args(argv)

    engine_dir = opts.engine_dir.expanduser().resolve()
    engine_bin = (opts.engine_bin or engine_dir / "target" / "release" / "harmonium-cli").expanduser().resolve()
    if not engine_bin.is_file():
        raise SystemExit(f"binaire du candidat introuvable : {engine_bin} (cargo build --release -p harmonium-cli)")
    cand = Side("candidat", engine_dir, engine_bin, (opts.profiles_dir or engine_dir / "profiles").expanduser().resolve())
    opts.soundfont = (opts.soundfont or engine_dir / "assets" / "GeneralUser-GS.sf2").expanduser().resolve()
    opts.refs, opts.out = opts.refs.resolve(), opts.out.resolve()
    opts.l3_work, opts.l4_work = opts.l3_work.resolve(), opts.l4_work.resolve()
    refs = er.load_refs(opts.refs)
    selected = parse_variants(opts.variant)
    plans = [make_plan(p, refs, selected, opts.all_exposed) for p in dict.fromkeys(opts.profile)]
    for plan in plans:
        if not (cand.profiles_dir / plan.profile / "profile.toml").is_file():
            raise SystemExit(f"profil `{plan.profile}` introuvable dans {cand.profiles_dir}")
    if any(p.l4_keys for p in plans) and not opts.soundfont.is_file():
        raise SystemExit(f"banque de rendu introuvable : {opts.soundfont} (--soundfont)")
    base = resolve_base(opts, engine_dir)
    if any(not (base.profiles_dir / p.profile / "profile.toml").is_file() for p in plans):
        print(f"avertissement : un profil manque à la base ({base.profiles_dir}) : profil nouveau, « sans base »", file=sys.stderr)

    ok = True
    for plan in plans:
        reports = {side.label: collect(side, plan, opts) for side in (base, cand)}
        result = compare(reports["base"], reports["candidat"])
        params = {"l3": [opts.l3_seeds, opts.l3_bars], "l4": [opts.l4_seeds, opts.l4_bars]}
        meta = {"candidat": engine_meta(cand, params), "base": engine_meta(base, params), "params": params}
        text = render(plan, result, meta, reports["candidat"]["l3"]["scopes"])
        out_dir = opts.out / plan.profile
        out_dir.mkdir(parents=True, exist_ok=True)
        (out_dir / "README.md").write_text(text + "\n", encoding="utf-8")
        (out_dir / "result.json").write_text(json.dumps({"profile": plan.profile, "ok": result["ok"], "meta": meta, "rows": result["rows"]},
                                                        ensure_ascii=False, indent=1), encoding="utf-8")
        print(text)
        ok &= result["ok"]
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
