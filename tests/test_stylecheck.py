"""021/L5 : règle d'acceptation de `make style-check`, sur des rapports factices (ni moteur, ni modèle, ni son)."""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pytest

from harmonium_lab import stylecheck as sc


# ── Rapports factices ──────────────────────────────────────────────────────────────────────────

DRAWS = 100


def normal(seed: int, sd: float, n: int = DRAWS) -> list[float]:
    return [float(x) for x in np.random.default_rng(seed).normal(0.0, sd, n)]


def l3_scope(default: dict[str, float | None], user: dict[str, float | None] | None = None, variants: dict | None = None,
             error: str | None = None, *, sd: float = 0.005, seed: int = 0, bars: int = 80) -> dict:
    """Un rapport L3 factice. `boot` : la valeur de chaque couche plus un bruit de `sd` propre à (`seed`, couche) : deux rapports de
    même `seed` rejouent les mêmes graines (bruit identique, delta sans bruit) ; des `seed` différentes, un bruit indépendant.
    `aa` : écarts de deux moitiés de la base, d'écart type `2 * sd`."""
    def grid(layers: dict[str, float | None]) -> dict:
        present = [v for v in layers.values() if v is not None]
        mean = sum(present) / len(present) if present else None
        boot = {l: [v + n for n in normal(seed * 1000 + i, sd)] for i, (l, v) in enumerate(sorted(layers.items())) if v is not None}
        boot["mean"] = [float(np.mean(draw)) for draw in zip(*boot.values())] if boot else []
        aa = {l: normal(seed * 1000 + 500 + i, 2 * sd, 40) for i, l in enumerate([*sorted(boot)])}
        return {"mean": mean, "layers": layers, "bars": bars, "boot": boot, "aa": aa}
    grids = {} if error else {"default": grid(default), **({"user": grid(user)} if user else {})}
    return {"variants": variants, "error": error, "grids": grids}


LAYERS = {"bass": 0.30, "comp": 0.40, "drums": 0.50, "timing": 0.20}


def l3(**scopes: dict) -> dict:
    return {"scopes": scopes}


def l4_target(per_seed: list[float], verdict: str = "limite", error: str | None = None) -> dict:
    if error:
        return {"error": error}
    return {"error": None, "verdict": verdict, "why": "ratio 0.5 ; test", "p_mean": sum(per_seed) / len(per_seed),
            "p_per_seed": per_seed, "ratio": 0.5, "ratio_ci90": [0.4, 0.6], "n_refs": 10}


SEEDS = [0.20, 0.24, 0.22, 0.26, 0.21, 0.25, 0.23, 0.22, 0.24, 0.21, 0.23, 0.25, 0.22, 0.24, 0.23, 0.22]
MEAN = sum(SEEDS) / len(SEEDS)


def report(l3_part: dict | None = None, l4_part: dict | None = None) -> dict:
    return {"l3": l3_part or {"scopes": {}}, "l4": {"targets": l4_part or {}}}


def verdicts(result: dict, **where: str) -> list[str]:
    return [r["verdict"] for r in result["rows"] if all(r[k] == v for k, v in where.items())]


# ── L3 ─────────────────────────────────────────────────────────────────────────────────────────

def test_identical_reports_pass() -> None:
    rep = report(l3(afrocuban=l3_scope(LAYERS, LAYERS)), {"gmd_afrocuban:son": l4_target(SEEDS)})
    result = sc.compare(rep, rep)
    assert result["ok"]
    assert {r["verdict"] for r in result["rows"]} == {"passe", "indicatif"}
    assert all(r["delta"] == 0 for r in result["rows"])


def test_l3_degradation_beyond_tolerance_fails_one_layer() -> None:
    base = report(l3(afrocuban=l3_scope(LAYERS)))
    worse = report(l3(afrocuban=l3_scope({**LAYERS, "drums": 0.5501})))
    result = sc.compare(base, worse)
    assert not result["ok"]
    assert verdicts(result, metric="drums") == ["échoue"]
    assert verdicts(result, metric="bass") == ["passe"]


def test_l3_mean_is_informative_only() -> None:
    base = report(l3(afrocuban=l3_scope(LAYERS)))
    # quatre couches à +0,05 : la moyenne bouge de 0,05, aucune couche ne dépasse la tolérance
    cand = report(l3(afrocuban=l3_scope({k: v + 0.05 for k, v in LAYERS.items()})))
    result = sc.compare(base, cand)
    assert result["ok"]
    assert verdicts(result, metric="mean") == ["indicatif"]


