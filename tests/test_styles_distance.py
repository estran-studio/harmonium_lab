"""021/L3 : distance généré ↔ banque (sans moteur : MIDI et vérité terrain synthétiques)."""

from __future__ import annotations

import json
from pathlib import Path

import mido
import pytest

from harmonium_lab.styles import engine_compare as ec
from harmonium_lab.styles import engine_distance as ed
from harmonium_lab.styles import engine_fields as ef


def test_distance_kinds() -> None:
    assert ed.distance("scalar", 3.0, 5.0) == 2.0
    assert ed.distance("dist", {"a": 0.5, "b": 0.5}, {"a": 1.0}) == 0.5
    assert ed.distance("vec", ("g", [0.0, 1.0]), ("g", [1.0, 1.0])) == 0.5
    assert ed.distance("vec", ("g", [0.0]), ("h", [0.0])) is None   # grilles différentes : pas de comparaison
    assert ed.distance("scalar", None, 1.0) is None


def test_gap_is_capped_and_needs_a_scale() -> None:
    assert ed.gap(0.5, 1.0) == 2.0
    assert ed.gap(0.1, 10.0) == ed.GAP_CAP
    assert ed.gap(None, 1.0) is None


def _ref(sources: dict) -> dict:
    return {"style": "x", "profile": "p", "sources": sources}


def test_eligible_sources_direct_first_then_proxy() -> None:
    direct = {"bass": {"reliability": "juste"}, "proxy": None}
    peu = {"bass": {"reliability": "peu"}, "proxy": None}
    proxy = {"bass": {"reliability": "assez"}, "proxy": "jazz"}
    assert ed.eligible_sources(_ref({"a": direct, "b": peu, "c": proxy}), "bass") == (["a"], False)
    assert ed.eligible_sources(_ref({"b": peu, "c": proxy}), "bass") == (["c"], True)
    assert ed.eligible_sources(_ref({"b": peu}), "bass") == ([], False)


def test_human_only_drops_sequenced_timing() -> None:
    src = {"drums": {"timing_to_grid": {"quantized_source": False, "quantized_share": 0.8}, "role_signed_ms_vs_grid": {}, "kept": 1},
           "bass": {"timing_to_grid": {"quantized_source": False, "quantized_share": 0.2}, "kept": 2}}
    out = ed.human_only(src)
    assert "timing_to_grid" not in out["drums"] and out["drums"]["kept"] == 1
    assert out["bass"] == src["bass"]


def test_pattern_coverage_uses_the_reference_pattern_list() -> None:
    ref_view = {"rhythm_patterns": [{"grid": "g", "pattern": "x...", "bars": 3}]}
    metric = next(m for m in ed.METRICS if m.key == "bass.pattern_coverage")
    extra = {"counters": {"bass.patterns": {"g|x...": 3, "g|.x..": 1}}}
    assert ed.pair_value(metric, ref_view, extra) == 0.75
    assert ed.pair_value(metric, {"rhythm_patterns": []}, extra) is None


def test_fields_resolve_filters_and_skips_missing() -> None:
    loaded = {"profile.toml": {"accompaniment": {"bass": {"low": 30, "motifs": [{}, {}]}}},
              "session.toml": {"variants": [{"group": "tempo", "name": "lent", "bpm": [80, 90]}, {"group": "kit", "name": "x"}]}}
    fields = ef.fields_for("bass.register_p50", loaded)
    assert {"file": "profile.toml", "field": "accompaniment.bass.low", "value": "30"} in fields
    assert not any(f["field"].endswith("walk_low") for f in fields)
    tempo = ef.fields_for("timing.tempo_p50", loaded)
    assert any(f["file"] == "session.toml" and "lent" in f["value"] for f in tempo)


