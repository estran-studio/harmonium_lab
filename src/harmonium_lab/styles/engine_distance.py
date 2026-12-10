"""Distance généré ↔ banque de référence, par couche (021/L3).

Entrées : le résumé S1 du généré (`engine_compare.Measured.summary()`, même schéma que
`references/styles/<style>.json`) et les JSON de référence. Sorties : métrique par métrique, la
valeur générée, la valeur de chaque source (jamais sommées) et un écart normalisé.

**Écart normalisé** = |généré − référence| / échelle, plafonné à `GAP_CAP`. L'échelle est tirée de la
banque elle-même, jamais d'un style en particulier : pour une grandeur scalaire, l'écart-type, entre
les styles de la banque, de la valeur de chaque style (médiane de ses sources admises ; plancher : 10 % de la valeur typique, pour qu'une grandeur presque constante d'un style à l'autre, comme la part d'anticipations, ne rende pas minuscule toute différence) ; pour une
distribution ou un vecteur (probabilités par pas, parts), la médiane des distances entre styles pris
deux à deux (variation totale pour les distributions, écart absolu moyen pour les vecteurs). 1,0 veut
donc dire « aussi loin que deux styles différents de la banque l'un de l'autre ». Les parts de
couverture et les parts de graines n'ont pas de variante entre styles : échelle fixe (`FIXED_SCALE`).

**Couches** : basse, comping, batterie, mise en place (tempo, swing, écart à la grille, basse−grosse
caisse, comping−caisse claire), harmonie (rythme harmonique, accords distincts, vamp, répétition, qualités, dominantes, degrés,
mode : `harmony_stats`, 021/H1 ; sources temporelles seules, accords annotés avant inférés). Distance d'une couche à une source = moyenne des familles de métriques
(chaque famille = moyenne de ses métriques), pour que dix rôles de batterie ne pèsent pas dix fois le
registre. Distance d'une couche à un style = moyenne, sur les sources admises, de la distance à
chaque source (les sources ne sont jamais mélangées dans un même agrégat statistique).

**Sources admises** pour une couche : directes (`proxy` nul) et de fiabilité `assez` ou `juste` ;
à défaut, les proxys (signalé : `proxy_only`). Les mesures de micro-timing d'une source séquencée
(`quantized_source`) et la mise en place d'une source non informative sont écartées.
"""

from __future__ import annotations

import math
import statistics
from dataclasses import dataclass, field
from typing import Any, Callable

GAP_CAP = 4.0
FIXED_SCALE = {"share": 0.25}
SCALE_FLOOR = 0.1
LAYERS = ("bass", "comp", "drums", "timing", "harmony")
LAYER_LABELS = {"bass": "basse", "comp": "comping", "drums": "batterie", "timing": "mise en place, tempo, swing", "harmony": "harmonie"}
DEGREE_CLASSES = ("root", "third", "fifth", "seventh", "other_chord_tone", "scale_step", "chromatic")
ROLES = ("kick", "snare", "sidestick", "hat_closed", "hat_pedal", "hat_open", "ride", "ride_bell", "crash", "tom")
STEP_ROLES = ("kick", "snare", "hat_closed", "hat_pedal", "hat_open", "ride")
LAGS = ("lag_1", "lag_2", "lag_4", "lag_8")


def dig(d: Any, path: str, default: Any = None) -> Any:
    """`dig(s, "a.b.c")` : valeur imbriquée, `default` si une clé manque ou vaut `None`."""
    cur = d
    for key in path.split("."):
        if not isinstance(cur, dict) or key not in cur or cur[key] is None:
            return default
        cur = cur[key]
    return cur


def dominant_grid(layer: dict[str, Any]) -> str | None:
    grids = layer.get("grids") or {}
    return max(grids, key=grids.get) if grids else None


def _num(x: Any) -> float | None:
    return float(x) if isinstance(x, (int, float)) and not isinstance(x, bool) and not math.isnan(x) else None


# ── Extracteurs : (couche → valeur) ─────────────────────────────────────────────────────────────
# Une valeur est un scalaire (`float`), une distribution (`dict[str, float]`) ou un vecteur étiqueté
# `(étiquette, [float…])` : deux vecteurs ne se comparent que s'ils ont la même étiquette (même grille).

def scalar(path: str) -> Callable[[dict, dict], float | None]:
    return lambda layer, _all: _num(dig(layer, path))


