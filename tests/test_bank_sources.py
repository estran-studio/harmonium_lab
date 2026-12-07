"""021/L2 : extraction, tempo stable, échantillonnage déterministe et sources de la banque."""

from __future__ import annotations

import io
from concurrent.futures import ThreadPoolExecutor

import mido

from harmonium_lab.styles.bank.pool import bounded_map
from harmonium_lab.styles.bank.rules import Physical, Signals, decide, load_rules
from harmonium_lab.styles.core import MidiFile, read_midi
from harmonium_lab.styles.sources import groove2groove, pdmx, xmidi
from harmonium_lab.styles.sources.lmd import extract

RULES = load_rules()


def _midi(bpm: float = 120.0, bars: int = 20, title: str = "") -> bytes:
    """Basse GM 33 (une noire par temps) + batterie (charley sur les croches droites) en 4/4."""
    mid = mido.MidiFile(ticks_per_beat=480)
    conductor = mido.MidiTrack()
    conductor.append(mido.MetaMessage("track_name", name=title, time=0))
    conductor.append(mido.MetaMessage("set_tempo", tempo=mido.bpm2tempo(bpm), time=0))
    conductor.append(mido.MetaMessage("time_signature", numerator=4, denominator=4, time=0))
    bass = mido.MidiTrack()
    bass.append(mido.Message("program_change", channel=0, program=33, time=0))
    drums = mido.MidiTrack()
    for beat in range(bars * 4):
        bass.append(mido.Message("note_on", channel=0, note=36 + beat % 5, velocity=80, time=0))
        bass.append(mido.Message("note_off", channel=0, note=36 + beat % 5, time=480))
        for _ in range(2):
            drums.append(mido.Message("note_on", channel=9, note=42, velocity=70, time=0))
            drums.append(mido.Message("note_off", channel=9, note=42, time=240))
    mid.tracks.extend([conductor, bass, drums])
    out = io.BytesIO()
    mid.save(file=out)
    return out.getvalue()


def test_extract_reports_decision_and_titles() -> None:
    sig = Signals(lf={"reggae": 90}, tt={"reggae": 3}, aa_magd={"reggae"})
    piece, row = extract(
        _midi(bpm=80, title="Some Reggae"),
        "TRX/abc",
        lambda phys, text: decide(sig, phys, RULES),
    )
    assert row["reason"] == "accepted" and row["meter"] == "4/4" and row["feel"] == "straight"
    assert piece is not None and piece.styles == ["reggae"] and piece.notes["confidence"]
    assert len(piece.bass) == 80 and len(piece.drums) == 160
    assert "Some Reggae" in " ".join(read_midi(_midi(title="Some Reggae")).titles)


def test_extract_skip_bars_and_tempo_override() -> None:
    sig = Signals(bn="Bossa at T=250 - Fast Bossa", pd=["latin"])
    seen = {}

    def decide_fn(phys: Physical, _text: str):
        seen["phys"] = phys
        return decide(sig, phys, RULES)

    piece, row = extract(
        _midi(bars=20), "t/x", decide_fn, source="groove2groove", skip_bars=2, bpm=150.0, feel="straight", min_bars=12
    )
    assert seen["phys"].bpm == 150.0 and seen["phys"].feel == "straight"
    assert row["bpm"] == 150.0
    assert piece is not None and piece.styles == ["bossa"]
    assert min(n.on for n in piece.bass) == 0.0  # décompte retiré, notes recalées
    assert piece.n_bars == 18


def test_free_tempo_files_are_rejected_and_steady_ones_use_the_median() -> None:
    steady = MidiFile(480, 4, 4, 0, [(0, 120.0), (96000, 60.0)], [], 100000)
    assert steady.steady_tempo() == 120.0
    free = MidiFile(480, 4, 4, 0, [(0, 120.0), (48000, 60.0)], [], 96000)
    assert free.steady_tempo() is None


def test_bounded_map_keeps_order_and_laziness() -> None:
    consumed = []

    def source():
        for i in range(100):
            consumed.append(i)
            yield i

    with ThreadPoolExecutor(4) as pool:
        it = bounded_map(pool, lambda x: x * 2, source(), window=8)
        first = [next(it) for _ in range(3)]
        assert first == [0, 2, 4]
        assert len(consumed) <= 12  # pas de lecture anticipée de toute la source
        assert list(it) == [x * 2 for x in range(3, 100)]


def test_xmidi_sampling_is_deterministic_and_proportional() -> None:
    names = [f"XMIDI_happy_rock_{i:08d}.midi" for i in range(4000)]
    kept = [n for n in names if xmidi.kept(n, 0.15)]
    assert kept == [n for n in names if xmidi.kept(n, 0.15)]
    assert 0.12 < len(kept) / len(names) < 0.18
    assert xmidi.NAME.match("XMIDI_warm_jazz_8U8Q3FFZ.midi")["genre"] == "jazz"


def test_groove2groove_signals_use_name_and_genres() -> None:
    row = {"Long Name": "Bossa at T=250 - Fast Bossa", "Genre": "Latin", "Other Genres": "Bossa, Jazz", "Tempo": "250", "EvSw": "ev8"}
    sig = groove2groove.signals_of(row)
    assert sig.bn == row["Long Name"] and sig.pd == ["latin", "bossa", "jazz"]
    assert groove2groove.NAME.match("maj500.R_PRINZ_a.mid")["style"] == "R_PRINZ"


def test_pdmx_signals_keep_tokens_not_titles_as_genre() -> None:
    row = {"genres": "jazz-classical", "tags": "jazz-bossanova", "title": "Fly me to The Moon"}
    sig = pdmx.signals_of(row)
    assert sig.pd == ["jazz", "classical", "jazz", "bossanova"]
    assert decide(sig, Physical("4/4", 120.0, "straight"), RULES).style == "bossa"


CALLS: list[int] = []


def _square(x: int) -> int:
    CALLS.append(x)
    return x * x


def test_cached_map_reprend_les_tranches_et_s_invalide_avec_les_regles(tmp_path, monkeypatch):
    """Une tranche écrite n'est pas recalculée ; changer les règles invalide tout ; un arrêt perd au plus une tranche."""
    from harmonium_lab.styles.bank import pool as pool_module

    CALLS.clear()
    with ThreadPoolExecutor(2) as pool:
        first = list(pool_module.cached_map(pool, _square, range(7), tmp_path, shard=3))
        assert first == [i * i for i in range(7)]
        assert len(CALLS) == 7
        # tranche 1 perdue (arrêt en cours de calcul) : seule elle est recalculée
        (tmp_path / "shard-00001.pkl").unlink()
        CALLS.clear()
        again = list(pool_module.cached_map(pool, _square, range(7), tmp_path, shard=3))
        assert again == first and sorted(CALLS) == [3, 4, 5]
        # règles modifiées : tout est recalculé
        monkeypatch.setattr(pool_module, "_shard_key", lambda shard: f"autre:{shard}")
        CALLS.clear()
        assert list(pool_module.cached_map(pool, _square, range(7), tmp_path, shard=3)) == first
        assert len(CALLS) == 7
