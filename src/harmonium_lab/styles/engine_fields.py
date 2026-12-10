"""Quel champ du profil moteur règle quelle métrique (021/L3).

Une table, la même pour tous les profils : métrique → champs candidats `(fichier, chemin)`. Pour un
profil donné, seuls les champs qui existent sont rendus, avec leur valeur actuelle (scalaire) ou leur
taille (liste, table). Aucun nom de style : un profil à marche (`walking`) montre ses champs de marche,
un profil à riffs (`motifs`) les siens.

Chemin : clés séparées par des points ; `variants[group=tempo]` filtre une liste de tables sur un champ.
"""

from __future__ import annotations

import tomllib
from pathlib import Path
from typing import Any

MISSING = object()

BASS_RHYTHM = [("profile.toml", "accompaniment.bass.motifs"), ("profile.toml", "accompaniment.bass.walking"),
               ("profile.toml", "accompaniment.bass.templates")]
BASS_PITCH = [("profile.toml", "accompaniment.bass.motifs"), ("profile.toml", "accompaniment.bass.passing.none_weight"),
              ("profile.toml", "accompaniment.bass.passing.rules"), ("profile.toml", "accompaniment.bass.walking"),
              ("profile.toml", "accompaniment.bass.templates")]
BASS_REGISTER = [("profile.toml", f"accompaniment.bass.{k}") for k in ("low", "high", "walk_low", "walk_high")]
COMP_RHYTHM = [("profile.toml", "accompaniment.chords.comping"), ("profile.toml", "accompaniment.chords.patterns"),
               ("profile.toml", "accompaniment.chords.phrases"), ("profile.toml", "accompaniment.chords.default_pattern"),
               ("arc.toml", "arcs")]
COMP_VOICING = [("profile.toml", f"accompaniment.chords.{k}") for k in
                ("voicing", "note_count", "color", "spread.up_note_count", "spread.max_spread_ratio")]
COMP_REGISTER = [("profile.toml", f"accompaniment.chords.{k}") for k in
                 ("center", "low", "high", "max_drift", "register_drift")]
DRUM_FIGURES = [("percussion.toml", "patterns"), ("percussion.toml", "phrases"), ("percussion.toml", "voices"),
                ("dynamics.toml", "percussion_intensity"), ("dynamics.toml", "density_percussion"),
                ("arc.toml", "arcs"), ("session.toml", "variants[group=kit]")]
DRUM_VELOCITY = [("percussion.toml", "voices"), ("dynamics.toml", "percussion_velocity"),
                 ("profile.toml", "performance.tracks.PercussionHigh.velocity_min")]


def TIMING_TRACK(track: str) -> list[tuple[str, str]]:  # noqa: N802
    return [("profile.toml", f"performance.tracks.{track}.offsets"),
            ("profile.toml", f"performance.tracks.{track}.voices"),
            ("profile.toml", f"performance.tracks.{track}.jitter")]

