"""021/L5b : rééchantillonnage des graines (`styles/seed_resample.py`) — la fusion de graines mesurées une à une doit donner
exactement le résumé de l'ajout séquentiel ; les tirages sont les mêmes pour la base et le candidat."""

from __future__ import annotations

import copy
import math
from typing import Any

import numpy as np

from harmonium_lab.backing.chords import from_engine
from harmonium_lab.styles import engine_compare as ec
from harmonium_lab.styles import seed_resample as sr
from harmonium_lab.styles.core import ChordSpan, Note, Piece

BARS = 8


def synthetic_seed(seed: int) -> tuple[Piece, dict[str, Any]]:
    """Une graine plausible : basse, comping, batterie (grosse caisse, caisse claire, charleston, ride) et grille d'accords, avec
    des variations (tempo, silences, vélocités, micro-timing) qui dépendent de la graine."""
    rng = np.random.default_rng(seed)
    bpm = float(rng.integers(90, 200))
    bass, comp, drums = [], [], []
    for bar in range(BARS):
        for beat in range(4):
            t = bar * 4.0 + beat
            if rng.random() < 0.9:
                bass.append(Note(t + float(rng.normal(0, 0.01)), 0.9, int(rng.choice([36, 38, 40, 43])), int(rng.integers(60, 110))))
            if beat in (0, 2) and rng.random() < 0.8:
                comp.extend(Note(t + 0.02, 1.5, p, int(rng.integers(50, 100))) for p in (60, 64, 67, 70)[: int(rng.integers(2, 5))])
            drums.append(Note(t, 0.1, 51 if rng.random() < 0.5 else 42, int(rng.integers(50, 100))))
            if rng.random() < 0.6:
                drums.append(Note(t + 0.5 + float(rng.choice([0.0, 0.17])), 0.1, 42, int(rng.integers(40, 80))))
            if beat in (0, 2):
                drums.append(Note(t, 0.1, 36, int(rng.integers(70, 120))))
            if beat in (1, 3) and rng.random() < 0.8:
                drums.append(Note(t, 0.1, 38, int(rng.integers(70, 120))))
    chords = [ChordSpan(b * 4.0, (b + 1) * 4.0, from_engine(int(rng.choice([0, 5, 7])), 0, "maj7", False)) for b in range(BARS)]
    piece = Piece(source="engine", pid=f"p:s{seed}", styles=["x"], bpm=bpm, bass=bass, comp=comp, drums=drums, chords=chords,
                  performer=f"seed{seed}", quantized=False, n_bars=BARS, feel="straight")
    info = {"chords_unparsed": 0, "chords_unparsed_qualities": {}, "drum_hits": len(drums), "unmapped_hits": 0, "unmapped_pitches": {},
            "bpm": bpm, "feel": "straight"}
    return piece, info


def assert_close(a: Any, b: Any, path: str = "") -> None:
    if isinstance(a, dict):
        assert isinstance(b, dict) and a.keys() == b.keys(), (path, set(a) ^ set(b))
        for k in a:
            assert_close(a[k], b[k], f"{path}/{k}")
    elif isinstance(a, (list, tuple)):
        assert len(a) == len(b), (path, len(a), len(b))
        for x, y in zip(a, b):
            assert_close(x, y, f"{path}[]")
    elif isinstance(a, float) or isinstance(b, float):
        assert math.isclose(a, b, rel_tol=1e-9, abs_tol=1e-12), (path, a, b)
    else:
        assert a == b, (path, a, b)


def sequential(pieces: list[tuple[Piece, dict[str, Any]]], idx: list[int], harmony: bool) -> ec.Measured:
    """Référence : `Measured.add` des mêmes graines dans l'ordre (identifiants suffixés par le rang, comme `combine`)."""
    out = ec.Measured(harmony)
    for rank, i in enumerate(idx):
        piece, info = pieces[i]
        again = copy.copy(piece)
        again.pid = f"{piece.pid}#{rank}"
        out.add(again, info)
    return out


def test_combine_equals_sequential_add_for_any_draw_including_repeats() -> None:
    pieces = [synthetic_seed(s) for s in range(1, 9)]
    for harmony in (True, False):
        parts = [sr.measure_seed(p, i, harmony) for p, i in pieces]
        rng = np.random.default_rng(3)
        for idx in (list(range(8)), [int(x) for x in rng.integers(0, 8, size=8)], [2, 2, 2, 5], [7]):
            want = sequential(pieces, idx, harmony)
            got = sr.combine([parts[i] for i in idx], harmony)
            assert_close(want.summary(), got.summary())
            assert_close(want.extra(), got.extra())
            assert_close(want.infos, got.infos)


