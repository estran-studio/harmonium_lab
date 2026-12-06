"""Vote de classement (021/L2) : signaux d'étiquettes croisés × contraintes physiques → style + confiance.

Les règles sont des **données** (`rules.json`). Le code ne connaît aucun style par son nom : il lit des
listes de jetons par groupe d'étiquettes (`tt`, `aa`, `lf`, `ti`, `mx`, `mc`, `pd`, `bn`, `sl`) et des
contraintes (mètre, feel, tempo). Déterministe, sans tirage aléatoire.

Confiance d'un style = `1 - Π (1 - q_g)` sur les groupes `g` qui portent un jeton du style (noisy-OR :
deux sources indépendantes qui s'accordent valent plus qu'une), × facteur physique (mètre, feel, tempo)
× facteur de veto. Un style est retenu si sa confiance atteint `threshold`, s'il l'emporte sur le suivant
d'au moins `margin` et qu'aucun style portant une preuve spécifique (tag Last.fm spécifique, titre, texte
MIDI, nom de style BiaB) n'est au-dessus de lui à seuil atteint.
"""

from __future__ import annotations

import json
import re
from dataclasses import dataclass, field
from functools import lru_cache
from pathlib import Path
from typing import Any

RULES_PATH = Path(__file__).with_name("rules.json")
TAG_MIN = 40  # score Last.fm minimal d'un tag (inchangé depuis S1)
SPECIFIC_GROUPS = ("lf", "ti", "mx", "bn")


@lru_cache(maxsize=1)
def load_rules(path: str | None = None) -> dict[str, Any]:
    return json.loads(Path(path or RULES_PATH).read_text(encoding="utf-8"))


def meter_label(beats_per_bar: float, compound: bool) -> str | None:
    return {
        (4.0, False): "4/4",
        (3.0, False): "3/4",
        (2.0, False): "2/4",
        (3.0, True): "6/8",
        (6.0, True): "12/8",
    }.get((beats_per_bar, compound))


@dataclass
class Signals:
    """Étiquettes disponibles pour une pièce ; tout champ absent = source muette (pas un « non »)."""

    tt: dict[str, int] = field(default_factory=dict)  # jeton tagtraum -> nb de fichiers CD1/CD2/CD2C
    aa_magd: set[str] = field(default_factory=set)
    aa_masd: set[str] = field(default_factory=set)
    lf: dict[str, int] = field(default_factory=dict)  # tag Last.fm minuscule -> valeur 0-100
    ti: str = ""
    mx: str = ""
    mc: list[str] = field(default_factory=list)
    mc_prob: list[float] = field(default_factory=list)
    pd: list[str] = field(default_factory=list)
    bn: str = ""
    sl: set[str] = field(default_factory=set)
    xg: str = ""


@dataclass
class Physical:
    meter: str | None  # "4/4", "3/4", "2/4", "6/8", "12/8"
    bpm: float | None
    feel: str | None  # "straight" | "ternary"


@dataclass
class Decision:
    style: str | None
    confidence: float
    reason: str  # "accepted" ou cause du rejet
    groups: list[str] = field(default_factory=list)
    runner_up: str | None = None
    runner_conf: float = 0.0
    candidates: dict[str, float] = field(default_factory=dict)
    label_top: str | None = None  # style que les étiquettes seules désignent (avant le fichier)
    label_conf: float = 0.0


@lru_cache(maxsize=None)
def _word_pattern(token: str) -> re.Pattern[str]:
    return re.compile(rf"(?<![a-z0-9]){re.escape(token)}(?![a-z0-9])")


def _word(text: str, token: str) -> bool:
    return _word_pattern(token).search(text) is not None


def _norm(text: str) -> str:
    return text.lower()


