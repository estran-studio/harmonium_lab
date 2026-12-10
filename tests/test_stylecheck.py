"""021/L5 : règle d'acceptation de `make style-check`, sur des rapports factices (ni moteur, ni modèle, ni son)."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from harmonium_lab import stylecheck as sc


# ── Rapports factices ──────────────────────────────────────────────────────────────────────────

def l3_scope(default: dict[str, float | None], user: dict[str, float | None] | None = None, variants: dict | None = None,
             error: str | None = None) -> dict:
    def grid(layers: dict[str, float | None]) -> dict:
        present = [v for v in layers.values() if v is not None]
        return {"mean": sum(present) / len(present) if present else None, "layers": layers}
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
        return {"style": style, "profile": "gmd_afrocuban", "engine_variants": variants, "grids": {"default": grid, "user": grid}}
    (tmp_path / "gmd_afrocuban.json").write_text(json.dumps(doc("afrocuban", None, 0.3)))
    (tmp_path / "gmd_afrocuban__son.json").write_text(json.dumps(doc("afrocuban_son", {"sous_style": "son"}, 0.4)))
    (tmp_path / "sous_styles.json").write_text(json.dumps({"failures": [
        {"style": "afrocuban_mambo", "engine_variants": [["sous_style", "mambo"]], "error": "ce binaire ne connaît pas `--force-variant`\nsuite"}]}))
    plan = sc.Plan("gmd_afrocuban", ("afrocuban", "afrocuban_son", "afrocuban_mambo", "afrocuban_bolero"), (), ())
    scopes = sc.read_l3(tmp_path, plan)["scopes"]
    assert scopes["afrocuban"]["grids"]["user"]["layers"]["drums"] == 0.3
    assert scopes["afrocuban_son"]["variants"] == {"sous_style": "son"}
    assert "force-variant" in scopes["afrocuban_mambo"]["error"]
    assert scopes["afrocuban_bolero"]["error"].startswith("non mesuré")


def test_render_lists_failures_first_and_decimal_commas() -> None:
    base = report(l3(afrocuban=l3_scope(LAYERS)), {"gmd_afrocuban:son": l4_target(SEEDS)})
    cand = report(l3(afrocuban=l3_scope({**LAYERS, "comp": 0.5})), {"gmd_afrocuban:son": l4_target([x - 0.1 for x in SEEDS])})
    result = sc.compare(base, cand)
    side = {"commit": "abc", "working_tree_dirty": False, "tuning_version": 38, "binary": "/b", "profiles_dir": "/p"}
    plan = sc.Plan("gmd_afrocuban", ("afrocuban",), ("gmd_afrocuban:son",), ((("sous_style", "son"),),))
    text = sc.render(plan, result, {"candidat": side, "base": side, "params": {"l3": [16, 48], "l4": [16, 32]}}, cand["l3"]["scopes"])
    assert text.startswith("# style-check `gmd_afrocuban` : **ÉCHOUE**")
    assert text.index("## Échecs") < text.index("## L3")
    assert "| `afrocuban` | défaut | comping | 0,400 | 0,500 | +0,100 | **échoue** |" in text
    assert "**échoue**" in text.split("## L4")[1]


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