FIELDS: dict[str, list[tuple[str, str]]] = {
    "bass.notes_per_bar": BASS_RHYTHM, "bass.step_probability": BASS_RHYTHM, "bass.pattern_coverage": BASS_RHYTHM,
    "bass.repetition_rhythm": BASS_RHYTHM + [("session.toml", "variants[group=basse]")],
    "bass.repetition_contour": BASS_RHYTHM,
    "bass.degrees_downbeat": BASS_PITCH, "bass.degrees_beat": BASS_PITCH, "bass.degrees_offbeat": BASS_PITCH,
    "bass.interval_to_root": BASS_PITCH, "bass.approach": BASS_PITCH, "bass.arrival": BASS_PITCH,
    "bass.melodic_intervals": BASS_PITCH,
    "bass.register_p50": BASS_REGISTER, "bass.register_spread": BASS_REGISTER,
    "bass.duration_p50": BASS_RHYTHM, "bass.legato_p50": BASS_RHYTHM, "bass.staccato_share": BASS_RHYTHM,
    "bass.velocity_mean": [("profile.toml", "accompaniment.bass.motifs"), ("profile.toml", "performance.tracks.Bass.velocity_min"),
                           ("profile.toml", "performance.tracks.Bass.velocity_max"), ("dynamics.toml", "bass_velocity")],
    "bass.velocity_sd": [("profile.toml", "accompaniment.bass.motifs"), ("profile.toml", "performance.tracks.Bass.velocity_min"),
                         ("profile.toml", "performance.tracks.Bass.velocity_max"), ("dynamics.toml", "bass_velocity")],
    "comp.attacks_per_bar": COMP_RHYTHM, "comp.step_probability": COMP_RHYTHM, "comp.pattern_coverage": COMP_RHYTHM,
    "comp.offbeat_share": COMP_RHYTHM, "comp.anticipation_share": COMP_RHYTHM,
    "comp.repetition_rhythm": COMP_RHYTHM, "comp.repetition_pitch": COMP_RHYTHM + COMP_VOICING,
    "comp.notes_per_attack": COMP_VOICING, "comp.span": COMP_VOICING + COMP_REGISTER, "comp.stack_coverage": COMP_VOICING,
    "comp.third": COMP_VOICING, "comp.seventh": COMP_VOICING, "comp.root": COMP_VOICING,
    "comp.third_and_seventh": COMP_VOICING, "comp.tension": COMP_VOICING, "comp.interval_to_root": COMP_VOICING,
    "comp.register_mean": COMP_REGISTER, "comp.register_low": COMP_REGISTER, "comp.register_high": COMP_REGISTER,
    "comp.duration_p50": COMP_RHYTHM, "comp.duration_over_gap": COMP_RHYTHM, "comp.staccato_share": COMP_RHYTHM,
    "comp.velocity_mean": [("profile.toml", "accompaniment.chords.comping"), ("profile.toml", "performance.tracks.Chords.velocity_min"),
                           ("profile.toml", "performance.tracks.Chords.velocity_max"), ("dynamics.toml", "chords_velocity")],
    "comp.velocity_sd": [("profile.toml", "accompaniment.chords.comping"), ("profile.toml", "performance.tracks.Chords.velocity_min"),
                         ("profile.toml", "accompaniment.chords.spread.velocity_jitter"), ("dynamics.toml", "chords_velocity")],
    "comp.ghost_share": [("profile.toml", "accompaniment.chords.comping"), ("profile.toml", "accompaniment.chords.spread.velocity_jitter")],
    "drums.timekeeper": DRUM_FIGURES, "drums.timekeeper_figure": DRUM_FIGURES, "drums.kick_coverage": DRUM_FIGURES,
    "drums.snare_coverage": DRUM_FIGURES, "drums.kick_snare_coverage": DRUM_FIGURES, "drums.repetition": DRUM_FIGURES,
    "timing.tempo_p50": [("profile.toml", "meter.default_bpm"), ("profile.toml", "meter.min_bpm"), ("profile.toml", "meter.max_bpm"),
                         ("session.toml", "variants[group=tempo]"), ("dynamics.toml", "tempo_offset")],
    "timing.tempo_in_range": [("profile.toml", "meter.min_bpm"), ("profile.toml", "meter.max_bpm"),
                              ("session.toml", "variants[group=tempo]")],
    "timing.swing": [("profile.toml", "meter.default_swing_ratio"), ("swing.toml", "tracks")],
    "timing.ternary_share": [("profile.toml", "meter.default_swing_ratio"), ("swing.toml", "tracks")],
    "timing.bass_sd": TIMING_TRACK("Bass"), "timing.bass_median": TIMING_TRACK("Bass"),
    "timing.comp_sd": TIMING_TRACK("Chords"), "timing.comp_median": TIMING_TRACK("Chords"),
    "timing.drums_sd": TIMING_TRACK("PercussionHigh") + TIMING_TRACK("PercussionLow"),
    "timing.drums_median": TIMING_TRACK("PercussionHigh") + TIMING_TRACK("PercussionLow"),
    "timing.bass_kick_p50": TIMING_TRACK("Bass") + TIMING_TRACK("PercussionLow"),
    "timing.bass_kick_sd": TIMING_TRACK("Bass") + TIMING_TRACK("PercussionLow"),
    "timing.comp_snare_p50": TIMING_TRACK("Chords") + TIMING_TRACK("PercussionHigh"),
    "timing.comp_snare_sd": TIMING_TRACK("Chords") + TIMING_TRACK("PercussionHigh"),
}
# Harmonie : la grille par défaut du profil (boucles, accords, durées) et ce que la session et l'arc y ajoutent.
HARMONY = [("profile.toml", "harmony"), ("profile.toml", "harmony.parts.Grille"), ("session.toml", "variants[group=harmonie]")]
for _key in ("changes_per_bar", "chord_length", "distinct_16", "distinct_32", "vamp_share", "repeat_8", "repeat_16", "qualities", "dominant_share",
             "secondary_dominant", "degrees", "chromatic", "minor"):
    FIELDS[f"harmony.{_key}"] = HARMONY
