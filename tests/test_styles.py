"""S1 : invariants et erreurs réellement observables des mesures par style."""

from __future__ import annotations

import io

import mido

from harmonium_lab.backing.chords import from_engine
from harmonium_lab.styles.core import ChordSpan, Note, Piece, read_midi
from harmonium_lab.styles.harmony import infer_chords, parse_harte
from harmonium_lab.styles.measure import BassAcc, CompAcc, SyncAcc


def test_midi_reader_handles_first_signature_and_changes() -> None:
    midi = mido.MidiFile(ticks_per_beat=480)
    track = mido.MidiTrack()
    midi.tracks.append(track)
    track.extend(
        [
            mido.MetaMessage("time_signature", numerator=3, denominator=4, time=0),
            mido.Message("note_on", note=45, velocity=87, channel=0, time=0),
            mido.Message("note_off", note=45, channel=0, time=480),
            mido.MetaMessage("time_signature", numerator=4, denominator=4, time=0),
        ]
    )
    out = io.BytesIO()
    midi.save(file=out)
    parsed = read_midi(out.getvalue())
    assert (parsed.numerator, parsed.denominator, parsed.signature_changes) == (3, 4, 1)
    assert parsed.tracks[0].notes[0] == Note(0.0, 1.0, 45, 87)


def test_bass_approach_and_chord_degree_and_repetition() -> None:
    c = from_engine(0, 0, "7")
    d = from_engine(2, 2, "m7")
    notes = [
        Note(b * 4 + i, 0.85, (36, 40, 43, 37)[i], 70 + i * 5)
        for b in range(8)
        for i in range(4)
    ]
    # Une seule pièce ne fait jamais paraître une mesure du corpus dans les « top patterns ».
    piece = Piece(
        "fixture",
        "one",
        ["swing"],
        120.0,
        bass=notes,
        chords=[ChordSpan(0, 32, c), ChordSpan(32, 64, d)],
    )
    acc = BassAcc()
    assert acc.add(piece)
    stats = acc.summary()
    assert stats["degrees"]["downbeat"]["root"] == 1.0
    assert stats["notes_per_bar"]["mean"] == 4.0
    assert stats["repetition_rhythm"]["lag_1"]["same_share"] == 1.0
    assert stats["rhythm_patterns"] == []
    assert stats["approach_to_next_chord"]["n"] == 1
    assert stats["approach_to_next_chord"]["semitone_below"] == 1.0


def test_comping_voicings_and_anticipation_and_ghost_notes() -> None:
    chord = from_engine(0, 0, "maj7")
    comp = []
    for b in range(8):
        for off in (1.0, 3.5):
            comp.extend(
                [
                    Note(b * 4 + off, 0.15, pitch, vel)
                    for pitch, vel in ((60, 60), (64, 90), (71, 100))
                ]
            )
    piece = Piece(
        "fixture", "comp", ["pop"], 120.0, comp=comp, chords=[ChordSpan(0, 32, chord)]
    )
    acc = CompAcc()
    assert acc.add(piece)
    stats = acc.summary()
    assert stats["notes_per_attack"]["shares"]["3"] == 1.0
    assert stats["voicing_vs_chord"]["third_and_seventh"] == 1.0
    assert stats["anticipation_share"]["value"] == 0.5
    assert stats["voicing_stacks"]["top"][0]["gaps"] == "4,7"


def test_anticipated_attacks_are_judged_against_the_chord_of_their_quantised_step() -> None:
    """Attaque 20-30 ms avant la barre (micro-timing) : accord du pas quantifié, pas de la mesure précédente."""
    qualities = (("maj7", 0), ("maj7", 2))                      # C maj7 puis D maj7, une mesure chacun
    chords = [ChordSpan(b * 4, b * 4 + 4, from_engine(*(root, root, q))) for b in range(8)
              for q, root in [qualities[b % 2]]]
    bass, comp = [], []
    for b in range(1, 8):
        root = qualities[b % 2][1]
        bass += [Note(b * 4 - 0.03, 0.5, 36 + root, 80)] + [Note(b * 4 + k, 0.5, 36 + root, 80) for k in (1, 2, 3)]
        comp += [Note(b * 4 - 0.02, 0.3, p + root, 80) for p in (64, 71)]       # tierce et septième de la mesure
        comp += [Note(b * 4 + 2.0, 0.3, p + root, 80) for p in (64, 71)]
    piece = Piece("fixture", "anticipation", ["pop"], 120.0, bass=bass, comp=comp, chords=chords)
    bass_acc, comp_acc = BassAcc(), CompAcc()
    assert bass_acc.add(piece) and comp_acc.add(piece)
    assert bass_acc.summary()["degrees"]["downbeat"]["root"] == 1.0
    assert comp_acc.summary()["voicing_vs_chord"]["third_and_seventh"] == 1.0