def dist(path: str, classes: tuple[str, ...] | None = None) -> Callable[[dict, dict], dict[str, float] | None]:
    def get(layer: dict, _all: dict) -> dict[str, float] | None:
        d = dig(layer, path)
        if not isinstance(d, dict):
            return None
        keys = classes or tuple(k for k in d if k not in ("n", "note", "definition") and _num(d[k]) is not None)
        out = {k: float(d[k]) for k in keys if _num(d.get(k)) is not None}
        if classes is None and not out:
            return None
        return out if out and (classes is None or len(out) == len(classes)) else None
    return get


def lags(path: str) -> Callable[[dict, dict], tuple[str, list[float]] | None]:
    def get(layer: dict, _all: dict) -> tuple[str, list[float]] | None:
        vals = [_num(dig(layer, f"{path}.{k}.same_share")) for k in LAGS]
        return ("lags 1/2/4/8", vals) if all(v is not None for v in vals) else None  # type: ignore[arg-type]
    return get


def step_vector(layer: dict, _all: dict) -> tuple[str, list[float]] | None:
    label = dominant_grid(layer)
    vec = (layer.get("step_probability") or {}).get(label) if label else None
    return (label, [float(v) for v in vec]) if vec else None


def step_role(role: str) -> Callable[[dict, dict], tuple[str, list[float]] | None]:
    def get(layer: dict, _all: dict) -> tuple[str, list[float]] | None:
        label = dominant_grid(layer)
        by_role = (layer.get("step_probability_by_role") or {}).get(label) if label else None
        if by_role is None:
            return None
        vec = by_role.get(role)
        n = len(next(iter(by_role.values()), []))
        return (label, [float(v or 0.0) for v in vec] if vec else [0.0] * n)
    return get


def register_spread(path: str) -> Callable[[dict, dict], float | None]:
    def get(layer: dict, _all: dict) -> float | None:
        hi, lo = _num(dig(layer, f"{path}.p95")), _num(dig(layer, f"{path}.p5"))
        return None if hi is None or lo is None else hi - lo
    return get


def per_role_hits(role: str) -> Callable[[dict, dict], float | None]:
    def get(layer: dict, _all: dict) -> float | None:
        hits = layer.get("hits_per_bar_by_role")
        return None if hits is None else float(hits.get(role, 0.0))
    return get


def role_velocity(role: str) -> Callable[[dict, dict], float | None]:
    def get(layer: dict, _all: dict) -> float | None:
        v = layer.get("velocity_by_role") or {}
        d = v.get(role)
        return _num(d.get("mean")) if isinstance(d, dict) and (d.get("n") or 0) >= 30 else None
    return get


def pattern_coverage(list_key: str) -> Callable[[dict, dict], float | None]:
    """Référence : part des mesures non vides couverte par les motifs les plus vus de la banque."""
    def get(layer: dict, _all: dict) -> float | None:
        pats = layer.get(list_key)
        n = layer.get("bars_non_empty")
        if not pats or not n:
            return None
        return min(1.0, sum(p["bars"] for p in pats) / n)
    return get


def stack_coverage(layer: dict, _all: dict) -> float | None:
    top = dig(layer, "voicing_stacks.top")
    return min(1.0, sum(t["share"] for t in top)) if top else None


def tempo_range_target(layers: dict, _all: dict) -> float | None:
    """Cible de la part de graines dans [p10, p90] de la référence : 0,8 par construction des centiles."""
    return 0.8 if tempo_median(layers) is not None else None


def feel_ternary_share(layer: dict, _all: dict) -> float | None:
    grids = layer.get("grids") or {}
    total = sum(grids.values())
    return sum(v for k, v in grids.items() if "ternaire" in k) / total if total else None


def swing_position(layers: dict) -> float | None:
    for name in ("drums", "comp", "bass"):
        v = _num(dig(layers.get(name) or {}, "swing_offbeat_position.p50"))
        if v is not None and (dig(layers.get(name), "swing_offbeat_position.n") or 0) >= 3:
            return v
    return None


def tempo_median(layers: dict) -> float | None:
    for name in ("drums", "comp", "bass"):
        v = _num(dig(layers.get(name) or {}, "tempo_bpm.p50"))
        if v is not None:
            return v
    return None


def timing_stat(layer_name: str, path: str) -> Callable[[dict, dict], float | None]:
    """Écart à la grille d'une couche (une source séquencée n'a plus ces champs : voir `human_only`)."""
    def get(layers: dict, _all: dict) -> float | None:
        layer = layers.get(layer_name)
        return _num(dig(layer, path)) if layer else None
    return get


