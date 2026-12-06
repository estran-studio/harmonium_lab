# Distance du généré à la banque S1 — lecture et recommandations (021, L3)

Résultats détaillés : [`README.md`](README.md) (un chapitre par style) et un `<profil>.json` par style (statistiques seulement, aucune donnée brute). Moteur `ca23975`, `TUNING_VERSION` 35, 16 graines × 48 mesures par profil, grille du profil puis grille utilisateur de training, hors ligne, sans audio. Rejouable : `make styles-distance ENGINE_DIR=../harmonium STYLES_REFS=<dossier>` (voir `README.md`, « Reproduire »).

## Comment lire les nombres

- Un écart de **1,0** vaut la distance typique entre deux styles de la banque. Presque tous les styles sont entre 0,9 et 1,6 : **le généré est partout plus loin de sa référence que deux styles ne le sont entre eux**. Ce n'est pas alarmant en soi (les références sont des MIDI séquencés, des amateurs ou un batteur humain, le moteur est volontairement plus propre), mais cela place le niveau de départ.
- L'écart d'une métrique est plafonné à 4 dans la moyenne ; la liste « plus grands écarts » donne le rapport brut (jusqu'à 12). Les sources ne sont jamais sommées : la cible citée est celle de la source la plus proche du généré, toutes les valeurs sont dans la ligne.
- Le classement des styles est dominé par deux familles de métriques (voicings du comping, vélocités et mise en place de la batterie). Il dit **où regarder**, pas « quel style est le plus mauvais » : un écart d'une source discutable pèse autant qu'un écart solide.
- `baiao` n'a ni source directe ni proxy pour la basse et le comping : sa moyenne (0,92) ne porte que sur 2 couches sur 4 et n'est pas comparable aux autres.

## Classement (grille par défaut, moyenne des couches mesurées)

| rang | style | moyenne | rang | style | moyenne |
|---|---|---|---|---|---|
| 1 | `ballad` | 1,62 | 8 | `swing` | 1,32 |
| 2 | `samba` | 1,59 | 9 | `soul` | 1,22 |
| 3 | `afrocuban` | 1,48 | 10 | `pop` | 1,18 |
| 4 | `reggae` | 1,38 | 11 | `blues_shuffle` | 1,16 |
| 5 | `jazz_waltz` | 1,36 | 12 | `rock` | 1,13 |
| 6 | `funk` | 1,35 | 13 | `baiao` | 0,92 (2/4 couches) |
| 7 | `bossa` | 1,34 | | | |

Par couche, en moyenne sur les styles : basse 1,27 ; comping 1,48 ; batterie 1,64 ; mise en place 0,93. La batterie est la couche la plus éloignée, la mise en place la plus proche.

La grille utilisateur de training change peu les distances (±0,1). Exceptions : `ballad` mise en place 1,19 → 1,40 (la grille utilisateur dégrade), `reggae` comping anticipations 9,8 → 11,4 fois l'écart typique, `pop` 1,18 → 1,26.

## Constats transversaux

1. **Voicings du comping trop riches en tierce + septième** (premier écart de 7 styles, dans les 5 premiers de 9 : ballad, samba, afrocuban, jazz_waltz, funk, bossa, swing, soul, blues_shuffle). Généré : 0,53–0,87 de notes où tierce et septième sont présentes ensemble ; cibles : 0,06–0,52 selon la source (LMD 0,08–0,26, RWC 0,06–0,52, GuitarSet 0,04). Le moteur joue presque toujours l'accord complet là où les corpus jouent des guides partiels, des triades ou des cordes plus creuses. Réglage : `accompaniment.chords.voicing`, `accompaniment.chords.color` et `accompaniment.chords.spread.{up_note_count,max_spread_ratio}` de `profiles/<id>/profile.toml`. **Réserve** : les sources divergent beaucoup (funk : RWC 0,52, LMD 0,16, GuitarSet 0,04) et LMD / Dubroom calculent les degrés sur un accord inféré (circulaire) ; avant de toucher, choisir la source qui fait foi par style (c'est exactement ce que la banque agrandie de L2 doit permettre).
2. **Micro-timing de la batterie trop régulier** (dans les 5 premiers de samba, reggae, funk, soul, pop, blues_shuffle, rock, baiao). Écart type à la grille généré : 2,6–9,7 ms ; GMD : 24,9–41,7 ms. Le GMD est un batteur humain sur batterie électronique : c'est la seule référence directe de micro-timing, mais la cible « 30 ms » n'est pas forcément souhaitable pour un backing track. Réglage : `performance.tracks.PercussionHigh.voices` et `PercussionLow.voices` (offsets et jitter par voix) de `profile.toml`. Même motif pour le comping (blues 4,2 ms contre 39,8 ms LMD ; rock 1,9 contre 27,4 GuitarSet) : `performance.tracks.Chords.{offsets,jitter}`. **Décision produit à prendre** (propriétaire) : combien d'imperfection humaine.
3. **Vélocités de batterie par voix** (tom, hat_open, hat_pedal sous-dynamiques : ballad tom 44 contre 102 ; jazz_waltz hat_pedal 54 contre 105 ; funk tom 37 contre 90 et hat_open 34 contre 92 ; swing tom 36 contre 78 ; baiao tom 55 contre 86). À l'inverse : reggae hat_pedal 121 contre 108 ; baiao kick 87 contre 37 (GMD). Réglage : `profiles/<id>/percussion.toml` → `voices` et `dynamics.toml` → `percussion_velocity`. Correction mécanique, peu risquée.
4. **Batterie jazz : répétition kick/caisse claire quasi nulle** (ballad, jazz_waltz, bossa : 0,03–0,20 aux retards 2/4/8, contre 0,67–0,81 dans LMD). Les phrases de batterie (141–159 entrées) produisent un jeu bien plus varié que les boucles de LMD. **Réserve** : LMD est séquencé, donc répétitif par construction ; la cible est un plafond, pas un objectif. Réglage : `percussion.toml` → `patterns`, `phrases`.
5. **Basse** : en bossa et afrocuban, la note d'approche de l'accord suivant est quasi toujours la même note (bossa : `same_root` 1,00 contre 0,10, car `accompaniment.bass.passing.none_weight` = 599 ; afrocuban 0,73 contre 0,10 avec `none_weight` = 60). En pop, rock et blues_shuffle, la basse du premier temps joue la fondamentale bien moins souvent que les corpus (0,09–0,32 contre 0,58–0,67) au profit de degrés de gamme et de chromatismes : `accompaniment.bass.motifs` / `templates`. WJazzD n'a pas de durées : la durée médiane de la basse de `ballad` (2,0 temps contre 0,5) vient de LMD seul.
6. **Cas isolés** : rock sans crash (0 contre 0,55 par mesure, `percussion.toml` → `patterns`) ; afrocuban ride_bell 3,3 contre 1,55 (GMD) mais 0,31 (LMD) ; reggae anticipations du comping 0,29 contre 0,13–0,24 et attaques hors temps 0,98 contre 0,58–0,68 (`accompaniment.chords.comping`, `patterns`, `phrases`) ; soul écart type de vélocité du comping 13 contre 24 (`performance.tracks.Chords.velocity_min`, `dynamics.toml` → `chords_velocity`).

