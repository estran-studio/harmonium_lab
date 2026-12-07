"""021/L2 : le vote de classement de la banque (étiquettes croisées × contraintes physiques)."""

from __future__ import annotations

from harmonium_lab.styles.bank.rules import (
    Physical,
    Signals,
    decide,
    label_only,
    load_rules,
    meter_label,
)

RULES = load_rules()


def phys(meter: str = "4/4", bpm: float = 120.0, feel: str = "straight") -> Physical:
    return Physical(meter, bpm, feel)


def test_generic_latin_is_never_a_specific_latin_style() -> None:
    sig = Signals(tt={"latin": 3}, aa_magd={"latin"})
    assert decide(sig, phys(), RULES).style is None
    assert label_only(sig, RULES) == {}


def test_specific_tag_alone_passes_but_weak_value_does_not() -> None:
    assert decide(Signals(lf={"bossa nova": 90}), phys(), RULES).style == "bossa"
    assert decide(Signals(lf={"bossa nova": 41}), phys(), RULES).reason == "low_confidence"


def test_jazz_labels_are_split_by_meter_tempo_and_feel() -> None:
    sig = Signals(tt={"jazz": 3}, aa_magd={"jazz"}, aa_masd={"jazz_classic"})
    assert decide(sig, phys("3/4", 170, "ternary"), RULES).style == "jazz_waltz"
    assert decide(sig, phys("4/4", 140, "ternary"), RULES).style == "swing"
    assert decide(sig, phys("4/4", 60, "straight"), RULES).style == "ballad"
    # un jazz droit à 140 n'est ni swing (feel dur) ni ballade
    assert decide(sig, phys("4/4", 140, "straight"), RULES).style is None


def test_blues_requires_ternary_feel() -> None:
    sig = Signals(tt={"blues": 3}, aa_magd={"blues"})
    assert decide(sig, phys(feel="straight"), RULES).reason == "physical:feel"
    assert decide(sig, phys(feel="ternary"), RULES).style == "blues_shuffle"


def test_veto_lowers_confidence_and_agreeing_sources_raise_it() -> None:
    one = decide(Signals(tt={"jazz": 2}), phys(bpm=140, feel="ternary"), RULES)
    two = decide(Signals(tt={"jazz": 3}, aa_magd={"jazz"}), phys(bpm=140, feel="ternary"), RULES)
    assert two.confidence > one.confidence >= RULES["threshold"]
    vetoed = decide(Signals(tt={"jazz": 3}, lf={"smooth jazz": 90}), phys(bpm=140, feel="ternary"), RULES)
    assert vetoed.style is None


def test_specific_evidence_beats_generic_jazz_label() -> None:
    sig = Signals(tt={"jazz": 3}, aa_magd={"jazz"}, lf={"dixieland": 80})
    assert decide(sig, phys(bpm=170, feel="ternary"), RULES).style == "trad_jazz"


def test_weak_predicted_genre_needs_corroboration() -> None:
    assert decide(Signals(mc=["reggae"]), phys(), RULES).reason == "low_confidence"
    assert decide(Signals(mc=["reggae"], mx="reggae"), phys(), RULES).style == "reggae"


def test_meter_labels() -> None:
    assert meter_label(4.0, False) == "4/4"
    assert meter_label(3.0, True) == "6/8"
    assert meter_label(6.0, True) == "12/8"
    assert meter_label(5.0, False) is None


def test_rules_are_data_and_cover_every_declared_group() -> None:
    groups = set(RULES["groups"])
    for name, spec in RULES["styles"].items():
        assert spec["tier"] in ("E1", "hors_liste", "candidat"), name
        assert spec["meter"] and spec["tempo"][0] < spec["tempo"][1], name
        assert set(spec) & groups, name


def test_minority_tagtraum_vote_alone_never_passes() -> None:
    assert decide(Signals(tt={"jazz": 1}), phys(bpm=140, feel="ternary"), RULES).reason == "low_confidence"
    sig = Signals(tt={"jazz": 1}, aa_magd={"jazz"})
    assert decide(sig, phys(bpm=140, feel="ternary"), RULES).style == "swing"


def test_pop_ballad_and_generic_waltz_are_not_jazz_ballad_or_waltz() -> None:
    assert decide(Signals(lf={"ballad": 100, "easy listening": 66}), phys(bpm=68), RULES).style is None
    assert decide(Signals(lf={"waltz": 100}), phys("3/4", 90, "ternary"), RULES).style is None
    assert decide(Signals(lf={"jazz ballad": 80}), phys(bpm=68), RULES).style == "ballad"


def test_composite_tags_are_vetoed_even_when_they_contain_the_specific_word() -> None:
    assert decide(Signals(lf={"disco": 90}), phys(bpm=120), RULES).style == "disco"
    assert decide(Signals(lf={"nu disco": 100}), phys(bpm=120), RULES).style is None
    assert decide(Signals(lf={"disco": 90, "nu disco": 100}), phys(bpm=120), RULES).style is None