def role_ms(role: str) -> Callable[[dict, dict], float | None]:
    def get(layers: dict, _all: dict) -> float | None:
        layer = layers.get("drums")
        return _num(dig(layer, f"role_signed_ms_vs_grid.{role}.median")) if layer else None
    return get



def sync_stat(path: str) -> Callable[[dict, dict], float | None]:
    def get(layers: dict, _all: dict) -> float | None:
        s = layers.get("sync")
        if not s or not s.get("informative"):
            return None
        return _num(dig(s, path))
    return get


# ── Métriques ──────────────────────────────────────────────────────────────────────────────────

@dataclass(frozen=True)
class Metric:
    key: str
    layer: str
    family: str
    label: str
    kind: str                                   # scalar | dist | vec | share
    get: Callable[[dict, dict], Any]            # (couche ou `layers` pour `timing`, tout le résumé)
    pair: str | None = None                     # métrique de couverture : `bass.patterns` etc. (généré lu dans l'accumulateur)
    unit: str = ""


def _m(key: str, layer: str, family: str, label: str, kind: str, get: Callable, unit: str = "",
       pair: str | None = None) -> Metric:
    return Metric(key, layer, family, label, kind, get, pair, unit)


def build_metrics() -> list[Metric]:
    M: list[Metric] = []
    # Basse
    M += [
        _m("bass.notes_per_bar", "bass", "rythme", "notes par mesure (moyenne)", "scalar", scalar("notes_per_bar.mean"), "notes"),
        _m("bass.step_probability", "bass", "rythme", "probabilité d'attaque par pas", "vec", step_vector),
        _m("bass.pattern_coverage", "bass", "rythme", "mesures couvertes par les motifs x/. de la banque", "share",
           pattern_coverage("rhythm_patterns"), "part", pair="bass.patterns"),
        _m("bass.repetition_rhythm", "bass", "répétition", "répétition du rythme (retards 1, 2, 4, 8)", "vec", lags("repetition_rhythm")),
        _m("bass.repetition_contour", "bass", "répétition", "répétition rythme + contour (retards 1, 2, 4, 8)", "vec", lags("repetition_rhythm_and_contour")),
        _m("bass.degrees_downbeat", "bass", "degrés", "degrés au premier temps", "dist", dist("degrees.downbeat", DEGREE_CLASSES)),
        _m("bass.degrees_beat", "bass", "degrés", "degrés aux autres temps", "dist", dist("degrees.beat", DEGREE_CLASSES)),
        _m("bass.degrees_offbeat", "bass", "degrés", "degrés hors temps", "dist", dist("degrees.offbeat", DEGREE_CLASSES)),
        _m("bass.interval_to_root", "bass", "degrés", "intervalle à la fondamentale", "dist", dist("interval_to_chord_root.shares")),
        _m("bass.approach", "bass", "degrés", "approche de l'accord suivant", "dist", dist("approach_to_next_chord")),
        _m("bass.arrival", "bass", "degrés", "arrivée sur un changement d'accord", "dist", dist("arrival_on_chord_change")),
        _m("bass.melodic_intervals", "bass", "degrés", "intervalles mélodiques", "dist", dist("intervals.shares")),
        _m("bass.register_p50", "bass", "registre", "registre, médiane", "scalar", scalar("register_midi.p50"), "MIDI"),
        _m("bass.register_spread", "bass", "registre", "registre, étendue p5–p95", "scalar", register_spread("register_midi"), "demi-tons"),
        _m("bass.duration_p50", "bass", "durée", "durée médiane", "scalar", scalar("duration_beats.p50"), "temps"),
        _m("bass.legato_p50", "bass", "durée", "durée / temps jusqu'à l'attaque suivante, médiane", "scalar", scalar("legato_ratio.p50")),
        _m("bass.staccato_share", "bass", "durée", "part de notes détachées (< 0,5)", "scalar", scalar("legato_ratio.staccato_share_lt_0_5"), "part"),
        _m("bass.velocity_mean", "bass", "vélocité", "vélocité moyenne", "scalar", lambda l, a: _num(l.get("velocity", {}).get("mean")) if l.get("velocity", {}).get("available") else None, "MIDI"),
        _m("bass.velocity_sd", "bass", "vélocité", "vélocité, écart type", "scalar", lambda l, a: _num(l.get("velocity", {}).get("sd")) if l.get("velocity", {}).get("available") else None, "MIDI"),
    ]
    # Comping
    M += [
        _m("comp.attacks_per_bar", "comp", "rythme", "attaques par mesure (moyenne)", "scalar", scalar("attacks_per_bar.mean"), "attaques"),
        _m("comp.step_probability", "comp", "rythme", "probabilité d'attaque par pas", "vec", step_vector),
        _m("comp.pattern_coverage", "comp", "rythme", "mesures couvertes par les motifs x/. de la banque", "share",
           pattern_coverage("rhythm_patterns"), "part", pair="comp.patterns"),
        _m("comp.offbeat_share", "comp", "rythme", "part d'attaques hors temps", "scalar", scalar("offbeat_attack_share"), "part"),
        _m("comp.anticipation_share", "comp", "rythme", "part d'anticipations (dernière croche)", "scalar", scalar("anticipation_share.value"), "part"),
        _m("comp.repetition_rhythm", "comp", "répétition", "répétition du rythme (retards 1, 2, 4, 8)", "vec", lags("repetition_rhythm")),
        _m("comp.repetition_pitch", "comp", "répétition", "répétition rythme + classes de hauteur (retards 1, 2, 4, 8)", "vec", lags("repetition_rhythm_and_pitch_classes")),
        _m("comp.notes_per_attack", "comp", "voicing", "notes par attaque", "dist", dist("notes_per_attack.shares")),
        _m("comp.span", "comp", "voicing", "étendue d'un voicing, médiane", "scalar", scalar("span_semitones.p50"), "demi-tons"),
        _m("comp.stack_coverage", "comp", "voicing", "attaques multi-notes dans les empilements les plus vus de la banque", "share",
           stack_coverage, "part", pair="comp.stacks"),
        _m("comp.third", "comp", "voicing", "tierce présente", "scalar", scalar("voicing_vs_chord.third_present"), "part"),
        _m("comp.seventh", "comp", "voicing", "septième présente", "scalar", scalar("voicing_vs_chord.seventh_present"), "part"),
        _m("comp.root", "comp", "voicing", "fondamentale présente", "scalar", scalar("voicing_vs_chord.root_present"), "part"),
        _m("comp.third_and_seventh", "comp", "voicing", "tierce et septième ensemble", "scalar", scalar("voicing_vs_chord.third_and_seventh"), "part"),
        _m("comp.tension", "comp", "voicing", "tension diatonique présente", "scalar", scalar("voicing_vs_chord.scale_tension_present"), "part"),
        _m("comp.interval_to_root", "comp", "voicing", "intervalles à la fondamentale présents", "dist", dist("voicing_vs_chord.interval_to_root_presence")),
        _m("comp.register_mean", "comp", "registre", "registre moyen d'un voicing, médiane", "scalar", scalar("register_midi.mean.p50"), "MIDI"),
        _m("comp.register_low", "comp", "registre", "note la plus grave, médiane", "scalar", scalar("register_midi.lowest.p50"), "MIDI"),
        _m("comp.register_high", "comp", "registre", "note la plus aiguë, médiane", "scalar", scalar("register_midi.highest.p50"), "MIDI"),
        _m("comp.duration_p50", "comp", "durée", "durée médiane", "scalar", scalar("duration_beats.p50"), "temps"),
        _m("comp.duration_over_gap", "comp", "durée", "durée / écart à l'attaque suivante, médiane", "scalar", scalar("duration_over_gap.p50")),
        _m("comp.staccato_share", "comp", "durée", "part d'attaques détachées (< 0,5)", "scalar", scalar("duration_over_gap.staccato_share_lt_0_5"), "part"),
        _m("comp.velocity_mean", "comp", "vélocité", "vélocité moyenne", "scalar", lambda l, a: _num(l.get("velocity", {}).get("mean")) if l.get("velocity", {}).get("available") else None, "MIDI"),
        _m("comp.velocity_sd", "comp", "vélocité", "vélocité, écart type", "scalar", lambda l, a: _num(l.get("velocity", {}).get("sd")) if l.get("velocity", {}).get("available") else None, "MIDI"),
        _m("comp.ghost_share", "comp", "vélocité", "notes fantômes (< 60 % de la médiane)", "scalar", lambda l, a: _num(l.get("velocity", {}).get("ghost_note_share_lt_60pct_of_median")) if l.get("velocity", {}).get("available") else None, "part"),
    ]
    # Batterie
    for role in ROLES:
        M.append(_m(f"drums.hits_{role}", "drums", "densité", f"coups par mesure : {role}", "scalar", per_role_hits(role), "coups"))
    for role in STEP_ROLES:
        M.append(_m(f"drums.steps_{role}", "drums", "figures", f"probabilité par pas : {role}", "vec", step_role(role)))
    M += [
        _m("drums.timekeeper", "drums", "figures", "rôle qui porte la pulsation", "dist", dist("timekeeper")),
        _m("drums.timekeeper_figure", "drums", "figures", "figure de la pulsation", "dist", dist("timekeeper_figure")),
        _m("drums.kick_coverage", "drums", "figures", "mesures couvertes par les motifs de grosse caisse de la banque", "share",
           pattern_coverage("kick_patterns"), "part", pair="drums.kick_pat"),
        _m("drums.snare_coverage", "drums", "figures", "mesures couvertes par les motifs de caisse claire de la banque", "share",
           pattern_coverage("snare_patterns"), "part", pair="drums.snare_pat"),
        _m("drums.kick_snare_coverage", "drums", "figures", "mesures couvertes par les couples grosse caisse / caisse claire de la banque", "share",
           pattern_coverage("kick_snare_patterns"), "part", pair="drums.ks_pat"),
        _m("drums.repetition", "drums", "répétition", "répétition du couple grosse caisse / caisse claire (retards 1, 2, 4, 8)", "vec", lags("repetition_kick_snare")),
    ]
    for role in ("kick", "snare", "hat_closed", "hat_pedal", "hat_open", "ride", "crash", "tom"):
        M.append(_m(f"drums.velocity_{role}", "drums", "vélocité", f"vélocité moyenne : {role}", "scalar", role_velocity(role), "MIDI"))
    # Mise en place : opère sur `layers` (tout le résumé d'une source)
    M += [
        _m("timing.tempo_p50", "timing", "tempo", "tempo, médiane", "scalar", lambda L, a: tempo_median(L), "BPM"),
        _m("timing.tempo_in_range", "timing", "tempo", "graines dans la plage p10–p90 de la référence", "share", tempo_range_target, "part"),
        _m("timing.swing", "timing", "swing", "position de la croche retardée, médiane", "scalar", lambda L, a: swing_position(L)),
        _m("timing.ternary_share", "timing", "swing", "pièces en grille ternaire", "scalar", lambda L, a: next((feel_ternary_share(L[n], a) for n in ("drums", "comp", "bass") if n in L), None), "part"),
        _m("timing.bass_sd", "timing", "écart à la grille", "basse : écart à la grille, écart type", "scalar", timing_stat("bass", "timing_to_grid.signed_ms.sd"), "ms"),
        _m("timing.bass_median", "timing", "écart à la grille", "basse : écart à la grille, médiane", "scalar", timing_stat("bass", "timing_to_grid.signed_ms.p50"), "ms"),
        _m("timing.comp_sd", "timing", "écart à la grille", "comping : écart à la grille, écart type", "scalar", timing_stat("comp", "timing_to_grid.signed_ms.sd"), "ms"),
        _m("timing.comp_median", "timing", "écart à la grille", "comping : écart à la grille, médiane", "scalar", timing_stat("comp", "timing_to_grid.signed_ms.p50"), "ms"),
        _m("timing.drums_sd", "timing", "écart à la grille", "batterie : écart à la grille, écart type", "scalar", timing_stat("drums", "timing_to_grid.signed_ms.sd"), "ms"),
        _m("timing.drums_median", "timing", "écart à la grille", "batterie : écart à la grille, médiane", "scalar", timing_stat("drums", "timing_to_grid.signed_ms.p50"), "ms"),
    ]
    for role in ("kick", "snare", "hat_closed"):
        M.append(_m(f"timing.role_{role}", "timing", "écart à la grille", f"{role} : écart médian à la grille", "scalar", role_ms(role), "ms"))
    M += [
        _m("timing.bass_kick_p50", "timing", "synchro", "basse − grosse caisse, médiane", "scalar", sync_stat("bass_minus_kick_ms.p50"), "ms"),
        _m("timing.bass_kick_sd", "timing", "synchro", "basse − grosse caisse, écart type", "scalar", sync_stat("bass_minus_kick_ms.sd"), "ms"),
        _m("timing.comp_snare_p50", "timing", "synchro", "comping − caisse claire, médiane", "scalar", sync_stat("comp_minus_snare_ms.p50"), "ms"),
        _m("timing.comp_snare_sd", "timing", "synchro", "comping − caisse claire, écart type", "scalar", sync_stat("comp_minus_snare_ms.sd"), "ms"),
    ]
    # Harmonie (021/H1) : grille d'accords relative à la tonique ; le résumé est celui de `harmony_stats.HarmonyAcc` (sources temporelles seules).
    M += [
        _m("harmony.changes_per_bar", "harmony", "rythme harmonique", "changements d'accord par mesure (médiane)", "scalar", scalar("rhythm.changes_per_bar.p50"), "changements"),
        _m("harmony.chord_length", "harmony", "rythme harmonique", "durée des accords (mesures par accord)", "dist", dist("rhythm.chord_length_bars")),
        _m("harmony.distinct_16", "harmony", "variété", "accords distincts sur 16 mesures (médiane)", "scalar", scalar("distinct_chords.per_16.p50"), "accords"),
        _m("harmony.distinct_32", "harmony", "variété", "accords distincts sur 32 mesures (médiane)", "scalar", scalar("distinct_chords.per_32.p50"), "accords"),
        _m("harmony.vamp_share", "harmony", "variété", "fenêtres de 8 mesures sur ≤ 2 accords", "scalar", scalar("vamp.window_share"), "part"),
        _m("harmony.repeat_8", "harmony", "variété", "répétition de l'accord à 8 mesures", "scalar", scalar("sections.repeat_at_lag.8"), "part"),
        _m("harmony.repeat_16", "harmony", "variété", "répétition de l'accord à 16 mesures", "scalar", scalar("sections.repeat_at_lag.16"), "part"),
        _m("harmony.qualities", "harmony", "accords", "qualités d'accord (part du temps)", "dist", dist("qualities.by_class")),
        _m("harmony.dominant_share", "harmony", "accords", "part d'accords de dominante", "scalar", scalar("harmony.dominant_chord_share"), "part"),
        _m("harmony.secondary_dominant", "harmony", "accords", "part de dominantes secondaires", "scalar", scalar("harmony.secondary_dominant_share"), "part"),
        _m("harmony.degrees", "harmony", "tonalité", "degrés des accords (part du temps)", "dist", dist("degrees")),
        _m("harmony.chromatic", "harmony", "tonalité", "part du temps sur des racines hors gamme", "scalar", scalar("harmony.chromatic_root_share"), "part"),
        _m("harmony.minor", "harmony", "tonalité", "part de pièces en mode mineur", "scalar", scalar("mode.minor"), "part"),
    ]
    return M


