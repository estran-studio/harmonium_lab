"""021/L4 — juge externe : MIDI (couches, pièces de référence), sélection, mesures, FAD. Sans modèle ni fluidsynth."""

from __future__ import annotations

import io

import mido
import numpy as np
import pytest

from harmonium_lab.judge import audio, model, refs, score
from harmonium_lab.judge.targets import BY_KEY, KIT_NOTES, TARGETS
from harmonium_lab.styles.core import Note, Piece


def engine_like_midi() -> bytes:
    """Un MIDI qui ressemble à celui du moteur : tempos, programmes, accords (1), basse (2), kit et conga/claves (9)."""
    track = mido.MidiTrack()
    track.append(mido.MetaMessage("set_tempo", tempo=mido.bpm2tempo(105), time=0))
    track.append(mido.MetaMessage("set_tempo", tempo=mido.bpm2tempo(155), time=0))
    for ch, prog in ((1, 24), (2, 35), (9, 40)):
        track.append(mido.Message("program_change", channel=ch, program=prog, time=0))
    track.append(mido.Message("control_change", channel=2, control=7, value=42, time=0))
    for beat in range(8):
        for ch, note in ((1, 50), (2, 40), (9, 36), (9, 63), (9, 75), (9, 38)):
            track.append(mido.Message("note_on", channel=ch, note=note, velocity=90, time=480 if (beat and note == 50 and ch == 1) else 0))
        for ch, note in ((1, 50), (2, 40), (9, 36), (9, 63), (9, 75), (9, 38)):
            track.append(mido.Message("note_off", channel=ch, note=note, velocity=0, time=240 if (ch, note) == (1, 50) else 0))
    mid = mido.MidiFile(type=0, ticks_per_beat=480)
    mid.tracks.append(track)
    buf = io.BytesIO()
    mid.save(file=buf)
    return buf.getvalue()


def notes_by_layer(data: bytes) -> dict[str, int]:
    return audio.layers_present(data)


def total_ticks(data: bytes) -> int:
    return sum(m.time for m in mido.MidiFile(file=io.BytesIO(data)).tracks[0])


# ── cibles ────────────────────────────────────────────────────────────────────────────────────────

def test_targets_cover_the_five_afrocuban_substyles_and_four_profiles():
    keys = {t.key for t in TARGETS}
    assert {f"gmd_afrocuban:{s}" for s in ("son", "cha_cha", "bolero", "mambo", "songo")} <= keys
    assert {"gmd_latin_brazilian_bossa", "gmd_latin_brazilian_samba", "gmd_latin_brazilian_baiao", "gmd_reggae"} <= keys
    assert all(t.target and t.close and not set(t.target) & set(t.close) for t in TARGETS)
    assert BY_KEY["gmd_afrocuban:songo"].engine_variant == ("sous_style", "songo")


def test_country_train_beat_target_and_references():
    t = BY_KEY["gmd_country:train_beat"]
    assert t.engine_variant == ("sous_style", "train_beat")
    rows = refs.candidates(t)
    assert {r.detail for r in rows} == {"C_VINCE", "C_VINCE2"}  # styles dont le nom long dit « train beat », classés country par L2
    assert len(rows) == 8 and len(refs.select(rows)) == 8


def test_every_target_label_exists_in_the_model_when_cached():
    labels = model.labels_from_cache()
    if not labels:
        pytest.skip("modèle MAEST absent du cache")
    assert len(labels) == 400
    for t in TARGETS:
        for name in t.target + t.close:
            assert name in labels, (t.key, name)


# ── MIDI : couches ────────────────────────────────────────────────────────────────────────────────

def test_layers_split_the_percussion_channel_by_note_number():
    assert {36, 38, 42, 51} <= KIT_NOTES and not {63, 64, 75, 82} & KIT_NOTES
    assert notes_by_layer(engine_like_midi()) == {"chords": 8, "bass": 8, "kit": 16, "latin": 16}