def test_sync_offsets_positive_means_bass_late() -> None:
    bass = [Note(b * 4 + 0.05, 0.5, 36) for b in range(16)]
    drums = [Note(b * 4, 0.1, 36) for b in range(16)]
    piece = Piece(
        "fixture", "sync", ["rock"], 120.0, bass=bass, drums=drums, quantized=False
    )
    acc = SyncAcc()
    assert acc.add(piece)
    stat = acc.summary()
    assert stat["bass_minus_kick_ms"]["n"] == 16
    assert stat["bass_minus_kick_ms"]["p50"] == 25.0
    assert stat["informative"] is True


def test_inferred_chord_is_marked_and_bass_degree_not_empty() -> None:
    comp = [Note(b * 4, 1.0, p) for b in range(8) for p in (60, 64, 67)]
    bass = [Note(b * 4, 0.8, 36) for b in range(8)]
    piece = Piece("fixture", "infer", ["reggae"], 120.0, bass=bass, comp=comp)
    piece.chords = infer_chords(piece, comp, bass=bass)
    piece.chords_inferred = True
    acc = BassAcc()
    assert acc.add(piece)
    stat = acc.summary()
    assert stat["chords"]["inferred_pieces"] == 1
    assert stat["degrees"]["downbeat"]["root"] == 1.0


def test_harte_symbols_parse() -> None:
    assert parse_harte("N") is None
    assert parse_harte("C:7(b9)").relative(1) == 1


def test_pop909_annotated_downbeats_override_misleading_one_four_midi(tmp_path) -> None:
    """Dans la vraie archive, 617 MIDI sont en 1/4 alors que les temps annotés font du 4/4."""
    import zipfile

    from harmonium_lab.styles.sources.pop909 import pieces

    midi = mido.MidiFile(ticks_per_beat=480)
    track = mido.MidiTrack()
    track.name = "PIANO"
    midi.tracks.append(track)
    track.append(mido.MetaMessage("time_signature", numerator=1, denominator=4))
    for _ in range(40):
        track.append(mido.Message("note_on", note=60, velocity=72, time=0))
        track.append(mido.Message("note_off", note=60, time=480))
    raw = io.BytesIO()
    midi.save(file=raw)
    path = tmp_path / "mini.zip"
    beats = "".join(
        f"{i / 2:.4f} 0.0 {1.0 if i % 4 == 0 else 0.0:.1f}\n" for i in range(40)
    )
    with zipfile.ZipFile(path, "w") as archive:
        archive.writestr("POP909/001/001.mid", raw.getvalue())
        archive.writestr("POP909/001/beat_midi.txt", beats)
        archive.writestr("POP909/001/chord_midi.txt", "0.0\t20.0\tC:maj\n")
    piece = list(pieces(path))[0]
    assert piece.beats_per_bar == 4.0
    assert piece.comp[0].on == 0.0
    assert piece.chords[0].chord.root == 0


# --- 021, L1 : sous-styles afro-cubains ---------------------------------------------------------


def _claves(template: set[int], cycles: int = 10, pitch: int = 75) -> list[Note]:
    """Coups de clave : les positions (doubles croches sur deux mesures) de `template` répétées `cycles` fois."""
    return [Note((c * 32 + p) / 4, 0.1, pitch, 90) for c in range(cycles) for p in sorted(template)]


def test_afrocuban_classifier_rejects_ambiguity_and_accepts_one_label() -> None:
    from harmonium_lab.styles.afrocuban import decide

    ok = decide(("Cha-Cha-Chá del Tren", "Orquesta"), None, 4.0, False, 118.0)
    assert (ok.sub_style, ok.tier, ok.rule) == ("cha_cha", "title", "accepte")
    # deux sous-styles désignés : rejet, jamais un choix arbitraire
    assert decide(("Si Te Contara (Bolero Cha Cha Cha)",), None, 4.0, False, 100.0).rule == "conflit"
    # Boléro de Ravel, rumba seule, salsa seule : aucun sous-style
    assert decide(("Bolero de Ravel",), None, 4.0, False, 70.0).rule == "mot_exclu"
    assert decide(("Rumba flamenca",), None, 4.0, False, 110.0).rule == "rumba_ambigu"
    salsa = decide(("Salsa del Barrio",), None, 4.0, False, 190.0)
    assert (salsa.sub_style, salsa.proxy) == (None, "salsa")
    # mètre et tempo contradictoires
    assert decide(("Mambo Jambo",), None, 3.0, False, 180.0).rule == "metre"
    assert decide(("Mambo Jambo",), None, 4.0, True, 180.0).rule == "metre"
    assert decide(("Bolero",), None, 4.0, False, 190.0).rule == "tempo"
    # un tag Last.fm de score ≥ 50 désigne ; en dessous, non ; titre et tag en désaccord : conflit
    assert decide(("Titre sans genre",), {"mambo": 80}, 4.0, False, 150.0).tier == "tag"
    assert decide(("Titre sans genre",), {"mambo": 30}, 4.0, False, 150.0).rule == "aucune_designation"
    assert decide(("Chacha",), {"mambo": 80}, 4.0, False, 120.0).rule == "conflit"
    assert decide(("Mambo",), {"mambo": 80}, 4.0, False, 150.0).tier == "title+tag"


