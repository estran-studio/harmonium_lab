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
| 1 | `ballad` | 1,62 | 8 | `swing` | 1,33 |
| 2 | `samba` | 1,60 | 9 | `soul` | 1,22 |
| 3 | `afrocuban` | 1,49 | 10 | `pop` | 1,18 |
| 4 | `reggae` | 1,37 | 11 | `blues_shuffle` | 1,16 |
| 5 | `jazz_waltz` | 1,37 | 12 | `rock` | 1,12 |
| 6 | `funk` | 1,36 | 13 | `baiao` | 0,92 (2/4 couches) |
| 7 | `bossa` | 1,34 | | | |

Par couche, en moyenne sur les styles : basse 1,27 ; comping 1,49 ; batterie 1,64 ; mise en place 0,93. La batterie est la couche la plus éloignée, la mise en place la plus proche.

La grille utilisateur de training change peu les distances (±0,1). Exceptions : `ballad` mise en place 1,19 → 1,40 (la grille utilisateur dégrade), `reggae` comping anticipations 9,8 → 11,4 fois l'écart typique, `pop` 1,18 → 1,26.

## Constats transversaux

1. **Voicings du comping trop riches en tierce + septième** (premier écart de 8 styles, dans les 5 premiers de 9 : ballad, samba, afrocuban, jazz_waltz, funk, bossa, swing, soul, blues_shuffle). Généré : 0,59–0,92 de notes où tierce et septième sont présentes ensemble ; cibles : 0,06–0,52 selon la source (LMD 0,08–0,26, RWC 0,06–0,52, GuitarSet 0,04). Le moteur joue presque toujours l'accord complet là où les corpus jouent des guides partiels, des triades ou des cordes plus creuses. Réglage : `accompaniment.chords.voicing`, `accompaniment.chords.color` et `accompaniment.chords.spread.{up_note_count,max_spread_ratio}` de `profiles/<id>/profile.toml`. **Réserve** : les sources divergent beaucoup (funk : RWC 0,52, LMD 0,16, GuitarSet 0,04) et LMD / Dubroom calculent les degrés sur un accord inféré (circulaire) ; avant de toucher, choisir la source qui fait foi par style (c'est exactement ce que la banque agrandie de L2 doit permettre).
2. **Micro-timing de la batterie trop régulier** (dans les 5 premiers de samba, reggae, funk, soul, pop, blues_shuffle, rock, baiao). Écart type à la grille généré : 2,6–9,7 ms ; GMD : 24,9–41,7 ms. Le GMD est un batteur humain sur batterie électronique : c'est la seule référence directe de micro-timing, mais la cible « 30 ms » n'est pas forcément souhaitable pour un backing track. Réglage : `performance.tracks.PercussionHigh.voices` et `PercussionLow.voices` (offsets et jitter par voix) de `profile.toml`. Même motif pour le comping (blues 4,2 ms contre 39,8 ms LMD ; rock 1,9 contre 27,4 GuitarSet) : `performance.tracks.Chords.{offsets,jitter}`. **Décision produit à prendre** (propriétaire) : combien d'imperfection humaine.
3. **Vélocités de batterie par voix** (tom, hat_open, hat_pedal sous-dynamiques : ballad tom 44 contre 102 ; jazz_waltz hat_pedal 54 contre 105 ; funk tom 37 contre 90 et hat_open 34 contre 92 ; swing tom 36 contre 78 ; baiao tom 55 contre 86). À l'inverse : reggae hat_pedal 121 contre 108 ; baiao kick 87 contre 37 (GMD). Réglage : `profiles/<id>/percussion.toml` → `voices` et `dynamics.toml` → `percussion_velocity`. Correction mécanique, peu risquée.
4. **Batterie jazz : répétition kick/caisse claire quasi nulle** (ballad, jazz_waltz, bossa : 0,03–0,20 aux retards 2/4/8, contre 0,67–0,81 dans LMD). Les phrases de batterie (141–159 entrées) produisent un jeu bien plus varié que les boucles de LMD. **Réserve** : LMD est séquencé, donc répétitif par construction ; la cible est un plafond, pas un objectif. Réglage : `percussion.toml` → `patterns`, `phrases`.
5. **Basse** : en bossa et afrocuban, la note d'approche de l'accord suivant est quasi toujours la même note (bossa : `same_root` 1,00 contre 0,10, car `accompaniment.bass.passing.none_weight` = 599 ; afrocuban 0,73 contre 0,10 avec `none_weight` = 60). (L'écart de fondamentale au premier temps de pop, rock et blues_shuffle, d'abord lu à 0,09–0,32, était un artefact de mesure : voir « Correctif de mesure » ci-dessous ; il n'y a plus d'écart là.) WJazzD n'a pas de durées : la durée médiane de la basse de `ballad` (2,0 temps contre 0,5) vient de LMD seul.
6. **Cas isolés** : rock sans crash (0 contre 0,55 par mesure, `percussion.toml` → `patterns`) ; afrocuban ride_bell 3,3 contre 1,55 (GMD) mais 0,31 (LMD) ; reggae anticipations du comping 0,29 contre 0,13–0,24 et attaques hors temps 0,98 contre 0,58–0,68 (`accompaniment.chords.comping`, `patterns`, `phrases`) ; soul écart type de vélocité du comping 13 contre 24 (`performance.tracks.Chords.velocity_min`, `dynamics.toml` → `chords_velocity`).