@pytest.mark.parametrize("layer,gone", [("bass", {"bass"}), ("chords", {"chords"}), ("kit", {"kit"}), ("latin", {"latin"})])
def test_mute_layer_removes_only_that_layer_and_keeps_timing(layer, gone):
    src = engine_like_midi()
    cut = audio.mute_layer(src, layer)
    before, after = notes_by_layer(src), notes_by_layer(cut)
    assert set(before) - set(after) == gone
    assert {k: v for k, v in before.items() if k not in gone} == after
    assert total_ticks(cut) == total_ticks(src)  # la durée totale ne change pas : retirer une voix ne raccourcit pas le clip
    setup = audio.channel_setup(cut)
    assert setup[2]["program"] == 35 and setup[2]["cc7"] == 42  # programmes et contrôleurs conservés
    assert audio.first_tempo(cut) == pytest.approx(155)  # le dernier tempo écrit à t = 0, celui que lit un lecteur


def test_mute_layer_keeps_note_on_and_off_paired():
    cut = audio.mute_layer(engine_like_midi(), "kit")
    on = off = 0
    for m in mido.MidiFile(file=io.BytesIO(cut)).tracks[0]:
        if m.type == "note_on" and m.velocity > 0:
            on += 1
        elif m.type in ("note_off", "note_on"):
            off += m.type == "note_off" or m.velocity == 0
    assert on == off


# ── Pièces de référence ───────────────────────────────────────────────────────────────────────────

def make_piece(bars: int = 40, bpm: float = 120.0) -> Piece:
    bass = [Note(b * 4.0, 1.0, 40, 100) for b in range(bars)]
    comp = [Note(b * 4.0 + 1, 0.5, 55, 80) for b in range(bars)]
    drums = [Note(b * 4.0 + k, 0.1, p, 90) for b in range(bars) for k in range(4) for p in (36, 63)]
    return Piece(source="groove2groove", pid="p", styles=[], bpm=bpm, bass=bass, comp=comp, drums=drums, n_bars=bars)


SETUP = {1: {"program": 24, "cc7": 48}, 2: {"program": 35, "cc7": 42}, 9: {"program": 40, "cc91": 8}, 5: {"program": 99}}


def test_piece_to_midi_uses_engine_channels_programs_and_tempo():
    data = refs.piece_to_midi(make_piece(), SETUP, bars=32)
    assert notes_by_layer(data) == {"chords": 32, "bass": 32, "kit": 32 * 4, "latin": 32 * 4}
    setup = audio.channel_setup(data)
    assert setup[1]["program"] == 24 and setup[2]["program"] == 35 and setup[9]["program"] == 40
    assert 5 not in setup  # un canal que la pièce n'a pas : jamais copié
    assert audio.first_tempo(data) == pytest.approx(120)


def test_piece_to_midi_loops_short_pieces_to_the_requested_length():
    data = refs.piece_to_midi(make_piece(bars=16), SETUP, bars=32)
    assert notes_by_layer(data)["bass"] == 32  # 16 mesures bouclées deux fois
    assert total_ticks(data) >= 31 * 4 * 480


def test_best_window_picks_the_densest_stretch():
    p = make_piece(bars=64)
    p.drums = [n for n in p.drums if n.on >= 20 * 4.0]  # rien avant la mesure 20 : la fenêtre ne peut pas commencer à 0
    assert refs.best_window(p, 32) >= 4
    assert refs.best_window(make_piece(bars=20), 32) == 0


def rows(n_g2g: int = 12, n_lmd: int = 3) -> list[refs.RefRow]:
    return [refs.RefRow("groove2groove", f"test/STYLE{i % 6}_a/maj{i}", f"STYLE{i % 6}", 0.95) for i in range(n_g2g)] + [
        refs.RefRow("lmd", f"TR{i}/md5{i}", f"TR{i}/md5{i}", 0.92) for i in range(n_lmd)]


def test_select_is_deterministic_caps_per_style_and_mixes_sources():
    a, b = refs.select(rows()), refs.select(list(reversed(rows())))
    assert [r.id for r in a] == [r.id for r in b]
    g2g = [r for r in a if r.source == "groove2groove"]
    assert max(sum(1 for r in g2g if r.detail == d) for d in {r.detail for r in g2g}) <= 2
    assert {r.source for r in a} == {"groove2groove", "lmd"}
    assert len(refs.select(rows(40, 10), n=16)) == 16


