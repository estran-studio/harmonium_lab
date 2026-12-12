"""021/L5b : rééchantillonnage des graines d'une mesure L3 (bruit d'échantillonnage de la distance au corpus).

La distance L3 d'un profil se calcule sur les accumulateurs S1 de **toutes** ses graines (`engine_compare.Measured`). Pour
savoir ce qu'un écart doit au tirage des graines, il faut la distance de sous-ensembles de graines (bootstrap, deux moitiés
disjointes) : refaire `Measured.add` (analyse de chaque mesure, ~40 ms par graine de 176 mesures) à chaque tirage coûterait
des minutes par couple (sous-style, grille). Ici, chaque graine est mesurée **une fois** dans son propre `Measured`, puis un
tirage fusionne les états (`combine` : somme des compteurs, concaténation des listes, somme terme à terme des vecteurs par pas).
La fusion donne le même résumé que l'ajout séquentiel des mêmes graines (`tests/test_seed_resample.py` le vérifie sur de vraies
graines du moteur) ; une graine tirée plusieurs fois compte autant de pièces (ses identifiants sont suffixés par le rang du tirage).
"""

from __future__ import annotations

import math
from collections import Counter
from functools import lru_cache
from pathlib import Path
from typing import Any, Sequence

import numpy as np

from . import engine_compare as ec
from . import engine_distance as ed
from . import engine_report as er

# Vecteurs par pas de grille (somme terme à terme, jamais concaténés) : toute autre liste est une suite d'observations.
VECTORS = frozenset({"step_hits", "vel_step", "vel_step_n", "step_vel"})
# Ensembles d'identifiants de pièces : une graine tirée deux fois compte pour deux pièces.
PIECE_SETS = frozenset({"pieces", "pattern_who", "who"})


def zero_like(name: str, value: Any) -> Any:
    """Élément neutre de `merge_value` pour une valeur de même forme que `value`."""
    if isinstance(value, bool):
        return False
    if isinstance(value, (int, float)):
        return type(value)()
    if isinstance(value, set):
        return set()
    if isinstance(value, Counter):
        return Counter()
    if isinstance(value, dict):
        return {}
    if isinstance(value, list):
        return [type(v)() for v in value] if name in VECTORS else []
    raise TypeError(f"{name} : type d'état non géré ({type(value).__name__})")


def merge_value(name: str, dst: Any, src: Any, tag: str) -> Any:
    """`dst + src` pour une valeur d'accumulateur ; `dst` est modifié sur place, `src` jamais."""
    if isinstance(src, bool):
        return dst or src
    if isinstance(src, (int, float)):
        return dst + src
    if isinstance(src, set):
        dst |= {f"{x}#{tag}" for x in src} if name in PIECE_SETS else src
        return dst
    if isinstance(src, Counter):
        dst.update(src)
        return dst
    if isinstance(src, dict):
        for key, value in src.items():
            if key not in dst:
                dst[key] = zero_like(name, value)
            dst[key] = merge_value(name, dst[key], value, tag)
        return dst
    if isinstance(src, list):
        if name in VECTORS:
            return [a + b for a, b in zip(dst, src)]
        dst.extend(src)
        return dst
    raise TypeError(f"{name} : type d'état non géré ({type(src).__name__})")


def merge_object(dst: Any, src: Any, tag: str) -> None:
    for name, value in vars(src).items():
        setattr(dst, name, merge_value(name, getattr(dst, name), value, tag))


def combine(parts: Sequence[ec.Measured], harmony: bool) -> ec.Measured:
    """Un `Measured` équivalent à l'ajout, dans l'ordre, des graines de `parts` (le rang de chaque part suffixe ses identifiants)."""
    out = ec.Measured(harmony)
    for rank, part in enumerate(parts):
        tag = str(rank)
        for name in ("bass", "comp", "drums", "sync"):
            merge_object(getattr(out, name), getattr(part, name), tag)
        if out.harmony is not None and part.harmony is not None:
            merge_object(out.harmony, part.harmony, tag)
        out.infos.extend(part.infos)
    return out