for _role in ("kick", "snare", "sidestick", "hat_closed", "hat_pedal", "hat_open", "ride", "ride_bell", "crash", "tom"):
    FIELDS[f"drums.hits_{_role}"] = DRUM_FIGURES
for _role in ("kick", "snare", "hat_closed", "hat_pedal", "hat_open", "ride"):
    FIELDS[f"drums.steps_{_role}"] = DRUM_FIGURES
for _role in ("kick", "snare", "hat_closed", "hat_pedal", "hat_open", "ride", "crash", "tom"):
    FIELDS[f"drums.velocity_{_role}"] = DRUM_VELOCITY
for _role in ("kick", "snare", "hat_closed"):
    FIELDS[f"timing.role_{_role}"] = TIMING_TRACK("PercussionLow" if _role == "kick" else "PercussionHigh")


def load_profile(profile_dir: Path) -> dict[str, dict[str, Any]]:
    """`profile.toml` et chacun de ses `[files]`, par nom de fichier (`percussion.toml`…)."""
    main = tomllib.loads((profile_dir / "profile.toml").read_text(encoding="utf-8"))
    loaded = {"profile.toml": main}
    for rel in (main.get("files") or {}).values():
        path = profile_dir / rel
        if path.is_file():
            loaded[Path(rel).name] = tomllib.loads(path.read_text(encoding="utf-8"))
    return loaded


def resolve(data: Any, path: str) -> Any:
    cur = data
    for token in path.split("."):
        name, _, flt = token.partition("[")
        if name:
            if not isinstance(cur, dict) or name not in cur:
                return MISSING
            cur = cur[name]
        if flt:
            key, _, want = flt.rstrip("]").partition("=")
            if not isinstance(cur, list):
                return MISSING
            cur = [item for item in cur if isinstance(item, dict) and item.get(key) == want]
            if not cur:
                return MISSING
    return cur


def describe(value: Any) -> str:
    if isinstance(value, list):
        if value and all(isinstance(v, dict) for v in value):
            names = [str(v.get("name")) for v in value if v.get("name")]
            bpm = [v["bpm"] for v in value if "bpm" in v]
            if bpm and len(bpm) == len(value):
                return "; ".join(f"{v.get('name')}={v['bpm']}" for v in value)
            return f"{len(value)} entrées" + (f" ({', '.join(names[:6])}{'…' if len(names) > 6 else ''})" if names else "")
        text = repr(value)
        return text if len(text) <= 60 else f"{len(value)} valeurs"
    if isinstance(value, dict):
        return f"table de {len(value)} champs"
    return repr(value)


def fields_for(metric_key: str, loaded: dict[str, dict[str, Any]]) -> list[dict[str, str]]:
    """Champs existants du profil qui règlent `metric_key` : `{file, field, value}`."""
    out, seen = [], set()
    for file, path in FIELDS.get(metric_key, []):
        data = loaded.get(file)
        if data is None:
            continue
        value = resolve(data, path)
        if value is MISSING or (file, path) in seen:
            continue
        seen.add((file, path))
        out.append({"file": file, "field": path, "value": describe(value)})
    return out
