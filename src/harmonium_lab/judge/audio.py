"""021/L4 — export du moteur, coupure de couches MIDI, rendu hors ligne (fluidsynth, fichier seulement) et cache des clips.

Aucun son n'est joué : `fluidsynth -F` écrit un fichier (rendu rapide, pas de pilote audio) et `harmonium-cli --export` rend hors
ligne. Chaîne commune au moteur et aux références de la banque : MIDI → fluidsynth 16 kHz → GeneralUser GS (la banque du
moteur, `assets/GeneralUser-GS.sf2`) → mono → gain pour un RMS fixe → MAEST. Le **même** code rend le MIDI du moteur et le
MIDI reconstruit d'une pièce de la banque : c'est ce qui donne « timbre égal ».

Un clip est identifié par `sha1(MIDI + banque + paramètres de rendu + modèle)` : un rendu déjà fait n'est pas refait (calcul
reprenable : `<travail>/clips/<clé>.npz`, quelques ko par clip ; les WAV ne sont jamais conservés).
"""

from __future__ import annotations

import hashlib
import io
import os
import shutil
import subprocess
import tempfile
from dataclasses import dataclass
from pathlib import Path

import mido
import numpy as np
import soundfile as sf

from . import model as maest
from .targets import CH_BASS, CH_CHORDS, CH_DRUMS, KIT_NOTES

RENDER_RATE = 16000
RENDER_GAIN = 0.4  # `fluidsynth -g` : fixe, le niveau final vient du RMS cible
TARGET_RMS = 0.05  # ≈ −26 dBFS sur le signal mono 16 kHz
RENDER_VERSION = "L4-1"


# ── Moteur ────────────────────────────────────────────────────────────────────────────────────────

def engine_info(engine_dir: Path, engine_bin: Path) -> dict:
    def git(*args: str) -> str:
        return subprocess.run(["git", "-C", str(engine_dir), *args], capture_output=True, text=True).stdout.strip()

    tuning = ""
    for path in (engine_dir / "harmonium_core").rglob("*.rs"):
        for line in path.read_text(encoding="utf-8", errors="ignore").splitlines():
            if "TUNING_VERSION" in line and "const" in line:
                tuning = line.split("=")[-1].strip(" ;")
                break
        if tuning:
            break
    return {
        "binary": str(engine_bin),
        "commit": git("rev-parse", "--short", "HEAD"),
        "tuning_version": tuning,
        "working_tree_dirty": bool(git("status", "--porcelain", "--untracked-files=no")),
        "binary_sha256": hashlib.sha256(engine_bin.read_bytes()).hexdigest()[:16],
    }


def export_midi(engine_bin: Path, engine_dir: Path, profile: str, variant: tuple[str, str] | None, seed: int, bars: int,
                *, wav: Path | None = None, soundfont: Path | None = None, profile_dir: Path | None = None) -> bytes:
    """MIDI d'une session du moteur (`--export --record-midi`), plus le WAV natif du moteur si `wav` est donné.

    `profile_dir` : dossier de profils externe (`<profile_dir>/<profile>`, `--profile`) au lieu du profil embarqué (`--style`)."""
    with tempfile.TemporaryDirectory(prefix="l4-") as tmp:
        out = Path(tmp) / "out.mid"
        which = ["--profile", str(profile_dir / profile)] if profile_dir else ["--style", profile]
        cmd = [str(engine_bin), "--export", "--bars", str(bars), *which, "--seed", str(seed), "--record-midi", str(out)]
        if variant:
            cmd += ["--force-variant", f"{variant[0]}={variant[1]}"]
        if wav is not None:
            cmd += ["--record-wav", str(wav)]
            if soundfont is not None:
                cmd += ["--soundfont", str(soundfont)]
        proc = subprocess.run(cmd, cwd=engine_dir, capture_output=True, text=True, timeout=300)
        if proc.returncode != 0 or not out.is_file():
            raise RuntimeError(f"harmonium-cli a échoué ({' '.join(cmd)}) : {(proc.stdout + proc.stderr)[-400:]}")
        return out.read_bytes()