def test_combine_does_not_touch_its_inputs() -> None:
    pieces = [synthetic_seed(s) for s in (1, 2)]
    parts = [sr.measure_seed(p, i, True) for p, i in pieces]
    before = [p.summary() for p in parts]
    sr.combine(parts + parts, True)
    for part, summary in zip(parts, before):
        assert_close(summary, part.summary())


def test_draw_plan_is_deterministic_and_the_same_for_both_sides() -> None:
    a, halves_a = sr.draw_plan(16, 50, 10)
    b, halves_b = sr.draw_plan(16, 50, 10)
    assert (a == b).all() and a.shape == (50, 16) and a.min() >= 0 and a.max() < 16
    for (x1, y1), (x2, y2) in zip(halves_a, halves_b):
        assert (x1 == x2).all() and (y1 == y2).all()
        assert len(x1) == len(y1) == 8 and not set(x1) & set(y1)   # deux moitiés disjointes
    assert not (sr.draw_plan(17, 50, 10)[0][:, :16] == a).all()


def test_draw_plan_odd_count_leaves_one_seed_out_of_each_split() -> None:
    _, halves = sr.draw_plan(9, 5, 4)
    assert all(len(x) == len(y) == 4 and not set(x) & set(y) for x, y in halves)


def test_matched_halves_split_every_pair_of_neighbouring_tempos() -> None:
    tempos = [100.0, 200.0, 101.0, 201.0, 102.0, 202.0, 103.0, 203.0, 150.0]   # 9 graines : celle du milieu (150) est laissée de côté
    order = [int(i) for i in np.argsort(tempos, kind="stable") if tempos[i] != 150.0]
    pairs = [{order[2 * k], order[2 * k + 1]} for k in range(4)]
    _, halves = sr.draw_plan(9, 5, 30, tempos)
    seen_first = set()
    for first, second in halves:
        assert len(first) == len(second) == 4 and not set(first) & set(second)
        assert all(len(pair & set(first)) == 1 and len(pair & set(second)) == 1 for pair in pairs)   # chaque paire est coupée en deux
        seen_first.add(tuple(first))
    assert len(seen_first) > 1                                        # d'un partage à l'autre, les côtés changent
    again = sr.draw_plan(9, 5, 30, tempos)[1]
    assert all((a == c).all() and (b == d).all() for (a, b), (c, d) in zip(halves, again))


def test_matched_halves_remove_the_tempo_composition_noise() -> None:
    """Deux moitiés au hasard n'ont pas le même mélange de tempos ; appariées, elles ont presque le même."""
    rng = np.random.default_rng(0)
    tempos = [float(t) for t in rng.integers(90, 300, size=32)]
    _, plain = sr.draw_plan(32, 5, 200)
    _, matched = sr.draw_plan(32, 5, 200, tempos)
    gap = lambda halves: float(np.mean([abs(np.mean([tempos[i] for i in a]) - np.mean([tempos[i] for i in b])) for a, b in halves]))  # noqa: E731
    assert gap(matched) < gap(plain) / 3


def test_seed_key_orders_by_feel_then_drawn_sub_style_then_tempo() -> None:
    seeds = [{"feel": "ternary", "session": {"sous_style": "son"}, "bpm": 90.0},
             {"feel": "ternary", "session": {"sous_style": "son"}, "bpm": 95.0},
             {"feel": "ternary", "session": {"sous_style": "son"}, "bpm": 92.0},
             {"feel": "straight", "session": {"sous_style": "mambo"}, "bpm": 140.0},
             {"feel": "straight", "session": {"sous_style": "mambo"}, "bpm": 120.0},
             {"feel": "straight", "session": {"sous_style": "bolero"}, "bpm": 200.0},
             {"feel": "straight", "bpm": 100.0}]                  # profil sans groupe `sous_style`, graine sans session
    keys = [sr.seed_key(s) for s in seeds]
    assert sorted(range(7), key=keys.__getitem__) == [6, 5, 4, 3, 0, 2, 1]
    # une paire n'unit que des graines de même classe ; une classe impaire laisse de côté sa graine du milieu, une classe seule disparaît
    assert sr.matched_pairs(keys) == [(4, 3), (0, 1)]
    _, halves = sr.draw_plan(7, 5, 30, keys)
    for first, second in halves:
        assert {int(first[0]), int(second[0])} == {4, 3} and {int(first[1]), int(second[1])} == {0, 1}