def _write_run(tmp_path: Path) -> ec.Run:
    """Deux mesures 4/4 : basse (canal 2) sur les temps, accords (canal 1) au temps 1, batterie (canal 9)."""
    mid = mido.MidiFile(ticks_per_beat=480)
    track = mido.MidiTrack()
    mid.tracks.append(track)
    track.append(mido.MetaMessage("set_tempo", tempo=mido.bpm2tempo(120.0), time=0))
    track.append(mido.MetaMessage("set_tempo", tempo=mido.bpm2tempo(100.0), time=0))   # le dernier au tick 0 l'emporte
    track.append(mido.MetaMessage("time_signature", numerator=4, denominator=4, time=0))
    events = []
    for beat in range(8):
        events += [(beat * 480, "on", 2, 36 + (beat % 2) * 7, 90), (beat * 480 + 400, "off", 2, 36 + (beat % 2) * 7, 0),
                   (beat * 480, "on", 9, 42, 70), (beat * 480 + 100, "off", 9, 42, 0),
                   (beat * 480 + 240, "on", 9, 42, 60), (beat * 480 + 300, "off", 9, 42, 0)]
    for bar in range(2):
        for pitch in (55, 59, 62):
            events += [(bar * 1920, "on", 1, pitch, 80), (bar * 1920 + 900, "off", 1, pitch, 0)]
    events.sort(key=lambda e: (e[0], e[1] == "on"))
    last = 0
    for tick, kind, ch, note, vel in events:
        track.append(mido.Message("note_on" if kind == "on" else "note_off", channel=ch, note=note, velocity=vel, time=tick - last))
        last = tick
    midi = tmp_path / "run.mid"
    mid.save(str(midi))
    measure = {"steps": 16, "time_sig_numerator": 4, "time_sig_denominator": 4, "chord_changes": [
        {"start_step": 0, "context": {"root_pc": 7, "bass_pc": 7, "quality": "7", "is_minor": False}}]}
    truth = tmp_path / "run.truth.json"
    truth.write_text(json.dumps({"measures": [{"bar": 1, "measure": measure}, {"bar": 2, "measure": measure}]}), encoding="utf-8")
    return ec.Run("p", 1, 2, midi, truth)


def test_piece_from_run_reads_channels_tempo_and_chords(tmp_path: Path) -> None:
    piece, info = ec.piece_from_run(_write_run(tmp_path), "x")
    assert piece.bpm == 100.0                       # tempo effectif, pas le premier événement
    assert piece.beats_per_bar == 4.0 and piece.compound is False
    assert len(piece.bass) == 8 and len(piece.drums) == 16
    assert len(piece.comp) == 6
    assert piece.chords and piece.chords[0].chord.root == 7 and piece.chords[-1].end == 8.0
    assert info["unmapped_hits"] == 0 and info["chords_unparsed"] == 0
    assert piece.feel == "straight"


def test_measured_summary_has_s1_schema(tmp_path: Path) -> None:
    measured = ec.measure_runs([_write_run(tmp_path)], "x")
    summary = measured.summary()
    assert summary["bass"]["notes_per_bar"]["mean"] == 4.0
    assert "step_probability" in summary["bass"] and "degrees" in summary["bass"]
    assert summary["drums"]["hits_per_bar_by_role"]["hat_closed"] == 8.0
    assert measured.extra()["tempos"] == [100.0]


# ── Sous-styles (plan 021) ─────────────────────────────────────────────────────────────────────

from harmonium_lab.styles import engine_report as er


def test_split_refs_routes_sub_styles_by_variants() -> None:
    afro = {"profile": "gmd_afrocuban", "sources": {}}
    refs = {
        "afrocuban": dict(afro),
        "afrocuban_son": {**afro, "sub_style": "son"},
        "afrocuban_timba": {**afro, "sub_style": "timba"},                                    # pas de variante moteur
        "afrocuban_x": {**afro, "sub_style": "x", "engine_variants": {"sous_style": "mambo"}},  # déclarée dans le JSON
        "funk": {"profile": "gmd_funk", "sources": {}},
    }
    base, subs, ignored = er.split_refs(refs)
    assert set(base) == {"afrocuban", "funk"}
    assert subs["afrocuban_son"][1] == (("sous_style", "son"),)
    assert subs["afrocuban_x"][1] == (("sous_style", "mambo"),)
    assert [i["style"] for i in ignored] == ["afrocuban_timba"]


def test_load_refs_is_keyed_by_file_name(tmp_path: Path) -> None:
    for name, sub in (("afrocuban", None), ("afrocuban_son", "son")):
        data = {"profile": "gmd_afrocuban", "style": "afrocuban", "sources": {}}
        if sub:
            data["sub_style"] = sub
        (tmp_path / f"{name}.json").write_text(json.dumps(data), encoding="utf-8")
    assert set(er.load_refs(tmp_path)) == {"afrocuban", "afrocuban_son"}


