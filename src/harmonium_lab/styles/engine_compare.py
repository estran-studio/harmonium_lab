"""Moteur → mesures S1 : le généré passe par les MÊMES accumulateurs que les corpus (021/L3).

`measure.py` (S1) range les attaques d'une `Piece` sur la grille du morceau (feel détecté par
`detect_feel`, 16 ou 12 pas…), puis agrège basse, comping, batterie et mise en place. Ici, chaque
graine du moteur devient une `Piece` (MIDI `--record-midi` pour les attaques, vélocités et durées ;
vérité terrain `--record-truth` pour les accords publiés) et passe par `BassAcc`, `CompAcc`,
`DrumAcc` et `SyncAcc` sans aucune variante : les chiffres sont comparables à `references/styles/`
parce que le code de mesure est le même.

Ce module ne contient aucun nom de style : les profils viennent de `styles.build.STYLE_PROFILE`
(champ `profile` des JSON de référence), les grilles utilisateur de `usergrid.py`.
"""

from __future__ import annotations

import json
import subprocess
from collections import Counter
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import mido

from ..backing.chords import Chord, ChordParseError, from_engine
from .core import ChordSpan, Note, Piece, attacks, detect_feel
from .harmony_stats import HarmonyAcc, grid_from_piece
from .measure import BassAcc, CompAcc, DrumAcc, SyncAcc, drum_role

# Canaux MIDI écrits par l'export du moteur : 0 mélodie, 1 accords (comping), 2 basse, 9 batterie GM.
CH_COMP, CH_BASS, CH_DRUMS = 1, 2, 9

# Percussion du moteur : les hauteurs GM que `backing.gmd_styles.PITCH_ROLE` nomme (grosse caisse, caisse
# claire, charlestons, ride, cloche 53, toms…) sont mesurées comme dans le GMD ; les autres (shaker 82,
# triangle 80-81, agogô 67-68, tambourin 54…) n'ont aucun rôle GMD : elles ne sont PAS mesurées, leur part
# est publiée (`unmapped_hits`). Aucune correspondance supposée.

@dataclass
class Run:
    """Une graine rendue : fichiers du moteur et grille d'accords publiée."""

    profile: str
    seed: int
    bars: int
    midi: Path
    truth: Path


def run_engine(engine_bin: Path, engine_dir: Path, profile_dir: Path, seed: int, bars: int,
               out_dir: Path, tag: str, force: bool = False, variants: tuple[tuple[str, str], ...] = ()) -> Run:
    """`harmonium-cli --export` hors ligne, sans audio (ni `--record-wav`, ni banque) : MIDI + vérité terrain.

    `variants` : `(groupe, nom)` imposés par `--force-variant groupe=nom` (sous-styles, plan 021) ; un binaire qui ne
    connaît pas ce drapeau (ou cette variante) fait échouer l'export avec un message qui le dit."""
    out_dir.mkdir(parents=True, exist_ok=True)
    stem = f"{tag}_b{bars}_s{seed}"
    midi, truth = out_dir / f"{stem}.mid", out_dir / f"{stem}.truth.json"
    if force or not (midi.is_file() and truth.is_file()):
        cmd = [str(engine_bin), "--export", "--bars", str(bars), "--profile", str(profile_dir),
               "--seed", str(seed), "--record-midi", str(midi), "--record-truth", str(truth)]
        for group, name in variants:
            cmd += ["--force-variant", f"{group}={name}"]
        proc = subprocess.run(cmd, capture_output=True, text=True, timeout=900, cwd=engine_dir)
        if proc.returncode != 0 or not (midi.is_file() and truth.is_file()):
            reason = (proc.stderr.strip().splitlines() or ["code de sortie " + str(proc.returncode)])[0]
            if variants and "--force-variant" in proc.stderr and "argument" in proc.stderr:
                reason = f"ce binaire ne connaît pas `--force-variant` (moteur sans les sous-styles) : {engine_bin}"
            raise RuntimeError(f"export moteur en échec (graine {seed}) : {reason}\n{' '.join(cmd)}\n"
                               f"{proc.stdout[-600:]}{proc.stderr[-1200:]}")
    return Run(tag, seed, bars, midi, truth)