def test_l3_degradation_of_exactly_the_tolerance_passes() -> None:
    base = report(l3(afrocuban=l3_scope(LAYERS)))
    edge = report(l3(afrocuban=l3_scope({**LAYERS, "drums": 0.55})))
    assert sc.compare(base, edge)["ok"]


def test_l3_improvement_never_fails() -> None:
    base = report(l3(afrocuban=l3_scope(LAYERS)))
    better = report(l3(afrocuban=l3_scope({k: v - 0.2 for k, v in LAYERS.items()})))
    result = sc.compare(base, better)
    assert result["ok"]
    assert all(r["delta"] < 0 for r in result["rows"])


def test_l3_each_sub_style_and_grid_is_judged_alone() -> None:
    base = report(l3(afrocuban=l3_scope(LAYERS, LAYERS), afrocuban_son=l3_scope(LAYERS, variants={"sous_style": "son"})))
    cand = report(l3(afrocuban=l3_scope(LAYERS, {**LAYERS, "bass": 0.40}), afrocuban_son=l3_scope(LAYERS, variants={"sous_style": "son"})))
    result = sc.compare(base, cand)
    failing = [(r["scope"], r["grid"], r["metric"]) for r in result["rows"] if r["blocking"]]
    assert ("afrocuban", "user", "bass") in failing
    assert all(scope == "afrocuban" and grid == "user" for scope, grid, _ in failing)


def test_l3_layer_lost_by_the_candidate_fails() -> None:
    base = report(l3(afrocuban=l3_scope(LAYERS)))
    cand = report(l3(afrocuban=l3_scope({**LAYERS, "timing": None})))
    result = sc.compare(base, cand)
    assert not result["ok"]
    assert verdicts(result, metric="timing") == ["échoue"]


def test_l3_sub_style_unknown_to_the_base_does_not_block_but_candidate_error_does() -> None:
    new = l3_scope(LAYERS, variants={"sous_style": "mambo"})
    broken = l3_scope({}, error="export moteur en échec : variante inconnue")
    base_without = report(l3(afrocuban=l3_scope(LAYERS), afrocuban_mambo=broken))
    cand = report(l3(afrocuban=l3_scope(LAYERS), afrocuban_mambo=new))
    result = sc.compare(base_without, cand)
    assert result["ok"]
    assert set(verdicts(result, scope="afrocuban_mambo")) == {"sans base"}
    assert not sc.compare(cand, base_without)["ok"]   # l'inverse : le candidat ne sait plus rendre le sous-style


def test_l3_scope_missing_from_the_base_is_without_base() -> None:
    base = report(l3(afrocuban=l3_scope(LAYERS)))
    cand = report(l3(afrocuban=l3_scope(LAYERS), afrocuban_mambo=l3_scope(LAYERS, variants={"sous_style": "mambo"})))
    result = sc.compare(base, cand)
    assert result["ok"]
    assert verdicts(result, scope="afrocuban_mambo") == ["sans base"]


# Règle de bruit (021/L5b) : un écart de plus de 0,05 n'échoue que si l'intervalle à 90 % du delta exclut zéro.

def drums(value: float, **kw: float) -> dict:
    return report(l3(afrocuban=l3_scope({**LAYERS, "drums": value}, **kw)))


def test_l3_noise_alone_passes_even_beyond_the_tolerance() -> None:
    # +0,07 sur la batterie, mais avec 16 graines les distances bougent de ±0,05 d'un tirage à l'autre : IC90 [-0,02 ; +0,16]
    base, cand = drums(0.50, sd=0.05, seed=1), drums(0.57, sd=0.05, seed=2)
    result = sc.compare(base, cand)
    row = next(r for r in result["rows"] if r["metric"] == "drums")
    assert result["ok"] and row["verdict"] == "passe" and not row["blocking"]
    assert row["delta"] == 0.07 and row["ci"][0] < 0 < row["ci"][1]
    assert "dans le bruit" in row["note"]


def test_l3_real_degradation_fails_when_the_interval_excludes_zero() -> None:
    base, cand = drums(0.50, sd=0.01, seed=1), drums(0.60, sd=0.01, seed=2)
    result = sc.compare(base, cand)
    row = next(r for r in result["rows"] if r["metric"] == "drums")
    assert not result["ok"] and row["verdict"] == "échoue" and row["blocking"]
    assert 0 < row["ci"][0] < 0.10 < row["ci"][1]
    assert "exclut zéro" in row["note"]