def test_select_relaxes_the_per_style_cap_only_when_the_bank_is_small():
    small = [refs.RefRow("groove2groove", f"test/ONE_a/maj{i}", "ONE", None) for i in range(6)]
    assert len(refs.select(small, min_n=4)) == 4  # le plafond passe de 2 à 4 pièces par style, pas plus
    assert len(refs.select(small, min_n=2)) == 2


def test_g2g_ids_map_between_l1_and_l2_forms():
    assert refs._g2g_l2_id("g2g/test/maj511.Guajir2_b") == "test/Guajir2_b/maj511"
    assert refs._g2g_l2_id("TR1/abc") == "TR1/abc"


# ── Fenêtres du modèle ────────────────────────────────────────────────────────────────────────────

def test_windows_are_30_seconds_with_15_second_hop_and_short_clips_are_looped():
    sr = model.SAMPLE_RATE
    assert model.window_starts(50 * sr) == [0, 15 * sr]
    assert model.window_starts(75 * sr) == [0, 15 * sr, 30 * sr, 45 * sr]
    assert model.window_starts(10 * sr) == [0]
    w = model.windows_of(np.arange(10 * sr, dtype=np.float32))
    assert w.shape == (1, model.WINDOW) and w[0, 10 * sr] == 0.0  # bouclé : le clip recommence, aucun silence ajouté


# ── Mesures ───────────────────────────────────────────────────────────────────────────────────────

def test_p_of_takes_best_label_and_ranks_are_one_based():
    probs = np.array([[0.1, 0.5, 0.3, 0.05], [0.4, 0.1, 0.2, 0.3]])
    assert score.p_of(probs, [0, 3]).tolist() == [0.1, 0.4]
    assert score.ranks(probs, [2]).tolist() == [2, 3]
    assert score.ranks(probs, [0, 1]).tolist() == [1, 1]  # meilleur rang parmi les étiquettes visées


def test_calibration_ratio_is_engine_mean_over_reference_median():
    eng, ref, neg = np.array([0.1, 0.1, 0.1]), np.array([0.2, 0.4, 0.2, 0.2]), np.array([0.01, 0.02, 0.03])
    cal = score.calibrate(eng, ref, neg, draws=200)
    assert cal["ratio"] == pytest.approx(0.5)
    assert cal["ratio_ci90"][0] <= cal["ratio"] <= cal["ratio_ci90"][1]
    assert cal["ref_auc_vs_other_styles"] == 1.0
    assert cal["engine_pct_in_neg"] == 1.0


def test_verdict_thresholds():
    def v(ratio, rank=5, auc=0.9, n=10):
        return score.verdict({"ratio": ratio, "ref_rank_median": rank, "ref_auc_vs_other_styles": auc}, n).label

    assert v(0.9) == "passe" and v(score.PASS_RATIO) == "passe"
    assert v(0.5) == "limite" and v(score.LIMIT_RATIO) == "limite"
    assert v(0.01) == "échoue"
    # références non reconnues, peu de références, cible qui ne sépare rien : on ne juge pas le moteur sur ce qui n'est pas mesurable
    assert v(0.01, rank=120) == "non concluant"
    assert v(0.9, auc=0.5) == "non concluant"
    assert v(0.9, n=3) == "non concluant"


def test_auc_counts_ties_as_half():
    assert score.auc(np.array([2.0]), np.array([1.0, 3.0])) == 0.5
    assert score.auc(np.array([1.0]), np.array([1.0])) == 0.5


def test_layer_delta_is_paired_and_suspect_needs_stability_and_more_than_references():
    full = np.array([0.1, 0.1, 0.1, 0.1, 0.1, 0.1, 0.1, 0.1])
    cut = full + np.array([0.05, 0.04, 0.06, 0.05, 0.03, 0.05, 0.04, 0.06])
    d = score.layer_delta(full, cut, draws=300)
    assert d["mean"] == pytest.approx(0.0475) and d["share_positive"] == 1.0 and d["ci90"][0] > 0
    assert score.suspect(d, None)
    assert score.suspect(d, 0.01)
    assert not score.suspect(d, 0.5)  # les références gagnent encore plus à perdre cette couche : pas la couche du moteur
    noisy = score.layer_delta(full, full + np.array([0.05, -0.05, 0.05, -0.05, 0.05, -0.05, 0.05, -0.05]), draws=300)
    assert not score.suspect(noisy, None)


