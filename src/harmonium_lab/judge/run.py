"""021/L4 — rend et classe les clips d'un (profil, sous-style) : moteur, rendu natif, coupures de couches, références.

Sortie : `<travail>/manifest/<clé>.json` (quels clips du cache composent chaque groupe) ; les clips sont dans
`<travail>/clips/`. Reprenable : un clip déjà classé n'est pas refait, un manifeste complet n'est pas recalculé
(`--force` le refait ; les clips restent en cache). `report.py` lit ces deux dossiers.
"""

from __future__ import annotations

import json
import pickle
import tempfile
import time
from pathlib import Path

from ..backing.corpus_cache import ROOT
from . import audio, refs
from .model import MODEL_ID, Maest
from .targets import BY_KEY, LAYERS, TARGETS, Target

DEFAULT_SEEDS = 16
DEFAULT_BARS = 32
DEFAULT_ABLATION_SEEDS = 8
DEFAULT_ABLATION_REFS = 8


def manifest_path(work: Path, key: str) -> Path:
    return work / "manifest" / f"{key.replace(':', '__')}.json"


def run_target(t: Target, *, engine_bin: Path, engine_dir: Path, soundfont: Path, work: Path, cache: audio.ClipCache,
               seeds: int, bars: int, abl_seeds: int, abl_refs: int, force: bool, log=print, profile_dir: Path | None = None) -> dict:
    out = manifest_path(work, t.key)
    out.parent.mkdir(parents=True, exist_ok=True)
    if out.is_file() and not force:
        log(f"[{t.key}] manifeste déjà complet : {out}")
        return json.loads(out.read_text(encoding="utf-8"))
    t0 = time.time()
    manifest: dict = {"target": t.key, "profile": t.profile, "variant": list(t.engine_variant) if t.engine_variant else None,
                      "bars": bars, "seeds": seeds, "engine": [], "ablation": {l: [] for l in LAYERS}, "refs": []}
    full_by_seed: dict[int, audio.Clip] = {}
    midi_by_seed: dict[int, bytes] = {}
    for seed in range(1, seeds + 1):
        with tempfile.TemporaryDirectory(prefix="l4-") as tmp:
            wav = Path(tmp) / "native.wav"
            midi = audio.export_midi(engine_bin, engine_dir, t.profile, t.engine_variant, seed, bars, wav=wav, soundfont=soundfont,
                                     profile_dir=profile_dir)
            clip = cache.midi(midi)
            native = cache.native(wav)
        midi_by_seed[seed], full_by_seed[seed] = midi, clip
        manifest["engine"].append({"seed": seed, "key": clip.key, "native_key": native.key, "seconds": clip.seconds,
                                   "bpm": audio.first_tempo(midi)})
        log(f"[{t.key}] moteur graine {seed}/{seeds} : {clip.seconds:.0f} s")
    present = audio.layers_present(midi_by_seed[1])
    manifest["layers_present"] = present
    for layer in LAYERS:
        if present.get(layer, 0) == 0:
            continue
        for seed in range(1, abl_seeds + 1):
            cut = audio.mute_layer(midi_by_seed[seed], layer)
            c = cache.midi(cut, gain=full_by_seed[seed].gain)
            manifest["ablation"][layer].append({"seed": seed, "key": c.key})
        log(f"[{t.key}] coupure {layer} : {abl_seeds} graines")

    setup = audio.channel_setup(midi_by_seed[1])
    manifest["setup"] = {str(k): v for k, v in setup.items()}
    rows = refs.select(refs.candidates(t))
    pieces = load_pieces_cached(work, t, rows)
    log(f"[{t.key}] références : {len(pieces)}/{len(rows)} pièces lues")
    for n, row in enumerate(r for r in rows if r.id in pieces):
        piece = pieces[row.id]
        midi = refs.piece_to_midi(piece, setup, bars)
        if not audio.layers_present(midi):
            continue
        clip = cache.midi(midi)
        entry = {"id": row.id, "source": row.source, "detail": row.detail, "confidence": row.confidence, "key": clip.key,
                 "bpm": piece.bpm, "seconds": clip.seconds, "abl": {}}
        if n < abl_refs:
            have = audio.layers_present(midi)
            for layer in LAYERS:
                if have.get(layer, 0):
                    entry["abl"][layer] = cache.midi(audio.mute_layer(midi, layer), gain=clip.gain).key
        manifest["refs"].append(entry)
    manifest["cache"] = {"hits": cache.hits, "misses": cache.misses}
    manifest["elapsed_s"] = round(time.time() - t0, 1)
    out.write_text(json.dumps(manifest, indent=1, ensure_ascii=False), encoding="utf-8")
    log(f"[{t.key}] terminé en {manifest['elapsed_s']} s ({len(manifest['refs'])} références)")
    return manifest


def load_pieces_cached(work: Path, t: Target, rows: list[refs.RefRow]) -> dict:
    path = work / "pieces" / f"{t.ref_label.replace(':', '__')}.pkl"
    ids = sorted(r.id for r in rows)
    if path.is_file():
        stored = pickle.loads(path.read_bytes())
        if stored["ids"] == ids:
            return stored["pieces"]
    pieces = refs.load_pieces(rows)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(pickle.dumps({"ids": ids, "pieces": pieces}, protocol=pickle.HIGHEST_PROTOCOL))
    return pieces


def run(args) -> None:
    engine_dir = Path(args.engine_dir).resolve()
    engine_bin = Path(args.engine_bin).resolve() if args.engine_bin else engine_dir / "target" / "release" / "harmonium-cli"
    soundfont = Path(args.soundfont).resolve() if args.soundfont else engine_dir / "assets" / "GeneralUser-GS.sf2"
    info = audio.engine_info(engine_dir, engine_bin)
    work = Path(args.work) / f"{info['commit']}-{info['binary_sha256'][:8]}"
    work.mkdir(parents=True, exist_ok=True)
    (work / "engine.json").write_text(json.dumps(info, indent=1), encoding="utf-8")
    print(f"moteur {info['commit']} (TUNING {info['tuning_version']}), travail : {work}", flush=True)
    only = set(args.only or [])
    todo = [t for t in TARGETS if not only or t.key in only or t.profile in only]
    if not todo:
        raise SystemExit(f"aucune cible parmi {sorted(BY_KEY)}")
    model = Maest()
    print(f"modèle {MODEL_ID} sur {model.device}", flush=True)
    cache = audio.ClipCache(work, soundfont, model)
    for t in todo:
        run_target(t, engine_bin=engine_bin, engine_dir=engine_dir, soundfont=soundfont, work=work, cache=cache,
                   seeds=args.seeds, bars=args.bars, abl_seeds=args.ablation_seeds, abl_refs=args.ablation_refs,
                   force=args.force, log=lambda m: print(m, flush=True))