METRICS = build_metrics()


# ── Sources admises ────────────────────────────────────────────────────────────────────────────

def layer_reliability(src: dict[str, Any], layer: str) -> str | None:
    names = ("bass", "comp", "drums") if layer == "timing" else (layer,)
    rel = [src[n]["reliability"] for n in names if n in src and "reliability" in src[n]]
    order = {"assez": 2, "juste": 1, "peu": 0}
    return min(rel, key=lambda r: order.get(r, 0)) if rel else None


def eligible_sources(ref: dict[str, Any], layer: str) -> tuple[list[str], bool]:
    """(identifiants admis, `proxy_only`) pour une couche d'un style."""
    direct, proxy = [], []
    for sid, src in sorted(ref["sources"].items()):
        rel = layer_reliability(src, layer)
        if rel is None:
            continue
        if layer == "timing" and not any(n in src for n in ("bass", "comp", "drums")):
            continue
        (direct if not src.get("proxy") else proxy).append((sid, rel))
    good = [sid for sid, rel in direct if rel in ("assez", "juste")]
    if good:
        return good, False
    fallback = [sid for sid, rel in direct + proxy if rel in ("assez", "juste")]
    return fallback, bool(fallback)


def source_view(src: dict[str, Any], metric: Metric) -> dict[str, Any]:
    """Ce que l'extracteur voit d'une source : sa couche, ou tout son résumé pour la mise en place."""
    return src if metric.layer == "timing" else (src.get(metric.layer) or {})