def _fake_engine(tmp_path: Path, body: str) -> Path:
    script = tmp_path / "fake-cli"
    script.write_text("#!/bin/bash\n" + body, encoding="utf-8")
    script.chmod(0o755)
    return script


def test_run_engine_forces_variants_and_reports_an_old_binary(tmp_path: Path) -> None:
    ok = _fake_engine(tmp_path, 'echo "$@" > "$0.args"\nwhile [ $# -gt 0 ]; do case "$1" in --record-midi) m="$2";; --record-truth) t="$2";; esac; shift; done\n: > "$m"; : > "$t"\n')
    run = ec.run_engine(ok, tmp_path, tmp_path, 1, 4, tmp_path / "out", "t", variants=(("sous_style", "son"), ("clave", "3-2")))
    args = (tmp_path / "fake-cli.args").read_text(encoding="utf-8")
    assert "--force-variant sous_style=son --force-variant clave=3-2" in args and run.midi.is_file()
    old = _fake_engine(tmp_path, 'echo "error: unexpected argument \'--force-variant\' found" >&2\nexit 2\n')
    try:
        ec.run_engine(old, tmp_path, tmp_path, 1, 4, tmp_path / "out2", "t", variants=(("sous_style", "son"),))
    except RuntimeError as exc:
        assert "ne connaît pas `--force-variant`" in str(exc).splitlines()[0]
    else:
        raise AssertionError("un binaire sans --force-variant doit échouer")


def test_sub_matrix_without_measures_is_empty() -> None:
    ref = {"profile": "p", "sources": {}}
    subs = {"p_son": (ref, (("sous_style", "son"),)), "p_mambo": (ref, (("sous_style", "mambo"),))}
    out = er.sub_matrix("p", subs, {}, {})
    assert out["columns"] == {"son": "p_son", "mambo": "p_mambo"} and out["rows"] == {} and out["criterion"] == {}


# ── Accords du moteur : aucune qualité ne doit être sautée ─────────────────────────────────────

from harmonium_lab.backing.chords import ChordParseError, from_engine

# Vocabulaire de `harmonium_core::theory::quality` (VOCABULARY du test Rust) + suffixes de `ChordType` (dont "5") + formes
# canoniques d'affichage des altérations multiples.
ENGINE_QUALITIES = [
    "", "maj", "maj7", "maj9", "maj13", "6", "6/9", "add2", "add9", "m", "m7", "m9", "m11", "m6", "m6/9", "mMaj7", "mMaj9",
    "m(b5)", "m(add9)", "7", "9", "11", "13", "7b5", "7#5", "7b9", "7#9", "7#11", "7b13", "7b9b5", "7b9#5", "7#9b5", "7#9#5",
    "7alt", "m7b5", "dim", "dim7", "aug", "+", "sus", "sus4", "sus2", "7sus4", "7sus2", "9sus4", "13sus4", "9#11", "7#9#11",
    "5", "7b5b9", "7b9#11", "7b9b13", "7#9b13", "7#11b13", "7b9#9",
]


def test_every_engine_quality_is_parsed() -> None:
    failed = []
    for q in ENGINE_QUALITIES:
        try:
            chord = from_engine(7, 7, q)
        except ChordParseError:
            failed.append(q)
            continue
        assert 7 in chord.tones
    assert not failed, f"qualités du moteur non analysées : {failed}"


def test_power_chord_is_root_and_fifth() -> None:
    chord = from_engine(9, 9, "5")
    assert chord.quality == "power" and chord.tones == frozenset({9, 4})
    assert from_engine(9, 4, "5").bass == 4


def _truth(quality: str | None) -> dict:
    return {"measures": [{"bar": b, "measure": {"steps": 16, "chord_root_pc": 0 if b % 2 else 7, "chord_bass_pc": 0 if b % 2 else 7,
                                               "chord_quality": quality if b % 2 == 0 else "m", "chord_is_minor": False}} for b in (1, 2)]}


def test_chord_spans_keep_power_chords_and_count_unknown_qualities() -> None:
    spans, skipped = ec._chord_spans(_truth("5"), 2, 4.0)
    assert [s.chord.quality for s in spans] == ["min", "power"] and not skipped
    spans, skipped = ec._chord_spans(_truth("zz9"), 2, 4.0)
    assert len(spans) == 1 and dict(skipped) == {"zz9": 1}