def test_heard_lists_the_highest_mean_probabilities_and_top1_share():
    probs = np.array([[0.9, 0.1, 0.0], [0.2, 0.7, 0.1]])
    h = score.heard(probs, ["a", "b", "c"], k=2)
    assert [x["label"] for x in h] == ["a", "b"]
    assert h[0]["top1_share"] == 0.5 and h[0]["p"] == pytest.approx(0.55)


# ── FAD ───────────────────────────────────────────────────────────────────────────────────────────

def test_frechet_of_shifted_gaussians_is_the_squared_shift():
    rng = np.random.default_rng(1)
    a = rng.normal(size=(4000, 3))
    assert score.frechet(a, a) == pytest.approx(0.0, abs=1e-6)
    shifted = a + np.array([2.0, 0.0, 0.0])
    assert score.frechet(a, shifted) == pytest.approx(4.0, abs=1e-3)


def clips(rng, center, n=12, windows=3, dim=20):
    return [center + rng.normal(size=(windows, dim)) for _ in range(n)]


def test_fad_study_same_distribution_is_near_the_floor_and_shifted_is_far():
    rng = np.random.default_rng(3)
    ref = clips(rng, 0.0, n=14)
    same = score.fad_study(clips(rng, 0.0, n=14), ref, dims=4, draws=60)
    far = score.fad_study(clips(rng, 4.0, n=14), ref, dims=4, draws=60)
    assert 0.5 < same["ratio_to_floor"] < 2.0
    assert far["ratio_to_floor"] > 3 * same["ratio_to_floor"]
    assert score.fad_study(clips(rng, 0.0, n=1), ref[:2])["skipped"]


# ── Analyse : couche en cause ─────────────────────────────────────────────────────────────────────

def layer_entry(delta_logit, ref_logit, suspect=False):
    return {"engine_delta_logit": {"mean": delta_logit}, "ref_delta_logit_median": ref_logit, "suspect": suspect}


def test_cause_prefers_a_suspect_layer_then_the_least_contributing_one():
    from harmonium_lab.judge.analysis import cause

    layers = {"bass": layer_entry(0.8, -0.2, suspect=True), "latin": layer_entry(-0.1, -3.0)}
    assert cause({"layers": layers}, "échoue") == {"layer": "bass", "kind": "suspecte", "delta_logit": 0.8}
    layers = {"bass": layer_entry(-1.0, -1.2), "latin": layer_entry(-0.1, -3.0)}  # les références perdent 3 logits sans les percussions, le moteur 0,1
    got = cause({"layers": layers}, "limite")
    assert got["layer"] == "latin" and got["kind"] == "sous-contributrice" and got["gap_logit"] == pytest.approx(2.9)
    assert cause({"layers": {"bass": layer_entry(-1.0, -1.1)}}, "limite")["kind"] == "indéterminée"


def test_cause_is_empty_when_the_verdict_does_not_blame_the_engine():
    from harmonium_lab.judge.analysis import cause

    layers = {"latin": layer_entry(-0.1, -3.0)}
    assert cause({"layers": layers}, "passe")["layer"] is None
    assert cause({"layers": layers}, "non concluant")["layer"] is None


def test_family_groups_afrocuban_substyles_and_brazilian_profiles():
    from harmonium_lab.judge.analysis import family_of

    assert family_of(BY_KEY["gmd_afrocuban:son"]) == family_of(BY_KEY["gmd_afrocuban:songo"]) == "afro"
    assert family_of(BY_KEY["gmd_latin_brazilian_bossa"]) == family_of(BY_KEY["gmd_latin_brazilian_samba"]) == "brazil"
    assert family_of(BY_KEY["gmd_reggae"]) == "gmd_reggae"


# ── Rapport : noms courts ─────────────────────────────────────────────────
def test_unique_names_keeps_genre_only_on_collision():
    from harmonium_lab.judge.report import heard_str, unique_names

    assert unique_names(["Reggae---Ska", "Rock---Ska", "Reggae---Reggae"]) == ["Reggae / Ska", "Rock / Ska", "Reggae"]
    assert heard_str([{"label": "Latin---Salsa", "p": 0.5}, {"label": "Latin---Son", "p": 0.25}]) == "Salsa 0.50, Son 0.25"