def _midi_channels(path: Path) -> tuple[dict[int, list[tuple[float, float, int, int]]], float | None, int]:
    """Notes par canal `(début, durée, hauteur, vélocité)` en temps de noire ; tempo effectif ; ppq.

    Le moteur écrit deux événements de tempo au tick 0 (défaut, puis tempo de la graine) : le dernier
    à ce tick l'emporte, comme dans un lecteur. Aucun changement de tempo après le tick 0 n'est toléré."""
    mid = mido.MidiFile(str(path), clip=True)
    ppq = mid.ticks_per_beat
    on: dict[tuple[int, int], list[tuple[int, int]]] = {}
    raw: dict[int, list[tuple[float, float, int, int]]] = {}
    tempo: float | None = None
    late_tempo = False
    for track in mid.tracks:
        tick = 0
        for msg in track:
            tick += msg.time
            if msg.type == "set_tempo":
                if tick == 0:
                    tempo = mido.tempo2bpm(msg.tempo)
                elif abs(mido.tempo2bpm(msg.tempo) - (tempo or 0)) > 1e-6:
                    late_tempo = True
            elif msg.type == "note_on" and msg.velocity > 0:
                on.setdefault((msg.channel, msg.note), []).append((tick, msg.velocity))
            elif msg.type in ("note_off", "note_on"):
                stack = on.get((msg.channel, msg.note))
                if stack:
                    start, vel = stack.pop(0)
                    raw.setdefault(msg.channel, []).append((start / ppq, (tick - start) / ppq, msg.note, vel))
    if late_tempo:
        raise ValueError(f"{path.name} : changement de tempo après le tick 0, hors du périmètre de la mesure")
    return raw, tempo, ppq


def _chord_spans(truth: dict[str, Any], bars: int, beats_per_bar: float) -> tuple[list[ChordSpan], Counter[str]]:
    """Accords publiés par la vérité terrain, en temps de noire depuis le début, `bars` mesures ; les qualités non
    analysées sont comptées (jamais ignorées : `chord_at` garderait l'accord précédent et fausserait les degrés)."""
    changes: list[tuple[float, Chord]] = []
    skipped: Counter[str] = Counter()
    for entry in truth["measures"]:
        if entry["bar"] > bars:
            continue
        m = entry["measure"]
        steps = int(m["steps"])
        start = (entry["bar"] - 1) * beats_per_bar
        items = m.get("chord_changes") or [{"start_step": 0, "context": {
            "root_pc": m["chord_root_pc"], "bass_pc": m["chord_bass_pc"],
            "quality": m.get("chord_quality"), "is_minor": m["chord_is_minor"]}}]
        for c in items:
            ctx = c["context"]
            try:
                chord = from_engine(int(ctx["root_pc"]), int(ctx["bass_pc"]), ctx.get("quality"),
                                    bool(ctx["is_minor"]))
            except ChordParseError:
                skipped[str(ctx.get("quality"))] += 1
                continue
            changes.append((start + int(c["start_step"]) * beats_per_bar / steps, chord))
    changes.sort(key=lambda x: x[0])
    spans = [ChordSpan(t, changes[i + 1][0] if i + 1 < len(changes) else bars * beats_per_bar, c)
             for i, (t, c) in enumerate(changes)]
    return spans, skipped