def test_l3_a_certain_degradation_below_the_tolerance_still_passes() -> None:
    base, cand = drums(0.50, sd=0.001, seed=1), drums(0.54, sd=0.001, seed=2)
    result = sc.compare(base, cand)
    row = next(r for r in result["rows"] if r["metric"] == "drums")
    assert result["ok"] and row["verdict"] == "passe" and row["ci"][0] > 0


def test_l3_the_same_degradation_is_noise_with_few_seeds_and_a_failure_with_many() -> None:
    # même delta (+0,08), même loi ; seule la dispersion des tirages change (peu / beaucoup de graines)
    few = sc.compare(drums(0.50, sd=0.06, seed=1), drums(0.58, sd=0.06, seed=2))
    many = sc.compare(drums(0.50, sd=0.01, seed=1), drums(0.58, sd=0.01, seed=2))
    assert few["ok"] and not many["ok"]


def test_l3_without_draws_a_degradation_beyond_the_tolerance_blocks() -> None:
    def bare(drums_value: float) -> dict:
        scope = l3_scope({**LAYERS, "drums": drums_value})
        for g in scope["grids"].values():
            del g["boot"], g["aa"]
        return report(l3(afrocuban=scope))
    result = sc.compare(bare(0.50), bare(0.56))
    row = next(r for r in result["rows"] if r["metric"] == "drums")
    assert not result["ok"] and row["ci"] is None and "pas d'intervalle" in row["note"]
    assert sc.compare(bare(0.50), bare(0.54))["ok"]


def test_l3_noise_never_excuses_a_layer_when_another_is_judged_alone() -> None:
    base = report(l3(afrocuban=l3_scope(LAYERS, sd=0.05, seed=1)))
    cand = report(l3(afrocuban=l3_scope({**LAYERS, "bass": 0.50, "comp": 0.48}, sd=0.05, seed=2)))   # bass +0,20 : au-delà du bruit
    result = sc.compare(base, cand)
    assert verdicts(result, metric="bass") == ["échoue"]
    assert verdicts(result, metric="comp") == ["passe"]


def test_delta_interval_is_deterministic_recentred_and_checks_its_inputs() -> None:
    base, cand = normal(1, 0.02), normal(2, 0.02)
    lo, hi = sc.delta_interval(0.07, base, cand)
    assert (lo, hi) == sc.delta_interval(0.07, base, cand)
    assert lo < 0.07 < hi and 0.04 < hi - lo < 0.2
    shifted = sc.delta_interval(0.07, [x + 0.3 for x in base], [x + 0.3 for x in cand])   # un biais commun ne décale rien
    assert shifted == (lo, hi)
    assert sc.delta_interval(0.07, [float("nan")] * 50, cand[:50]) is None            # tirages inexploitables
    assert sc.delta_interval(0.07, base[:10], cand[:10]) is None                       # moins de MIN_DRAWS
    with pytest.raises(ValueError, match="incompatibles"):
        sc.delta_interval(0.07, base, cand[:-1])


def test_aa_floor_is_the_root_mean_square_of_half_to_half_differences() -> None:
    assert sc.aa_floor([0.03, -0.03, 0.03, -0.03]) == 0.03
    assert sc.aa_floor([0.01, None, -0.01]) == 0.01
    assert sc.aa_floor([None]) is None and sc.aa_floor([]) is None


def test_compare_reports_the_highest_noise_floor_of_the_layers() -> None:
    rep = report(l3(afrocuban=l3_scope(LAYERS, LAYERS, sd=0.01)))
    worst = sc.compare(rep, rep)["floor_max"]
    assert worst["metric"] in LAYERS and 0.01 < worst["floor"] < 0.04


# ── L4 ─────────────────────────────────────────────────────────────────────────────────────────

def test_mean_interval_is_deterministic_and_contains_the_mean() -> None:
    lo, hi = sc.mean_interval(SEEDS)
    assert (lo, hi) == sc.mean_interval(SEEDS)
    assert lo < MEAN < hi
    assert hi - lo < 0.03


def test_l4_drop_below_the_base_interval_fails() -> None:
    base = report(l4_part={"gmd_afrocuban:son": l4_target(SEEDS)})
    lo, _ = sc.mean_interval(SEEDS)
    below = [x - (MEAN - lo) - 0.01 for x in SEEDS]
    result = sc.compare(base, report(l4_part={"gmd_afrocuban:son": l4_target(below)}))
    assert not result["ok"]
    assert verdicts(result, level="L4") == ["échoue"]