def label_confidence(
    style: str, sig: Signals, rules: dict[str, Any], only: tuple[str, ...] | None = None
) -> tuple[float, list[str], bool]:
    """(confiance des étiquettes seules, groupes déclenchés, preuve spécifique ?)."""
    spec = rules["styles"][style]
    probs = rules["groups"]
    qs: dict[str, float] = {}

    def on(g: str) -> bool:
        return only is None or g in only

    if on("tt") and spec.get("tt"):
        best = max((sig.tt.get(t, 0) for t in spec["tt"]), default=0)
        if best:
            qs["tt"] = probs["tt"]["p"] + 0.10 if best >= 2 else probs["tt"]["single_file_q"]
    if on("aa") and spec.get("aa"):
        magd = any(t in sig.aa_magd for t in spec["aa"])
        masd = any(t in sig.aa_masd for t in spec["aa"])
        if magd or masd:
            qs["aa"] = probs["aa"]["p"] + (0.10 if magd and masd else 0.0)
    if on("lf") and spec.get("lf"):
        specific = set(spec.get("lf_specific", []))
        vetoes = spec.get("veto_lf", [])
        best_q = 0.0
        for tag, value in sig.lf.items():
            if value < TAG_MIN:
                continue
            hit_specific = any(_word(tag, t) for t in specific)
            hit_generic = tag in spec["lf"] and tag not in specific
            if not (hit_specific or hit_generic):
                continue
            if any(_word(tag, v) for v in vetoes) and not any(tag == t for t in specific):
                continue
            base = 0.85 if hit_specific else probs["lf"]["p"]
            best_q = max(best_q, base * min(1.0, value / 60.0))
        if best_q:
            qs["lf"] = best_q
    for group, text in (("ti", sig.ti), ("mx", sig.mx), ("bn", sig.bn)):
        if on(group) and text and spec.get(group):
            hay = _norm(text)
            if any(_word(hay, t) for t in spec[group]):
                qs[group] = probs[group]["p"]
    if on("mc") and sig.mc and spec.get("mc"):
        by_token = probs["mc"].get("by_genre", {})
        hits = [by_token.get(g, probs["mc"]["p"]) for g in map(_norm, sig.mc) if g in spec["mc"]]
        if hits:
            qs["mc"] = max(hits)
    if on("xg") and sig.xg and spec.get("xg") and _norm(sig.xg) in spec["xg"]:
        qs["xg"] = probs["xg"]["p"]
    if on("pd") and sig.pd and spec.get("pd"):
        hay = [_norm(v) for v in sig.pd]
        if any(t in hay for t in spec["pd"]):
            qs["pd"] = probs["pd"]["p"]
    if on("sl") and sig.sl and spec.get("sl") and sig.sl & set(spec["sl"]):
        qs["sl"] = probs["sl"]["p"]
    if not qs:
        return 0.0, [], False
    miss = 1.0
    for q in qs.values():
        miss *= 1.0 - q
    conf = 1.0 - miss
    # Vetos : genre incompatible déclaré par une source taxonomique ou un tag.
    vetoed = False
    if any(t in sig.tt for t in spec.get("veto_tt", [])):
        vetoed = True
    if any(t in (sig.aa_magd | sig.aa_masd) for t in spec.get("veto_aa", [])):
        vetoed = True
    veto_lf = spec.get("veto_lf", [])
    exact_specific = set(spec.get("lf_specific", []))
    if veto_lf and any(
        v_ >= TAG_MIN and tag not in exact_specific and any(_word(tag, v) for v in veto_lf)
        for tag, v_ in sig.lf.items()
    ):
        vetoed = True
    if vetoed:
        conf *= rules["veto_factor"]
    spec_ev = not spec.get("generic_text") and any(g in qs for g in SPECIFIC_GROUPS)
    return conf, sorted(qs), spec_ev