## Limites de la mesure

- Percussion non mesurée : shaker, triangle, agogô, tambourin, güiro n'ont pas de rôle dans le GMD. Part des coups concernés : samba 62 %, afrocuban 51 %, baiao 24 %, 0 % ailleurs. La distance de la batterie de ces trois styles ne couvre que le reste.
- LMD, RWC et Dubroom sont séquencés ou amateurs : leur mise en place est écartée ; WJazzD n'a ni attaques ni durées.
- Les écarts de vélocité et de micro-timing viennent d'un seul batteur (GMD) pour la plupart des styles à batterie.
- Les distances dépendent de l'échelle tirée de la banque : une banque agrandie la modifie. Comparer deux rapports n'a de sens qu'avec le même dossier de références (indiqué en tête de `README.md`).

## Priorités proposées pour 021

1. Corriger les vélocités par voix (constat 3) : écart net, source concordante, effet peu discutable.
2. Trancher la cible de voicing du comping par style (constat 1) avec la banque L2 avant de modifier `voicing`/`color`.
3. Régler la note d'approche de bossa et afrocuban (`passing.none_weight`, constat 5).
4. Décision produit sur l'imperfection de timing (constat 2) : ne pas aligner mécaniquement sur le GMD.

## Sous-styles (021, ajout)

Les références `references/styles/afrocuban_<sous_style>.json` (L1) ne sont **pas** comparées au profil sans variante : `afrocuban.json` reste la seule référence de `gmd_afrocuban` dans le classement et dans les échelles. Un sous-style est comparé à des graines rendues avec `harmonium-cli --export --force-variant sous_style=<nom>` ; `son`, `cha_cha`, `bolero`, `mambo` et `songo` ont une variante moteur (table `SUB_STYLE_GROUPS` de `engine_report.py`, ou clé `engine_variants` dans le JSON), `guajira`, `guaracha`, `timba`, `mozambique` et `rumba` sont ignorés et listés dans le rapport. La section « Sous-styles » du `README.md` (et `sous_styles.json`) donne la matrice sous-style généré × référence, par couche, et le critère du plan 021 (chaque sous-style généré plus proche de sa référence que de celle du `son`) ; elle n'existe qu'après une passe avec un moteur qui connaît `--force-variant`.

## Correctif de mesure : accord du pas quantifié (021)

**Artefact corrigé.** Les degrés de la basse (par position) et les voicings du comping étaient jugés contre l'accord à l'instant exact de l'attaque ; une attaque 13–19 ms avant la barre (micro-timing voulu du moteur, jeu humain) tombait dans l'accord de la mesure précédente. Règle appliquée maintenant, aux corpus comme au généré (mêmes accumulateurs, `measure.chord_at_step`) : chaque note est jugée contre l'accord de son **pas de grille quantifié** (pas le plus proche, comme les motifs x/.). Test : `tests/test_styles.py::test_anticipated_attacks_are_judged_against_the_chord_of_their_quantised_step` (échoue avec l'ancien code).

**Généré, avant → après** (grille par défaut ; fondamentale de la basse au premier temps, tierce + septième ensemble du comping) :

