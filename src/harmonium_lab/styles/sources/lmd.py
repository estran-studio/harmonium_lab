"""Lakh MIDI Dataset (LMD-matched, CC BY 4.0) : basse, comping, batterie de morceaux étiquetés par genre.

**Étiquetage (021/L2).** LMD n'a aucune étiquette de style. Les morceaux de LMD-matched portent
l'identifiant MSD `TR…` dans leur chemin ; `bank.labels` joint tagtraum CD1/CD2/CD2C, AllMusic
MAGD/MASD, les tags Last.fm et le titre MSD ; `bank.rules` vote (confiance noisy-OR × contraintes
physiques, `bank/rules.json`). Jusqu'à `PER_SONG` MIDI par `TR…` (score d'appariement ≥ `MIN_MATCH_SCORE`).
Chaque candidat analysé laisse une ligne de journal (accepté ou rejeté, avec la cause).

**Rôles.** Batterie : canal 10. Basse : programmes GM 32-39 (ou nom de piste « bass ») ; la piste
la plus fournie et la plus grave. Comping : pistes de guitare (24-31), de piano et claviers (0-7,
16-20) **polyphoniques** (au moins `MIN_POLYPHONY` des attaques à ≥ 2 notes) ; la plus polyphonique.
Fichiers à changement de mètre, à tempo libre (plus de 10 % de la durée à > 25 % du tempo médian) ou hors
2/4-12/8 écartés ; le tempo retenu est le tempo médian pondéré par la durée.
"""

from __future__ import annotations

import re
import tarfile
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from typing import Callable, Iterator

from ..bank.labels import MsdLabels
from ..bank.pool import cached_map
from ..bank.rules import Decision, Physical, Signals, decide, label_only, load_rules, meter_label
from ..harmony import infer_chords
from ..core import (
    Note,
    Piece,
    attacks,
    detect_feel,
    meter_of,
    monophonic_bass,
    read_midi,
)

MIN_MATCH_SCORE = 0.70
PER_SONG = 3
MIN_POLYPHONY = 0.25
MIN_BARS = 16
BASS_PROGRAMS = range(32, 40)
GUITAR_PROGRAMS = range(24, 32)
KEYS_PROGRAMS = (*range(0, 8), *range(16, 21))
MIN_NOTES = {"bass": 48, "comp": 48, "drums": 64}

# --- Extraction des rôles ---------------------------------------------------------------------


def _polyphony(notes: list[Note]) -> tuple[float, int]:
    groups = attacks(notes)
    if not groups:
        return 0.0, 0
    return sum(1 for g in groups if len({n.pitch for n in g}) >= 2) / len(groups), len(
        groups
    )


DecideFn = Callable[[Physical, str], Decision]


def _shift(notes: list[Note], cut: float) -> list[Note]:
    return [Note(n.on - cut, n.dur, n.pitch, n.vel) for n in notes if n.on >= cut]


