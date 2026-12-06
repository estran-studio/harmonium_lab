"""MidiCaps (Hugging Face `amaai-lab/MidiCaps`, CC BY-SA 4.0) : MIDI de Lakh-full + genre **prédit**.

168 385 MIDI de LMD-full avec pour chacun les deux genres les plus probables d'un classifieur audio
(sur le rendu du MIDI), tempo, signature, instruments. Pas d'identifiant MSD. **Étiquette faible**
(modèle, pas annotateur) : groupe `mc`, avec une précision calibrée par genre contre les étiquettes MSD
des MIDI appariés (`bank.calibration`). Les MIDI déjà classés via LMD-matched sont exclus (aucun
doublon) ; rock et pop prédits ne servent pas (trop généraux). Le titre embarqué (`mx`) corrobore.
"""

from __future__ import annotations

import json
import tarfile
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from typing import Iterator

from ..bank.pool import cached_map
from ..bank.rules import Decision, Physical, Signals, decide, label_only, load_rules
from ..core import Piece
from .lmd import extract


def load_captions(path: Path) -> dict[str, dict]:
    out: dict[str, dict] = {}
    with path.open(encoding="utf-8") as f:
        for line in f:
            r = json.loads(line)
            md5 = Path(r["location"]).stem
            out[md5] = {"genre": r["genre"], "prob": r["genre_prob"]}
    return out


def _work(args):
    data, pid, sig = args
    rules = load_rules()

    def decide_fn(phys: Physical, text: str) -> Decision:
        sig.mx = text
        return decide(sig, phys, rules)

    return extract(data, pid, decide_fn, source="midicaps")


def pieces(
    archive: Path,
    captions: dict[str, dict],
    exclude: set[str],
    workers: int = 3,
    journal: list[dict] | None = None,
    counts: dict | None = None,
    cache: Path | None = None,
) -> Iterator[Piece]:
    rules = load_rules()
    counts = counts if counts is not None else {}

    def candidates() -> Iterator[tuple]:
        with tarfile.open(archive, "r|gz") as tar:
            for member in tar:
                if not member.isfile() or not member.name.endswith(".mid"):
                    continue
                md5 = Path(member.name).stem
                cap = captions.get(md5)
                if cap is None:
                    continue
                counts["scanned"] = counts.get("scanned", 0) + 1
                if md5 in exclude:
                    counts["already_in_lmd_matched"] = counts.get("already_in_lmd_matched", 0) + 1
                    continue
                sig = Signals(mc=list(cap["genre"]), mc_prob=list(cap["prob"]))
                scored = label_only(sig, rules)
                if not scored or max(v[0] for v in scored.values()) < rules["prefilter"]:
                    counts["no_label_signal"] = counts.get("no_label_signal", 0) + 1
                    continue
                yield (tar.extractfile(member).read(), md5, sig)  # type: ignore[union-attr]

    with ProcessPoolExecutor(workers) as pool:
        for piece, row in cached_map(pool, _work, candidates(), cache):
            counts["analysed"] = counts.get("analysed", 0) + 1
            if journal is not None:
                journal.append(row)
            if piece is not None:
                yield piece