| profil | fondamentale 1er temps | tierce + 7e comping | distance basse | distance comping | moyenne |
|---|---|---|---|---|---|
| `gmd_pop` | 0,09 → **1,00** | 0,00 → 0,00 | 1,30 → 1,28 | 1,34 → 1,35 | 1,18 → 1,18 |
| `gmd_blues_shuffle` | 0,32 → **1,00** | 0,81 → 0,92 | 1,15 → 1,12 | 1,11 → 1,12 | 1,16 → 1,16 |
| `gmd_rock` | 0,17 → **0,71** | 0,00 → 0,00 | 1,20 → 1,17 | 1,05 → 1,06 | 1,13 → 1,12 |
| `gmd_reggae` | 0,27 → 1,00 | 0,00 → 0,00 | 1,47 → 1,45 | 1,60 → 1,60 | 1,38 → 1,37 |
| `gmd_soul` | 0,14 → 1,00 | 0,75 → 0,91 | 1,56 → 1,53 | 1,53 → 1,55 | 1,22 → 1,22 |
| `gmd_latin_brazilian_samba` | 0,52 → 1,00 | 0,64 → 0,76 | 1,50 → 1,53 | 2,13 → 2,15 | 1,59 → 1,60 |
| `gmd_latin_brazilian_bossa` | 1,00 → 1,00 | 0,57 → 0,72 | 1,08 → 1,08 | 1,20 → 1,20 | 1,34 → 1,34 |
| `gmd_funk` | 0,69 → 1,00 | 0,76 → 0,80 | 1,62 → 1,65 | 1,39 → 1,40 | 1,35 → 1,36 |
| `gmd_afrocuban` | 0,86 → 1,00 | 0,77 → 0,81 | 1,60 → 1,61 | 1,40 → 1,42 | 1,48 → 1,49 |
| `gmd_jazz_waltz` | 0,54 → 0,67 | 0,70 → 0,76 | 0,72 → 0,73 | 1,57 → 1,57 | 1,36 → 1,37 |
| `wjazzd_ballad` | 0,53 → 0,68 | 0,71 → 0,80 | 1,18 → 1,19 | 1,72 → 1,73 | 1,62 → 1,62 |
| `wjazzd_swing` | 0,45 → 0,61 | 0,53 → 0,59 | 0,88 → 0,90 | 1,74 → 1,74 | 1,32 → 1,33 |
| `gmd_latin_brazilian_baiao` | 0,77 → 1,00 | 0,52 → 0,54 | — | — | 0,92 → 0,92 |

(Pop et blues : les valeurs 0,08/0,09 et 0,32 de Q1 sont retrouvées avant le correctif, 1,00 après. Pour rock, 0,71 après : le moteur y joue encore des degrés de gamme au premier temps, c'est un vrai écart de profil, non un artefact.)

**Ce que ça change dans les conclusions.** Le constat « fondamentale du premier temps trop rare en pop, rock, blues » (ancien constat 5) disparaît ; la basse du premier temps joue désormais la fondamentale presque toujours, là où les corpus la jouent à 0,5–0,7 : l'écart restant est donc *au-dessus* de la cible (la basse du moteur est plus « de fondamentale » que les corpus), cet écart n'entre plus dans les 5 premiers écarts de pop ni de blues. Les distances par couche bougent de moins de 0,03 ; le classement des 13 styles est identique. Les écarts de comping (tierce + septième) **augmentent** un peu (le moteur joue l'accord de sa mesure, et le jugement est plus juste) : le premier constat sort renforcé.

**Références (`references/styles/*.json`)** : remesurées dans une copie jetable (code corrigé, mêmes sources vérifiées par SHA256 dans `~/orca/harmonium-cache/`), **non versionnées ici** : L2 régénère les mêmes fichiers en parallèle, il faudra les regénérer avec ce code (`make styles-measures`) après fusion. Variation par rapport aux JSON actuels (96 couples style × source × couche comparés sur degrés de basse, approche, arrivée, voicings du comping) : 89 changent de moins de 0,02, le plus grand écart est 0,094 (blues, RWC, une seule pièce : fondamentale au 1er temps 0,58 → 0,67), puis 0,046 (swing, LMD, chromatique au 1er temps), 0,034 (ballad, RWC), 0,031 (ballad, LMD) ; LMD, Dubroom et POP909 bougent de moins de 0,05, RWC de 0,094 au plus (une pièce de blues). Les JSON de sous-style de L1 (`afrocuban_*.json`) n'ont pas été remesurés (mêmes accumulateurs, même variation attendue). Le rapport ci-dessus est calculé contre ces références remesurées (`target/refs-pas-quantifie`, copie locale non versionnée) ; contre les JSON actuels, les distances par couche diffèrent de moins de 0,01 (essai avec les références actuelles, même moteur).