def measure_seed(piece: Any, info: dict[str, Any], harmony: bool) -> ec.Measured:
    """Une graine dans son propre accumulateur."""
    one = ec.Measured(harmony)
    one.add(piece, info)
    return one


# ── Tirages ────────────────────────────────────────────────────────────────────────────────────

DRAWS = 200            # tirages bootstrap (graines tirées avec remise)
SPLITS = 40            # partages A/A (deux moitiés disjointes des graines)
RESAMPLE_SEED = 1      # mêmes tirages d'indices pour la base et le candidat (un tirage = les mêmes graines des deux côtés)
SUB_STYLE_GROUP = "sous_style"   # groupe de session que le moteur expose pour les sous-styles (`--force-variant sous_style=…`)
MEAN = "mean"


def seed_key(info: dict[str, Any]) -> tuple[str, str, float]:
    """Ce que la graine tire et qui change les mesures : feel détecté (droit / ternaire), sous-style tiré (profil sans variante
    imposée), tempo. Le moteur rejoue les mêmes graines des deux côtés de la règle ; deux moitiés au hasard n'ont pas la même composition."""
    return (info.get("feel") or "", (info.get("session") or {}).get(SUB_STYLE_GROUP, ""), float(info.get("bpm") or 0.0))


def matched_pairs(keys: Sequence[Any]) -> list[tuple[int, int]]:
    """Paires de graines voisines : les graines de même classe (`key[:-1]`, ce que la graine tire de discret) sont classées par `key[-1]`
    (le tempo) et appariées deux à deux ; dans une classe de taille impaire, la graine du milieu reste de côté (ni l'une ni l'autre moitié).
    Une clé qui n'est pas un tuple est un tempo seul (une seule classe)."""
    def classes(key: Any) -> Any:
        return key[:-1] if isinstance(key, tuple) else ()

    by_class: dict[Any, list[int]] = {}
    for i in sorted(range(len(keys)), key=keys.__getitem__):
        by_class.setdefault(classes(keys[i]), []).append(i)
    pairs: list[tuple[int, int]] = []
    for members in by_class.values():
        if len(members) % 2:
            del members[len(members) // 2]
        pairs += [(members[k], members[k + 1]) for k in range(0, len(members), 2)]
    return pairs


def draw_plan(n: int, draws: int = DRAWS, splits: int = SPLITS, keys: Sequence[Any] | None = None
              ) -> tuple[np.ndarray, list[tuple[np.ndarray, np.ndarray]]]:
    """Indices de graines : `draws` tirages de `n` avec remise ; `splits` partages disjoints en deux moitiés de même taille.

    Sans `keys`, les moitiés sont des permutations au hasard (`n // 2` graines chacune). Avec une clé par graine (`seed_key`), elles sont
    **appariées** (`matched_pairs`) : chaque paire de voisines est répartie au hasard entre les deux moitiés, donc les deux moitiés ont
    exactement les mêmes classes (feel, sous-style) et presque le même tempo. Pourquoi : le candidat et la base rejouent les mêmes
    graines, donc la même composition ; deux moitiés au hasard n'ont pas le même mélange, ce qui gonfle le bruit de bien plus que celui
    de la comparaison (mesuré : « mise en place, tempo, swing » de `wjazzd_swing` 0,17 → 0,04 à 16 graines).

    Ne dépend que de `(n, draws, splits, keys)` : la base et le candidat (même nombre de graines) reçoivent les mêmes tirages."""
    rng = np.random.default_rng(RESAMPLE_SEED)
    boot = rng.integers(0, n, size=(draws, n))
    pairs = np.array(matched_pairs(keys), dtype=int).reshape(-1, 2) if keys is not None else None
    if pairs is None or not len(pairs):
        half = n // 2
        cuts = [rng.permutation(n) for _ in range(splits)]
        return boot, [(c[:half], c[half:2 * half]) for c in cuts]
    rows = np.arange(len(pairs))
    flips = [rng.integers(0, 2, size=len(pairs)) for _ in range(splits)]
    return boot, [(pairs[rows, f], pairs[rows, 1 - f]) for f in flips]


def layer_distances(ref: dict[str, Any], summary: dict[str, Any], extra: dict[str, Any], scales: dict[str, Any]) -> dict[str, float | None]:
    """Distance par couche et moyenne des couches mesurées d'un résumé S1 à une référence (même calcul que `engine_report.analyse`)."""
    cmp = ed.compare_style(ref, summary, extra, scales, ed.pair_value)
    out: dict[str, float | None] = {layer: cmp["layers"][layer]["distance"] for layer in ed.LAYERS}
    values = [v for v in out.values() if v is not None]
    out[MEAN] = sum(values) / len(values) if values else None
    return out


@lru_cache(maxsize=2)
def refs_and_scales(refs_dir: str) -> tuple[dict[str, dict[str, Any]], dict[str, Any]]:
    """Références de la banque et échelles (tirées des seules références de profil, comme `engine_report.main`), une fois par processus."""
    refs = er.load_refs(Path(refs_dir))
    base, _subs, _ignored = er.split_refs(refs)
    return refs, ed.compute_scales(list(base.values()))


def _round(x: float | None) -> float | None:
    return None if x is None or math.isnan(x) else round(x, 4)


def noise_job(args: tuple) -> tuple[str, tuple, str, dict[str, Any]]:
    """Processus fils : pour un jeu de graines (profil, variantes imposées, grille) et chaque référence `stems` qu'il sert,
    distance de toutes les graines (`full`), de `draws` tirages bootstrap (`boot`) et de `splits` partages A/A (`aa` : distance de la
    première moitié moins celle de la seconde). Les graines viennent du cache de rendu de `measure_job` (rien n'est rendu ici)."""
    profile, variants, grid, profile_dir, style, engine_bin, engine_dir, seeds, bars, work, stems, refs_dir, draws, splits = args
    try:
        runs = er.render_runs(profile, variants, grid, Path(profile_dir), Path(engine_bin), Path(engine_dir), seeds, bars, Path(work))
    except RuntimeError as exc:
        return profile, variants, grid, {"error": str(exc)}
    harmony = grid == "default"
    parts = [measure_seed(*ec.piece_from_run(run, style), harmony) for run in runs]
    refs, scales = refs_and_scales(str(refs_dir))
    boot, halves = draw_plan(len(parts), draws, splits, [seed_key(p.infos[0]) for p in parts])
    samples: dict[str, dict[str, list[dict[str, float | None]]]] = {stem: {"full": [], "boot": [], "aa": []} for stem in stems}

    def measure(idx: Sequence[int], kind: str) -> None:
        pooled = combine([parts[i] for i in idx], harmony)
        summary, extra = pooled.summary(), pooled.extra()
        for stem in stems:
            samples[stem][kind].append(layer_distances(refs[stem], summary, extra, scales))

    measure(range(len(parts)), "full")
    for idx in boot:
        measure(idx, "boot")
    for first, second in halves:
        measure(first, "aa")
        measure(second, "aa")
    out: dict[str, Any] = {}
    layers = (*ed.LAYERS, MEAN)
    for stem, got in samples.items():
        pairs = list(zip(got["aa"][0::2], got["aa"][1::2]))
        out[stem] = {
            "full": {l: _round(got["full"][0][l]) for l in layers},
            "boot": {l: [_round(d[l]) for d in got["boot"]] for l in layers},
            "aa": {l: [None if a[l] is None or b[l] is None else _round(a[l] - b[l]) for a, b in pairs] for l in layers},
        }
    return profile, variants, grid, out
