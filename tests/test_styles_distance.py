"""021/L3 : distance généré ↔ banque (sans moteur : MIDI et vérité terrain synthétiques)."""

from __future__ import annotations

import json
from pathlib import Path

import mido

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