SEQUENCED_SHARE = 0.5


def human_only(src: dict[str, Any]) -> dict[str, Any]:
    """Source de référence sans le micro-timing d'une couche séquencée : `quantized_source`, ou plus de la
    moitié des attaques à moins de 0,05 pas de la grille (LMD, RWC, Dubroom : MIDI séquencés ou quantifiés, dont
    l'écart nul n'est pas une mise en place humaine)."""
    out = dict(src)
    for name in ("bass", "comp", "drums"):
        layer = src.get(name)
        if not layer:
            continue
        t = layer.get("timing_to_grid") or {}
        if t.get("quantized_source") or (t.get("quantized_share") or 0.0) > SEQUENCED_SHARE:
            out[name] = {k: v for k, v in layer.items() if k not in ("timing_to_grid", "role_signed_ms_vs_grid")}
    return out


def value_of(metric: Metric, view: dict[str, Any], whole: dict[str, Any]) -> Any:
    if metric.layer != "timing" and not view:
        return None
    return metric.get(view, whole)


# ── Distances ──────────────────────────────────────────────────────────────────────────────────

def distance(kind: str, a: Any, b: Any) -> float | None:
    if a is None or b is None:
        return None
    if kind in ("scalar", "share"):
        return abs(a - b)
    if kind == "dist":
        keys = set(a) | set(b)
        return 0.5 * sum(abs(a.get(k, 0.0) - b.get(k, 0.0)) for k in keys)
    if kind == "vec":
        if a[0] != b[0] or len(a[1]) != len(b[1]) or not a[1]:
            return None
        return sum(abs(x - y) for x, y in zip(a[1], b[1])) / len(a[1])
    raise ValueError(kind)