def test_l4_drop_inside_the_base_interval_and_any_rise_pass() -> None:
    base = report(l4_part={"gmd_afrocuban:son": l4_target(SEEDS)})
    lo, _ = sc.mean_interval(SEEDS)
    inside = [x - (MEAN - lo) / 2 for x in SEEDS]
    assert sc.compare(base, report(l4_part={"gmd_afrocuban:son": l4_target(inside)}))["ok"]
    assert sc.compare(base, report(l4_part={"gmd_afrocuban:son": l4_target([x + 0.3 for x in SEEDS])}))["ok"]


def test_l4_inconclusive_verdicts_never_block() -> None:
    low = [0.01] * 16
    for b, c in (("non concluant", "limite"), ("limite", "non concluant"), ("non concluant", "non concluant")):
        result = sc.compare(report(l4_part={"k:x": l4_target(SEEDS, b)}), report(l4_part={"k:x": l4_target(low, c)}))
        assert result["ok"], (b, c)
        assert verdicts(result, level="L4") == ["non concluant"]


def test_l4_candidate_that_cannot_render_blocks_and_base_that_cannot_does_not() -> None:
    ok = {"gmd_afrocuban:mambo": l4_target(SEEDS)}
    broken = {"gmd_afrocuban:mambo": l4_target([], error="harmonium-cli a échoué : variante inconnue")}
    assert not sc.compare(report(l4_part=ok), report(l4_part=broken))["ok"]
    result = sc.compare(report(l4_part=broken), report(l4_part=ok))
    assert result["ok"]
    assert verdicts(result, level="L4") == ["sans base"]


# ── Sélection ──────────────────────────────────────────────────────────────────────────────────

REFS = {
    "afrocuban": {"profile": "gmd_afrocuban", "sources": {}},
    "afrocuban_son": {"profile": "gmd_afrocuban", "sub_style": "son", "sources": {}},
    "afrocuban_mambo": {"profile": "gmd_afrocuban", "sub_style": "mambo", "sources": {}},
    "afrocuban_rumba": {"profile": "gmd_afrocuban", "sub_style": "rumba", "sources": {}},   # sans variante moteur : ignoré
    "reggae": {"profile": "gmd_reggae", "sources": {}},
    "funk": {"profile": "gmd_funk", "sources": {}},
}


def test_parse_variants() -> None:
    assert sc.parse_variants(["sous_style=son", "b=2+a=1"]) == [(("sous_style", "son"),), (("a", "1"), ("b", "2"))]
    with pytest.raises(SystemExit):
        sc.parse_variants(["sous_style"])


def test_plan_profile_alone() -> None:
    plan = sc.make_plan("gmd_afrocuban", REFS, [], False)
    assert plan.l3_stems == ("afrocuban",)
    assert plan.l4_keys == ()   # toutes les cibles du juge de ce profil imposent une variante


def test_plan_selected_variants() -> None:
    plan = sc.make_plan("gmd_afrocuban", REFS, sc.parse_variants(["sous_style=mambo"]), False)
    assert plan.l3_stems == ("afrocuban", "afrocuban_mambo")
    assert plan.l4_keys == ("gmd_afrocuban:mambo",)


def test_plan_all_exposed_takes_every_variant_of_the_profile_only() -> None:
    plan = sc.make_plan("gmd_afrocuban", REFS, [], True)
    assert set(plan.l3_stems) == {"afrocuban", "afrocuban_son", "afrocuban_mambo"}
    assert set(plan.l4_keys) == {f"gmd_afrocuban:{s}" for s in ("son", "cha_cha", "bolero", "mambo", "songo")}


def test_plan_profile_without_variants_has_its_own_target() -> None:
    plan = sc.make_plan("gmd_reggae", REFS, [], False)
    assert plan.l3_stems == ("reggae",)
    assert plan.l4_keys == ("gmd_reggae",)


def test_plan_rejects_unknown_variant_and_empty_selection() -> None:
    with pytest.raises(SystemExit, match="inconnu"):
        sc.make_plan("gmd_afrocuban", REFS, sc.parse_variants(["sous_style=zouk"]), False)
    with pytest.raises(SystemExit):
        sc.make_plan("gmd_rock", REFS, [], False)


# ── Lecture du rapport de L3 et rendu ──────────────────────────────────────────────────────────

