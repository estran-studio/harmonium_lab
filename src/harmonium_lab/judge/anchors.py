"""021/L4 — repère absolu : quelques enregistrements réels (ou produits) étiquetés, libres de droits, de Wikimedia Commons.

Pourquoi : le calibrage par références **rendues** (`score.calibrate`) dit si le moteur sonne comme la banque *sous le même
timbre* ; il ne dit pas si le modèle reconnaît ce style quand il est joué pour de vrai. Quelques enregistrements donnent une
borne haute. Aucun jeu complet n'est disponible : Extended Ballroom (XML seul en cache ; l'adresse de téléchargement du jeu,
`media.ballroomdancers.com/mp3/<id>.mp3`, répond 404), IEMP (annotations seules), Salsa beat dataset (temps seuls).

Fichiers sous licence ouverte (indiquée), téléchargés dans `~/orca/harmonium-cache/anchors/` (jamais versionnés). L'étiquette est
celle du descripteur de Commons ; les titres de Kevin MacLeod sont des morceaux produits (échantillons/séquenceur), pas des
prises : ils sont indiqués « produit ».
"""

from __future__ import annotations

import hashlib
import json
import time
import urllib.error
import urllib.parse
import urllib.request
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import soundfile as sf

from . import model as maest
from .audio import RENDER_RATE, TARGET_RMS


@dataclass(frozen=True)
class Anchor:
    file: str  # nom du fichier Commons (sans `File:`)
    target_key: str  # clé de `targets.TARGETS` dont c'est le repère
    nature: str  # `enregistrement` ou `produit`
    license: str
    note: str


ANCHORS: tuple[Anchor, ...] = (
    Anchor("Samba de fato 1932.ogg", "gmd_latin_brazilian_samba", "enregistrement", "domaine public", "Pixinguinha et Cícero de Almeida, 1932"),
    Anchor("Extrait d'une Samba Funk jouée par une batucada.ogg", "gmd_latin_brazilian_samba", "enregistrement", "CC BY 3.0", "batucada, Pulsabatouk"),
    Anchor("Vilage no Samba 2012 - Filhos do Faz de Conta.ogg", "gmd_latin_brazilian_samba", "enregistrement", "CC BY-SA 3.0", "Samba da Vilage"),
    Anchor("Nylza - Samba de Salão.wav", "gmd_latin_brazilian_samba", "enregistrement", "CC BY-SA 4.0", "José do Carmo Silveira Junior"),
    Anchor("Casa Bossa Nova (ISRC USUAN1600012).mp3", "gmd_latin_brazilian_bossa", "produit", "CC BY 3.0", "Kevin MacLeod"),
    Anchor("Nova Bossa Jazz Something (Antti Luode).mp3", "gmd_latin_brazilian_bossa", "produit", "CC BY 3.0", "Antti Luode"),
    Anchor("Tea Roots (MacLeod, Kevin) (ISRC USUAN1100472).oga", "gmd_reggae", "produit", "CC BY 3.0", "Kevin MacLeod : « presque du reggae pur »"),
    Anchor("No Frills Salsa (ISRC USUAN1100133).mp3", "gmd_afrocuban:son", "produit", "CC BY 3.0", "Kevin MacLeod : « salsa de base » (proxy du son)"),
    Anchor("PRINCE BARRETO - LA CUENTA.wav", "gmd_afrocuban:son", "enregistrement", "CC BY-SA 4.0", "Prince Barreto (étiquette de Commons : salsa) (proxy du son)"),
)
USER_AGENT = "harmonium-lab/0.1 (juge externe 021/L4; recherche interne)"


def cache_dir() -> Path:
    d = maest.cache_root().parent / "anchors"
    d.mkdir(parents=True, exist_ok=True)
    return d


def fetch(a: Anchor, pause: float = 2.0) -> Path:
    dest = cache_dir() / hashlib.sha1(a.file.encode()).hexdigest()[:12]
    dest = dest.with_suffix(Path(a.file).suffix)
    if dest.is_file() and dest.stat().st_size > 0:
        return dest
    url = "https://commons.wikimedia.org/wiki/Special:FilePath/" + urllib.parse.quote(a.file)
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    for attempt in range(6):
        try:
            with urllib.request.urlopen(req, timeout=120) as r:
                data = r.read()
            break
        except urllib.error.HTTPError as e:
            if e.code != 429 or attempt == 5:
                raise
            time.sleep(30 * (attempt + 1))  # Commons : 429 = trop de requêtes, on attend
    dest.with_suffix(".part").write_bytes(data)
    dest.with_suffix(".part").replace(dest)
    time.sleep(pause)  # un fichier toutes les 2 s au plus
    return dest


def load(path: Path) -> np.ndarray:
    import librosa

    y, sr = sf.read(path, dtype="float32", always_2d=True)
    y = y.mean(axis=1)
    y = librosa.resample(y, orig_sr=sr, target_sr=RENDER_RATE, res_type="soxr_hq") if sr != RENDER_RATE else y
    return y.astype(np.float32)


def classify_all(model: "maest.Maest", out: Path, log=print) -> dict:
    """Probabilités moyennes (400) de chaque ancre, au même niveau RMS que les clips rendus ; écrit `out`."""
    rows = []
    for a in ANCHORS:
        y = load(fetch(a))
        # les 5 premières minutes au plus : 30 s fenêtrées par pas de 15 s ; au-delà, le cache disque et le temps n'apportent rien
        y = y[: 5 * 60 * RENDER_RATE]
        rms = float(np.sqrt(np.mean(np.square(y, dtype=np.float64)))) or 1e-9
        o = model(np.clip(y * (TARGET_RMS / rms), -1, 1))
        probs = maest.sigmoid(o.logits).mean(axis=0)
        rows.append({"file": a.file, "target": a.target_key, "nature": a.nature, "license": a.license, "note": a.note,
                     "seconds": round(len(y) / RENDER_RATE, 1), "probs": probs.tolist()})
        log(f"ancre {a.file}: {len(y) / RENDER_RATE:.0f} s")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(rows), encoding="utf-8")
    return {"n": len(rows)}