def physical_factor(
    style: str, phys: Physical, rules: dict[str, Any]
) -> tuple[float, str | None]:
    """(facteur, cause) ; facteur 0 = rejet dur, cause = contrainte violée."""
    spec = rules["styles"][style]
    factor, cause = 1.0, None
    if phys.meter is None or phys.meter not in spec["meter"]:
        return 0.0, "meter"
    feel_ok = spec["feel"] == ["any"] or phys.feel in spec["feel"]
    if not feel_ok:
        if spec.get("feel_hard"):
            return 0.0, "feel"
        factor *= rules["feel_soft_factor"]
        cause = "feel"
    lo, hi = spec["tempo"]
    t = rules["tempo"]
    if phys.bpm is not None and not (lo <= phys.bpm <= hi):
        d = (lo - phys.bpm) / lo if phys.bpm < lo else (phys.bpm - hi) / hi
        if d <= t["soft_ratio"]:
            factor *= t["soft_factor"]
            cause = cause or "tempo"
        elif d <= t["far_ratio"]:
            factor *= t["far_factor"]
            cause = cause or "tempo"
        else:
            return 0.0, "tempo"
    return factor, cause


def label_only(
    sig: Signals, rules: dict[str, Any] | None = None
) -> dict[str, tuple[float, list[str], bool]]:
    """Confiances d'étiquettes par style (> 0 seulement), avant lecture du fichier."""
    rules = rules or load_rules()
    out = {}
    for style in rules["styles"]:
        conf, groups, spec = label_confidence(style, sig, rules)
        if conf > 0:
            out[style] = (conf, groups, spec)
    return out


def decide(
    sig: Signals,
    phys: Physical,
    rules: dict[str, Any] | None = None,
    only: tuple[str, ...] | None = None,
    tiers: tuple[str, ...] | None = None,
) -> Decision:
    rules = rules or load_rules()
    scored: dict[str, tuple[float, list[str], bool]] = {}
    causes: dict[str, str] = {}
    label_top, label_conf = None, 0.0
    for style, spec in rules["styles"].items():
        if tiers is not None and spec["tier"] not in tiers:
            continue
        conf, groups, spec_ev = label_confidence(style, sig, rules, only)
        if conf <= 0:
            continue
        if conf > label_conf:
            label_top, label_conf = style, conf
        factor, cause = physical_factor(style, phys, rules)
        if factor == 0.0:
            causes[style] = cause or "physical"
            continue
        scored[style] = (conf * factor, groups, spec_ev)
    cands = {s: round(v[0], 4) for s, v in scored.items()}
    if not scored:
        if causes:
            best = max(
                causes,
                key=lambda s: label_confidence(s, sig, rules, only)[0],
            )
            top = label_confidence(best, sig, rules, only)[0]
            return Decision(None, round(top, 4), f"physical:{causes[best]}", candidates={}, label_top=best, label_conf=round(top, 4))
        return Decision(None, 0.0, "no_label")
    ok = {s: v for s, v in scored.items() if v[0] >= rules["threshold"]}
    if not ok:
        best = max(scored, key=lambda s: scored[s][0])
        return Decision(
            None, round(scored[best][0], 4), "low_confidence", scored[best][1],
            candidates=cands, label_top=label_top, label_conf=round(label_conf, 4),
        )
    specific = {s: v for s, v in ok.items() if v[2]}
    pool = specific or ok
    ranked = sorted(pool.items(), key=lambda kv: (-kv[1][0], kv[0]))
    top_style, (top_conf, top_groups, _) = ranked[0]
    if len(ranked) > 1 and top_conf - ranked[1][1][0] < rules["margin"]:
        return Decision(
            None, round(top_conf, 4), "ambiguous", top_groups,
            runner_up=ranked[1][0], runner_conf=round(ranked[1][1][0], 4), candidates=cands,
            label_top=label_top, label_conf=round(label_conf, 4),
        )
    run = ranked[1] if len(ranked) > 1 else None
    return Decision(
        top_style, round(top_conf, 4), "accepted", top_groups,
        runner_up=run[0] if run else None, runner_conf=round(run[1][0], 4) if run else 0.0,
        candidates=cands, label_top=label_top, label_conf=round(label_conf, 4),
    )
