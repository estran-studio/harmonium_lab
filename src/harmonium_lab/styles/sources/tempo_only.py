"""Sources audio sans notes : tempo et étiquettes seulement (Extended Ballroom, Salsa beat dataset).

Aucune de ces deux sources ne donne de basse, de comping ni de percussion : elles bornent le **tempo** par
genre et rien d'autre.

* **Extended Ballroom** (Marchand & Peeters, Ircam, 2016, v1.1) : 4 180 pistes de danse de salon, 13 genres,
  `bpm` scrapé d'un site de danse puis corrigé à la main (la moyenne si le tempo varie). Seuls `Chacha`, `Rumba`
  (américaine, internationale et divers confondus : le fichier ne les sépare pas) et `Salsa` servent ici. Licence :
  non publiée sur la page de l'Ircam (usage de recherche) ; le XML (métadonnées) est lu, jamais l'audio.
* **Salsa beat dataset** (Zenodo 13120822, TISMIR 2024, CC BY 4.0) : 124 morceaux de salsa, temps annotés (ms).
  Le tempo est celui de **la pulsation annotée** par les auteurs (médiane des intervalles), pas celui de la noire
  d'un séquenceur : les auteurs comptent la pulsation de danse de la salsa (voir le compte rendu, § tempo).
"""

from __future__ import annotations

import statistics
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path
from typing import Any

from ..measure import pcts

EXTENDED_BALLROOM = {
    "url": "http://anasynth.ircam.fr/home/system/files/attachment_uploads/marchand/private/extendedballroom_v1.1.zip",
    "archive": "extendedballroom_v1.1.zip",
    "xml": "extendedballroom_v1.1.xml",
    "license": "non publiée (recherche, Ircam Anasynth) ; XML de métadonnées seul lu",
    "license_url": "http://anasynth.ircam.fr/home/english/media/ExtendedBallroom",
}
SALSA = {
    "url": "https://zenodo.org/api/records/13120822/files/beat_annotations.zip/content",
    "archive": "beat_annotations.zip",
    "md5": "e6b4457a6ce6e77dbeb1f320599e481e",
    "license": "CC-BY-4.0",
    "license_url": "https://zenodo.org/api/records/13120822",
}
BALLROOM_GENRES = ("Chacha", "Rumba", "Salsa")
DUPLICATE_ATTRIBUTES = ("version", "exact", "time", "karaoke")


def ballroom_tempos(archive: Path) -> dict[str, list[float]]:
    """`bpm` des pistes (doublons exclus : `version`, `exact`, `time`, `karaoke`) des genres `BALLROOM_GENRES`."""
    out: dict[str, list[float]] = {}
    with zipfile.ZipFile(archive) as z:
        root = ET.fromstring(z.read(EXTENDED_BALLROOM["xml"]))
    for genre in root:
        if genre.tag not in BALLROOM_GENRES:
            continue
        values = []
        for song in genre:
            if any(k in song.attrib for k in DUPLICATE_ATTRIBUTES):
                continue
            try:
                bpm = float(song.attrib["bpm"])
            except (KeyError, ValueError):
                continue
            if bpm > 0:
                values.append(bpm)
        out[genre.tag] = values
    return out


def salsa_tempos(archive: Path) -> list[float]:
    """Tempo (pulsations annotées par minute) de chaque morceau : 60 000 / médiane des intervalles entre temps (ms)."""
    out: list[float] = []
    with zipfile.ZipFile(archive) as z:
        for name in sorted(z.namelist()):
            if not name.endswith(".txt"):
                continue
            beats = [float(line.split()[0]) for line in z.read(name).decode().splitlines() if line.strip()]
            gaps = [b - a for a, b in zip(beats, beats[1:]) if b > a]
            if len(gaps) >= 8:
                out.append(60000.0 / statistics.median(gaps))
    return out


def tempo_summary(values: list[float], note: str) -> dict[str, Any]:
    return {**pcts(values), "note": note}