def test_read_l3_normalises_engine_report_output(tmp_path: Path) -> None:
    def doc(style: str, variants: dict | None, dist: float) -> dict:
        grid = {"distance": dist, "layers": {l: {"distance": dist} for l in ("bass", "comp", "drums", "timing")}}
        return {"style": style, "profile": "gmd_afrocuban", "engine_variants": variants, "grids": {"default": grid, "user": grid},
                "meta": {"bars_by_grid": {"gmd_afrocuban/default": 80, "gmd_afrocuban/user": 40}}}
    (tmp_path / "gmd_afrocuban.json").write_text(json.dumps(doc("afrocuban", None, 0.3)))
    (tmp_path / "gmd_afrocuban__son.json").write_text(json.dumps(doc("afrocuban_son", {"sous_style": "son"}, 0.4)))
    (tmp_path / "sous_styles.json").write_text(json.dumps({"failures": [
        {"style": "afrocuban_mambo", "engine_variants": [["sous_style", "mambo"]], "error": "ce binaire ne connaît pas `--force-variant`\nsuite"}]}))
    plan = sc.Plan("gmd_afrocuban", ("afrocuban", "afrocuban_son", "afrocuban_mambo", "afrocuban_bolero"), (), ())
    scopes = sc.read_l3(tmp_path, plan)["scopes"]
    assert scopes["afrocuban"]["grids"]["user"]["layers"]["drums"] == 0.3
    assert (scopes["afrocuban"]["grids"]["default"]["bars"], scopes["afrocuban"]["grids"]["user"]["bars"]) == (80, 40)
    assert scopes["afrocuban_son"]["variants"] == {"sous_style": "son"}
    assert "force-variant" in scopes["afrocuban_mambo"]["error"]
    assert scopes["afrocuban_bolero"]["error"].startswith("non mesuré")


def test_noise_jobs_group_the_references_that_share_the_same_seeds(tmp_path: Path) -> None:
    refs = tmp_path / "refs"
    refs.mkdir()
    for stem, extra in {"afrocuban": {}, "afrocuban_son": {"sub_style": "son"}, "afrocuban_mambo": {"sub_style": "mambo"}}.items():
        (refs / f"{stem}.json").write_text(json.dumps({"profile": "gmd_afrocuban", "sources": {}, **extra}))
    scopes = {s: l3_scope(LAYERS, LAYERS, bars=80) for s in ("afrocuban", "afrocuban_son", "afrocuban_mambo")}
    scopes["afrocuban_mambo"] = l3_scope({}, error="export refusé")
    plan = sc.Plan("gmd_afrocuban", tuple(scopes), (), ())
    side = sc.Side("candidat", tmp_path, tmp_path / "bin", tmp_path / "profiles")
    jobs = sc.noise_jobs(side, plan, scopes, refs_dir=refs, work_dir=tmp_path / "w", seeds=32)
    got = {(j[0], j[1], j[2]): (j[10], j[7], j[8]) for j in jobs}   # (profil, variantes, grille) → (références, graines, mesures)
    assert got == {
        ("gmd_afrocuban", (), "default"): (["afrocuban"], 32, 80), ("gmd_afrocuban", (), "user"): (["afrocuban"], 32, 80),
        ("gmd_afrocuban", (("sous_style", "son"),), "default"): (["afrocuban_son"], 32, 80),
        ("gmd_afrocuban", (("sous_style", "son"),), "user"): (["afrocuban_son"], 32, 80),
    }   # le sous-style que le binaire refuse n'est pas rééchantillonné


def test_render_lists_failures_first_and_decimal_commas() -> None:
    base = report(l3(afrocuban=l3_scope(LAYERS)), {"gmd_afrocuban:son": l4_target(SEEDS)})
    cand = report(l3(afrocuban=l3_scope({**LAYERS, "comp": 0.5})), {"gmd_afrocuban:son": l4_target([x - 0.1 for x in SEEDS])})
    result = sc.compare(base, cand)
    side = {"commit": "abc", "working_tree_dirty": False, "tuning_version": 38, "binary": "/b", "profiles_dir": "/p"}
    plan = sc.Plan("gmd_afrocuban", ("afrocuban",), ("gmd_afrocuban:son",), ((("sous_style", "son"),),))
    text = sc.render(plan, result, {"candidat": side, "base": side, "params": {"l3": [16, "air"], "l4": [16, 32]}}, cand["l3"]["scopes"])
    assert text.startswith("# style-check `gmd_afrocuban` : **ÉCHOUE**")
    assert text.index("## Échecs") < text.index("## L3")
    assert "L3 16 graines × un air complet (défaut : 80 mesures)" in text
    assert "| sous-style | grille | couche | avant | après | delta | IC90 du delta | plancher A/A | verdict |" in text
    assert "| `afrocuban` | défaut | comping | 0,400 | 0,500 | +0,100 | [+0,100 ; +0,100] | 0,0" in text
    assert "**échoue** (dégradation > 0,05, IC90 [+0,100 ; +0,100] exclut zéro)" in text
    assert "**échoue**" in text.split("## L4")[1]


