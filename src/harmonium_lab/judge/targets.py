"""021/L4 — cibles Discogs de chaque (profil, sous-style) et couches du diagnostic.

Données seulement : aucune logique. Les noms sont ceux de `genre_discogs400` (`Famille---Style`), tels que le modèle les
publie dans `config.json` (`id2label`) ; `tests/test_judge.py` vérifie que chacun existe.

* `target` : étiquettes qui désignent le style visé ; `P(cible)` est le maximum de leurs probabilités (le modèle est
  multi-étiquette : sigmoïde par style, pas de softmax).
* `close` : voisins acceptés comme « proches » (même famille musicale, souvent confondus par les annotateurs de Discogs).
  Un style proche entendu à la place de la cible est un échec de précision, pas de famille.
* `engine_variant` : variante à imposer au moteur (`--force-variant groupe=nom`), `None` pour le profil seul.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Target:
    key: str  # identifiant stable : `<profil>` ou `<profil>:<sous_style>`
    profile: str
    sub_style: str | None
    engine_variant: tuple[str, str] | None
    target: tuple[str, ...]
    close: tuple[str, ...]
    ref_label: str  # étiquette de la banque : sous-style L1 (`afrocuban:<x>`) ou style L2 (`bossa`…)


def _afro(sub: str, target: tuple[str, ...], close: tuple[str, ...]) -> Target:
    return Target(
        key=f"gmd_afrocuban:{sub}",
        profile="gmd_afrocuban",
        sub_style=sub,
        engine_variant=("sous_style", sub),
        target=target,
        close=close,
        ref_label=f"afrocuban:{sub}",
    )


TARGETS: tuple[Target, ...] = (
    _afro("son", ("Latin---Son", "Latin---Son Montuno"), ("Latin---Cubano", "Latin---Afro-Cuban", "Latin---Salsa", "Latin---Guajira", "Latin---Guaracha")),
    _afro("cha_cha", ("Latin---Cha-Cha",), ("Latin---Mambo", "Latin---Charanga", "Latin---Pachanga", "Latin---Boogaloo", "Latin---Salsa", "Latin---Cubano")),
    _afro("bolero", ("Latin---Bolero",), ("Latin---Beguine", "Latin---Cubano", "Latin---Son", "Latin---Nueva Cancion")),
    _afro("mambo", ("Latin---Mambo",), ("Latin---Afro-Cuban", "Latin---Cubano", "Latin---Descarga", "Latin---Pachanga", "Latin---Salsa", "Latin---Cha-Cha", "Latin---Guaracha")),
    _afro("songo", ("Latin---Afro-Cuban", "Latin---Cubano", "Latin---Salsa"), ("Latin---Son", "Latin---Son Montuno", "Latin---Descarga", "Latin---Guaguancó", "Latin---Rumba", "Latin---Mambo", "Jazz---Latin Jazz")),
    Target(
        "gmd_latin_brazilian_bossa", "gmd_latin_brazilian_bossa", None, None,
        ("Latin---Bossanova", "Jazz---Bossa Nova"),
        ("Latin---MPB", "Latin---Samba", "Jazz---Latin Jazz"),
        "bossa",
    ),
    Target(
        "gmd_latin_brazilian_samba", "gmd_latin_brazilian_samba", None, None,
        ("Latin---Samba", "Latin---Batucada"),
        ("Latin---MPB", "Latin---Bossanova", "Latin---Forró", "Latin---Baião"),
        "samba",
    ),
    Target(
        "gmd_latin_brazilian_baiao", "gmd_latin_brazilian_baiao", None, None,
        ("Latin---Baião", "Latin---Forró"),
        ("Latin---MPB", "Latin---Samba", "Latin---Batucada"),
        "baiao",
    ),
    # P4 : le train beat country (caisse claire en croches ou doubles croches continues). Références : les 8 pièces Groove2Groove des styles dont le nom long dit « train beat » (`country_train_beat_straight.json`), PAS
    # les pièces de `country_bluegrass` en général.
    Target(
        "gmd_country:train_beat", "gmd_country", "train_beat", ("sous_style", "train_beat"),
        ("Folk, World, & Country---Country", "Folk, World, & Country---Honky Tonk"),
        (
            "Folk, World, & Country---Bluegrass", "Rock---Country Rock", "Folk, World, & Country---Hillbilly", "Rock---Rockabilly",
            "Rock---Folk Rock", "Folk, World, & Country---Folk", "Blues---Country Blues",
        ),
        "country_sub:train_beat",
    ),
    Target(
        "gmd_reggae", "gmd_reggae", None, None,
        ("Reggae---Reggae", "Reggae---Roots Reggae"),
        ("Reggae---Dub", "Reggae---Lovers Rock", "Reggae---Ska", "Reggae---Rocksteady", "Reggae---Dancehall", "Reggae---Reggae-Pop"),
        "reggae",
    ),
)

BY_KEY = {t.key: t for t in TARGETS}

# ── Couches du diagnostic ─────────────────────────────────────────────────────────────────────────
# Le moteur écrit une voix par canal MIDI : 1 accords, 2 basse, 9 percussion (tous les instruments de percussion sur le même
# canal : noyau GM). La percussion se sépare par numéro de note : `KIT` = batterie (grosse caisse, caisses claires, toms,
# charlestons, cymbales), `LATIN` = percussions latines et petites percussions (tout le reste du canal 9).
CH_CHORDS, CH_BASS, CH_DRUMS = 1, 2, 9
KIT_NOTES = frozenset({35, 36, 37, 38, 40, 41, 42, 43, 44, 45, 46, 47, 48, 49, 50, 51, 52, 53, 55, 57, 59})

LAYERS = ("bass", "chords", "kit", "latin")
LAYER_LABELS = {
    "bass": "basse",
    "chords": "accords",
    "kit": "batterie (kit GM)",
    "latin": "percussions latines (canal 9 hors kit)",
}
# Couche → couche de la distance L3 (`engine_distance.LAYERS`) et fichiers du profil moteur qui la règlent.
L3_LAYER = {"bass": "bass", "chords": "comp", "kit": "drums", "latin": "drums"}
PROFILE_FILES = {
    "bass": "profile.toml (`accompaniment.bass.*`), bass.toml",
    "chords": "profile.toml (`accompaniment.chords.*`), chords.toml",
    "kit": "percussion.toml (`patterns`, `phrases`, `voices`), dynamics.toml (`percussion_velocity`)",
    "latin": "percussion.toml (`patterns`, `phrases`, `voices` : voix hors kit)",
}
