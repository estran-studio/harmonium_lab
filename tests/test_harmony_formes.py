"""021/G1 : formes de blues de douze mesures (traits de forme sur des chorus synthétiques dont la réponse est connue)."""

from __future__ import annotations

from harmonium_lab.styles.harmony_formes import BARS, bar_tokens, features, summarise, tonic_of


def bars(spec: str) -> tuple:
    """`I7 IV7 I7 …` (une mesure par mot ; `IIm/V7` = deux moitiés) → mesures de `bar_tokens` degré + famille."""
    out = []
    for word in spec.split():
        halves = []
        for part in word.split("/"):
            degree = part.rstrip("7m")
            family = "m" if part.endswith("m") else "7"
            halves.append((degree, family))
        out.append(tuple(halves) if len(halves) == 2 and halves[0] != halves[1] else (halves[0],))
    return tuple(out)


def test_tonic_of_reads_the_annotated_key() -> None:
    assert tonic_of("F-maj") == 5
    assert tonic_of("Bb-blues") == 10
    assert tonic_of("C#-min") == 1
    assert tonic_of("") is None and tonic_of("-") is None


def test_bar_tokens_take_the_dominant_chord_of_each_half_bar() -> None:
    cache: dict = {}
    beats = [(1, "F7"), (2, "F7"), (3, "C7"), (4, "C7")]
    assert bar_tokens(beats, 5, cache) == (("I", "7"), ("V", "7"))
    assert bar_tokens([(1, "F7"), (2, "F7"), (3, "F7"), (4, "F7")], 5, cache) == (("I", "7"),)


def test_basic_twelve_bar_has_no_quick_change_nor_ii_V() -> None:
    f = features(bars("I7 I7 I7 I7 IV7 IV7 I7 I7 V7 IV7 I7 V7"))
    assert not f["quick_change"] and not f["ii_V_bars_9_10"] and not f["minor"]
    assert f["V_IV_bars_9_10"] and f["turnaround_bar_12"]


def test_jazz_blues_has_quick_change_ii_V_and_a_two_chord_turnaround() -> None:
    f = features(bars("I7 IV7 I7 I7 IV7 IV7 I7 III7/VI7 IIm V7 I7 IIm/V7"))
    assert f["quick_change"] and f["ii_V_bars_9_10"] and f["bar8_moves"] and f["ii_V_in_bar_12"]
    assert not f["V_IV_bars_9_10"]


def test_minor_blues_is_flagged_and_summary_weights_one_vote_per_composition() -> None:
    minor = bars("Im Im Im Im IVm IVm Im Im VI7 V7 Im V7")
    basic = bars("I7 I7 I7 I7 IV7 IV7 I7 I7 V7 IV7 I7 V7")
    assert features(minor)["minor"] and not features(basic)["minor"]
    # une composition mineure jouée une fois, une composition majeure jouée neuf fois : une voix chacune
    by_comp = {"a": [(minor, features(minor))], "b": [(basic, features(basic)) for _ in range(9)]}
    s = summarise(by_comp)
    assert s["compositions"] == 2 and s["choruses"] == 10
    assert s["feature_shares"]["minor"] == 0.5
    assert len(s["bars"]) == BARS