def test_render_flags_a_noise_floor_above_the_target() -> None:
    rep = report(l3(afrocuban=l3_scope(LAYERS, sd=0.05)))    # plancher A/A ≈ 0,10
    result = sc.compare(rep, rep)
    side = {"commit": "abc", "working_tree_dirty": False, "tuning_version": 38, "binary": "/b", "profiles_dir": "/p"}
    text = sc.render(sc.Plan("gmd_afrocuban", ("afrocuban",), (), ()), result,
                     {"candidat": side, "base": side, "params": {"l3": [16, 48], "l4": [16, 32]}}, rep["l3"]["scopes"])
    assert "L3 16 graines × 48 mesures" in text
    assert "**au-dessus de 0,03**" in text
    assert "(> 0,03)" in text


# ── Base : extraction du moteur et caches partagés ─────────────────────────────────────────────

def _git(repo: Path, *args: str) -> str:
    import subprocess
    env = {"GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@t", "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@t", "PATH": __import__("os").environ["PATH"]}
    return subprocess.run(["git", "-C", str(repo), *args], check=True, capture_output=True, text=True, env=env).stdout.strip()


def test_base_checkout_follows_the_ref_without_touching_the_candidate(tmp_path: Path) -> None:
    repo = tmp_path / "engine"
    repo.mkdir()
    _git(repo, "init", "-q", "-b", "main")
    (repo / "profile.toml").write_text("v = 1\n")
    _git(repo, "add", ".")
    _git(repo, "commit", "-q", "-m", "un")
    first = _git(repo, "rev-parse", "HEAD")
    dest = tmp_path / "cache" / "base-engine"
    assert sc.ensure_base_checkout(repo, "main", dest) == first
    assert (dest / "profile.toml").read_text() == "v = 1\n"
    _git(repo, "checkout", "-q", "-b", "feat")                 # le candidat avance sur sa branche
    (repo / "profile.toml").write_text("v = 2\n")
    _git(repo, "commit", "-q", "-am", "deux")
    assert sc.ensure_base_checkout(repo, "main", dest) == first
    assert (dest / "profile.toml").read_text() == "v = 1\n"
    _git(repo, "checkout", "-q", "main")                       # main avance : la base suit
    (repo / "profile.toml").write_text("v = 3\n")
    _git(repo, "commit", "-q", "-am", "trois")
    assert sc.ensure_base_checkout(repo, "main", dest) == _git(repo, "rev-parse", "HEAD")
    assert (dest / "profile.toml").read_text() == "v = 3\n"
    with pytest.raises(SystemExit):
        sc.ensure_base_checkout(repo, "absente", dest)


def test_share_cache_links_clips_and_pieces_once(tmp_path: Path) -> None:
    root = tmp_path / "judge"
    a, b = root / "a", root / "b"
    sc.share_cache(a, root)
    sc.share_cache(b, root)
    (a / "clips" / "xx").mkdir()
    (a / "clips" / "xx" / "k.npz").write_bytes(b"1")
    assert (b / "clips" / "xx" / "k.npz").read_bytes() == b"1"
    sc.share_cache(a, root)                                    # idempotent
    assert (root / "_shared" / "pieces").is_dir()


def test_fingerprint_changes_with_binary_and_profile(tmp_path: Path) -> None:
    def side(tag: str, profile_text: str) -> sc.Side:
        d = tmp_path / tag
        (d / "profiles" / "p").mkdir(parents=True, exist_ok=True)
        (d / "profiles" / "p" / "profile.toml").write_text(profile_text)
        (d / "bin").write_bytes(tag.encode())
        return sc.Side(tag, d, d / "bin", d / "profiles")
    refs = tmp_path / "refs"
    refs.mkdir()
    (refs / "x.json").write_text("{}")
    plan = sc.Plan("p", ("x",), (), ())
    fp = lambda s: sc.fingerprint(s, plan, {"k": 1}, refs, None)  # noqa: E731
    assert fp(side("a", "v=1")) == fp(side("a", "v=1"))
    assert fp(side("a", "v=1")) != fp(side("a", "v=2"))
    assert fp(side("a", "v=1")) != fp(side("b", "v=1"))