def test_clave_form_and_direction_from_percussion() -> None:
    from harmonium_lab.styles.afrocuban import CLAVE_TEMPLATES, detect_clave

    for name, template in CLAVE_TEMPLATES.items():
        found = detect_clave(_claves(set(template)))
        assert found is not None, name
        form, _, direction = name.partition("_")
        assert (found.form, found.direction) == (form, direction)
        assert found.f1 == 1.0 and found.cycles == 10
    # trois coups sur cinq décalés d'une double croche : F1 trop bas, pas de clave
    assert detect_clave(_claves({1, 7, 13, 20, 24})) is None
    # des coups de clave trop rares ne suffisent pas
    assert detect_clave(_claves({0, 6, 12, 20, 24}, cycles=3)) is None
    # 3/4 : pas de clave
    assert detect_clave(_claves({0, 6, 12, 20, 24}), beats_per_bar=3.0) is None
    # la même clave écrite sur une seule mesure (styles d'éditeur de mambo et de guaguancó)
    from harmonium_lab.styles.afrocuban import CLAVE_TEMPLATES_ONE_BAR

    for name, template in CLAVE_TEMPLATES_ONE_BAR.items():
        notes = [Note((b * 16 + p) / 4, 0.1, 75, 90) for b in range(24) for p in sorted(template)]
        found = detect_clave(notes)
        assert found is not None and found.bars_per_cycle == 1 and found.key == f"{name}_1bar", name
    assert detect_clave(_claves({0, 6, 12, 20, 24})).key == "son_three_two"


def test_tumbao_and_latin_percussion_read_steps_of_a_straight_bar() -> None:
    from harmonium_lab.styles.afrocuban import LatinPercAcc, TumbaoAcc, bar_figure

    bass = [Note(b * 4 + s / 4, 0.2, 40, 90) for b in range(12) for s in (6, 12, 14)]
    perc = [Note(b * 4 + k, 0.1, 56, 80) for b in range(12) for k in range(4)]
    perc += [Note(b * 4 + s / 4, 0.1, 73, 80) for b in range(12) for s in range(0, 16, 2)]
    piece = Piece("test", "afro", [], 110.0, bass=bass, drums=perc, feel="straight")
    tumbao = TumbaoAcc()
    assert tumbao.add(piece)
    stat = tumbao.summary()
    assert stat["attack_at_step"]["0_beat_one"] == 0.0
    assert stat["attack_at_step"]["6_and_of_two"] == 1.0 and stat["core_6_and_12_share"] == 1.0
    # pas 14 joué et pas 0 absent à la mesure suivante : 11 mesures suivies d'une autre, toutes anticipées
    assert stat["anticipated_share"]["share_of_step14_bars"] == 1.0 and stat["anticipated_share"]["n"] == 11
    acc = LatinPercAcc()
    assert acc.add(piece)
    roles = acc.summary()["roles"]
    assert roles["cowbell"]["figure_shares"] == {"quarters": 1.0}
    assert roles["guiro"]["figure_shares"] == {"eighths": 1.0}
    assert roles["cowbell"]["step_probability"][0] == 1.0 and roles["cowbell"]["step_probability"][1] == 0.0
    assert bar_figure({0, 4, 8, 12}) == "quarters" and bar_figure(set(range(16))) == "sixteenths"


def test_iemp_cycle_is_rotated_to_three_two() -> None:
    from harmonium_lab.styles.sources.iemp import CLAVE_EIGHTHS, aligned, key_of

    two_three = {(p + 8) % 16 for p in CLAVE_EIGHTHS["son_three_two"]}
    assert aligned(two_three, "two_three") == set(CLAVE_EIGHTHS["son_three_two"])
    assert aligned({3}, "three_two") == {3}
    assert key_of({0, 3, 6}) == "x..x..x........."


def test_drum_role_reads_general_midi_bass_drum_and_floor_tom() -> None:
    """021/G4 : les sources GM jouent la grosse caisse en 35 et le tom grave en 41 ; la table Roland du GMD (36) reste inchangée."""
    from harmonium_lab.styles.measure import drum_role

    assert drum_role(36) == "kick" and drum_role(35) == "kick"
    assert drum_role(41) == "tom" and drum_role(43) == "tom"
    assert drum_role(38) == "snare" and drum_role(37) == "sidestick"
    assert drum_role(39) is None and drum_role(54) is None
