"""021/H1 : contrat des mesures d'harmonie (grilles synthétiques dont la réponse est connue)."""

from __future__ import annotations

import json

from harmonium_lab.styles.harmony_sources import parse_chordonomicon
from harmonium_lab.styles.harmony_stats import Grid, HarmonyAcc, estimate_key, measure_piece, normalise, to_events


def grid(spec: list[tuple[int, str, float]], bars: int | None = None, sev: dict[int, int] | None = None, pid: str = "p", performer: str | None = None) -> Grid:
    """`spec` : (fondamentale, qualité, durée en mesures de 4 temps)."""
    spans, t = [], 0.0
    for root, quality, d in spec:
        spans.append((t, t + 4 * d, root, quality, 1 if quality == "dom" else 0))
        t += 4 * d
    return Grid("test", pid, "style", spans, 4.0, bars or int(t / 4), "timed", performer)


def test_chordonomicon_sharps_and_sus_are_not_confused() -> None:
    assert parse_chordonomicon("Csus4") == (0, "sus", 0)      # do suspendu, pas do dièse + « us4 »
    assert parse_chordonomicon("Cssus4") == (1, "sus", 0)     # do dièse suspendu
    assert parse_chordonomicon("Fs7") == (6, "dom", 1)
    assert parse_chordonomicon("Amin7") == (9, "min", 1)
    assert parse_chordonomicon("Dno3d") == (2, "power", 0)
    assert parse_chordonomicon("Bb") == (10, "maj", 0)
    assert parse_chordonomicon("Gmaj7/B") == (7, "maj", 2)


def test_key_estimator_finds_tonic_and_mode() -> None:
    major = [(0.0, 4.0, 0, "maj", 0), (4.0, 8.0, 5, "maj", 0), (8.0, 12.0, 7, "dom", 1), (12.0, 16.0, 0, "maj", 0)]
    assert estimate_key(major)[:2] == (0, "major")
    minor = [(0.0, 4.0, 9, "min", 1), (4.0, 8.0, 2, "min", 1), (8.0, 12.0, 4, "dom", 1), (12.0, 16.0, 9, "min", 1)]
    assert estimate_key(minor)[:2] == (9, "minor")


def test_short_chords_are_absorbed_and_equal_neighbours_merged() -> None:
    g = Grid("t", "p", "s", [(0, 4, 0, "maj", 0), (4, 4.5, 7, "dom", 1), (4.5, 8, 0, "maj", 0), (8, 12, 0, "maj", 2)], 4.0, 3)
    spans = normalise(g)
    assert [(s[2], s[3]) for s in spans] == [(0, "maj")]        # l'accord d'un demi-temps est du bruit, les C se fondent
    assert spans[0][:2] == (0, 12) and spans[0][4] == 2


def test_vamp_loop_and_form_length() -> None:
    # Boucle de 4 mesures (I, IV, V7, IV) sur 32 mesures : pas de vamp (3 accords distincts), période 4, répétition parfaite.
    loop = [(0, "maj", 1), (5, "maj", 1), (7, "dom", 1), (5, "maj", 1)] * 8
    m = measure_piece(grid(loop))
    assert m is not None
    assert m.period == 4 and m.repeat_lag[8] == 1.0
    assert m.vamp_share == 0.0 and m.distinct[16] == 3
    # Deux accords sur 32 mesures : vamp entier.
    vamp = measure_piece(grid([(0, "dom", 2), (5, "dom", 2)] * 8))
    assert vamp is not None and vamp.vamp_share == 1.0 and vamp.vamp_pattern == "tout_vamp"
    assert vamp.changes_per_bar == 0.5 and vamp.chord_bars[0] == 2.0


def test_body_then_vamp_pattern_is_detected() -> None:
    body = [(0, "maj", 1), (9, "min", 1), (2, "min", 1), (7, "dom", 1)] * 4         # 16 mesures qui bougent
    vamp = [(0, "maj", 2), (7, "dom", 2)] * 4                                       # 16 mesures sur deux accords
    m = measure_piece(grid(body + vamp))
    assert m is not None
    assert m.vamp_pattern == "corps_puis_vamp" and m.vamp_tail_bars == 16 and m.body_before_tail_bars == 16