# ── MIDI : couches ────────────────────────────────────────────────────────────────────────────────

def layer_of(channel: int, note: int) -> str | None:
    """Couche d'une note du moteur (`None` : voix hors couches diagnostiquées, jamais coupée)."""
    if channel == CH_BASS:
        return "bass"
    if channel == CH_CHORDS:
        return "chords"
    if channel == CH_DRUMS:
        return "kit" if note in KIT_NOTES else "latin"
    return None


def layers_present(midi: bytes) -> dict[str, int]:
    counts: dict[str, int] = {}
    for track in mido.MidiFile(file=io.BytesIO(midi)).tracks:
        for m in track:
            if m.type == "note_on" and m.velocity > 0:
                layer = layer_of(m.channel, m.note)
                if layer:
                    counts[layer] = counts.get(layer, 0) + 1
    return counts


def mute_layer(midi: bytes, layer: str) -> bytes:
    """Le même MIDI sans les notes de `layer` (mêmes tempos, programmes, durée : les autres voix ne bougent pas)."""
    src = mido.MidiFile(file=io.BytesIO(midi))
    out = mido.MidiFile(type=src.type, ticks_per_beat=src.ticks_per_beat)
    for track in src.tracks:
        new = mido.MidiTrack()
        carry = 0
        for m in track:
            if m.type in ("note_on", "note_off") and layer_of(m.channel, m.note) == layer:
                carry += m.time
                continue
            new.append(m.copy(time=m.time + carry))
            carry = 0
        out.tracks.append(new)
    buf = io.BytesIO()
    out.save(file=buf)
    return buf.getvalue()


def channel_setup(midi: bytes) -> dict[int, dict[str, int]]:
    """Dernier programme et contrôleurs 7 (volume), 10 (panoramique), 91 (réverbération) de chaque canal du MIDI du moteur."""
    state: dict[int, dict[str, int]] = {}
    for track in mido.MidiFile(file=io.BytesIO(midi)).tracks:
        for m in track:
            if m.type == "program_change":
                state.setdefault(m.channel, {})["program"] = m.program
            elif m.type == "control_change" and m.control in (7, 10, 91):
                state.setdefault(m.channel, {})[f"cc{m.control}"] = m.value
    return state


def first_tempo(midi: bytes) -> float | None:
    for track in mido.MidiFile(file=io.BytesIO(midi)).tracks:
        tempos = [m.tempo for m in track if m.type == "set_tempo"]
        if tempos:
            return mido.tempo2bpm(tempos[-1])  # le dernier tempo écrit à t = 0 est celui que lit un lecteur
    return None


# ── Rendu ─────────────────────────────────────────────────────────────────────────────────────────

def fluidsynth_version() -> str:
    exe = shutil.which("fluidsynth")
    if exe is None:
        raise RuntimeError("fluidsynth introuvable : `brew install fluid-synth`")
    out = subprocess.run([exe, "--version"], capture_output=True, text=True).stdout
    return out.splitlines()[0].strip() if out else "inconnue"


def render_midi(midi: bytes, soundfont: Path) -> np.ndarray:
    """MIDI → signal mono 16 kHz (float32), fichier temporaire seulement."""
    exe = shutil.which("fluidsynth")
    if exe is None:
        raise RuntimeError("fluidsynth introuvable : `brew install fluid-synth`")
    with tempfile.TemporaryDirectory(prefix="l4-") as tmp:
        mid, wav = Path(tmp) / "in.mid", Path(tmp) / "out.wav"
        mid.write_bytes(midi)
        proc = subprocess.run(
            [exe, "-ni", "-g", str(RENDER_GAIN), "-r", str(RENDER_RATE), "-F", str(wav), str(soundfont), str(mid)],
            capture_output=True, text=True, timeout=300,
        )
        if not wav.is_file() or wav.stat().st_size == 0:
            raise RuntimeError(f"fluidsynth n'a rien produit : {(proc.stdout + proc.stderr)[-300:]}")
        y, sr = sf.read(wav, dtype="float32")
    assert sr == RENDER_RATE
    return y.mean(axis=1) if y.ndim > 1 else y