def compute_scales(refs: list[dict[str, Any]]) -> dict[str, dict[str, Any]]:
    """Échelle par métrique, depuis la banque : scalaires, écart type des valeurs de style (médiane de ses sources admises) ;
    distributions et vecteurs, médiane des distances entre styles, chaque paire de styles valant la médiane des distances
    entre leurs sources (ne dépend ni de l'ordre ni du nombre des sources : avec la banque agrandie, la première source de
    chaque style était Groove2Groove, aux motifs presque identiques d'un style à l'autre, et l'échelle s'effondrait)."""
    scales: dict[str, dict[str, Any]] = {}
    for m in METRICS:
        per_style: list[Any] = []
        for ref in refs:
            sids, _ = eligible_sources(ref, m.layer)
            vals = [v for sid in sids
                    if (v := value_of(m, source_view(hv := human_only(ref["sources"][sid]), m), hv)) is not None]
            if not vals:
                continue
            if m.kind in ("scalar", "share"):
                per_style.append(statistics.median(vals))
            else:
                per_style.append(vals)
        if m.key == "timing.tempo_in_range":
            scales[m.key] = {"scale": FIXED_SCALE["share"], "basis": "fixe", "n_styles": len(per_style)}
            continue
        if m.kind == "share":
            scales[m.key] = {"scale": FIXED_SCALE["share"], "basis": "fixe", "n_styles": len(per_style)}
            continue
        scale, basis = None, ""
        if m.kind == "scalar" and len(per_style) >= 3:
            floor = SCALE_FLOOR * sum(abs(v) for v in per_style) / len(per_style)
            scale, basis = max(statistics.pstdev(per_style), floor), "écart type entre styles (plancher : 10 % de la valeur typique)"
        elif m.kind in ("dist", "vec") and len(per_style) >= 3:
            ds = []
            for i, a in enumerate(per_style):
                for b in per_style[i + 1:]:
                    pair = [d for x in a for y in b if (d := distance(m.kind, x, y)) is not None]
                    if pair:
                        ds.append(statistics.median(pair))
            if len(ds) >= 3:
                scale, basis = statistics.median(ds), "distance médiane entre styles"
        scales[m.key] = {"scale": scale if scale and scale > 1e-9 else None, "basis": basis, "n_styles": len(per_style)}
    return scales