def piece_from_run(run: Run, style: str) -> tuple[Piece, dict[str, Any]]:
    """`Piece` d'une graine + compte rendu (accords non analysés, percussion hors rôles, tempo, mètre)."""
    channels, bpm, _ = _midi_channels(run.midi)
    truth = json.loads(run.truth.read_text(encoding="utf-8"))
    first = next(e for e in truth["measures"] if e["bar"] == 1)["measure"]
    numerator, denominator = int(first["time_sig_numerator"]), int(first["time_sig_denominator"])
    if denominator == 4:
        beats, compound = float(numerator), False
    elif denominator == 8 and numerator in (6, 12):
        beats, compound = numerator / 2.0, True
    else:
        raise ValueError(f"mètre {numerator}/{denominator} hors du périmètre de S1")
    def notes(ch: int) -> list[Note]:
        return [Note(on, dur, p, v) for on, dur, p, v in sorted(channels.get(ch, []))]

    drums, unmapped = [], Counter()
    for n in notes(CH_DRUMS):
        if drum_role(n.pitch) is None:
            unmapped[n.pitch] += 1
            continue
        drums.append(n)
    chords, skipped = _chord_spans(truth, run.bars, beats)
    piece = Piece(
        source="engine", pid=f"{run.profile}:s{run.seed}", styles=[style], bpm=bpm,
        beats_per_bar=beats, compound=compound, bass=notes(CH_BASS), comp=notes(CH_COMP),
        comp_kind="comp", drums=drums, chords=chords or None, chords_inferred=False,
        performer=f"seed{run.seed}", quantized=False, n_bars=run.bars)
    onsets = ([n.on for n in drums if drum_role(n.pitch) in ("hat_closed", "ride", "hat_open")] if drums
              else [g[0].on for g in attacks(piece.comp)] if piece.comp else [n.on for n in piece.bass])
    piece.feel = detect_feel(onsets)[0]
    total_drum = sum(1 for n in notes(CH_DRUMS))
    info = {"chords_unparsed": sum(skipped.values()), "chords_unparsed_qualities": dict(skipped), "drum_hits": total_drum,
            "unmapped_hits": sum(unmapped.values()), "unmapped_pitches": dict(unmapped),
            "bpm": bpm, "feel": piece.feel, "session": {g["group"]: g["name"] for g in first.get("session", [])}}
    return piece, info


class Measured:
    """Accumulateurs S1 d'un jeu de graines (un profil sous une grille donnée)."""

    def __init__(self, harmony: bool = True) -> None:
        self.bass, self.comp, self.drums, self.sync = BassAcc(), CompAcc(), DrumAcc(), SyncAcc()
        self.harmony = HarmonyAcc() if harmony else None   # sous une grille utilisateur, la grille est celle de l'utilisateur : rien à mesurer
        self.infos: list[dict[str, Any]] = []

    def add(self, piece: Piece, info: dict[str, Any]) -> None:
        self.infos.append(info)
        if self.harmony is not None and (grid := grid_from_piece(piece, "engine")) is not None:
            self.harmony.add(grid)
        if piece.bass:
            self.bass.add(piece)
        if piece.comp:
            self.comp.add(piece)
        if piece.drums:
            self.drums.add(piece)
        if piece.drums and (piece.bass or piece.comp):
            self.sync.add(piece)

    def summary(self) -> dict[str, Any]:
        """Même schéma que `Acc.summary` de `build.py` (une source « engine »)."""
        out: dict[str, Any] = {}
        for name in ("bass", "comp", "drums"):
            acc = getattr(self, name)
            if acc.pieces:
                out[name] = acc.summary()
        if self.sync.pieces:
            out["sync"] = self.sync.summary()
        if self.harmony is not None and (h := self.harmony.summary()) is not None:
            out["harmony"] = h
        return out


    def extra(self) -> dict[str, Any]:
        """Compteurs bruts et tempos par graine (les métriques de couverture et de plage les lisent)."""
        return {
            "counters": {"bass.patterns": self.bass.patterns, "comp.patterns": self.comp.patterns,
                         "comp.stacks": self.comp.stacks, "drums.kick_pat": self.drums.kick_pat,
                         "drums.snare_pat": self.drums.snare_pat, "drums.ks_pat": self.drums.ks_pat},
            "tempos": [i["bpm"] for i in self.infos if i["bpm"]],
        }


def measure_runs(runs: list[Run], style: str, harmony: bool = True) -> Measured:
    measured = Measured(harmony)
    for run in runs:
        piece, info = piece_from_run(run, style)
        measured.add(piece, info)
    return measured