def test_secondary_dominant_borrowed_iv_and_minor_tonic() -> None:
    # do majeur : C Am E7 Am (E7 est la dominante de vi) puis Fm (iv mineur emprunté), C.
    seq = [(0, "maj", 1), (9, "min", 1), (4, "dom", 1), (9, "min", 1), (5, "min", 1), (0, "maj", 1), (7, "dom", 1), (0, "maj", 1)]
    m = measure_piece(grid(seq * 2))
    assert m is not None and m.mode == "major"
    assert m.secondary_dominant_share > 0 and m.borrowed["iv_mineur"] > 0
    # V7 → I n'est pas une dominante secondaire.
    plain = measure_piece(grid([(0, "maj", 2), (7, "dom", 1), (0, "maj", 1)] * 4))
    assert plain is not None and plain.secondary_dominant_share == 0.0 and plain.dominant_share > 0


def test_summary_publishes_only_short_generic_progressions_seen_twice() -> None:
    acc = HarmonyAcc()
    for i in range(3):
        acc.add(grid([(0, "maj", 1), (5, "maj", 1), (7, "dom", 1), (0, "maj", 1)] * 4, pid=f"a{i}", performer=f"x{i}"))
    acc.add(grid([(0, "maj", 1), (2, "min", 1), (9, "min", 1), (7, "dom", 1)] * 4, pid="solo", performer="y"))
    s = acc.summary()
    assert s is not None
    for k in ("2", "3", "4"):
        for row in s["progressions"][k]:
            assert len(row["chords"].split("-")) == int(k)
            assert row["piece_share"] >= 2 / 4
    top = s["progressions"]["3"][0]["chords"]
    assert top in ("I-IV-V7", "IV-V7-I", "V7-I-IV")            # la boucle partagée, pas la pièce isolée
    assert "II" not in json.dumps(s["progressions"])           # la grille d'une seule pièce ne sort pas
    assert s["distinct_grids"] == 2                            # trois copies d'une même grille = une grille


def test_events_view_has_no_rhythm() -> None:
    g = grid([(0, "maj", 2), (5, "maj", 2), (7, "dom", 2), (0, "maj", 2)] * 4)
    acc = HarmonyAcc()
    acc.add(to_events(g))
    s = acc.summary()
    assert s["kind"] == "events" and "note" in s["rhythm"] and "changes_per_bar" not in s["rhythm"]


def test_reliability_uses_distinct_grids_not_pieces() -> None:
    acc = HarmonyAcc()
    for i in range(36):                                        # 36 pièces, une seule grille (GuitarSet : trois grilles dans cinq styles)
        acc.add(grid([(0, "maj", 1), (5, "maj", 1)] * 16, pid=f"p{i}", performer=f"g{i % 6}"))
    s = acc.summary()
    assert s["pieces"] == 36 and s["distinct_grids"] == 1 and s["reliability"] == "peu"


# ── Propositions de boucles et références ──────────────────────────────────────────────────────

def test_proposals_are_16_bars_with_weights_summing_to_one() -> None:
    from harmonium_lab.styles.harmony_proposals import LOOP_BARS, build, check

    data = build()
    for name, sub in data["sub_styles"].items():
        if "same_bank_as" in sub:
            assert sub["same_bank_as"] in data["sub_styles"]
            continue
        assert abs(sum(l["weight"] for l in sub["loops"]) - 1.0) < 1e-9
        for loop in sub["loops"]:
            assert sum(c["bars"] for c in loop["chords"]) == LOOP_BARS
        measured = check(sub)
        assert measured["rhythm"]["changes_per_bar"]["p50"] > 0.5   # la banque proposée bouge plus que les boucles de 2 mesures par accord du moteur


def test_proposal_loops_with_wrong_length_are_refused() -> None:
    import pytest

    from harmonium_lab.styles.harmony_proposals import expand

    with pytest.raises(ValueError, match="mesures"):
        expand([("court", "major", "cuerpo", 1.0, "I:1 V7:1")])


def test_reference_value_prefers_direct_annotated_chords_and_ignores_controls() -> None:
    from harmonium_lab.styles.harmony_report import reference_value

    def src(role: str, inferred: float, value: float, kind: str = "timed") -> dict:
        return {"role": role, "kind": kind, "reliability": "assez", "chords_inferred_share": inferred, "rhythm": {"changes_per_bar": {"p50": value}}}

    data = {"sources": {"annotee": src("reference", 0.0, 1.0), "inferee": src("reference", 1.0, 9.0), "temoin": src("control", 0.0, 5.0),
                        "proxy": src("proxy", 0.0, 7.0), "evenements": src("reference", 0.0, 3.0, "events")}}
    assert reference_value(data, "rhythm.changes_per_bar.p50") == (1.0, 1)
    del data["sources"]["annotee"]
    assert reference_value(data, "rhythm.changes_per_bar.p50") == (9.0, 1)   # direct inféré avant proxy annoté