def gap(scale: float | None, d: float | None) -> float | None:
    if d is None or not scale:
        return None
    return min(GAP_CAP, d / scale)


@dataclass
class MetricResult:
    metric: Metric
    generated: Any
    per_source: dict[str, dict[str, Any]] = field(default_factory=dict)   # sid → {value, distance, gap}
    note: str | None = None

    def mean_gap(self) -> float | None:
        gaps = [v["gap"] for v in self.per_source.values() if v["gap"] is not None]
        return sum(gaps) / len(gaps) if gaps else None

    def mean_raw_gap(self) -> float | None:
        """Moyenne des écarts non plafonnés : sert à classer les écarts, le plafond servant aux moyennes de couche."""
        gaps = [v["gap_raw"] for v in self.per_source.values() if v.get("gap_raw") is not None]
        return sum(gaps) / len(gaps) if gaps else None


def compare_style(ref: dict[str, Any], gen_summary: dict[str, Any], gen_extra: dict[str, Any],
                  scales: dict[str, dict[str, Any]], bank_pair: Callable[[Metric, dict, dict], Any]) -> dict[str, Any]:
    """Tous les écarts d'un style : métriques, couches, sources."""
    results: dict[str, MetricResult] = {}
    eligible = {layer: eligible_sources(ref, layer) for layer in LAYERS}
    for m in METRICS:
        sids, _ = eligible[m.layer]
        view_gen = source_view(gen_summary, m)
        if m.pair:
            gen_value = None   # dépend de la source : calculé par source
        else:
            gen_value = value_of(m, view_gen, gen_summary)
            if m.key == "timing.tempo_in_range":
                gen_value = None
        res = MetricResult(m, gen_value)
        for sid in sids:
            src = human_only(ref["sources"][sid])
            view = source_view(src, m)
            ref_value = value_of(m, view, src)
            if ref_value is None:
                continue
            g = gen_value
            if m.pair:
                g = bank_pair(m, view, gen_extra)
            elif m.key == "timing.tempo_in_range":
                t = dig(src.get("drums") or src.get("comp") or src.get("bass") or {}, "tempo_bpm")
                bpms = gen_extra["tempos"]
                g = (sum(1 for b in bpms if t["p10"] <= b <= t["p90"]) / len(bpms)) if t and t.get("p10") is not None and bpms else None
            if g is None:
                res.per_source[sid] = {"value": ref_value, "distance": None, "gap": None, "generated": None}
                continue
            d = distance(m.kind, g, ref_value)
            res.per_source[sid] = {"value": ref_value, "distance": d, "gap": gap(scales[m.key]["scale"], d),
                                   "gap_raw": None if d is None or not scales[m.key]["scale"] else d / scales[m.key]["scale"], "generated": g}
            if d is None and m.kind == "vec":
                res.note = f"grilles différentes (généré : {g[0]} ; référence : {ref_value[0]})"
        if m.pair or m.key == "timing.tempo_in_range":
            res.generated = next((v["generated"] for v in res.per_source.values() if v["generated"] is not None), None)
        results[m.key] = res

    layers: dict[str, Any] = {}
    for layer in LAYERS:
        sids, proxy_only = eligible[layer]
        per_source: dict[str, Any] = {}
        for sid in sids:
            fam: dict[str, list[float]] = {}
            n = 0
            for m in METRICS:
                if m.layer != layer:
                    continue
                v = results[m.key].per_source.get(sid)
                if v and v["gap"] is not None:
                    fam.setdefault(m.family, []).append(v["gap"])
                    n += 1
            if fam:
                per_source[sid] = {"distance": sum(sum(g) / len(g) for g in fam.values()) / len(fam),
                                   "metrics": n, "families": {k: sum(g) / len(g) for k, g in fam.items()}}
        distances = [v["distance"] for v in per_source.values()]
        layers[layer] = {
            "distance": sum(distances) / len(distances) if distances else None,
            "per_source": per_source,
            "proxy_only": proxy_only,
            "sources": sids,
        }
    return {"results": results, "layers": layers}


