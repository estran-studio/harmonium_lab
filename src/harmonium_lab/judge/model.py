"""021/L4 — classifieur de style externe : MAEST (`mtg-upf/discogs-maest-30s-pw-129e`, 400 styles Discogs).

Pourquoi MAEST et pas Discogs-EffNet : même taxonomie (`genre_discogs400`), mais il s'installe sans Essentia ni
TensorFlow (aucune roue `essentia-tensorflow` pour macOS arm64) : `transformers` + `torch`, le prétraitement officiel du
dépôt du modèle (`feature_extraction_maest.py`), un seul fichier de poids en cache. Le modèle n'a jamais vu nos profils ni
nos mesures : entraîné sur des morceaux Discogs (annotation de style par les éditeurs de disques).

Sortie : pour chaque fenêtre de 30 s (pas de 15 s), 400 logits (multi-étiquette : sigmoïde, comme Essentia) et un
plongement de 768 dimensions (moyenne des jetons de la dernière couche), pour la FAD.

Cache : `HARMONIUM_MODEL_CACHE` (défaut `~/orca/harmonium-cache/models`), sous-dossier `hf/` (HF_HOME).
"""

from __future__ import annotations

import json
import os
from dataclasses import dataclass
from pathlib import Path

import numpy as np

MODEL_ID = "mtg-upf/discogs-maest-30s-pw-129e"
MODEL_LICENSE = "CC BY-NC-SA 4.0 (usage non commercial ; recherche interne, aucun poids redistribué)"
MODEL_PAPER = "arXiv:2309.16418 (Alonso-Jiménez et al., ISMIR 2023)"
SAMPLE_RATE = 16000
WINDOW_S = 30.0
HOP_S = 15.0
WINDOW = int(WINDOW_S * SAMPLE_RATE)
HOP = int(HOP_S * SAMPLE_RATE)


def cache_root() -> Path:
    return Path(os.environ.get("HARMONIUM_MODEL_CACHE", "~/orca/harmonium-cache/models")).expanduser()


def window_starts(n_samples: int) -> list[int]:
    """Débuts (en échantillons) des fenêtres de 30 s, pas de 15 s ; une seule fenêtre (bouclée) si le clip est plus court."""
    if n_samples <= WINDOW:
        return [0]
    return list(range(0, n_samples - WINDOW + 1, HOP))


def windows_of(y: np.ndarray) -> np.ndarray:
    """(W, 480 000) : les fenêtres ; un clip de moins de 30 s est bouclé jusqu'à 30 s (jamais de silence ajouté)."""
    if len(y) < WINDOW:
        y = np.tile(y, int(np.ceil(WINDOW / max(len(y), 1))))[:WINDOW]
    return np.stack([y[s : s + WINDOW] for s in window_starts(len(y))])


@dataclass
class Output:
    logits: np.ndarray  # (W, 400)
    emb: np.ndarray  # (W, 768)


class Maest:
    def __init__(self, device: str | None = None) -> None:
        os.environ.setdefault("HF_HOME", str(cache_root() / "hf"))
        import torch
        from transformers import AutoFeatureExtractor, AutoModelForAudioClassification

        self.torch = torch
        self.device = device or ("mps" if torch.backends.mps.is_available() else "cpu")
        self.fe = AutoFeatureExtractor.from_pretrained(MODEL_ID, trust_remote_code=True)
        self.model = AutoModelForAudioClassification.from_pretrained(MODEL_ID).eval().to(self.device)
        self.labels: list[str] = [self.model.config.id2label[i] for i in range(self.model.config.num_labels)]

    def __call__(self, y: np.ndarray, batch: int = 4) -> Output:
        wins = windows_of(np.asarray(y, dtype=np.float32))
        logits, embs = [], []
        for i in range(0, len(wins), batch):
            feats = self.fe(list(wins[i : i + batch]), sampling_rate=SAMPLE_RATE, return_tensors="pt")
            with self.torch.no_grad():
                out = self.model(input_values=feats["input_values"].to(self.device), output_hidden_states=True)
            logits.append(out.logits.float().cpu().numpy())
            embs.append(out.hidden_states[-1].float().mean(dim=1).cpu().numpy())
        return Output(np.concatenate(logits), np.concatenate(embs))


def labels_from_cache() -> list[str]:
    """Les 400 noms, lus dans `config.json` du cache (sans charger le modèle) ; `[]` si le modèle n'est pas en cache."""
    base = cache_root() / "hf" / "hub" / f"models--{MODEL_ID.replace('/', '--')}" / "snapshots"
    for cfg in sorted(base.glob("*/config.json")):
        d = json.loads(cfg.read_text(encoding="utf-8"))["id2label"]
        return [d[str(i)] for i in range(len(d))]
    return []


def sigmoid(x: np.ndarray) -> np.ndarray:
    return 1.0 / (1.0 + np.exp(-x))