def test_unparsed_chords_fail_the_report(tmp_path: Path) -> None:
    ok = {"summary": {}, "extra": {}, "infos": [{"chords_unparsed": 0, "chords_unparsed_qualities": {}}]}
    bad = {"summary": {}, "extra": {}, "infos": [{"chords_unparsed": 3, "chords_unparsed_qualities": {"zz9": 3}}]}
    er.check_chords_parsed({("p", (), "default"): ok})
    try:
        er.check_chords_parsed({("p", (), "default"): ok, ("q", (), "user"): bad})
    except SystemExit as exc:
        assert "zz9" in str(exc) and "q (user)" in str(exc)
    else:
        raise AssertionError("des accords non analysés doivent faire échouer le rapport")


# ── Couche « harmonie » (021/H1) ───────────────────────────────────────────────────────────────

def test_measured_summary_has_a_harmony_layer_only_under_the_default_grid(tmp_path: Path) -> None:
    summary = ec.measure_runs([_write_run(tmp_path)], "x").summary()
    assert summary["harmony"]["rhythm"]["changes_per_bar"]["p50"] == 0.5        # un accord sur deux mesures
    assert summary["harmony"]["distinct_chords"]["per_16"]["n"] == 0            # pièce trop courte pour une fenêtre de 16 mesures
    assert "harmony" not in ec.measure_runs([_write_run(tmp_path)], "x", harmony=False).summary()   # grille utilisateur : rien à mesurer


def test_attach_harmony_uses_the_reference_tier_and_never_a_control(tmp_path: Path) -> None:
    def src(role: str, inferred: float, kind: str = "timed", group: str | None = None) -> dict:
        return {"role": role, "kind": kind, "reliability": "assez", "chords_inferred_share": inferred, "source": "s", "group": group, "license": "l"}

    harmony = {"sources": {"wjazzd": src("reference", 0.0), "lmd": src("reference", 1.0), "guitarset": src("control", 0.0),
                           "chordonomicon:tag:x": src("reference", 0.0, "events")}}
    ref = {"profile": "p", "sources": {"wjazzd": {"bass": {"reliability": "assez"}}}}
    er.attach_harmony(ref, harmony)
    assert set(ref["sources"]) == {"wjazzd"}                       # annoté direct : ni l'inféré, ni le témoin, ni les événements
    assert "bass" in ref["sources"]["wjazzd"] and ref["sources"]["wjazzd"]["harmony"]["reliability"] == "assez"
    proxy_only = {"sources": {"wjazzd:latin_jazz": src("proxy", 0.0, group="latin_jazz")}}
    ref2 = {"profile": "p", "sources": {}}
    er.attach_harmony(ref2, proxy_only)
    assert ref2["sources"]["wjazzd:latin_jazz"]["proxy"] == "latin_jazz"   # une source créée garde son statut de proxy


def test_harmony_layer_distance_between_identical_summaries_is_zero() -> None:
    from harmonium_lab.styles import engine_distance as ed

    def summary(changes: float) -> dict:
        return {"reliability": "assez", "rhythm": {"changes_per_bar": {"p50": changes}, "chord_length_bars": {"1": 0.6, "2": 0.4}},
                "distinct_chords": {"per_16": {"p50": 5.0}, "per_32": {"p50": 7.0}}, "vamp": {"window_share": 0.1},
                "sections": {"repeat_at_lag": {"8": 0.3, "16": 0.4}}, "qualities": {"by_class": {"maj": 0.6, "dom": 0.4}},
                "harmony": {"dominant_chord_share": 0.3, "secondary_dominant_share": 0.1, "chromatic_root_share": 0.02},
                "degrees": {"I": 0.5, "V": 0.5}, "mode": {"minor": 0.2}}

    refs = [{"sources": {"a": {"harmony": summary(c)}}} for c in (0.5, 1.0, 1.5, 2.0)]
    scales = ed.compute_scales(refs)
    same = ed.compare_style(refs[1], {"harmony": summary(1.0)}, {"tempos": []}, scales, ed.pair_value)
    off = ed.compare_style(refs[1], {"harmony": summary(2.0)}, {"tempos": []}, scales, ed.pair_value)
    assert same["layers"]["harmony"]["distance"] == 0.0
    assert off["layers"]["harmony"]["distance"] > 0.0
    assert same["layers"]["bass"]["distance"] is None                  # les autres couches ne sont pas inventées