def load_native(wav: Path) -> np.ndarray:
    """WAV natif du moteur (44,1 kHz stéréo, OxiSynth) → mono 16 kHz."""
    import librosa

    y, sr = sf.read(wav, dtype="float32")
    y = y.mean(axis=1) if y.ndim > 1 else y
    return librosa.resample(y, orig_sr=sr, target_sr=RENDER_RATE, res_type="soxr_hq").astype(np.float32)


# ── Clips et cache ────────────────────────────────────────────────────────────────────────────────

@dataclass
class Clip:
    key: str
    logits: np.ndarray  # (W, 400)
    emb: np.ndarray  # (W, 768)
    gain: float
    seconds: float

    def probs(self) -> np.ndarray:
        """Probabilité de chaque style : sigmoïde moyennée sur les fenêtres de 30 s (400,)."""
        return maest.sigmoid(self.logits).mean(axis=0)


def _file_sha(path: Path) -> str:
    h = hashlib.sha1()
    with path.open("rb") as fh:
        for block in iter(lambda: fh.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


class ClipCache:
    """Rend, classe et met en cache. `gain=None` : le gain est celui qui amène ce clip à `TARGET_RMS` ; sinon (coupure d'une
    couche) celui du clip complet, pour que retirer une voix baisse le niveau au lieu de le renormaliser."""

    def __init__(self, work: Path, soundfont: Path, model: "maest.Maest") -> None:
        self.dir = work / "clips"
        self.dir.mkdir(parents=True, exist_ok=True)
        self.sf2 = soundfont
        self.model = model
        self._sf2_sha = _file_sha(soundfont)
        self._tag = f"{RENDER_VERSION}|{fluidsynth_version()}|{RENDER_RATE}|{RENDER_GAIN}|{TARGET_RMS}|{maest.MODEL_ID}|{maest.WINDOW_S}|{maest.HOP_S}"
        self.hits = self.misses = 0

    def _path(self, key: str) -> Path:
        return self.dir / key[:2] / f"{key}.npz"

    def _load(self, key: str) -> Clip | None:
        path = self._path(key)
        if not path.is_file():
            return None
        try:
            z = np.load(path)
            return Clip(key, z["logits"], z["emb"], float(z["gain"]), float(z["seconds"]))
        except Exception:  # noqa: BLE001 — fichier tronqué par une coupure : refait
            path.unlink(missing_ok=True)
            return None

    def _store(self, key: str, logits: np.ndarray, emb: np.ndarray, gain: float, seconds: float) -> Clip:
        path = self._path(key)
        path.parent.mkdir(parents=True, exist_ok=True)
        tmp = path.with_suffix(".tmp.npz")
        np.savez_compressed(tmp, logits=logits.astype(np.float32), emb=emb.astype(np.float32), gain=gain, seconds=seconds)
        os.replace(tmp, path)
        return Clip(key, logits, emb, gain, seconds)

    def _classify(self, y: np.ndarray, key: str, gain: float | None) -> Clip:
        if gain is None:
            rms = float(np.sqrt(np.mean(np.square(y, dtype=np.float64)))) or 1e-9
            gain = TARGET_RMS / rms
        out = self.model(np.clip(y * gain, -1.0, 1.0))
        return self._store(key, out.logits, out.emb, gain, len(y) / RENDER_RATE)

    def midi(self, midi: bytes, *, gain: float | None = None) -> Clip:
        key = hashlib.sha1(midi + self._sf2_sha.encode() + self._tag.encode() + repr(gain).encode()).hexdigest()
        hit = self._load(key)
        if hit is not None:
            self.hits += 1
            return hit
        self.misses += 1
        return self._classify(render_midi(midi, self.sf2), key, gain)

    def native(self, wav: Path) -> Clip:
        """Rendu natif du moteur (OxiSynth, canal Odin éventuel) : même classifieur, autre synthèse."""
        key = hashlib.sha1(_file_sha(wav).encode() + b"native" + self._tag.encode()).hexdigest()
        hit = self._load(key)
        if hit is not None:
            self.hits += 1
            return hit
        self.misses += 1
        return self._classify(load_native(wav), key, None)