## Limites de la mesure

- Percussion non mesurée : shaker, triangle, agogô, tambourin, güiro n'ont pas de rôle dans le GMD. Part des coups concernés : samba 62 %, afrocuban 51 %, baiao 24 %, 0 % ailleurs. La distance de la batterie de ces trois styles ne couvre que le reste.
- LMD, RWC et Dubroom sont séquencés ou amateurs : leur mise en place est écartée ; WJazzD n'a ni attaques ni durées.
- Les écarts de vélocité et de micro-timing viennent d'un seul batteur (GMD) pour la plupart des styles à batterie.
- Les distances dépendent de l'échelle tirée de la banque : une banque agrandie la modifie. Comparer deux rapports n'a de sens qu'avec le même dossier de références (indiqué en tête de `README.md`).

## Priorités proposées pour 021

1. Corriger les vélocités par voix (constat 3) : écart net, source concordante, effet peu discutable.
2. Trancher la cible de voicing du comping par style (constat 1) avec la banque L2 avant de modifier `voicing`/`color`.
3. Régler la note d'approche de bossa et afrocuban (`passing.none_weight`) et la fondamentale du premier temps pop/rock/blues (constat 5).
4. Décision produit sur l'imperfection de timing (constat 2) : ne pas aligner mécaniquement sur le GMD.

## Sous-styles (021, ajout)

Les références `references/styles/afrocuban_<sous_style>.json` (L1) ne sont **pas** comparées au profil sans variante : `afrocuban.json` reste la seule référence de `gmd_afrocuban` dans le classement et dans les échelles. Un sous-style est comparé à des graines rendues avec `harmonium-cli --export --force-variant sous_style=<nom>` ; `son`, `cha_cha`, `bolero`, `mambo` et `songo` ont une variante moteur (table `SUB_STYLE_GROUPS` de `engine_report.py`, ou clé `engine_variants` dans le JSON), `guajira`, `guaracha`, `timba`, `mozambique` et `rumba` sont ignorés et listés dans le rapport. La section « Sous-styles » du `README.md` (et `sous_styles.json`) donne la matrice sous-style généré × référence, par couche, et le critère du plan 021 (chaque sous-style généré plus proche de sa référence que de celle du `son`) ; elle n'existe qu'après une passe avec un moteur qui connaît `--force-variant`.