# ── Un air complet (021/L5b) ───────────────────────────────────────────────────────────────────

def _tune_truth(bars: int, air: int | None, first_bar: int = 1) -> dict:
    return {"measures": [{"bar": first_bar + i, "measure": {"position": {"tune_index": 0 if air is None or i < air else 1}}} for i in range(bars)]}


def test_air_from_truth_reads_the_first_change_of_tune() -> None:
    assert er.air_from_truth(_tune_truth(299, 176)) == 176
    assert er.air_from_truth(_tune_truth(120, 80)) == 80
    assert er.air_from_truth(_tune_truth(50, 8, first_bar=5)) == 8
    assert er.air_from_truth(_tune_truth(60, None)) is None       # l'export s'arrête avant la fin du premier air


def _air_engine(tmp_path: Path, air: int | None) -> Path:
    """Faux moteur : la vérité terrain publie 1,5 × `--bars` mesures, l'air change de `tune_index` après `air` mesures."""
    script = tmp_path / "fake-air"
    script.write_text("#!/usr/bin/env python3\nimport json, sys\na = sys.argv\n"
                      "bars = int(a[a.index('--bars') + 1])\n"
                      "open(a[a.index('--record-midi') + 1], 'wb').close()\n"
                      "open(sys.argv[0] + '.calls', 'a').write(f'{bars}\\n')\n"
                      f"air = {air!r}\n"
                      "n = int(bars * 1.5)\n"
                      "json.dump({'measures': [{'bar': i, 'measure': {'position': {'tune_index': 0 if air is None or i <= air else 1}}} for i in range(1, n + 1)]},\n"
                      "          open(a[a.index('--record-truth') + 1], 'w'))\n", encoding="utf-8")
    script.chmod(0o755)
    return script


def test_air_bars_probes_wider_until_the_tune_changes_and_remembers(tmp_path: Path) -> None:
    engine = _air_engine(tmp_path, 100)
    profile = tmp_path / "profiles" / "p"
    profile.mkdir(parents=True)
    (profile / "profile.toml").write_text("x = 1\n")
    work = tmp_path / "work"
    assert er.air_bars("p", "default", profile, engine, tmp_path, work) == 100
    assert (tmp_path / "fake-air.calls").read_text().split() == ["64", "256"]     # 64 mesures ne montrent pas la fin de l'air
    assert er.air_bars("p", "default", profile, engine, tmp_path, work) == 100
    assert (tmp_path / "fake-air.calls").read_text().split() == ["64", "256"]     # relu du cache : aucun nouveau sondage
    (profile / "profile.toml").write_text("x = 2\n")                              # un autre profil : nouvelle mesure
    er.air_bars("p", "default", profile, engine, tmp_path, work)
    assert (tmp_path / "fake-air.calls").read_text().split() == ["64", "256", "64", "256"]


def test_air_bars_fails_loudly_when_the_tune_never_ends(tmp_path: Path) -> None:
    engine = _air_engine(tmp_path, None)
    profile = tmp_path / "profiles" / "p"
    profile.mkdir(parents=True)
    (profile / "profile.toml").write_text("x = 1\n")
    with pytest.raises(RuntimeError, match="aucune fin d'air"):
        er.air_bars("p", "default", profile, engine, tmp_path, tmp_path / "work")


def test_bars_argument_is_a_number_or_air() -> None:
    assert er.bars_arg("48") == 48 and er.bars_arg("air") == "air"
    assert er.resolve_bars(48, "p", "default", Path("."), Path("."), Path("."), Path(".")) == 48


def test_render_key_ignores_seed_count_and_measure_code_but_not_profile_or_variant(tmp_path: Path) -> None:
    binary = tmp_path / "bin"
    binary.write_bytes(b"x")
    profile = tmp_path / "p"
    profile.mkdir()
    (profile / "profile.toml").write_text("a = 1\n")
    base = er.render_key(binary, profile, "default")
    assert base == er.render_key(binary, profile, "default")
    assert base != er.render_key(binary, profile, "default", (("sous_style", "son"),))
    assert base != er.render_key(binary, profile, "user")
    assert er.cache_key(binary, profile, "default", 16, 48) != er.cache_key(binary, profile, "default", 32, 48)   # la mesure en dépend
    (profile / "profile.toml").write_text("a = 2\n")
    assert base != er.render_key(binary, profile, "default")