def pair_value(metric: Metric, ref_view: dict[str, Any], extra: dict[str, Any]) -> float | None:
    """Valeur générée d'une métrique de couverture, lue dans les compteurs bruts de l'accumulateur."""
    counters = extra["counters"]
    if metric.pair in ("bass.patterns", "comp.patterns", "drums.kick_pat", "drums.snare_pat", "drums.ks_pat"):
        counter = counters[metric.pair]
        list_key = {"bass.patterns": "rhythm_patterns", "comp.patterns": "rhythm_patterns",
                    "drums.kick_pat": "kick_patterns", "drums.snare_pat": "snare_patterns",
                    "drums.ks_pat": "kick_snare_patterns"}[metric.pair]
        pats = ref_view.get(list_key) or []
        if not pats or not counter:
            return None
        known = {f"{p['grid']}|{p['pattern']}" for p in pats}
        total = sum(counter.values())
        return sum(c for k, c in counter.items() if k in known) / total if total else None
    if metric.pair == "comp.stacks":
        top = dig(ref_view, "voicing_stacks.top")
        counter = counters["comp.stacks"]
        total = sum(counter.values())
        if not top or not total:
            return None
        known = {t["gaps"] for t in top}
        return sum(c for k, c in counter.items() if k in known) / total
    raise ValueError(metric.pair)