def extract(
    data: bytes,
    pid: str,
    decide_fn: DecideFn,
    source: str = "lmd",
    skip_bars: int = 0,
    performer: str | None = None,
    bpm: float | None = None,
    feel: str | None = None,
    min_bars: int = MIN_BARS,
) -> tuple[Piece | None, dict]:
    """(`Piece` ou `None`, ligne de journal) depuis les octets d'un MIDI.

    `decide_fn(physique, texte_embarqué)` rend la `Decision` de style ; la pièce n'est construite que
    si elle est acceptée. Les causes de rejet avant décision : `unreadable`, `meter_unsupported`,
    `signature_change`, `free_tempo`, `no_role`, `too_short`. `skip_bars` retire les premières mesures
    (décompte d'un rendu BiaB) et recale les notes sur la mesure. `bpm` et `feel` remplacent les valeurs
    du fichier quand la source les déclare (rendus à tempo fixe) ; `min_bars` borne la longueur.
    """
    row: dict = {"id": pid, "source": source}
    try:
        mid = read_midi(data)
    except Exception:  # noqa: BLE001 — fichier corrompu : écarté
        return None, {**row, "style": None, "reason": "unreadable"}
    meter = meter_of(mid)
    if meter is None or mid.bpm is None:
        return None, {**row, "style": None, "reason": "meter_unsupported"}
    steady = mid.steady_tempo()
    if mid.signature_changes:
        return None, {**row, "style": None, "reason": "signature_change"}
    if steady is None:
        return None, {**row, "style": None, "reason": "free_tempo"}
    drums = [n for t in mid.tracks if t.is_drums for n in t.notes]
    bass_tracks = [
        t
        for t in mid.tracks
        if not t.is_drums
        and (
            t.program in BASS_PROGRAMS
            or re.search(r"bass", t.name, re.I)
            and t.program is not None
            and t.program < 40
            and not re.search(r"drum", t.name, re.I)
        )
    ]
    bass, bass_track = [], None
    if bass_tracks:
        bass_track = max(bass_tracks, key=lambda t: len(t.notes))
        bass = monophonic_bass(bass_track.notes)
    comps = []
    for t in mid.tracks:
        if t.is_drums or t.program is None or t is bass_track:
            continue
        kind = (
            "guitar"
            if t.program in GUITAR_PROGRAMS
            else ("keys" if t.program in KEYS_PROGRAMS else None)
        )
        if kind is None:
            continue
        poly, n_att = _polyphony(t.notes)
        if poly >= MIN_POLYPHONY and n_att >= MIN_NOTES["comp"] // 2:
            comps.append((poly * n_att, kind, t.notes))
    comp, kind = ([], "comp")
    if comps:
        _, kind, comp = max(comps, key=lambda c: c[0])
    if skip_bars:
        cut = skip_bars * meter[0]
        bass = _shift(bass, cut)
        comp = _shift(comp, cut)
        drums = _shift(drums, cut)
    if not (
        len(bass) >= MIN_NOTES["bass"]
        or len(comp) >= MIN_NOTES["comp"]
        or len(drums) >= MIN_NOTES["drums"]
    ):
        return None, {**row, "style": None, "reason": "no_role"}
    onsets = (
        [n.on for n in drums if n.pitch in (42, 44, 46, 51, 53, 59)]
        or [n.on for n in bass]
        or [n.on for n in comp]
    )
    detected, _ = detect_feel(onsets)
    feel = feel or detected
    tempo = bpm or steady
    phys = Physical(meter_label(*meter), tempo, feel)
    decision = decide_fn(phys, " / ".join(mid.titles))
    row.update(
        {
            "style": decision.style,
            "confidence": decision.confidence,
            "reason": decision.reason,
            "groups": decision.groups,
            "runner_up": decision.runner_up,
            "label_top": decision.label_top,
            "meter": phys.meter,
            "bpm": round(tempo, 1),
            "feel": feel,
        }
    )
    if decision.style is None:
        return None, row
    n_bars = int(
        max((n.on + n.dur for n in (bass or comp or drums)), default=0) // meter[0]
    )
    if n_bars < min_bars:
        return None, {**row, "style": None, "reason": "too_short"}
    piece = Piece(
        source=source,
        pid=pid,
        styles=[decision.style],
        bpm=tempo,
        beats_per_bar=meter[0],
        compound=meter[1],
        bass=bass if len(bass) >= MIN_NOTES["bass"] else [],
        comp=comp if len(comp) >= MIN_NOTES["comp"] else [],
        comp_kind=kind,
        drums=drums if len(drums) >= MIN_NOTES["drums"] else [],
        feel=feel,
        performer=performer,
        quantized=None,
        n_bars=n_bars,
        notes={"confidence": str(decision.confidence)},
    )
    if piece.bass and piece.comp:  # accords déduits du comping et de la basse (marqués inférés)
        piece.chords = infer_chords(piece, piece.comp, bass=piece.bass)
        piece.chords_inferred = bool(piece.chords)
    return piece, row


def _work(args):
    name, data, tid, md5, sig = args
    rules = load_rules()

    def decide_fn(phys: Physical, text: str) -> Decision:
        sig.mx = text
        return decide(sig, phys, rules)

    piece, row = extract(data, f"{tid}/{md5}", decide_fn)
    if piece is not None:
        row_a = decide(sig, Physical(row["meter"], row["bpm"], row["feel"]), rules, only=("tt", "aa"))
        row_b = decide(sig, Physical(row["meter"], row["bpm"], row["feel"]), rules, only=("lf", "ti", "mx"))
        row["fam_a"], row["fam_b"] = row_a.style, row_b.style
    return piece, row


def pieces(
    archive: Path,
    labels: MsdLabels,
    workers: int = 3,
    limit: int | None = None,
    journal: list[dict] | None = None,
    counts: dict | None = None,
    cache: Path | None = None,
) -> Iterator[Piece]:
    """Parcourt l'archive une fois ; seuls les MIDI à signal d'étiquettes ≥ `prefilter` sont analysés."""
    rules = load_rules()
    wanted = {(tid, md5): (tid, score) for tid, lst in labels.matches.items() for md5, score in lst}
    counts = counts if counts is not None else {}

    def candidates() -> Iterator[tuple]:
        sig_cache: dict[str, tuple[Signals, bool]] = {}
        with tarfile.open(archive, "r|gz") as tar:
            for member in tar:
                if not member.isfile() or not member.name.endswith(".mid"):
                    continue
                parts = member.name.split("/")
                tid, md5 = parts[-2], parts[-1][:-4]
                if (tid, md5) not in wanted:
                    continue
                counts["scanned"] = counts.get("scanned", 0) + 1
                if counts["scanned"] % 5000 == 0:
                    print(f"S1: lmd: {counts}", flush=True)
                if tid not in sig_cache:  # une seule évaluation des étiquettes par morceau MSD (jusqu'à 3 MIDI)
                    sig = labels.signals(tid)
                    scored = label_only(sig, rules)
                    keep = bool(scored) and max(v[0] for v in scored.values()) >= rules["prefilter"]
                    sig_cache.clear()
                    sig_cache[tid] = (sig, keep)
                sig, keep = sig_cache[tid]
                if not keep:
                    counts["no_label_signal"] = counts.get("no_label_signal", 0) + 1
                    continue
                data = tar.extractfile(member).read()  # type: ignore[union-attr]
                yield (member.name, data, tid, md5, sig)

    count = 0
    with ProcessPoolExecutor(workers) as pool:
        for piece, row in cached_map(pool, _work, candidates(), cache):
            counts["analysed"] = counts.get("analysed", 0) + 1
            if journal is not None:
                journal.append(row)
            if piece is not None:
                yield piece
                count += 1
                if limit and count >= limit:
                    return
