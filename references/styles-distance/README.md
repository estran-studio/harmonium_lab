# Distance du généré à la banque de référence (021, L3)

Moteur `18764f4` (`TUNING_VERSION` 35), 16 graines × 48 mesures par profil, hors ligne et sans audio ; banque : `target/refs-pas-quantifie` (L1-021-1, S1-020-1). Lecture, constats et recommandations : [`LECTURE.md`](LECTURE.md).

## Reproduire

```sh
make styles-distance ENGINE_DIR=../harmonium ENGINE_BIN=../harmonium/target/release/harmonium-cli
# banque agrandie : STYLES_REFS=references/styles-plus  (tout JSON avec `profile` et `sources` est repris)
# sous-styles : un moteur dont le CLI connaît `--force-variant` (ENGINE_DIR=<worktree du moteur>, ENGINE_BIN=<son harmonium-cli>)
```

Rien n'est écrit hors de `target/styles_distance/` (MIDI et vérités terrain, gitignorés) et de ce dossier. Le code est dans `src/harmonium_lab/styles/engine_{compare,distance,fields,report}.py` : les graines passent par **les mêmes accumulateurs S1** (`BassAcc`, `CompAcc`, `DrumAcc`, `SyncAcc`, détection de feel et grille par pièce) que les corpus, donc les chiffres sont comparables terme à terme.

## Méthode

- **Écart** d'une métrique à une source = |généré − référence| / échelle, plafonné à 4. L'échelle vient de la banque : écart type, entre styles, de la valeur de chaque style (grandeurs scalaires, plancher 10 % de la valeur typique) ; distance médiane entre styles pris deux à deux (distributions, vecteurs). **1,0 = aussi loin que deux styles différents de la banque l'un de l'autre.** Distribution : variation totale ; vecteur (probabilités par pas, répétition 1/2/4/8) : écart absolu moyen, comparable seulement à grille égale (sinon `grille ≠`). Parts de couverture (motifs, empilements) : échelle fixe 0,25.
- **Couche** = moyenne de ses familles (rythme, degrés, registre, durée, vélocité, répétition…), chaque famille = moyenne de ses métriques. **Distance d'une couche à un style** = moyenne, sur les sources admises, de la distance à chaque source : les sources ne sont jamais sommées dans une même statistique, chaque colonne des tableaux est une source.
- **Sources admises** pour une couche : directes (pas de proxy) de fiabilité `assez` ou `juste` ; à défaut, les proxys (`proxy_only` dans le JSON). Micro-timing d'une source séquencée et mise en place d'une source non informative : écartés.
- **Mise en place, tempo, swing** : tempo (médiane, et part des graines dans la plage p10–p90 de la source), position de la croche retardée, part de pièces en grille ternaire (même détection que les corpus), écart à la grille par couche et par rôle de batterie, basse − grosse caisse, comping − caisse claire.
- **Percussion non mesurée** : les hauteurs sans rôle dans le GMD (shaker, triangle, agogô, tambourin, güiro…) ne sont pas comparables à une référence ; leur part est donnée par style (`percussion_not_measured` du JSON, colonne « perc. hors rôles »).
- Limites de la banque héritées de S1 (`references/styles/README.md`) : LMD, RWC et Dubroom sont des MIDI séquencés ou amateurs (mise en place écartée), WJazzD n'a ni attaques ni durées (basse : hauteurs seulement), les degrés de LMD/Dubroom sont calculés sur un accord inféré (circulaire).

## Synthèse globale

Distance moyenne des quatre couches, grille par défaut ; du plus éloigné au plus proche. « 1,0 » = l'écart typique entre deux styles de la banque.

| rang | style | profil | basse | comping | batterie | mise en place | **moyenne** (couches mesurées) | grille utilisateur | perc. hors rôles | plus grand écart (grille par défaut) |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | `ballad` | `wjazzd_ballad` | 1,19 | 1,73 | 2,40 | 1,19 | **1,62** | 1,63 | 0 % | comping : tierce et septième ensemble |
| 2 | `samba` | `gmd_latin_brazilian_samba` | 1,53 | 2,15 | 1,16 | 1,55 | **1,60** | 1,52 | 62 % | comping : tierce et septième ensemble |
| 3 | `afrocuban` | `gmd_afrocuban` | 1,61 | 1,42 | 1,95 | 0,99 | **1,49** | 1,46 | 51 % | comping : tierce et septième ensemble |
| 4 | `reggae` | `gmd_reggae` | 1,45 | 1,60 | 1,55 | 0,89 | **1,37** | 1,40 | 0 % | comping : part d'anticipations (dernière croche) |
| 5 | `jazz_waltz` | `gmd_jazz_waltz` | 0,73 | 1,57 | 2,38 | 0,78 | **1,37** | 1,36 | 0 % | comping : tierce et septième ensemble |
| 6 | `funk` | `gmd_funk` | 1,65 | 1,40 | 1,56 | 0,83 | **1,36** | 1,35 | 0 % | comping : tierce et septième ensemble |
| 7 | `bossa` | `gmd_latin_brazilian_bossa` | 1,08 | 1,20 | 1,83 | 1,24 | **1,34** | 1,31 | 0 % | comping : tierce et septième ensemble |
| 8 | `swing` | `wjazzd_swing` | 0,90 | 1,74 | 1,51 | 1,18 | **1,33** | 1,26 | 0 % | comping : part d'anticipations (dernière croche) |
| 9 | `soul` | `gmd_soul` | 1,53 | 1,55 | 1,28 | 0,50 | **1,22** | 1,21 | 0 % | comping : tierce et septième ensemble |
| 10 | `pop` | `gmd_pop` | 1,28 | 1,35 | 1,39 | 0,69 | **1,18** | 1,25 | 0 % | comping : notes fantômes (< 60 % de la médiane) |
| 11 | `blues_shuffle` | `gmd_blues_shuffle` | 1,12 | 1,12 | 1,48 | 0,91 | **1,16** | 1,18 | 0 % | comping : tierce et septième ensemble |
| 12 | `rock` | `gmd_rock` | 1,17 | 1,06 | 1,42 | 0,83 | **1,12** | 1,17 | 0 % | mise en place, tempo, swing : batterie : écart à la grille, écart type |
| 13 | `baiao` | `gmd_latin_brazilian_baiao` | — | — | 1,36 | 0,48 | **0,92** (2/4) | 0,89 | 24 % | mise en place, tempo, swing : batterie : écart à la grille, écart type |

`*` : couche sans source directe admise, mesurée contre un proxy.

Distance moyenne par couche sur les styles : basse 1,27 ; comping 1,49 ; batterie 1,64 ; mise en place, tempo, swing 0,93.


## `ballad` — profil `wjazzd_ballad`

Distance moyenne **1,62** (grille par défaut), 1,63 (grille utilisateur). Tempos générés 48–77 BPM, 5 graines sur 16 détectées ternaires. Percussion hors rôles GMD : 0 % des coups.

### Distance par couche et par source

| couche | `lmd` | `wjazzd` | couche | grille utilisateur |
|---|---|---|---|---|
| basse | 1,65 (18) | 0,72 (9) | **1,19** | 1,17 |
| comping | 1,73 (25) | — | **1,73** | 1,68 |
| batterie | 2,40 (27) | — | **2,40** | 2,28 |
| mise en place, tempo, swing | 0,95 (4) | 1,43 (3) | **1,19** | 1,40 |

Entre parenthèses : nombre de métriques comparées à cette source.

### Les plus grands écarts

1. **comping — tierce et septième ensemble** (écart : 12,2 × l'écart typique entre deux styles) : généré 0,80, cible 0,13 (lmd) ; valeur par source : lmd 0,13.
   Réglé par : `harmonium/profiles/wjazzd_ballad/profile.toml` → `accompaniment.chords.voicing` ('drop2') ; `harmonium/profiles/wjazzd_ballad/profile.toml` → `accompaniment.chords.color` (table de 5 champs).
2. **comping — septième présente** (écart : 8,85 × l'écart typique entre deux styles) : généré 0,81, cible 0,24 (lmd) ; valeur par source : lmd 0,24.
   Réglé par : `harmonium/profiles/wjazzd_ballad/profile.toml` → `accompaniment.chords.voicing` ('drop2') ; `harmonium/profiles/wjazzd_ballad/profile.toml` → `accompaniment.chords.color` (table de 5 champs).
3. **batterie — vélocité moyenne : tom** (écart : 5,64 × l'écart typique entre deux styles) : généré 44,3 MIDI, cible 102 MIDI (lmd) ; valeur par source : lmd 102.
   Réglé par : `harmonium/profiles/wjazzd_ballad/percussion.toml` → `voices` (7 entrées (kick, pedal, ride, snare, swirl, tap…)) ; `harmonium/profiles/wjazzd_ballad/dynamics.toml` → `percussion_velocity` ([[0.0, 0.7], [0.5, 1.0], [1.0, 1.2]]).
4. **batterie — répétition du couple grosse caisse / caisse claire (retards 1, 2, 4, 8)** (écart : 4,45 × l'écart typique entre deux styles) : écart moyen 0,51 vs lmd ; plus grands écarts : retard 2 : généré 0,20 pour cible 0,73; retard 4 : généré 0,20 pour cible 0,71; retard 8 : généré 0,17 pour cible 0,67.
   Réglé par : `harmonium/profiles/wjazzd_ballad/percussion.toml` → `patterns` (21 entrées) ; `harmonium/profiles/wjazzd_ballad/percussion.toml` → `phrases` (141 entrées) ; `harmonium/profiles/wjazzd_ballad/percussion.toml` → `voices` (7 entrées (kick, pedal, ride, snare, swirl, tap…)) ; `harmonium/profiles/wjazzd_ballad/dynamics.toml` → `percussion_intensity` ([[0.0, -1.0], [0.5, 0.0], [1.0, 1.0]]) ; `harmonium/profiles/wjazzd_ballad/dynamics.toml` → `density_percussion` ([[0.0, 0.0], [1.0, 0.0]]) ; `harmonium/profiles/wjazzd_ballad/session.toml` → `variants[group=kit]` (2 entrées (balais, baguettes_douces)).
5. **basse — durée médiane** (écart : 4,38 × l'écart typique entre deux styles) : généré 2,00 temps, cible 0,50 temps (lmd) ; valeur par source : lmd 0,50.
   Réglé par : `harmonium/profiles/wjazzd_ballad/profile.toml` → `accompaniment.bass.walking` (table de 10 champs).

Grille utilisateur, plus grands écarts : comping — tierce et septième ensemble (9,16) ; comping — septième présente (6,36) ; batterie — répétition du couple grosse caisse / caisse claire (retards 1, 2, 4, 8) (4,79) ; basse — durée médiane (4,38) ; comping — vélocité, écart type (3,86).

### Métriques : généré et références (grille par défaut)

Cellules : valeur de la source ; `d x` = distance de la distribution ou du vecteur au généré ; « écart » = moyenne des écarts normalisés sur les sources.


**basse**

| métrique | généré | `lmd` | `wjazzd` | écart |
|---|---|---|---|---|
| notes par mesure (moyenne) (notes) | 2,36 | 4,77 | — | 1,43 |
| probabilité d'attaque par pas | vecteur | d 0,19 | — | 1,24 |
| mesures couvertes par les motifs x/. de la banque | 0,13 | 0,43 | — | 1,18 |
| répétition du rythme (retards 1, 2, 4, 8) | vecteur | d 0,63 | — | 3,96 |
| répétition rythme + contour (retards 1, 2, 4, 8) | vecteur | d 0,02 | d 0,12 | 0,39 |
| degrés au premier temps | distribution | d 0,20 | d 0,18 | 1,14 |
| degrés aux autres temps | distribution | d 0,30 | d 0,31 | 1,21 |
| degrés hors temps | distribution | grille ≠ | — | — |
| intervalle à la fondamentale | distribution | d 0,19 | d 0,19 | 1,06 |
| approche de l'accord suivant | distribution | d 0,17 | d 0,33 | 1,87 |
| arrivée sur un changement d'accord | distribution | d 0,28 | d 0,15 | 0,98 |
| intervalles mélodiques | distribution | d 0,31 | d 0,28 | 0,85 |
| registre, médiane (MIDI) | 39,0 | 36,0 | 40,0 | 0,52 |
| registre, étendue p5–p95 (demi-tons) | 11,0 | 22,0 | 14,0 | 0,73 |
| durée médiane (temps) | 2,00 | 0,50 | — | 4,00 |
| durée / temps jusqu'à l'attaque suivante, médiane | 1,00 | 0,90 | — | 1,11 |
| part de notes détachées (< 0,5) | 0,00 | 0,17 | — | 2,10 |
| vélocité moyenne (MIDI) | 70,1 | 97,2 | — | 2,80 |
| vélocité, écart type (MIDI) | 14,8 | 22,0 | — | 1,35 |

**comping**

| métrique | généré | `lmd` | écart |
|---|---|---|---|
| attaques par mesure (moyenne) (attaques) | 2,70 | 7,70 | 1,85 |
| probabilité d'attaque par pas | vecteur | d 0,32 | 1,63 |
| mesures couvertes par les motifs x/. de la banque | 0,29 | 0,41 | 0,46 |
| part d'attaques hors temps | 0,34 | 0,58 | 2,47 |
| part d'anticipations (dernière croche) | 0,15 | 0,11 | 3,11 |
| répétition du rythme (retards 1, 2, 4, 8) | vecteur | d 0,12 | 0,38 |
| répétition rythme + classes de hauteur (retards 1, 2, 4, 8) | vecteur | d 0,04 | 0,42 |
| notes par attaque | distribution | d 0,86 | 3,72 |
| étendue d'un voicing, médiane (demi-tons) | 15,0 | 3,00 | 2,92 |
| attaques multi-notes dans les empilements les plus vus de la banque | 0,05 | 0,53 | 1,93 |
| tierce présente | 0,93 | 0,47 | 4,00 |
| septième présente | 0,81 | 0,24 | 4,00 |
| fondamentale présente | 0,77 | 0,45 | 2,48 |
| tierce et septième ensemble | 0,80 | 0,13 | 4,00 |
| tension diatonique présente | 0,57 | 0,15 | 4,00 |
| intervalles à la fondamentale présents | distribution | d 1,02 | 2,98 |
| registre moyen d'un voicing, médiane (MIDI) | 61,8 | 61,0 | 0,12 |
| note la plus grave, médiane (MIDI) | 53,0 | 57,0 | 0,72 |
| note la plus aiguë, médiane (MIDI) | 70,0 | 65,0 | 0,75 |
| durée médiane (temps) | 1,00 | 0,49 | 2,20 |
| durée / écart à l'attaque suivante, médiane | 0,98 | 1,00 | 0,09 |
| part d'attaques détachées (< 0,5) | 0,08 | 0,11 | 0,17 |
| vélocité moyenne (MIDI) | 54,7 | 82,6 | 3,37 |
| vélocité, écart type (MIDI) | 14,1 | 24,0 | 4,00 |
| notes fantômes (< 60 % de la médiane) | 0,00 | 0,05 | 2,74 |

**batterie**

| métrique | généré | `lmd` | écart |
|---|---|---|---|
| coups par mesure : kick (coups) | 0,13 | 1,43 | 0,87 |
| coups par mesure : snare (coups) | 3,95 | 1,13 | 1,07 |
| coups par mesure : sidestick (coups) | 0,00 | 0,62 | 1,05 |
| coups par mesure : hat_closed (coups) | 0,00 | 5,68 | 2,95 |
| coups par mesure : hat_pedal (coups) | 1,74 | 1,15 | 0,64 |
| coups par mesure : hat_open (coups) | 0,00 | 0,18 | 0,54 |
| coups par mesure : ride (coups) | 0,53 | 2,36 | 1,58 |
| coups par mesure : ride_bell (coups) | 0,00 | 0,01 | 0,04 |
| coups par mesure : crash (coups) | 0,00 | 0,51 | 3,29 |
| coups par mesure : tom (coups) | 0,06 | 0,35 | 0,79 |
| probabilité par pas : kick | vecteur | d 0,12 | 0,66 |
| probabilité par pas : snare | vecteur | d 0,25 | 1,15 |
| probabilité par pas : hat_closed | vecteur | d 0,29 | 1,59 |
| probabilité par pas : hat_pedal | vecteur | d 0,14 | 1,05 |
| probabilité par pas : hat_open | vecteur | d 0,01 | 0,22 |
| probabilité par pas : ride | vecteur | d 0,18 | 1,93 |
| rôle qui porte la pulsation | distribution | d 0,72 | 1,89 |
| figure de la pulsation | distribution | d 0,51 | 1,32 |
| mesures couvertes par les motifs de grosse caisse de la banque | 0,94 | 0,80 | 0,54 |
| mesures couvertes par les motifs de caisse claire de la banque | 0,13 | 0,83 | 2,80 |
| mesures couvertes par les couples grosse caisse / caisse claire de la banque | 0,01 | 0,51 | 1,97 |
| répétition du couple grosse caisse / caisse claire (retards 1, 2, 4, 8) | vecteur | d 0,51 | 4,00 |
| vélocité moyenne : kick (MIDI) | 30,4 | 115 | 4,00 |
| vélocité moyenne : snare (MIDI) | 46,2 | 112 | 3,58 |
| vélocité moyenne : hat_closed (MIDI) | — | 81,6 | — |
| vélocité moyenne : hat_pedal (MIDI) | 53,1 | 85,5 | 2,94 |
| vélocité moyenne : hat_open (MIDI) | — | 76,3 | — |
| vélocité moyenne : ride (MIDI) | 69,8 | 71,0 | 0,16 |
| vélocité moyenne : crash (MIDI) | — | 63,4 | — |
| vélocité moyenne : tom (MIDI) | 44,3 | 102 | 4,00 |

**mise en place, tempo, swing**

| métrique | généré | `lmd` | `wjazzd` | écart |
|---|---|---|---|---|
| tempo, médiane (BPM) | 58,5 | 70,0 | 60,2 | 0,25 |
| graines dans la plage p10–p90 de la référence | 0,38 | 0,80 | 0,80 | 1,57 |
| position de la croche retardée, médiane | 0,70 | 0,61 | — | 1,39 |
| pièces en grille ternaire | 0,31 | 0,40 | 1,00 | 1,18 |

## `samba` — profil `gmd_latin_brazilian_samba`

Distance moyenne **1,60** (grille par défaut), 1,52 (grille utilisateur). Tempos générés 89–116 BPM, 0 graines sur 16 détectées ternaires. Percussion hors rôles GMD : 62 % des coups (hauteurs 82, 76, 67, 68, 54).

### Distance par couche et par source

| couche | `gmd` | `rwc` | couche | grille utilisateur |
|---|---|---|---|---|
| basse | — | 1,53 (19) | **1,53** | 1,48 |
| comping | — | 2,15 (25) | **2,15** | 1,84 |
| batterie | 1,35 (24) | 0,98 (24) | **1,16** | 1,20 |
| mise en place, tempo, swing | 1,21 (8) | 1,88 (7) | **1,55** | 1,55 |

Entre parenthèses : nombre de métriques comparées à cette source.

### Les plus grands écarts

1. **comping — tierce et septième ensemble** (écart : 12,7 × l'écart typique entre deux styles) : généré 0,76, cible 0,06 (rwc) ; valeur par source : rwc 0,06.
   Réglé par : `harmonium/profiles/gmd_latin_brazilian_samba/profile.toml` → `accompaniment.chords.voicing` ('guide_tones') ; `harmonium/profiles/gmd_latin_brazilian_samba/profile.toml` → `accompaniment.chords.spread.up_note_count` (2) ; `harmonium/profiles/gmd_latin_brazilian_samba/profile.toml` → `accompaniment.chords.spread.max_spread_ratio` (0.4).
2. **comping — septième présente** (écart : 8,40 × l'écart typique entre deux styles) : généré 0,78, cible 0,24 (rwc) ; valeur par source : rwc 0,24.
   Réglé par : `harmonium/profiles/gmd_latin_brazilian_samba/profile.toml` → `accompaniment.chords.voicing` ('guide_tones') ; `harmonium/profiles/gmd_latin_brazilian_samba/profile.toml` → `accompaniment.chords.spread.up_note_count` (2) ; `harmonium/profiles/gmd_latin_brazilian_samba/profile.toml` → `accompaniment.chords.spread.max_spread_ratio` (0.4).
3. **mise en place, tempo, swing — batterie : écart à la grille, écart type** (écart : 6,38 × l'écart typique entre deux styles) : généré 2,60 ms, cible 31,5 ms (gmd) ; valeur par source : gmd 31,5.
   Réglé par : `harmonium/profiles/gmd_latin_brazilian_samba/profile.toml` → `performance.tracks.PercussionHigh.voices` (2 entrées) ; `harmonium/profiles/gmd_latin_brazilian_samba/profile.toml` → `performance.tracks.PercussionLow.voices` (2 entrées).
4. **mise en place, tempo, swing — comping − caisse claire, écart type** (écart : 5,13 × l'écart typique entre deux styles) : généré 2,02 ms, cible 23,1 ms (rwc) ; valeur par source : rwc 23,1.
   Réglé par : `harmonium/profiles/gmd_latin_brazilian_samba/profile.toml` → `performance.tracks.Chords.offsets` (16 valeurs) ; `harmonium/profiles/gmd_latin_brazilian_samba/profile.toml` → `performance.tracks.Chords.jitter` (0.02) ; `harmonium/profiles/gmd_latin_brazilian_samba/profile.toml` → `performance.tracks.PercussionHigh.voices` (2 entrées).
5. **mise en place, tempo, swing — kick : écart médian à la grille** (écart : 3,86 × l'écart typique entre deux styles) : généré -1,40 ms, cible -16,9 ms (gmd) ; valeur par source : gmd -16,9.
   Réglé par : `harmonium/profiles/gmd_latin_brazilian_samba/profile.toml` → `performance.tracks.PercussionLow.voices` (2 entrées).

Grille utilisateur, plus grands écarts : comping — tierce et septième ensemble (10,7) ; comping — septième présente (6,49) ; mise en place, tempo, swing — batterie : écart à la grille, écart type (6,37) ; mise en place, tempo, swing — comping − caisse claire, écart type (5,10) ; mise en place, tempo, swing — kick : écart médian à la grille (3,86).

### Métriques : généré et références (grille par défaut)

Cellules : valeur de la source ; `d x` = distance de la distribution ou du vecteur au généré ; « écart » = moyenne des écarts normalisés sur les sources.


**basse**

| métrique | généré | `rwc` | écart |
|---|---|---|---|
| notes par mesure (moyenne) (notes) | 4,52 | 4,34 | 0,10 |
| probabilité d'attaque par pas | vecteur | d 0,12 | 0,78 |
| mesures couvertes par les motifs x/. de la banque | 0,31 | 0,55 | 0,97 |
| répétition du rythme (retards 1, 2, 4, 8) | vecteur | d 0,56 | 3,51 |
| répétition rythme + contour (retards 1, 2, 4, 8) | vecteur | d 0,37 | 2,06 |
| degrés au premier temps | distribution | d 0,44 | 2,68 |
| degrés aux autres temps | distribution | d 0,37 | 1,50 |
| degrés hors temps | distribution | d 0,33 | 1,51 |
| intervalle à la fondamentale | distribution | d 0,32 | 1,77 |
| approche de l'accord suivant | distribution | d 0,41 | 3,00 |
| arrivée sur un changement d'accord | distribution | d 0,42 | 1,94 |
| intervalles mélodiques | distribution | d 0,26 | 0,75 |
| registre, médiane (MIDI) | 40,0 | 37,0 | 0,78 |
| registre, étendue p5–p95 (demi-tons) | 12,0 | 14,0 | 0,21 |
| durée médiane (temps) | 0,75 | 0,74 | 0,03 |
| durée / temps jusqu'à l'attaque suivante, médiane | 0,99 | 0,98 | 0,11 |
| part de notes détachées (< 0,5) | 0,03 | 0,23 | 2,59 |
| vélocité moyenne (MIDI) | 86,3 | 108 | 2,22 |
| vélocité, écart type (MIDI) | 18,5 | 3,62 | 2,79 |

**comping**

| métrique | généré | `rwc` | écart |
|---|---|---|---|
| attaques par mesure (moyenne) (attaques) | 5,37 | 15,6 | 3,77 |
| probabilité d'attaque par pas | vecteur | d 0,64 | 3,23 |
| mesures couvertes par les motifs x/. de la banque | 0,03 | 0,79 | 3,05 |
| part d'attaques hors temps | 0,57 | 0,75 | 1,86 |
| part d'anticipations (dernière croche) | 0,16 | 0,13 | 2,67 |
| répétition du rythme (retards 1, 2, 4, 8) | vecteur | d 0,64 | 2,10 |
| répétition rythme + classes de hauteur (retards 1, 2, 4, 8) | vecteur | d 0,04 | 0,49 |
| notes par attaque | distribution | d 0,51 | 2,23 |
| étendue d'un voicing, médiane (demi-tons) | 6,00 | 20,0 | 3,41 |
| attaques multi-notes dans les empilements les plus vus de la banque | 0,45 | 0,77 | 1,28 |
| tierce présente | 0,90 | 0,36 | 4,00 |
| septième présente | 0,78 | 0,24 | 4,00 |
| fondamentale présente | 0,15 | 0,20 | 0,33 |
| tierce et septième ensemble | 0,76 | 0,06 | 4,00 |
| tension diatonique présente | 0,07 | 0,38 | 3,32 |
| intervalles à la fondamentale présents | distribution | d 0,90 | 2,63 |
| registre moyen d'un voicing, médiane (MIDI) | 60,5 | 72,0 | 1,89 |
| note la plus grave, médiane (MIDI) | 57,0 | 61,0 | 0,72 |
| note la plus aiguë, médiane (MIDI) | 64,0 | 82,0 | 2,69 |
| durée médiane (temps) | 0,50 | 0,02 | 2,07 |
| durée / écart à l'attaque suivante, médiane | 0,99 | 0,27 | 3,09 |
| part d'attaques détachées (< 0,5) | 0,13 | 0,66 | 3,04 |
| vélocité moyenne (MIDI) | 67,3 | 71,6 | 0,52 |
| vélocité, écart type (MIDI) | 16,6 | 21,9 | 2,21 |
| notes fantômes (< 60 % de la médiane) | 0,05 | 0,08 | 1,49 |

**batterie**

| métrique | généré | `gmd` | `rwc` | écart |
|---|---|---|---|---|
| coups par mesure : kick (coups) | 4,81 | 7,37 | 4,23 | 1,05 |
| coups par mesure : snare (coups) | 2,57 | 12,4 | 3,57 | 2,05 |
| coups par mesure : sidestick (coups) | 0,00 | 1,77 | 0,26 | 1,72 |
| coups par mesure : hat_closed (coups) | 0,00 | 0,35 | 6,44 | 1,76 |
| coups par mesure : hat_pedal (coups) | 2,00 | 3,80 | 1,46 | 1,27 |
| coups par mesure : hat_open (coups) | 0,00 | 0,19 | 0,21 | 0,60 |
| coups par mesure : ride (coups) | 0,00 | 2,11 | 0,77 | 1,24 |
| coups par mesure : ride_bell (coups) | 0,00 | 0,27 | 0,00 | 0,54 |
| coups par mesure : crash (coups) | 0,00 | 0,08 | 0,16 | 0,77 |
| coups par mesure : tom (coups) | 1,85 | 2,10 | 0,38 | 2,34 |
| probabilité par pas : kick | vecteur | d 0,16 | d 0,07 | 0,62 |
| probabilité par pas : snare | vecteur | d 0,61 | d 0,13 | 1,70 |
| probabilité par pas : hat_closed | vecteur | d 0,02 | d 0,40 | 1,14 |
| probabilité par pas : hat_pedal | vecteur | d 0,11 | d 0,03 | 0,55 |
| probabilité par pas : hat_open | vecteur | d 0,01 | d 0,01 | 0,47 |
| probabilité par pas : ride | vecteur | d 0,13 | d 0,05 | 0,98 |
| rôle qui porte la pulsation | distribution | grille ≠ | grille ≠ | — |
| figure de la pulsation | distribution | grille ≠ | grille ≠ | — |
| mesures couvertes par les motifs de grosse caisse de la banque | 0,38 | 0,84 | 0,31 | 1,31 |
| mesures couvertes par les motifs de caisse claire de la banque | 0,75 | 0,48 | 0,52 | 0,93 |
| mesures couvertes par les couples grosse caisse / caisse claire de la banque | 0,02 | 0,39 | 0,24 | 1,23 |
| répétition du couple grosse caisse / caisse claire (retards 1, 2, 4, 8) | vecteur | d 0,19 | d 0,10 | 1,28 |
| vélocité moyenne : kick (MIDI) | 58,7 | 30,5 | 68,8 | 0,91 |
| vélocité moyenne : snare (MIDI) | 66,9 | 50,2 | 57,0 | 0,72 |
| vélocité moyenne : hat_closed (MIDI) | — | 48,2 | 77,9 | — |
| vélocité moyenne : hat_pedal (MIDI) | 59,7 | 64,3 | 94,2 | 1,78 |
| vélocité moyenne : hat_open (MIDI) | — | 49,9 | 99,5 | — |
| vélocité moyenne : ride (MIDI) | — | 69,4 | 79,0 | — |
| vélocité moyenne : crash (MIDI) | — | 84,0 | 89,7 | — |
| vélocité moyenne : tom (MIDI) | 72,3 | 86,1 | 71,0 | 0,74 |

**mise en place, tempo, swing**

| métrique | généré | `gmd` | `rwc` | écart |
|---|---|---|---|---|
| tempo, médiane (BPM) | 92,0 | 93,0 | 120 | 0,54 |
| graines dans la plage p10–p90 de la référence | 0,88 | 0,80 | 0,80 | 1,25 |
| position de la croche retardée, médiane | 0,49 | 0,49 | 0,71 | 1,69 |
| pièces en grille ternaire | 0,00 | 0,00 | 0,00 | 0,00 |
| batterie : écart à la grille, écart type (ms) | 2,60 | 31,5 | — | 4,00 |
| batterie : écart à la grille, médiane (ms) | -4,17 | -21,1 | — | 3,23 |
| kick : écart médian à la grille (ms) | -1,40 | -16,9 | — | 3,86 |
| snare : écart médian à la grille (ms) | -7,30 | -25,0 | — | 2,76 |
| hat_closed : écart médian à la grille (ms) | — | -22,6 | — | — |
| basse − grosse caisse, médiane (ms) | 0,00 | — | 0,00 | — |
| basse − grosse caisse, écart type (ms) | 1,81 | — | 3,03 | 0,24 |
| comping − caisse claire, médiane (ms) | 1,37 | — | -8,93 | 2,76 |
| comping − caisse claire, écart type (ms) | 2,02 | — | 23,1 | 4,00 |

## `afrocuban` — profil `gmd_afrocuban`

Distance moyenne **1,49** (grille par défaut), 1,46 (grille utilisateur). Tempos générés 105–128 BPM, 6 graines sur 16 détectées ternaires. Percussion hors rôles GMD : 51 % des coups (hauteurs 82, 75, 64, 63, 62, 56, 61, 74).

### Distance par couche et par source

| couche | `gmd` | `lmd` | couche | grille utilisateur |
|---|---|---|---|---|
| basse | — | 1,61 (19) | **1,61** | 1,58 |
| comping | — | 1,42 (25) | **1,42** | 1,40 |
| batterie | 1,19 (26) | 2,71 (26) | **1,95** | 1,91 |
| mise en place, tempo, swing | 0,56 (8) | 1,42 (4) | **0,99** | 0,95 |

Entre parenthèses : nombre de métriques comparées à cette source.

### Les plus grands écarts

1. **comping — tierce et septième ensemble** (écart : 13,3 × l'écart typique entre deux styles) : généré 0,81, cible 0,08 (lmd) ; valeur par source : lmd 0,08.
   Réglé par : `harmonium/profiles/gmd_afrocuban/profile.toml` → `accompaniment.chords.voicing` ('drop2') ; `harmonium/profiles/gmd_afrocuban/profile.toml` → `accompaniment.chords.color` (table de 2 champs).
2. **comping — septième présente** (écart : 10,2 × l'écart typique entre deux styles) : généré 0,84, cible 0,18 (lmd) ; valeur par source : lmd 0,18.
   Réglé par : `harmonium/profiles/gmd_afrocuban/profile.toml` → `accompaniment.chords.voicing` ('drop2') ; `harmonium/profiles/gmd_afrocuban/profile.toml` → `accompaniment.chords.color` (table de 2 champs).
3. **batterie — coups par mesure : ride_bell** (écart : 9,38 × l'écart typique entre deux styles) : généré 3,26 coups, cible 1,55 coups (gmd) ; valeur par source : gmd 1,55, lmd 0,31.
   Réglé par : `harmonium/profiles/gmd_afrocuban/percussion.toml` → `patterns` (36 entrées) ; `harmonium/profiles/gmd_afrocuban/percussion.toml` → `phrases` (72 entrées) ; `harmonium/profiles/gmd_afrocuban/percussion.toml` → `voices` (22 entrées (kick, hat_pedal, hat_closed, ride, ride_bell, snare…)) ; `harmonium/profiles/gmd_afrocuban/dynamics.toml` → `percussion_intensity` ([[0.0, -1.0], [0.5, 0.0], [1.0, 1.0]]) ; `harmonium/profiles/gmd_afrocuban/dynamics.toml` → `density_percussion` ([[0.0, 0.0], [1.0, 0.0]]) ; `harmonium/profiles/gmd_afrocuban/session.toml` → `variants[group=kit]` (4 entrées (standard, room, power, jazz)).
4. **basse — approche de l'accord suivant** (écart : 4,66 × l'écart typique entre deux styles) : écart moyen 0,63 vs lmd ; plus grands écarts : classe same_root : généré 0,73 pour cible 0,10; classe fifth : généré 0,12 pour cible 0,39; classe other : généré 0,00 pour cible 0,20.
   Réglé par : `harmonium/profiles/gmd_afrocuban/profile.toml` → `accompaniment.bass.passing.none_weight` (60) ; `harmonium/profiles/gmd_afrocuban/profile.toml` → `accompaniment.bass.passing.rules` (2 entrées) ; `harmonium/profiles/gmd_afrocuban/profile.toml` → `accompaniment.bass.templates` (4 entrées).
5. **comping — part d'anticipations (dernière croche)** (écart : 4,13 × l'écart typique entre deux styles) : généré 0,09, cible 0,14 (lmd) ; valeur par source : lmd 0,14.
   Réglé par : `harmonium/profiles/gmd_afrocuban/profile.toml` → `accompaniment.chords.comping` (12 entrées) ; `harmonium/profiles/gmd_afrocuban/profile.toml` → `accompaniment.chords.patterns` (1 entrées) ; `harmonium/profiles/gmd_afrocuban/profile.toml` → `accompaniment.chords.phrases` (42 entrées) ; `harmonium/profiles/gmd_afrocuban/profile.toml` → `accompaniment.chords.default_pattern` (0).

Grille utilisateur, plus grands écarts : comping — tierce et septième ensemble (10,7) ; comping — septième présente (7,60) ; basse — approche de l'accord suivant (4,74) ; batterie — coups par mesure : ride_bell (4,23) ; basse — registre, étendue p5–p95 (3,75).

### Métriques : généré et références (grille par défaut)

Cellules : valeur de la source ; `d x` = distance de la distribution ou du vecteur au généré ; « écart » = moyenne des écarts normalisés sur les sources.


**basse**

| métrique | généré | `lmd` | écart |
|---|---|---|---|
| notes par mesure (moyenne) (notes) | 4,30 | 6,56 | 1,33 |
| probabilité d'attaque par pas | vecteur | d 0,22 | 1,48 |
| mesures couvertes par les motifs x/. de la banque | 0,10 | 0,48 | 1,51 |
| répétition du rythme (retards 1, 2, 4, 8) | vecteur | d 0,36 | 2,26 |
| répétition rythme + contour (retards 1, 2, 4, 8) | vecteur | d 0,32 | 1,78 |
| degrés au premier temps | distribution | d 0,34 | 2,05 |
| degrés aux autres temps | distribution | d 0,44 | 1,75 |
| degrés hors temps | distribution | d 0,21 | 0,95 |
| intervalle à la fondamentale | distribution | d 0,18 | 1,01 |
| approche de l'accord suivant | distribution | d 0,63 | 4,00 |
| arrivée sur un changement d'accord | distribution | d 0,57 | 2,65 |
| intervalles mélodiques | distribution | d 0,40 | 1,14 |
| registre, médiane (MIDI) | 41,0 | 43,0 | 0,52 |
| registre, étendue p5–p95 (demi-tons) | 10,0 | 45,0 | 3,65 |
| durée médiane (temps) | 0,50 | 0,39 | 0,32 |
| durée / temps jusqu'à l'attaque suivante, médiane | 0,91 | 0,98 | 0,78 |
| part de notes détachées (< 0,5) | 0,14 | 0,23 | 1,21 |
| vélocité moyenne (MIDI) | 87,8 | 92,7 | 0,51 |
| vélocité, écart type (MIDI) | 13,3 | 25,6 | 2,30 |

**comping**

| métrique | généré | `lmd` | écart |
|---|---|---|---|
| attaques par mesure (moyenne) (attaques) | 3,96 | 8,76 | 1,78 |
| probabilité d'attaque par pas | vecteur | d 0,38 | 1,91 |
| mesures couvertes par les motifs x/. de la banque | 0,01 | 0,40 | 1,57 |
| part d'attaques hors temps | 0,49 | 0,56 | 0,72 |
| part d'anticipations (dernière croche) | 0,09 | 0,14 | 4,00 |
| répétition du rythme (retards 1, 2, 4, 8) | vecteur | d 0,23 | 0,73 |
| répétition rythme + classes de hauteur (retards 1, 2, 4, 8) | vecteur | d 0,04 | 0,52 |
| notes par attaque | distribution | d 0,80 | 3,49 |
| étendue d'un voicing, médiane (demi-tons) | 15,0 | 8,00 | 1,71 |
| attaques multi-notes dans les empilements les plus vus de la banque | 0,10 | 0,48 | 1,52 |
| tierce présente | 0,97 | 0,62 | 3,73 |
| septième présente | 0,84 | 0,18 | 4,00 |
| fondamentale présente | 0,85 | 0,61 | 1,90 |
| tierce et septième ensemble | 0,81 | 0,08 | 4,00 |
| tension diatonique présente | 0,05 | 0,11 | 0,68 |
| intervalles à la fondamentale présents | distribution | d 0,82 | 2,40 |
| registre moyen d'un voicing, médiane (MIDI) | 63,5 | 62,2 | 0,22 |
| note la plus grave, médiane (MIDI) | 57,0 | 57,0 | 0,00 |
| note la plus aiguë, médiane (MIDI) | 70,0 | 68,0 | 0,30 |
| durée médiane (temps) | 0,50 | 0,25 | 1,08 |
| durée / écart à l'attaque suivante, médiane | 0,50 | 0,92 | 1,80 |
| part d'attaques détachées (< 0,5) | 0,44 | 0,28 | 0,90 |
| vélocité moyenne (MIDI) | 66,6 | 88,5 | 2,65 |
| vélocité, écart type (MIDI) | 15,6 | 21,2 | 2,37 |
| notes fantômes (< 60 % de la médiane) | 0,04 | 0,03 | 0,59 |

**batterie**

| métrique | généré | `gmd` | `lmd` | écart |
|---|---|---|---|---|
| coups par mesure : kick (coups) | 1,75 | 3,92 | 1,50 | 0,81 |
| coups par mesure : snare (coups) | 1,58 | 4,32 | 1,43 | 0,55 |
| coups par mesure : sidestick (coups) | 1,66 | 1,11 | 0,58 | 1,38 |
| coups par mesure : hat_closed (coups) | 0,00 | 1,20 | 5,89 | 1,84 |
| coups par mesure : hat_pedal (coups) | 3,45 | 3,99 | 0,90 | 1,68 |
| coups par mesure : hat_open (coups) | 0,00 | 0,23 | 1,06 | 1,93 |
| coups par mesure : ride (coups) | 0,94 | 3,46 | 0,25 | 1,39 |
| coups par mesure : ride_bell (coups) | 3,26 | 1,55 | 0,31 | 4,00 |
| coups par mesure : crash (coups) | 0,00 | 0,12 | 0,57 | 2,23 |
| coups par mesure : tom (coups) | 0,02 | 1,77 | 0,77 | 3,03 |
| probabilité par pas : kick | vecteur | d 0,27 | d 0,19 | 1,24 |
| probabilité par pas : snare | vecteur | d 0,20 | d 0,16 | 0,82 |
| probabilité par pas : hat_closed | vecteur | d 0,11 | d 0,41 | 1,40 |
| probabilité par pas : hat_pedal | vecteur | d 0,16 | d 0,16 | 1,20 |
| probabilité par pas : hat_open | vecteur | d 0,02 | d 0,08 | 1,88 |
| probabilité par pas : ride | vecteur | d 0,15 | d 0,06 | 1,14 |
| rôle qui porte la pulsation | distribution | d 0,58 | d 0,91 | 1,96 |
| figure de la pulsation | distribution | d 0,48 | d 0,34 | 1,06 |
| mesures couvertes par les motifs de grosse caisse de la banque | 0,41 | 0,52 | 0,57 | 1,30 |
| mesures couvertes par les motifs de caisse claire de la banque | 0,04 | 0,16 | 0,65 | 1,49 |
| mesures couvertes par les couples grosse caisse / caisse claire de la banque | 0,01 | 0,03 | 0,25 | 0,53 |
| répétition du couple grosse caisse / caisse claire (retards 1, 2, 4, 8) | vecteur | d 0,09 | d 0,68 | 2,38 |
| vélocité moyenne : kick (MIDI) | 54,0 | 42,9 | 102 | 1,39 |
| vélocité moyenne : snare (MIDI) | 45,0 | 58,6 | 82,3 | 1,38 |
| vélocité moyenne : hat_closed (MIDI) | — | 56,0 | 95,2 | — |
| vélocité moyenne : hat_pedal (MIDI) | 39,3 | 65,7 | 90,1 | 3,20 |
| vélocité moyenne : hat_open (MIDI) | — | 67,1 | 68,1 | — |
| vélocité moyenne : ride (MIDI) | 44,5 | 60,3 | 75,1 | 3,06 |
| vélocité moyenne : crash (MIDI) | — | 94,9 | 70,8 | — |
| vélocité moyenne : tom (MIDI) | — | 90,7 | 77,5 | — |

**mise en place, tempo, swing**

| métrique | généré | `gmd` | `lmd` | écart |
|---|---|---|---|---|
| tempo, médiane (BPM) | 110 | 110 | 131 | 0,39 |
| graines dans la plage p10–p90 de la référence | 0,75 | 0,80 | 0,80 | 0,50 |
| position de la croche retardée, médiane | 0,71 | 0,64 | 0,50 | 2,16 |
| pièces en grille ternaire | 0,38 | 0,29 | 0,09 | 0,57 |
| batterie : écart à la grille, écart type (ms) | 28,2 | 25,4 | — | 0,61 |
| batterie : écart à la grille, médiane (ms) | -19,5 | -19,3 | — | 0,04 |
| kick : écart médian à la grille (ms) | -23,9 | -15,0 | — | 2,21 |
| snare : écart médian à la grille (ms) | -22,7 | -18,1 | — | 0,72 |
| hat_closed : écart médian à la grille (ms) | — | -19,2 | — | — |

## `reggae` — profil `gmd_reggae`

Distance moyenne **1,37** (grille par défaut), 1,40 (grille utilisateur). Tempos générés 83–121 BPM, 0 graines sur 16 détectées ternaires. Percussion hors rôles GMD : 0 % des coups.

### Distance par couche et par source

| couche | `dubroom` | `gmd` | `lmd` | `rwc` | couche | grille utilisateur |
|---|---|---|---|---|---|---|
| basse | 1,42 (19) | — | 1,72 (19) | 1,20 (19) | **1,45** | 1,44 |
| comping | 1,42 (25) | — | 1,72 (25) | 1,66 (24) | **1,60** | 1,80 |
| batterie | 1,62 (28) | 1,32 (28) | 1,78 (28) | 1,48 (28) | **1,55** | 1,50 |
| mise en place, tempo, swing | 1,22 (4) | 1,16 (9) | 0,46 (4) | 0,71 (4) | **0,89** | 0,88 |

Entre parenthèses : nombre de métriques comparées à cette source.

### Les plus grands écarts

1. **comping — part d'anticipations (dernière croche)** (écart : 9,81 × l'écart typique entre deux styles) : généré 0,29, cible 0,24 (rwc) ; valeur par source : dubroom 0,13, lmd 0,13, rwc 0,24.
   Réglé par : `harmonium/profiles/gmd_reggae/profile.toml` → `accompaniment.chords.comping` (8 entrées) ; `harmonium/profiles/gmd_reggae/profile.toml` → `accompaniment.chords.patterns` (1 entrées) ; `harmonium/profiles/gmd_reggae/profile.toml` → `accompaniment.chords.phrases` (12 entrées) ; `harmonium/profiles/gmd_reggae/profile.toml` → `accompaniment.chords.default_pattern` (0).
2. **comping — notes fantômes (< 60 % de la médiane)** (écart : 6,46 × l'écart typique entre deux styles) : généré 0,19, cible 0,16 (dubroom) ; valeur par source : dubroom 0,16, lmd 0,05, rwc 0,02.
   Réglé par : `harmonium/profiles/gmd_reggae/profile.toml` → `accompaniment.chords.comping` (8 entrées) ; `harmonium/profiles/gmd_reggae/profile.toml` → `accompaniment.chords.spread.velocity_jitter` (4).
3. **mise en place, tempo, swing — batterie : écart à la grille, écart type** (écart : 4,58 × l'écart typique entre deux styles) : généré 7,59 ms, cible 28,3 ms (gmd) ; valeur par source : gmd 28,3.
   Réglé par : `harmonium/profiles/gmd_reggae/profile.toml` → `performance.tracks.PercussionHigh.voices` (5 entrées) ; `harmonium/profiles/gmd_reggae/profile.toml` → `performance.tracks.PercussionLow.voices` (1 entrées).
4. **batterie — vélocité moyenne : hat_pedal** (écart : 3,85 × l'écart typique entre deux styles) : généré 121 MIDI, cible 108 MIDI (dubroom) ; valeur par source : dubroom 108, gmd 44,7, lmd 79,4, rwc 83,6.
   Réglé par : `harmonium/profiles/gmd_reggae/percussion.toml` → `voices` (8 entrées (kick, hat, open, pedal, sidestick, snare…)) ; `harmonium/profiles/gmd_reggae/dynamics.toml` → `percussion_velocity` ([[0.0, 0.7], [0.5, 1.0], [1.0, 1.3]]).
5. **comping — part d'attaques hors temps** (écart : 3,62 × l'écart typique entre deux styles) : généré 0,98, cible 0,68 (lmd) ; valeur par source : dubroom 0,66, lmd 0,68, rwc 0,58.
   Réglé par : `harmonium/profiles/gmd_reggae/profile.toml` → `accompaniment.chords.comping` (8 entrées) ; `harmonium/profiles/gmd_reggae/profile.toml` → `accompaniment.chords.patterns` (1 entrées) ; `harmonium/profiles/gmd_reggae/profile.toml` → `accompaniment.chords.phrases` (12 entrées) ; `harmonium/profiles/gmd_reggae/profile.toml` → `accompaniment.chords.default_pattern` (0).

Grille utilisateur, plus grands écarts : comping — part d'anticipations (dernière croche) (11,4) ; comping — notes fantômes (< 60 % de la médiane) (7,51) ; comping — septième présente (7,11) ; comping — tierce et septième ensemble (5,55) ; mise en place, tempo, swing — batterie : écart à la grille, écart type (4,62).

### Métriques : généré et références (grille par défaut)

Cellules : valeur de la source ; `d x` = distance de la distribution ou du vecteur au généré ; « écart » = moyenne des écarts normalisés sur les sources.


**basse**

| métrique | généré | `dubroom` | `lmd` | `rwc` | écart |
|---|---|---|---|---|---|
| notes par mesure (moyenne) (notes) | 3,76 | 4,86 | 7,87 | 4,41 | 1,15 |
| probabilité d'attaque par pas | vecteur | d 0,12 | d 0,30 | d 0,25 | 1,48 |
| mesures couvertes par les motifs x/. de la banque | 0,21 | 0,41 | 0,38 | 0,05 | 0,53 |
| répétition du rythme (retards 1, 2, 4, 8) | vecteur | d 0,41 | d 0,37 | d 0,35 | 2,35 |
| répétition rythme + contour (retards 1, 2, 4, 8) | vecteur | d 0,36 | d 0,14 | d 0,19 | 1,26 |
| degrés au premier temps | distribution | d 0,52 | d 0,26 | d 0,11 | 1,80 |
| degrés aux autres temps | distribution | d 0,29 | d 0,30 | d 0,54 | 1,52 |
| degrés hors temps | distribution | d 0,54 | d 0,40 | d 0,41 | 2,04 |
| intervalle à la fondamentale | distribution | d 0,37 | d 0,31 | d 0,33 | 1,89 |
| approche de l'accord suivant | distribution | d 0,24 | d 0,19 | d 0,20 | 1,55 |
| arrivée sur un changement d'accord | distribution | d 0,41 | d 0,33 | d 0,33 | 1,65 |
| intervalles mélodiques | distribution | d 0,36 | d 0,45 | d 0,55 | 1,30 |
| registre, médiane (MIDI) | 35,0 | 33,0 | 39,0 | 36,0 | 0,60 |
| registre, étendue p5–p95 (demi-tons) | 17,0 | 20,0 | 42,0 | 16,0 | 1,01 |
| durée médiane (temps) | 1,00 | 0,44 | 0,31 | 0,39 | 1,81 |
| durée / temps jusqu'à l'attaque suivante, médiane | 1,00 | 0,74 | 0,80 | 0,80 | 2,45 |
| part de notes détachées (< 0,5) | 0,02 | 0,10 | 0,23 | 0,16 | 1,83 |
| vélocité moyenne (MIDI) | 91,4 | 97,8 | 91,7 | 106 | 0,72 |
| vélocité, écart type (MIDI) | 11,2 | 22,1 | 26,4 | 6,58 | 1,92 |

**comping**

| métrique | généré | `dubroom` | `lmd` | `rwc` | écart |
|---|---|---|---|---|---|
| attaques par mesure (moyenne) (attaques) | 4,10 | 6,85 | 8,10 | 5,30 | 0,98 |
| probabilité d'attaque par pas | vecteur | d 0,24 | d 0,31 | d 0,26 | 1,35 |
| mesures couvertes par les motifs x/. de la banque | 0,32 | 0,50 | 0,54 | — | 0,79 |
| part d'attaques hors temps | 0,98 | 0,66 | 0,68 | 0,58 | 3,53 |
| part d'anticipations (dernière croche) | 0,29 | 0,13 | 0,13 | 0,24 | 3,97 |
| répétition du rythme (retards 1, 2, 4, 8) | vecteur | d 0,15 | d 0,18 | d 0,54 | 0,94 |
| répétition rythme + classes de hauteur (retards 1, 2, 4, 8) | vecteur | d 0,22 | d 0,12 | d 0,30 | 2,57 |
| notes par attaque | distribution | d 0,13 | d 0,74 | d 0,53 | 2,03 |
| étendue d'un voicing, médiane (demi-tons) | 8,00 | 7,00 | 8,00 | 5,00 | 0,32 |
| attaques multi-notes dans les empilements les plus vus de la banque | 0,81 | 0,95 | 0,43 | 1,00 | 1,01 |
| tierce présente | 0,94 | 0,91 | 0,49 | 0,71 | 2,28 |
| septième présente | 0,00 | 0,11 | 0,14 | 0,08 | 1,71 |
| fondamentale présente | 0,99 | 0,87 | 0,69 | 0,65 | 1,94 |
| tierce et septième ensemble | 0,00 | 0,09 | 0,09 | 0,01 | 1,16 |
| tension diatonique présente | 0,03 | 0,05 | 0,07 | 0,01 | 0,29 |
| intervalles à la fondamentale présents | distribution | d 0,45 | d 0,84 | d 0,61 | 1,86 |
| registre moyen d'un voicing, médiane (MIDI) | 65,7 | 60,3 | 55,5 | 64,0 | 0,94 |
| note la plus grave, médiane (MIDI) | 61,0 | 56,0 | 47,0 | 61,0 | 1,14 |
| note la plus aiguë, médiane (MIDI) | 69,0 | 64,0 | 65,0 | 67,0 | 0,55 |
| durée médiane (temps) | 0,50 | 0,17 | 0,21 | 0,17 | 1,37 |
| durée / écart à l'attaque suivante, médiane | 0,50 | 0,38 | 0,65 | 0,20 | 0,82 |
| part d'attaques détachées (< 0,5) | 0,50 | 0,62 | 0,34 | 0,72 | 0,93 |
| vélocité moyenne (MIDI) | 75,7 | 85,6 | 87,9 | 84,4 | 1,24 |
| vélocité, écart type (MIDI) | 20,5 | 37,9 | 25,6 | 18,3 | 2,35 |
| notes fantômes (< 60 % de la médiane) | 0,19 | 0,16 | 0,05 | 0,02 | 3,30 |

**batterie**

| métrique | généré | `dubroom` | `gmd` | `lmd` | `rwc` | écart |
|---|---|---|---|---|---|---|
| coups par mesure : kick (coups) | 2,44 | 1,45 | 2,67 | 2,23 | 1,77 | 0,35 |
| coups par mesure : snare (coups) | 1,56 | 1,40 | 3,98 | 2,52 | 1,10 | 0,38 |
| coups par mesure : sidestick (coups) | 1,98 | 0,63 | 1,21 | 0,67 | 0,40 | 2,12 |
| coups par mesure : hat_closed (coups) | 5,51 | 6,73 | 5,71 | 6,66 | 3,25 | 0,63 |
| coups par mesure : hat_pedal (coups) | 0,60 | 0,01 | 0,86 | 1,14 | 0,87 | 0,45 |
| coups par mesure : hat_open (coups) | 0,60 | 0,63 | 1,48 | 0,64 | 0,11 | 1,07 |
| coups par mesure : ride (coups) | 0,00 | 0,00 | 0,00 | 0,52 | 0,48 | 0,22 |
| coups par mesure : ride_bell (coups) | 0,00 | 0,00 | 0,00 | 0,00 | 0,00 | 0,00 |
| coups par mesure : crash (coups) | 0,00 | 0,09 | 0,13 | 0,26 | 0,31 | 1,27 |
| coups par mesure : tom (coups) | 0,42 | 0,32 | 0,46 | 0,62 | 0,11 | 0,45 |
| probabilité par pas : kick | vecteur | d 0,12 | d 0,07 | d 0,14 | d 0,16 | 0,66 |
| probabilité par pas : snare | vecteur | d 0,11 | d 0,18 | d 0,13 | d 0,08 | 0,57 |
| probabilité par pas : hat_closed | vecteur | d 0,10 | d 0,20 | d 0,18 | d 0,17 | 0,87 |
| probabilité par pas : hat_pedal | vecteur | d 0,04 | d 0,04 | d 0,10 | d 0,06 | 0,45 |
| probabilité par pas : hat_open | vecteur | d 0,07 | d 0,10 | d 0,06 | d 0,04 | 2,42 |
| probabilité par pas : ride | vecteur | d 0,00 | d 0,00 | d 0,03 | d 0,03 | 0,16 |
| rôle qui porte la pulsation | distribution | d 0,00 | d 0,16 | d 0,11 | d 0,13 | 0,27 |
| figure de la pulsation | distribution | d 0,38 | d 0,27 | d 0,65 | d 0,57 | 1,21 |
| mesures couvertes par les motifs de grosse caisse de la banque | 0,28 | 0,90 | 0,50 | 0,81 | 0,60 | 0,96 |
| mesures couvertes par les motifs de caisse claire de la banque | 0,24 | 0,73 | 0,14 | 0,74 | 0,38 | 1,31 |
| mesures couvertes par les couples grosse caisse / caisse claire de la banque | 0,12 | 0,57 | 0,07 | 0,50 | 0,02 | 1,00 |
| répétition du couple grosse caisse / caisse claire (retards 1, 2, 4, 8) | vecteur | d 0,43 | d 0,10 | d 0,54 | d 0,33 | 2,90 |
| vélocité moyenne : kick (MIDI) | 114 | 107 | 37,2 | 108 | 89,6 | 1,36 |
| vélocité moyenne : snare (MIDI) | 86,9 | 91,0 | 50,6 | 99,0 | 104 | 0,93 |
| vélocité moyenne : hat_closed (MIDI) | 81,0 | 83,2 | 56,2 | 88,4 | 94,6 | 1,16 |
| vélocité moyenne : hat_pedal (MIDI) | 121 | 108 | 44,7 | 79,4 | 83,6 | 3,11 |
| vélocité moyenne : hat_open (MIDI) | 122 | 67,3 | 64,0 | 91,4 | 113 | 2,91 |
| vélocité moyenne : ride (MIDI) | — | — | — | 64,0 | 102 | — |
| vélocité moyenne : crash (MIDI) | — | 104 | 97,1 | 85,5 | 94,4 | — |
| vélocité moyenne : tom (MIDI) | 75,5 | 82,0 | 92,9 | 77,7 | 80,7 | 0,77 |

**mise en place, tempo, swing**

| métrique | généré | `dubroom` | `gmd` | `lmd` | `rwc` | écart |
|---|---|---|---|---|---|---|
| tempo, médiane (BPM) | 101 | 134 | 102 | 110 | 130 | 0,68 |
| graines dans la plage p10–p90 de la référence | 0,06 | 0,80 | 0,80 | 0,80 | 0,80 | 1,15 |
| position de la croche retardée, médiane | 0,47 | 0,50 | 0,58 | 0,50 | 0,58 | 1,08 |
| pièces en grille ternaire | 0,00 | 0,08 | 0,25 | 0,07 | 0,00 | 0,30 |
| batterie : écart à la grille, écart type (ms) | 7,59 | — | 28,3 | — | — | 4,00 |
| batterie : écart à la grille, médiane (ms) | -19,1 | — | -11,2 | — | — | 1,50 |
| kick : écart médian à la grille (ms) | -15,4 | — | -11,7 | — | — | 0,92 |
| snare : écart médian à la grille (ms) | -20,3 | — | -12,9 | — | — | 1,15 |
| hat_closed : écart médian à la grille (ms) | -19,2 | — | -8,00 | — | — | 1,63 |

## `jazz_waltz` — profil `gmd_jazz_waltz`

Distance moyenne **1,37** (grille par défaut), 1,36 (grille utilisateur). Tempos générés 118–194 BPM, 13 graines sur 16 détectées ternaires. Percussion hors rôles GMD : 0 % des coups.

### Distance par couche et par source

| couche | `lmd` | `wjazzd` | couche | grille utilisateur |
|---|---|---|---|---|
| basse | 0,74 (18) | 0,72 (9) | **0,73** | 0,81 |
| comping | 1,57 (24) | — | **1,57** | 1,52 |
| batterie | 2,38 (20) | — | **2,38** | 2,35 |
| mise en place, tempo, swing | 0,94 (4) | 0,61 (3) | **0,78** | 0,78 |

Entre parenthèses : nombre de métriques comparées à cette source.

### Les plus grands écarts

1. **comping — tierce et septième ensemble** (écart : 10,4 × l'écart typique entre deux styles) : généré 0,76, cible 0,19 (lmd) ; valeur par source : lmd 0,19.
   Réglé par : `harmonium/profiles/gmd_jazz_waltz/profile.toml` → `accompaniment.chords.voicing` ('rootless') ; `harmonium/profiles/gmd_jazz_waltz/profile.toml` → `accompaniment.chords.color` (table de 5 champs).
2. **comping — septième présente** (écart : 7,16 × l'écart typique entre deux styles) : généré 0,77, cible 0,31 (lmd) ; valeur par source : lmd 0,31.
   Réglé par : `harmonium/profiles/gmd_jazz_waltz/profile.toml` → `accompaniment.chords.voicing` ('rootless') ; `harmonium/profiles/gmd_jazz_waltz/profile.toml` → `accompaniment.chords.color` (table de 5 champs).
3. **comping — part d'anticipations (dernière croche)** (écart : 6,53 × l'écart typique entre deux styles) : généré 0,20, cible 0,12 (lmd) ; valeur par source : lmd 0,12.
   Réglé par : `harmonium/profiles/gmd_jazz_waltz/profile.toml` → `accompaniment.chords.comping` (10 entrées) ; `harmonium/profiles/gmd_jazz_waltz/profile.toml` → `accompaniment.chords.patterns` (1 entrées) ; `harmonium/profiles/gmd_jazz_waltz/profile.toml` → `accompaniment.chords.phrases` (12 entrées) ; `harmonium/profiles/gmd_jazz_waltz/profile.toml` → `accompaniment.chords.default_pattern` (0).
4. **batterie — répétition du couple grosse caisse / caisse claire (retards 1, 2, 4, 8)** (écart : 5,57 × l'écart typique entre deux styles) : écart moyen 0,64 vs lmd ; plus grands écarts : retard 2 : généré 0,07 pour cible 0,79; retard 4 : généré 0,06 pour cible 0,74; retard 8 : généré 0,06 pour cible 0,70.
   Réglé par : `harmonium/profiles/gmd_jazz_waltz/percussion.toml` → `patterns` (21 entrées) ; `harmonium/profiles/gmd_jazz_waltz/percussion.toml` → `phrases` (159 entrées) ; `harmonium/profiles/gmd_jazz_waltz/percussion.toml` → `voices` (7 entrées (kick, pedal, ride, snare, swirl, tap…)) ; `harmonium/profiles/gmd_jazz_waltz/dynamics.toml` → `percussion_intensity` ([[0.0, -1.0], [0.5, 0.0], [1.0, 1.0]]) ; `harmonium/profiles/gmd_jazz_waltz/dynamics.toml` → `density_percussion` ([[0.0, 0.0], [1.0, 0.0]]) ; `harmonium/profiles/gmd_jazz_waltz/session.toml` → `variants[group=kit]` (2 entrées (baguettes, balais)).
5. **batterie — vélocité moyenne : hat_pedal** (écart : 4,60 × l'écart typique entre deux styles) : généré 54,2 MIDI, cible 105 MIDI (lmd) ; valeur par source : lmd 105.
   Réglé par : `harmonium/profiles/gmd_jazz_waltz/percussion.toml` → `voices` (7 entrées (kick, pedal, ride, snare, swirl, tap…)) ; `harmonium/profiles/gmd_jazz_waltz/dynamics.toml` → `percussion_velocity` ([[0.0, 0.8], [0.5, 1.0], [1.0, 1.2]]).

Grille utilisateur, plus grands écarts : comping — tierce et septième ensemble (7,70) ; batterie — répétition du couple grosse caisse / caisse claire (retards 1, 2, 4, 8) (5,62) ; comping — tierce présente (5,40) ; batterie — vélocité moyenne : hat_pedal (4,58) ; comping — part d'anticipations (dernière croche) (4,12).

### Métriques : généré et références (grille par défaut)

Cellules : valeur de la source ; `d x` = distance de la distribution ou du vecteur au généré ; « écart » = moyenne des écarts normalisés sur les sources.


**basse**

| métrique | généré | `lmd` | `wjazzd` | écart |
|---|---|---|---|---|
| notes par mesure (moyenne) (notes) | 1,96 | 1,71 | — | 0,15 |
| probabilité d'attaque par pas | vecteur | grille ≠ | — | — |
| mesures couvertes par les motifs x/. de la banque | 0,91 | 0,92 | — | 0,04 |
| répétition du rythme (retards 1, 2, 4, 8) | vecteur | d 0,03 | — | 0,22 |
| répétition rythme + contour (retards 1, 2, 4, 8) | vecteur | d 0,23 | d 0,07 | 0,83 |
| degrés au premier temps | distribution | d 0,19 | d 0,20 | 1,19 |
| degrés aux autres temps | distribution | d 0,23 | d 0,27 | 1,02 |
| degrés hors temps | distribution | d 0,47 | — | 2,12 |
| intervalle à la fondamentale | distribution | d 0,20 | d 0,15 | 0,98 |
| approche de l'accord suivant | distribution | d 0,21 | d 0,34 | 2,06 |
| arrivée sur un changement d'accord | distribution | d 0,25 | d 0,21 | 1,05 |
| intervalles mélodiques | distribution | d 0,27 | d 0,40 | 0,96 |
| registre, médiane (MIDI) | 40,0 | 40,0 | 40,0 | 0,00 |
| registre, étendue p5–p95 (demi-tons) | 11,0 | 22,0 | 20,0 | 1,04 |
| durée médiane (temps) | 1,00 | 1,55 | — | 1,61 |
| durée / temps jusqu'à l'attaque suivante, médiane | 1,00 | 0,97 | — | 0,33 |
| part de notes détachées (< 0,5) | 0,01 | 0,03 | — | 0,25 |
| vélocité moyenne (MIDI) | 76,6 | 91,0 | — | 1,49 |
| vélocité, écart type (MIDI) | 14,8 | 18,1 | — | 0,62 |

**comping**

| métrique | généré | `lmd` | écart |
|---|---|---|---|
| attaques par mesure (moyenne) (attaques) | 1,82 | 3,07 | 0,46 |
| probabilité d'attaque par pas | vecteur | grille ≠ | — |
| mesures couvertes par les motifs x/. de la banque | 0,07 | 0,50 | 1,75 |
| part d'attaques hors temps | 0,24 | 0,34 | 1,09 |
| part d'anticipations (dernière croche) | 0,20 | 0,12 | 4,00 |
| répétition du rythme (retards 1, 2, 4, 8) | vecteur | d 0,27 | 0,89 |
| répétition rythme + classes de hauteur (retards 1, 2, 4, 8) | vecteur | d 0,10 | 1,16 |
| notes par attaque | distribution | d 0,62 | 2,67 |
| étendue d'un voicing, médiane (demi-tons) | 12,0 | 3,00 | 2,19 |
| attaques multi-notes dans les empilements les plus vus de la banque | 0,02 | 0,66 | 2,53 |
| tierce présente | 0,95 | 0,43 | 4,00 |
| septième présente | 0,77 | 0,31 | 4,00 |
| fondamentale présente | 0,43 | 0,53 | 0,77 |
| tierce et septième ensemble | 0,76 | 0,19 | 4,00 |
| tension diatonique présente | 0,50 | 0,13 | 3,94 |
| intervalles à la fondamentale présents | distribution | d 0,83 | 2,43 |
| registre moyen d'un voicing, médiane (MIDI) | 61,2 | 62,0 | 0,12 |
| note la plus grave, médiane (MIDI) | 54,0 | 57,0 | 0,54 |
| note la plus aiguë, médiane (MIDI) | 67,0 | 67,0 | 0,00 |
| durée médiane (temps) | 0,87 | 1,00 | 0,56 |
| durée / écart à l'attaque suivante, médiane | 0,50 | 1,00 | 2,15 |
| part d'attaques détachées (< 0,5) | 0,34 | 0,09 | 1,40 |
| vélocité moyenne (MIDI) | 56,0 | 84,3 | 3,42 |
| vélocité, écart type (MIDI) | 16,4 | 22,6 | 2,61 |
| notes fantômes (< 60 % de la médiane) | 0,00 | 0,00 | 0,02 |

**batterie**

| métrique | généré | `lmd` | écart |
|---|---|---|---|
| coups par mesure : kick (coups) | 0,38 | 0,57 | 0,13 |
| coups par mesure : snare (coups) | 3,06 | 0,64 | 0,92 |
| coups par mesure : sidestick (coups) | 0,00 | 0,90 | 1,53 |
| coups par mesure : hat_closed (coups) | 0,00 | 0,75 | 0,39 |
| coups par mesure : hat_pedal (coups) | 1,57 | 0,43 | 1,24 |
| coups par mesure : hat_open (coups) | 0,00 | 0,02 | 0,06 |
| coups par mesure : ride (coups) | 1,14 | 2,12 | 0,85 |
| coups par mesure : ride_bell (coups) | 0,00 | 0,09 | 0,36 |
| coups par mesure : crash (coups) | 0,00 | 0,08 | 0,52 |
| coups par mesure : tom (coups) | 0,01 | 0,01 | 0,00 |
| probabilité par pas : kick | vecteur | grille ≠ | — |
| probabilité par pas : snare | vecteur | grille ≠ | — |
| probabilité par pas : hat_closed | vecteur | grille ≠ | — |
| probabilité par pas : hat_pedal | vecteur | grille ≠ | — |
| probabilité par pas : hat_open | vecteur | grille ≠ | — |
| probabilité par pas : ride | vecteur | grille ≠ | — |
| rôle qui porte la pulsation | distribution | d 0,18 | 0,49 |
| figure de la pulsation | distribution | d 0,47 | 1,21 |
| mesures couvertes par les motifs de grosse caisse de la banque | 0,87 | 0,94 | 0,29 |
| mesures couvertes par les motifs de caisse claire de la banque | 0,17 | 0,89 | 2,90 |
| mesures couvertes par les couples grosse caisse / caisse claire de la banque | 0,12 | 0,77 | 2,61 |
| répétition du couple grosse caisse / caisse claire (retards 1, 2, 4, 8) | vecteur | d 0,64 | 4,00 |
| vélocité moyenne : kick (MIDI) | 29,5 | 102 | 3,41 |
| vélocité moyenne : snare (MIDI) | 41,9 | 84,6 | 2,31 |
| vélocité moyenne : hat_closed (MIDI) | — | 65,4 | — |
| vélocité moyenne : hat_pedal (MIDI) | 54,2 | 105 | 4,00 |
| vélocité moyenne : ride (MIDI) | 48,8 | 79,5 | 4,00 |
| vélocité moyenne : crash (MIDI) | — | 93,1 | — |

**mise en place, tempo, swing**

| métrique | généré | `lmd` | `wjazzd` | écart |
|---|---|---|---|---|
| tempo, médiane (BPM) | 157 | 108 | 178 | 1,30 |
| graines dans la plage p10–p90 de la référence | 0,62 | 0,80 | 0,80 | 0,45 |
| position de la croche retardée, médiane | 0,69 | 0,67 | — | 0,31 |
| pièces en grille ternaire | 0,81 | 0,50 | 0,57 | 0,84 |

## `funk` — profil `gmd_funk`

Distance moyenne **1,36** (grille par défaut), 1,35 (grille utilisateur). Tempos générés 80–126 BPM, 0 graines sur 16 détectées ternaires. Percussion hors rôles GMD : 0 % des coups.

### Distance par couche et par source

| couche | `gmd` | `guitarset` | `lmd` | `rwc` | couche | grille utilisateur |
|---|---|---|---|---|---|---|
| basse | — | — | 1,76 (19) | 1,54 (18) | **1,65** | 1,62 |
| comping | — | 1,05 (22) | 1,57 (25) | 1,58 (24) | **1,40** | 1,32 |
| batterie | 0,81 (29) | — | 1,96 (29) | 1,90 (26) | **1,56** | 1,61 |
| mise en place, tempo, swing | 0,44 (9) | 1,49 (6) | 0,38 (4) | 1,02 (4) | **0,83** | 0,83 |

Entre parenthèses : nombre de métriques comparées à cette source.

### Les plus grands écarts

1. **comping — tierce et septième ensemble** (écart : 10,3 × l'écart typique entre deux styles) : généré 0,80, cible 0,52 (rwc) ; valeur par source : guitarset 0,04, lmd 0,16, rwc 0,52.
   Réglé par : `harmonium/profiles/gmd_funk/profile.toml` → `accompaniment.chords.voicing` ('guide_tones') ; `harmonium/profiles/gmd_funk/profile.toml` → `accompaniment.chords.color` (table de 5 champs) ; `harmonium/profiles/gmd_funk/profile.toml` → `accompaniment.chords.spread.up_note_count` (2) ; `harmonium/profiles/gmd_funk/profile.toml` → `accompaniment.chords.spread.max_spread_ratio` (0.4).
2. **comping — septième présente** (écart : 9,51 × l'écart typique entre deux styles) : généré 0,90, cible 0,56 (rwc) ; valeur par source : guitarset 0,05, lmd 0,24, rwc 0,56.
   Réglé par : `harmonium/profiles/gmd_funk/profile.toml` → `accompaniment.chords.voicing` ('guide_tones') ; `harmonium/profiles/gmd_funk/profile.toml` → `accompaniment.chords.color` (table de 5 champs) ; `harmonium/profiles/gmd_funk/profile.toml` → `accompaniment.chords.spread.up_note_count` (2) ; `harmonium/profiles/gmd_funk/profile.toml` → `accompaniment.chords.spread.max_spread_ratio` (0.4).
3. **batterie — vélocité moyenne : tom** (écart : 5,85 × l'écart typique entre deux styles) : généré 37,2 MIDI, cible 89,5 MIDI (lmd) ; valeur par source : gmd 104, lmd 89,5.
   Réglé par : `harmonium/profiles/gmd_funk/percussion.toml` → `voices` (9 entrées (kick, hat, open, pedal, ride, sidestick…)) ; `harmonium/profiles/gmd_funk/dynamics.toml` → `percussion_velocity` ([[0.0, 0.6], [0.5, 1.0], [1.0, 1.3]]).
4. **batterie — vélocité moyenne : hat_open** (écart : 5,60 × l'écart typique entre deux styles) : généré 34,4 MIDI, cible 92,2 MIDI (lmd) ; valeur par source : gmd 97,7, lmd 92,2, rwc 98,6.
   Réglé par : `harmonium/profiles/gmd_funk/percussion.toml` → `voices` (9 entrées (kick, hat, open, pedal, ride, sidestick…)) ; `harmonium/profiles/gmd_funk/dynamics.toml` → `percussion_velocity` ([[0.0, 0.6], [0.5, 1.0], [1.0, 1.3]]).
5. **mise en place, tempo, swing — batterie : écart à la grille, écart type** (écart : 5,28 × l'écart typique entre deux styles) : généré 4,84 ms, cible 28,8 ms (gmd) ; valeur par source : gmd 28,8.
   Réglé par : `harmonium/profiles/gmd_funk/profile.toml` → `performance.tracks.PercussionHigh.voices` (11 entrées) ; `harmonium/profiles/gmd_funk/profile.toml` → `performance.tracks.PercussionLow.voices` (1 entrées).

Grille utilisateur, plus grands écarts : comping — tierce et septième ensemble (7,00) ; comping — septième présente (6,14) ; batterie — vélocité moyenne : hat_open (5,66) ; batterie — vélocité moyenne : tom (5,44) ; mise en place, tempo, swing — batterie : écart à la grille, écart type (5,29).

### Métriques : généré et références (grille par défaut)

Cellules : valeur de la source ; `d x` = distance de la distribution ou du vecteur au généré ; « écart » = moyenne des écarts normalisés sur les sources.


**basse**

| métrique | généré | `lmd` | `rwc` | écart |
|---|---|---|---|---|
| notes par mesure (moyenne) (notes) | 5,74 | 6,95 | 7,70 | 0,94 |
| probabilité d'attaque par pas | vecteur | d 0,20 | d 0,25 | 1,51 |
| mesures couvertes par les motifs x/. de la banque | 0,12 | 0,38 | — | 1,05 |
| répétition du rythme (retards 1, 2, 4, 8) | vecteur | d 0,42 | d 0,41 | 2,60 |
| répétition rythme + contour (retards 1, 2, 4, 8) | vecteur | d 0,29 | d 0,44 | 2,05 |
| degrés au premier temps | distribution | d 0,50 | d 0,31 | 2,42 |
| degrés aux autres temps | distribution | d 0,48 | d 0,57 | 2,11 |
| degrés hors temps | distribution | d 0,53 | d 0,45 | 2,24 |
| intervalle à la fondamentale | distribution | d 0,52 | d 0,45 | 2,69 |
| approche de l'accord suivant | distribution | d 0,25 | d 0,56 | 2,94 |
| arrivée sur un changement d'accord | distribution | d 0,57 | d 0,74 | 3,02 |
| intervalles mélodiques | distribution | d 0,52 | d 0,57 | 1,57 |
| registre, médiane (MIDI) | 38,0 | 38,0 | 32,0 | 0,78 |
| registre, étendue p5–p95 (demi-tons) | 20,0 | 40,0 | 12,0 | 1,46 |
| durée médiane (temps) | 0,50 | 0,28 | 0,25 | 0,69 |
| durée / temps jusqu'à l'attaque suivante, médiane | 0,99 | 0,71 | 1,00 | 1,62 |
| part de notes détachées (< 0,5) | 0,09 | 0,35 | 0,18 | 2,28 |
| vélocité moyenne (MIDI) | 85,3 | 95,7 | 96,3 | 1,11 |
| vélocité, écart type (MIDI) | 11,2 | 23,4 | 14,3 | 1,43 |

**comping**

| métrique | généré | `guitarset` | `lmd` | `rwc` | écart |
|---|---|---|---|---|---|
| attaques par mesure (moyenne) (attaques) | 6,25 | 7,81 | 7,32 | 7,55 | 0,48 |
| probabilité d'attaque par pas | vecteur | d 0,12 | d 0,09 | d 0,19 | 0,69 |
| mesures couvertes par les motifs x/. de la banque | 0,00 | 0,15 | 0,41 | — | 0,43 |
| part d'attaques hors temps | 0,65 | 0,68 | 0,64 | 0,69 | 0,27 |
| part d'anticipations (dernière croche) | 0,15 | 0,12 | 0,12 | 0,09 | 3,12 |
| répétition du rythme (retards 1, 2, 4, 8) | vecteur | d 0,14 | d 0,32 | d 0,34 | 0,86 |
| répétition rythme + classes de hauteur (retards 1, 2, 4, 8) | vecteur | d 0,05 | d 0,21 | d 0,46 | 2,36 |
| notes par attaque | distribution | d 0,50 | d 0,62 | d 0,39 | 2,19 |
| étendue d'un voicing, médiane (demi-tons) | 6,00 | 7,00 | 9,00 | 9,00 | 0,57 |
| attaques multi-notes dans les empilements les plus vus de la banque | 0,68 | 0,59 | 0,47 | 1,00 | 1,23 |
| tierce présente | 0,87 | 0,47 | 0,57 | 0,77 | 2,77 |
| septième présente | 0,90 | 0,05 | 0,24 | 0,56 | 4,00 |
| fondamentale présente | 0,17 | 0,58 | 0,63 | 0,63 | 3,41 |
| tierce et septième ensemble | 0,80 | 0,04 | 0,16 | 0,52 | 4,00 |
| tension diatonique présente | 0,32 | 0,30 | 0,11 | 0,45 | 1,30 |
| intervalles à la fondamentale présents | distribution | d 1,07 | d 1,20 | d 0,95 | 3,14 |
| registre moyen d'un voicing, médiane (MIDI) | 67,0 | 61,0 | 59,0 | 62,5 | 1,01 |
| note la plus grave, médiane (MIDI) | 64,0 | 56,0 | 53,0 | 57,0 | 1,56 |
| note la plus aiguë, médiane (MIDI) | 71,0 | 65,0 | 67,0 | 71,0 | 0,50 |
| durée médiane (temps) | 0,25 | 0,32 | 0,23 | 0,25 | 0,13 |
| durée / écart à l'attaque suivante, médiane | 0,97 | 0,94 | 0,67 | 0,50 | 1,15 |
| part d'attaques détachées (< 0,5) | 0,30 | 0,22 | 0,35 | 0,43 | 0,49 |
| vélocité moyenne (MIDI) | 69,2 | — | 87,2 | 84,7 | 2,03 |
| vélocité, écart type (MIDI) | 17,6 | — | 24,9 | 18,9 | 1,79 |
| notes fantômes (< 60 % de la médiane) | 0,09 | — | 0,06 | 0,06 | 1,79 |

**batterie**

| métrique | généré | `gmd` | `lmd` | `rwc` | écart |
|---|---|---|---|---|---|
| coups par mesure : kick (coups) | 2,79 | 4,12 | 2,63 | 2,16 | 0,47 |
| coups par mesure : snare (coups) | 7,03 | 6,72 | 2,58 | 2,04 | 1,23 |
| coups par mesure : sidestick (coups) | 0,00 | 0,22 | 0,54 | 0,01 | 0,44 |
| coups par mesure : hat_closed (coups) | 6,54 | 6,15 | 5,60 | 7,08 | 0,32 |
| coups par mesure : hat_pedal (coups) | 0,96 | 2,03 | 1,57 | 0,43 | 0,80 |
| coups par mesure : hat_open (coups) | 0,20 | 0,96 | 1,10 | 0,83 | 2,28 |
| coups par mesure : ride (coups) | 0,68 | 1,19 | 0,66 | 0,00 | 0,35 |
| coups par mesure : ride_bell (coups) | 0,00 | 0,13 | 0,09 | 0,00 | 0,30 |
| coups par mesure : crash (coups) | 0,00 | 0,16 | 0,74 | 0,22 | 2,15 |
| coups par mesure : tom (coups) | 0,15 | 0,34 | 0,42 | 0,07 | 0,49 |
| probabilité par pas : kick | vecteur | d 0,10 | d 0,19 | d 0,15 | 0,81 |
| probabilité par pas : snare | vecteur | d 0,10 | d 0,31 | d 0,31 | 1,09 |
| probabilité par pas : hat_closed | vecteur | d 0,10 | d 0,13 | d 0,12 | 0,62 |
| probabilité par pas : hat_pedal | vecteur | d 0,07 | d 0,09 | d 0,04 | 0,50 |
| probabilité par pas : hat_open | vecteur | d 0,05 | d 0,06 | d 0,05 | 1,96 |
| probabilité par pas : ride | vecteur | d 0,03 | d 0,01 | d 0,04 | 0,31 |
| rôle qui porte la pulsation | distribution | d 0,09 | d 0,10 | d 0,10 | 0,25 |
| figure de la pulsation | distribution | d 0,24 | d 0,25 | d 0,28 | 0,66 |
| mesures couvertes par les motifs de grosse caisse de la banque | 0,24 | 0,37 | 0,79 | 0,35 | 1,23 |
| mesures couvertes par les motifs de caisse claire de la banque | 0,22 | 0,37 | 0,75 | 0,37 | 1,51 |
| mesures couvertes par les couples grosse caisse / caisse claire de la banque | 0,11 | 0,24 | 0,49 | — | 1,24 |
| répétition du couple grosse caisse / caisse claire (retards 1, 2, 4, 8) | vecteur | d 0,03 | d 0,37 | d 0,49 | 2,49 |
| vélocité moyenne : kick (MIDI) | 84,5 | 58,9 | 112 | 97,4 | 1,05 |
| vélocité moyenne : snare (MIDI) | 64,9 | 66,7 | 96,8 | 97,6 | 1,20 |
| vélocité moyenne : hat_closed (MIDI) | 70,3 | 62,7 | 83,6 | 87,2 | 1,21 |
| vélocité moyenne : hat_pedal (MIDI) | 67,6 | 54,1 | 93,2 | 89,8 | 1,86 |
| vélocité moyenne : hat_open (MIDI) | 34,4 | 97,7 | 92,2 | 98,6 | 4,00 |
| vélocité moyenne : ride (MIDI) | 75,2 | 73,9 | 78,7 | — | 0,32 |
| vélocité moyenne : crash (MIDI) | — | 67,5 | 91,6 | 99,6 | — |
| vélocité moyenne : tom (MIDI) | 37,2 | 104 | 89,5 | — | 4,00 |

**mise en place, tempo, swing**

| métrique | généré | `gmd` | `guitarset` | `lmd` | `rwc` | écart |
|---|---|---|---|---|---|---|
| tempo, médiane (BPM) | 101 | 100 | 110 | 118 | 120 | 0,43 |
| graines dans la plage p10–p90 de la référence | 0,88 | 0,80 | 0,80 | 0,80 | 0,80 | 1,29 |
| position de la croche retardée, médiane | 0,49 | 0,51 | 0,54 | 0,50 | 0,50 | 0,35 |
| pièces en grille ternaire | 0,00 | 0,02 | 0,00 | 0,01 | 0,00 | 0,02 |
| comping : écart à la grille, écart type (ms) | 2,32 | — | 24,9 | — | — | 3,86 |
| comping : écart à la grille, médiane (ms) | -5,43 | — | 10,3 | — | — | 3,02 |
| batterie : écart à la grille, écart type (ms) | 4,84 | 28,8 | — | — | — | 4,00 |
| batterie : écart à la grille, médiane (ms) | -5,90 | -7,89 | — | — | — | 0,38 |
| kick : écart médian à la grille (ms) | -7,50 | -7,80 | — | — | — | 0,07 |
| snare : écart médian à la grille (ms) | -2,80 | -4,60 | — | — | — | 0,28 |
| hat_closed : écart médian à la grille (ms) | -5,80 | -6,30 | — | — | — | 0,07 |

## `bossa` — profil `gmd_latin_brazilian_bossa`

Distance moyenne **1,34** (grille par défaut), 1,31 (grille utilisateur). Tempos générés 104–176 BPM, 0 graines sur 16 détectées ternaires. Percussion hors rôles GMD : 0 % des coups.

### Distance par couche et par source

| couche | `guitarset` | `lmd` | `rwc` | couche | grille utilisateur |
|---|---|---|---|---|---|
| basse | — | 1,12 (19) | 1,04 (19) | **1,08** | 1,00 |
| comping | 1,10 (22) | 1,35 (25) | 1,16 (25) | **1,20** | 1,17 |
| batterie | — | 1,83 (28) | — | **1,83** | 1,84 |
| mise en place, tempo, swing | 1,59 (6) | 0,88 (7) | — | **1,24** | 1,25 |

Entre parenthèses : nombre de métriques comparées à cette source.

### Les plus grands écarts

1. **comping — tierce et septième ensemble** (écart : 9,20 × l'écart typique entre deux styles) : généré 0,72, cible 0,34 (rwc) ; valeur par source : guitarset 0,04, lmd 0,26, rwc 0,34.
   Réglé par : `harmonium/profiles/gmd_latin_brazilian_bossa/profile.toml` → `accompaniment.chords.voicing` ('guide_tones') ; `harmonium/profiles/gmd_latin_brazilian_bossa/profile.toml` → `accompaniment.chords.color` (table de 5 champs) ; `harmonium/profiles/gmd_latin_brazilian_bossa/profile.toml` → `accompaniment.chords.spread.up_note_count` (2) ; `harmonium/profiles/gmd_latin_brazilian_bossa/profile.toml` → `accompaniment.chords.spread.max_spread_ratio` (0.4).
2. **comping — septième présente** (écart : 7,84 × l'écart typique entre deux styles) : généré 0,79, cible 0,45 (rwc) ; valeur par source : guitarset 0,05, lmd 0,34, rwc 0,45.
   Réglé par : `harmonium/profiles/gmd_latin_brazilian_bossa/profile.toml` → `accompaniment.chords.voicing` ('guide_tones') ; `harmonium/profiles/gmd_latin_brazilian_bossa/profile.toml` → `accompaniment.chords.color` (table de 5 champs) ; `harmonium/profiles/gmd_latin_brazilian_bossa/profile.toml` → `accompaniment.chords.spread.up_note_count` (2) ; `harmonium/profiles/gmd_latin_brazilian_bossa/profile.toml` → `accompaniment.chords.spread.max_spread_ratio` (0.4).
3. **basse — approche de l'accord suivant** (écart : 6,74 × l'écart typique entre deux styles) : écart moyen 0,90 vs lmd ; plus grands écarts : classe same_root : généré 1,00 pour cible 0,10; classe fifth : généré 0,00 pour cible 0,28; classe other : généré 0,00 pour cible 0,22.
   Réglé par : `harmonium/profiles/gmd_latin_brazilian_bossa/profile.toml` → `accompaniment.bass.passing.none_weight` (599) ; `harmonium/profiles/gmd_latin_brazilian_bossa/profile.toml` → `accompaniment.bass.passing.rules` (2 entrées) ; `harmonium/profiles/gmd_latin_brazilian_bossa/profile.toml` → `accompaniment.bass.templates` (3 entrées).
4. **batterie — répétition du couple grosse caisse / caisse claire (retards 1, 2, 4, 8)** (écart : 6,18 × l'écart typique entre deux styles) : écart moyen 0,70 vs lmd ; plus grands écarts : retard 2 : généré 0,03 pour cible 0,81; retard 4 : généré 0,03 pour cible 0,79; retard 8 : généré 0,02 pour cible 0,75.
   Réglé par : `harmonium/profiles/gmd_latin_brazilian_bossa/percussion.toml` → `patterns` (9 entrées) ; `harmonium/profiles/gmd_latin_brazilian_bossa/percussion.toml` → `phrases` (30 entrées) ; `harmonium/profiles/gmd_latin_brazilian_bossa/percussion.toml` → `voices` (8 entrées (kick, sidestick, snare, hat, pedal, ride…)) ; `harmonium/profiles/gmd_latin_brazilian_bossa/dynamics.toml` → `percussion_intensity` ([[0.0, -1.0], [0.5, 0.0], [1.0, 1.0]]) ; `harmonium/profiles/gmd_latin_brazilian_bossa/dynamics.toml` → `density_percussion` ([[0.0, 0.0], [1.0, 0.0]]) ; `harmonium/profiles/gmd_latin_brazilian_bossa/session.toml` → `variants[group=kit]` (4 entrées (standard, room, jazz, balais)).
5. **mise en place, tempo, swing — comping : écart à la grille, médiane** (écart : 3,63 × l'écart typique entre deux styles) : généré -11,0 ms, cible 7,87 ms (guitarset) ; valeur par source : guitarset 7,87.
   Réglé par : `harmonium/profiles/gmd_latin_brazilian_bossa/profile.toml` → `performance.tracks.Chords.offsets` (16 valeurs) ; `harmonium/profiles/gmd_latin_brazilian_bossa/profile.toml` → `performance.tracks.Chords.jitter` (0.02).

Grille utilisateur, plus grands écarts : batterie — répétition du couple grosse caisse / caisse claire (retards 1, 2, 4, 8) (6,22) ; basse — approche de l'accord suivant (6,19) ; comping — tierce et septième ensemble (5,95) ; comping — septième présente (5,17) ; mise en place, tempo, swing — comping : écart à la grille, médiane (3,68).

### Métriques : généré et références (grille par défaut)

Cellules : valeur de la source ; `d x` = distance de la distribution ou du vecteur au généré ; « écart » = moyenne des écarts normalisés sur les sources.


**basse**

| métrique | généré | `lmd` | `rwc` | écart |
|---|---|---|---|---|
| notes par mesure (moyenne) (notes) | 4,51 | 3,30 | 3,95 | 0,52 |
| probabilité d'attaque par pas | vecteur | d 0,08 | d 0,06 | 0,47 |
| mesures couvertes par les motifs x/. de la banque | 0,26 | 0,70 | 0,77 | 1,44 |
| répétition du rythme (retards 1, 2, 4, 8) | vecteur | d 0,29 | d 0,27 | 1,77 |
| répétition rythme + contour (retards 1, 2, 4, 8) | vecteur | d 0,22 | d 0,15 | 1,04 |
| degrés au premier temps | distribution | d 0,28 | d 0,22 | 1,52 |
| degrés aux autres temps | distribution | d 0,32 | d 0,18 | 0,99 |
| degrés hors temps | distribution | d 0,67 | d 0,47 | 2,58 |
| intervalle à la fondamentale | distribution | d 0,26 | d 0,21 | 1,31 |
| approche de l'accord suivant | distribution | d 0,90 | d 0,93 | 4,00 |
| arrivée sur un changement d'accord | distribution | d 0,32 | d 0,27 | 1,36 |
| intervalles mélodiques | distribution | d 0,17 | d 0,19 | 0,52 |
| registre, médiane (MIDI) | 40,0 | 41,0 | 36,0 | 0,65 |
| registre, étendue p5–p95 (demi-tons) | 11,0 | 20,0 | 18,0 | 0,83 |
| durée médiane (temps) | 0,50 | 1,00 | 0,50 | 0,73 |
| durée / temps jusqu'à l'attaque suivante, médiane | 1,00 | 0,95 | 0,83 | 1,23 |
| part de notes détachées (< 0,5) | 0,00 | 0,10 | 0,13 | 1,44 |
| vélocité moyenne (MIDI) | 83,4 | 88,2 | 93,0 | 0,75 |
| vélocité, écart type (MIDI) | 11,1 | 15,1 | 13,4 | 0,58 |

**comping**

| métrique | généré | `guitarset` | `lmd` | `rwc` | écart |
|---|---|---|---|---|---|
| attaques par mesure (moyenne) (attaques) | 3,50 | 6,02 | 7,84 | 6,12 | 1,17 |
| probabilité d'attaque par pas | vecteur | d 0,17 | d 0,29 | d 0,18 | 1,07 |
| mesures couvertes par les motifs x/. de la banque | 0,07 | 0,37 | 0,55 | 0,67 | 1,68 |
| part d'attaques hors temps | 0,48 | 0,55 | 0,63 | 0,47 | 0,82 |
| part d'anticipations (dernière croche) | 0,16 | 0,12 | 0,17 | 0,13 | 2,25 |
| répétition du rythme (retards 1, 2, 4, 8) | vecteur | d 0,12 | d 0,15 | d 0,18 | 0,49 |
| répétition rythme + classes de hauteur (retards 1, 2, 4, 8) | vecteur | d 0,01 | d 0,02 | d 0,17 | 0,81 |
| notes par attaque | distribution | d 0,52 | d 0,52 | d 0,34 | 1,99 |
| étendue d'un voicing, médiane (demi-tons) | 7,00 | 5,00 | 18,0 | 6,00 | 1,14 |
| attaques multi-notes dans les empilements les plus vus de la banque | 0,50 | 0,63 | 0,24 | 0,78 | 1,00 |
| tierce présente | 0,85 | 0,45 | 0,62 | 0,46 | 3,48 |
| septième présente | 0,79 | 0,05 | 0,34 | 0,45 | 4,00 |
| fondamentale présente | 0,25 | 0,59 | 0,58 | 0,49 | 2,31 |
| tierce et septième ensemble | 0,72 | 0,04 | 0,26 | 0,34 | 4,00 |
| tension diatonique présente | 0,34 | 0,31 | 0,10 | 0,16 | 1,57 |
| intervalles à la fondamentale présents | distribution | d 0,81 | d 0,80 | d 0,68 | 2,22 |
| registre moyen d'un voicing, médiane (MIDI) | 60,5 | 56,3 | 56,0 | 59,0 | 0,56 |
| note la plus grave, médiane (MIDI) | 56,0 | 52,0 | 42,0 | 54,0 | 1,20 |
| note la plus aiguë, médiane (MIDI) | 65,0 | 60,0 | 67,0 | 65,0 | 0,35 |
| durée médiane (temps) | 0,75 | 0,61 | 0,23 | 0,44 | 1,40 |
| durée / écart à l'attaque suivante, médiane | 0,67 | 1,01 | 0,77 | 0,50 | 0,87 |
| part d'attaques détachées (< 0,5) | 0,20 | 0,13 | 0,26 | 0,39 | 0,60 |
| vélocité moyenne (MIDI) | 68,7 | — | 71,7 | 76,1 | 0,63 |
| vélocité, écart type (MIDI) | 15,4 | — | 21,3 | 16,8 | 1,54 |
| notes fantômes (< 60 % de la médiane) | 0,03 | — | 0,06 | 0,02 | 1,12 |

**batterie**

| métrique | généré | `lmd` | écart |
|---|---|---|---|
| coups par mesure : kick (coups) | 4,40 | 1,56 | 1,90 |
| coups par mesure : snare (coups) | 0,33 | 1,40 | 0,41 |
| coups par mesure : sidestick (coups) | 1,30 | 2,16 | 1,46 |
| coups par mesure : hat_closed (coups) | 2,58 | 2,89 | 0,16 |
| coups par mesure : hat_pedal (coups) | 2,07 | 0,37 | 1,84 |
| coups par mesure : hat_open (coups) | 0,00 | 0,26 | 0,78 |
| coups par mesure : ride (coups) | 4,52 | 1,53 | 2,58 |
| coups par mesure : ride_bell (coups) | 0,00 | 0,00 | 0,00 |
| coups par mesure : crash (coups) | 0,00 | 0,09 | 0,58 |
| coups par mesure : tom (coups) | 0,25 | 0,20 | 0,14 |
| probabilité par pas : kick | vecteur | d 0,20 | 1,09 |
| probabilité par pas : snare | vecteur | d 0,11 | 0,48 |
| probabilité par pas : hat_closed | vecteur | d 0,04 | 0,21 |
| probabilité par pas : hat_pedal | vecteur | d 0,13 | 0,94 |
| probabilité par pas : hat_open | vecteur | d 0,02 | 0,67 |
| probabilité par pas : ride | vecteur | d 0,18 | 1,91 |
| rôle qui porte la pulsation | distribution | d 0,39 | 1,04 |
| figure de la pulsation | distribution | d 0,41 | 1,05 |
| mesures couvertes par les motifs de grosse caisse de la banque | 0,07 | 0,78 | 2,85 |
| mesures couvertes par les motifs de caisse claire de la banque | 0,24 | 0,45 | 0,87 |
| mesures couvertes par les couples grosse caisse / caisse claire de la banque | 0,02 | 0,13 | 0,44 |
| répétition du couple grosse caisse / caisse claire (retards 1, 2, 4, 8) | vecteur | d 0,70 | 4,00 |
| vélocité moyenne : kick (MIDI) | 46,4 | 90,3 | 2,08 |
| vélocité moyenne : snare (MIDI) | 40,9 | 72,7 | 1,72 |
| vélocité moyenne : hat_closed (MIDI) | 72,0 | 75,7 | 0,36 |
| vélocité moyenne : hat_pedal (MIDI) | 72,9 | 67,1 | 0,53 |
| vélocité moyenne : hat_open (MIDI) | — | 56,4 | — |
| vélocité moyenne : ride (MIDI) | 90,9 | 67,9 | 3,10 |
| vélocité moyenne : crash (MIDI) | — | 71,9 | — |
| vélocité moyenne : tom (MIDI) | 60,3 | 60,6 | 0,03 |

**mise en place, tempo, swing**

| métrique | généré | `guitarset` | `lmd` | écart |
|---|---|---|---|---|
| tempo, médiane (BPM) | 128 | 139 | 135 | 0,32 |
| graines dans la plage p10–p90 de la référence | 0,50 | 0,80 | 0,80 | 0,75 |
| position de la croche retardée, médiane | 0,49 | 0,54 | 0,50 | 0,46 |
| pièces en grille ternaire | 0,00 | 0,11 | 0,00 | 0,17 |
| comping : écart à la grille, écart type (ms) | 4,89 | 23,9 | — | 3,24 |
| comping : écart à la grille, médiane (ms) | -11,0 | 7,87 | — | 3,63 |
| basse − grosse caisse, médiane (ms) | 0,00 | — | 0,00 | — |
| basse − grosse caisse, écart type (ms) | 1,38 | — | 14,5 | 2,56 |
| comping − caisse claire, médiane (ms) | -3,70 | — | 0,00 | 0,99 |
| comping − caisse claire, écart type (ms) | 4,80 | — | 18,3 | 3,28 |

## `swing` — profil `wjazzd_swing`

Distance moyenne **1,33** (grille par défaut), 1,26 (grille utilisateur). Tempos générés 106–259 BPM, 10 graines sur 16 détectées ternaires. Percussion hors rôles GMD : 0 % des coups.

### Distance par couche et par source

| couche | `filobass` | `gmd` | `jtd` | `lmd` | `rwc` | `wjazzd` | couche | grille utilisateur |
|---|---|---|---|---|---|---|---|---|
| basse | 0,76 (17) | — | — | 1,64 (19) | 0,66 (19) | 0,55 (9) | **0,90** | 0,95 |
| comping | — | — | 1,80 (19) | 1,86 (25) | 1,57 (25) | — | **1,74** | 1,66 |
| batterie | — | 1,92 (21) | — | 1,12 (27) | 1,48 (27) | — | **1,51** | 1,33 |
| mise en place, tempo, swing | 1,36 (4) | 1,43 (8) | 1,12 (6) | 1,38 (9) | 0,79 (4) | 0,97 (3) | **1,18** | 1,10 |

Entre parenthèses : nombre de métriques comparées à cette source.

### Les plus grands écarts

1. **comping — part d'anticipations (dernière croche)** (écart : 8,28 × l'écart typique entre deux styles) : généré 0,21, cible 0,12 (rwc) ; valeur par source : jtd 0,11, lmd 0,09, rwc 0,12.
   Réglé par : `harmonium/profiles/wjazzd_swing/profile.toml` → `accompaniment.chords.comping` (15 entrées) ; `harmonium/profiles/wjazzd_swing/profile.toml` → `accompaniment.chords.patterns` (1 entrées) ; `harmonium/profiles/wjazzd_swing/profile.toml` → `accompaniment.chords.phrases` (24 entrées) ; `harmonium/profiles/wjazzd_swing/profile.toml` → `accompaniment.chords.default_pattern` (0).
2. **comping — tierce et septième ensemble** (écart : 7,24 × l'écart typique entre deux styles) : généré 0,59, cible 0,24 (rwc) ; valeur par source : lmd 0,15, rwc 0,24.
   Réglé par : `harmonium/profiles/wjazzd_swing/profile.toml` → `accompaniment.chords.voicing` ('rootless') ; `harmonium/profiles/wjazzd_swing/profile.toml` → `accompaniment.chords.color` (table de 5 champs).
3. **comping — notes fantômes (< 60 % de la médiane)** (écart : 5,85 × l'écart typique entre deux styles) : généré 0,15, cible 0,06 (lmd) ; valeur par source : jtd 0,03, lmd 0,06, rwc 0,04.
   Réglé par : `harmonium/profiles/wjazzd_swing/profile.toml` → `accompaniment.chords.comping` (15 entrées).
4. **comping — septième présente** (écart : 5,65 × l'écart typique entre deux styles) : généré 0,65, cible 0,34 (rwc) ; valeur par source : lmd 0,23, rwc 0,34.
   Réglé par : `harmonium/profiles/wjazzd_swing/profile.toml` → `accompaniment.chords.voicing` ('rootless') ; `harmonium/profiles/wjazzd_swing/profile.toml` → `accompaniment.chords.color` (table de 5 champs).
5. **batterie — vélocité moyenne : tom** (écart : 4,45 × l'écart typique entre deux styles) : généré 36,0 MIDI, cible 78,0 MIDI (lmd) ; valeur par source : gmd 86,6, lmd 78,0, rwc 79,7.
   Réglé par : `harmonium/profiles/wjazzd_swing/percussion.toml` → `voices` (7 entrées (kick, pedal, ride, snare, tom, swirl…)) ; `harmonium/profiles/wjazzd_swing/dynamics.toml` → `percussion_velocity` ([[0.0, 0.7], [0.5, 1.0], [1.0, 1.3]]).

Grille utilisateur, plus grands écarts : comping — part d'anticipations (dernière croche) (10,3) ; comping — tierce et septième ensemble (6,31) ; comping — notes fantômes (< 60 % de la médiane) (5,68) ; comping — septième présente (4,50) ; batterie — vélocité moyenne : tom (4,26).

### Métriques : généré et références (grille par défaut)

Cellules : valeur de la source ; `d x` = distance de la distribution ou du vecteur au généré ; « écart » = moyenne des écarts normalisés sur les sources.


**basse**

| métrique | généré | `filobass` | `lmd` | `rwc` | `wjazzd` | écart |
|---|---|---|---|---|---|---|
| notes par mesure (moyenne) (notes) | 3,78 | 4,30 | 7,98 | 3,69 | — | 0,95 |
| probabilité d'attaque par pas | vecteur | d 0,06 | d 0,33 | d 0,04 | — | 0,96 |
| mesures couvertes par les motifs x/. de la banque | 0,50 | 0,88 | 0,57 | 0,79 | — | 1,05 |
| répétition du rythme (retards 1, 2, 4, 8) | vecteur | d 0,01 | d 0,09 | d 0,04 | — | 0,31 |
| répétition rythme + contour (retards 1, 2, 4, 8) | vecteur | d 0,02 | d 0,05 | d 0,03 | d 0,02 | 0,16 |
| degrés au premier temps | distribution | d 0,19 | d 0,27 | d 0,25 | d 0,38 | 1,65 |
| degrés aux autres temps | distribution | d 0,13 | d 0,26 | d 0,14 | d 0,18 | 0,70 |
| degrés hors temps | distribution | d 0,16 | d 0,33 | d 0,17 | — | 0,99 |
| intervalle à la fondamentale | distribution | d 0,11 | d 0,21 | d 0,16 | d 0,22 | 0,98 |
| approche de l'accord suivant | distribution | d 0,24 | d 0,12 | d 0,12 | d 0,13 | 1,13 |
| arrivée sur un changement d'accord | distribution | d 0,24 | d 0,38 | d 0,31 | d 0,35 | 1,47 |
| intervalles mélodiques | distribution | d 0,18 | d 0,44 | d 0,15 | d 0,10 | 0,63 |
| registre, médiane (MIDI) | 41,0 | 53,0 | 44,0 | 41,0 | 42,0 | 1,03 |
| registre, étendue p5–p95 (demi-tons) | 11,0 | 21,0 | 45,0 | 17,0 | 15,0 | 1,41 |
| durée médiane (temps) | 1,00 | 1,00 | 0,29 | 0,92 | — | 0,77 |
| durée / temps jusqu'à l'attaque suivante, médiane | 1,00 | 1,00 | 0,91 | 0,92 | — | 0,63 |
| part de notes détachées (< 0,5) | 0,00 | 0,00 | 0,30 | 0,07 | — | 1,56 |
| vélocité moyenne (MIDI) | 73,7 | — | 83,3 | 96,2 | — | 1,66 |
| vélocité, écart type (MIDI) | 17,2 | — | 30,0 | 13,3 | — | 1,57 |

**comping**

| métrique | généré | `jtd` | `lmd` | `rwc` | écart |
|---|---|---|---|---|---|
| attaques par mesure (moyenne) (attaques) | 1,77 | 10,3 | 8,27 | 4,68 | 2,20 |
| probabilité d'attaque par pas | vecteur | d 0,71 | d 0,54 | d 0,23 | 2,52 |
| mesures couvertes par les motifs x/. de la banque | 0,00 | 0,13 | 0,47 | 0,37 | 0,62 |
| part d'attaques hors temps | 0,57 | 0,62 | 0,49 | 0,47 | 0,83 |
| part d'anticipations (dernière croche) | 0,21 | 0,11 | 0,09 | 0,12 | 4,00 |
| répétition du rythme (retards 1, 2, 4, 8) | vecteur | d 0,21 | d 0,11 | d 0,11 | 0,46 |
| répétition rythme + classes de hauteur (retards 1, 2, 4, 8) | vecteur | d 0,02 | d 0,02 | d 0,01 | 0,23 |
| notes par attaque | distribution | d 0,67 | d 0,57 | d 0,57 | 2,62 |
| étendue d'un voicing, médiane (demi-tons) | 12,0 | 0,00 | 7,00 | 7,00 | 1,79 |
| attaques multi-notes dans les empilements les plus vus de la banque | 0,21 | 0,47 | 0,39 | 0,36 | 0,94 |
| tierce présente | 0,80 | — | 0,58 | 0,50 | 2,75 |
| septième présente | 0,65 | — | 0,23 | 0,34 | 4,00 |
| fondamentale présente | 0,27 | — | 0,72 | 0,51 | 2,66 |
| tierce et septième ensemble | 0,59 | — | 0,15 | 0,24 | 4,00 |
| tension diatonique présente | 0,55 | — | 0,16 | 0,19 | 3,90 |
| intervalles à la fondamentale présents | distribution | — | d 1,06 | d 0,88 | 2,84 |
| registre moyen d'un voicing, médiane (MIDI) | 61,5 | 66,5 | 57,0 | 61,8 | 0,53 |
| note la plus grave, médiane (MIDI) | 55,0 | 64,0 | 51,0 | 57,0 | 0,90 |
| note la plus aiguë, médiane (MIDI) | 67,0 | 70,0 | 64,0 | 67,0 | 0,30 |
| durée médiane (temps) | 1,00 | 0,42 | 0,36 | 0,50 | 2,48 |
| durée / écart à l'attaque suivante, médiane | 0,50 | 1,40 | 0,93 | 0,88 | 2,45 |
| part d'attaques détachées (< 0,5) | 0,43 | 0,13 | 0,23 | 0,27 | 1,26 |
| vélocité moyenne (MIDI) | 56,3 | 69,5 | 78,9 | 86,5 | 2,67 |
| vélocité, écart type (MIDI) | 16,2 | 14,9 | 23,7 | 20,9 | 1,88 |
| notes fantômes (< 60 % de la médiane) | 0,15 | 0,03 | 0,06 | 0,04 | 4,00 |

**batterie**

| métrique | généré | `gmd` | `lmd` | `rwc` | écart |
|---|---|---|---|---|---|
| coups par mesure : kick (coups) | 0,20 | 2,25 | 0,44 | 0,71 | 0,62 |
| coups par mesure : snare (coups) | 2,89 | 3,17 | 1,31 | 2,14 | 0,33 |
| coups par mesure : sidestick (coups) | 0,00 | 0,03 | 0,73 | 0,01 | 0,44 |
| coups par mesure : hat_closed (coups) | 0,00 | 0,35 | 4,47 | 0,78 | 0,97 |
| coups par mesure : hat_pedal (coups) | 0,52 | 2,16 | 0,23 | 1,10 | 0,91 |
| coups par mesure : hat_open (coups) | 0,00 | 0,34 | 0,46 | 0,34 | 1,13 |
| coups par mesure : ride (coups) | 3,25 | 3,14 | 3,15 | 3,22 | 0,07 |
| coups par mesure : ride_bell (coups) | 0,00 | 0,09 | 0,00 | 0,04 | 0,17 |
| coups par mesure : crash (coups) | 0,00 | 0,18 | 0,12 | 0,22 | 1,12 |
| coups par mesure : tom (coups) | 0,47 | 2,08 | 0,18 | 0,08 | 1,95 |
| probabilité par pas : kick | vecteur | grille ≠ | d 0,05 | d 0,07 | 0,32 |
| probabilité par pas : snare | vecteur | grille ≠ | d 0,10 | d 0,08 | 0,43 |
| probabilité par pas : hat_closed | vecteur | grille ≠ | d 0,37 | d 0,07 | 1,20 |
| probabilité par pas : hat_pedal | vecteur | grille ≠ | d 0,02 | d 0,05 | 0,25 |
| probabilité par pas : hat_open | vecteur | grille ≠ | d 0,04 | d 0,03 | 1,28 |
| probabilité par pas : ride | vecteur | grille ≠ | d 0,15 | d 0,12 | 1,45 |
| rôle qui porte la pulsation | distribution | d 0,22 | d 0,43 | d 0,25 | 0,80 |
| figure de la pulsation | distribution | d 0,31 | d 0,28 | d 0,34 | 0,79 |
| mesures couvertes par les motifs de grosse caisse de la banque | 0,91 | 0,51 | 0,98 | 0,89 | 1,13 |
| mesures couvertes par les motifs de caisse claire de la banque | 0,47 | 0,35 | 0,79 | 0,62 | 0,88 |
| mesures couvertes par les couples grosse caisse / caisse claire de la banque | 0,47 | 0,13 | 0,72 | 0,45 | 0,96 |
| répétition du couple grosse caisse / caisse claire (retards 1, 2, 4, 8) | vecteur | d 0,55 | d 0,05 | d 0,37 | 2,54 |
| vélocité moyenne : kick (MIDI) | 29,0 | 82,1 | 84,9 | 59,7 | 2,20 |
| vélocité moyenne : snare (MIDI) | 44,1 | 72,9 | 74,6 | 52,0 | 1,21 |
| vélocité moyenne : hat_closed (MIDI) | — | 91,9 | 99,2 | 59,6 | — |
| vélocité moyenne : hat_pedal (MIDI) | 66,1 | 64,4 | 50,3 | 85,7 | 1,12 |
| vélocité moyenne : hat_open (MIDI) | — | 99,6 | 47,2 | 70,2 | — |
| vélocité moyenne : ride (MIDI) | 71,9 | 69,9 | 62,3 | 73,3 | 0,58 |
| vélocité moyenne : crash (MIDI) | — | 99,9 | 85,8 | 65,9 | — |
| vélocité moyenne : tom (MIDI) | 36,0 | 86,6 | 78,0 | 79,7 | 4,00 |

**mise en place, tempo, swing**

| métrique | généré | `filobass` | `gmd` | `jtd` | `lmd` | `rwc` | `wjazzd` | écart |
|---|---|---|---|---|---|---|---|---|
| tempo, médiane (BPM) | 154 | 172 | 200 | 195 | 122 | 194 | 176 | 1,24 |
| graines dans la plage p10–p90 de la référence | 0,62 | 0,80 | 0,80 | 0,80 | 0,80 | 0,80 | 0,80 | 0,88 |
| position de la croche retardée, médiane | 0,69 | 0,50 | 0,61 | 0,64 | 0,67 | 0,67 | — | 1,11 |
| pièces en grille ternaire | 0,62 | 1,00 | 0,44 | 0,89 | 1,00 | 0,85 | 1,00 | 0,91 |
| comping : écart à la grille, écart type (ms) | 12,6 | — | — | 28,9 | 35,7 | — | — | 3,37 |
| comping : écart à la grille, médiane (ms) | 0,00 | — | — | -0,83 | -5,30 | — | — | 0,59 |
| batterie : écart à la grille, écart type (ms) | 11,3 | — | 29,3 | — | — | — | — | 3,96 |
| batterie : écart à la grille, médiane (ms) | 0,00 | — | -8,78 | — | — | — | — | 1,68 |
| kick : écart médian à la grille (ms) | -6,20 | — | -9,90 | — | — | — | — | 0,92 |
| snare : écart médian à la grille (ms) | 0,00 | — | -7,10 | — | — | — | — | 1,11 |
| hat_closed : écart médian à la grille (ms) | — | — | 2,90 | — | — | — | — | — |
| basse − grosse caisse, médiane (ms) | -2,36 | — | — | — | 0,00 | — | — | — |
| basse − grosse caisse, écart type (ms) | 5,65 | — | — | — | 4,41 | — | — | 0,24 |
| comping − caisse claire, médiane (ms) | -1,10 | — | — | — | -6,12 | — | — | 1,35 |
| comping − caisse claire, écart type (ms) | 5,85 | — | — | — | 13,0 | — | — | 1,75 |

## `soul` — profil `gmd_soul`

Distance moyenne **1,22** (grille par défaut), 1,21 (grille utilisateur). Tempos générés 80–105 BPM, 0 graines sur 16 détectées ternaires. Percussion hors rôles GMD : 0 % des coups.

### Distance par couche et par source

| couche | `gmd` | `lmd` | couche | grille utilisateur |
|---|---|---|---|---|
| basse | — | 1,53 (19) | **1,53** | 1,61 |
| comping | — | 1,55 (25) | **1,55** | 1,58 |
| batterie | 1,32 (28) | 1,24 (28) | **1,28** | 1,19 |
| mise en place, tempo, swing | 0,56 (9) | 0,44 (4) | **0,50** | 0,46 |

Entre parenthèses : nombre de métriques comparées à cette source.

### Les plus grands écarts

1. **comping — tierce et septième ensemble** (écart : 13,9 × l'écart typique entre deux styles) : généré 0,91, cible 0,14 (lmd) ; valeur par source : lmd 0,14.
   Réglé par : `harmonium/profiles/gmd_soul/profile.toml` → `accompaniment.chords.voicing` ('drop2') ; `harmonium/profiles/gmd_soul/profile.toml` → `accompaniment.chords.color` (table de 5 champs).
2. **comping — septième présente** (écart : 11,2 × l'écart typique entre deux styles) : généré 0,94, cible 0,22 (lmd) ; valeur par source : lmd 0,22.
   Réglé par : `harmonium/profiles/gmd_soul/profile.toml` → `accompaniment.chords.voicing` ('drop2') ; `harmonium/profiles/gmd_soul/profile.toml` → `accompaniment.chords.color` (table de 5 champs).
3. **comping — vélocité, écart type** (écart : 4,57 × l'écart typique entre deux styles) : généré 13,3 MIDI, cible 24,2 MIDI (lmd) ; valeur par source : lmd 24,2.
   Réglé par : `harmonium/profiles/gmd_soul/profile.toml` → `accompaniment.chords.comping` (8 entrées) ; `harmonium/profiles/gmd_soul/profile.toml` → `performance.tracks.Chords.velocity_min` (32) ; `harmonium/profiles/gmd_soul/dynamics.toml` → `chords_velocity` ([[0.0, 0.7], [0.5, 1.0], [1.0, 1.25]]).
4. **mise en place, tempo, swing — batterie : écart à la grille, écart type** (écart : 4,49 × l'écart typique entre deux styles) : généré 7,77 ms, cible 28,1 ms (gmd) ; valeur par source : gmd 28,1.
   Réglé par : `harmonium/profiles/gmd_soul/profile.toml` → `performance.tracks.PercussionHigh.voices` (9 entrées) ; `harmonium/profiles/gmd_soul/profile.toml` → `performance.tracks.PercussionLow.voices` (1 entrées).
5. **comping — part d'anticipations (dernière croche)** (écart : 4,23 × l'écart typique entre deux styles) : généré 0,17, cible 0,12 (lmd) ; valeur par source : lmd 0,12.
   Réglé par : `harmonium/profiles/gmd_soul/profile.toml` → `accompaniment.chords.comping` (8 entrées) ; `harmonium/profiles/gmd_soul/profile.toml` → `accompaniment.chords.patterns` (1 entrées) ; `harmonium/profiles/gmd_soul/profile.toml` → `accompaniment.chords.phrases` (12 entrées) ; `harmonium/profiles/gmd_soul/profile.toml` → `accompaniment.chords.default_pattern` (0).

Grille utilisateur, plus grands écarts : comping — tierce et septième ensemble (10,9) ; comping — septième présente (8,26) ; comping — vélocité, écart type (4,67) ; mise en place, tempo, swing — batterie : écart à la grille, écart type (4,52) ; basse — part de notes détachées (< 0,5) (3,20).

### Métriques : généré et références (grille par défaut)

Cellules : valeur de la source ; `d x` = distance de la distribution ou du vecteur au généré ; « écart » = moyenne des écarts normalisés sur les sources.


**basse**

| métrique | généré | `lmd` | écart |
|---|---|---|---|
| notes par mesure (moyenne) (notes) | 5,00 | 6,46 | 0,86 |
| probabilité d'attaque par pas | vecteur | d 0,18 | 1,23 |
| mesures couvertes par les motifs x/. de la banque | 0,20 | 0,37 | 0,64 |
| répétition du rythme (retards 1, 2, 4, 8) | vecteur | d 0,32 | 2,01 |
| répétition rythme + contour (retards 1, 2, 4, 8) | vecteur | d 0,16 | 0,88 |
| degrés au premier temps | distribution | d 0,36 | 2,20 |
| degrés aux autres temps | distribution | d 0,36 | 1,46 |
| degrés hors temps | distribution | d 0,48 | 2,18 |
| intervalle à la fondamentale | distribution | d 0,37 | 2,07 |
| approche de l'accord suivant | distribution | d 0,18 | 1,31 |
| arrivée sur un changement d'accord | distribution | d 0,42 | 1,92 |
| intervalles mélodiques | distribution | d 0,44 | 1,28 |
| registre, médiane (MIDI) | 36,0 | 40,0 | 1,03 |
| registre, étendue p5–p95 (demi-tons) | 19,0 | 42,0 | 2,40 |
| durée médiane (temps) | 0,75 | 0,37 | 1,11 |
| durée / temps jusqu'à l'attaque suivante, médiane | 0,99 | 0,81 | 2,01 |
| part de notes détachées (< 0,5) | 0,01 | 0,27 | 3,31 |
| vélocité moyenne (MIDI) | 89,4 | 92,7 | 0,34 |
| vélocité, écart type (MIDI) | 11,1 | 22,2 | 2,09 |

**comping**

| métrique | généré | `lmd` | écart |
|---|---|---|---|
| attaques par mesure (moyenne) (attaques) | 4,45 | 7,52 | 1,14 |
| probabilité d'attaque par pas | vecteur | d 0,21 | 1,06 |
| mesures couvertes par les motifs x/. de la banque | 0,34 | 0,32 | 0,05 |
| part d'attaques hors temps | 0,55 | 0,59 | 0,41 |
| part d'anticipations (dernière croche) | 0,17 | 0,12 | 4,00 |
| répétition du rythme (retards 1, 2, 4, 8) | vecteur | d 0,14 | 0,47 |
| répétition rythme + classes de hauteur (retards 1, 2, 4, 8) | vecteur | d 0,13 | 1,59 |
| notes par attaque | distribution | d 0,59 | 2,55 |
| étendue d'un voicing, médiane (demi-tons) | 15,0 | 8,00 | 1,71 |
| attaques multi-notes dans les empilements les plus vus de la banque | 0,11 | 0,38 | 1,08 |
| tierce présente | 0,95 | 0,56 | 4,00 |
| septième présente | 0,94 | 0,22 | 4,00 |
| fondamentale présente | 0,67 | 0,61 | 0,50 |
| tierce et septième ensemble | 0,91 | 0,14 | 4,00 |
| tension diatonique présente | 0,56 | 0,10 | 4,00 |
| intervalles à la fondamentale présents | distribution | d 0,97 | 2,83 |
| registre moyen d'un voicing, médiane (MIDI) | 63,5 | 59,0 | 0,74 |
| note la plus grave, médiane (MIDI) | 56,0 | 53,0 | 0,54 |
| note la plus aiguë, médiane (MIDI) | 72,0 | 66,0 | 0,90 |
| durée médiane (temps) | 0,50 | 0,32 | 0,78 |
| durée / écart à l'attaque suivante, médiane | 1,00 | 0,91 | 0,39 |
| part d'attaques détachées (< 0,5) | 0,07 | 0,26 | 1,04 |
| vélocité moyenne (MIDI) | 69,6 | 85,2 | 1,88 |
| vélocité, écart type (MIDI) | 13,3 | 24,2 | 4,00 |
| notes fantômes (< 60 % de la médiane) | 0,00 | 0,04 | 2,35 |

**batterie**

| métrique | généré | `gmd` | `lmd` | écart |
|---|---|---|---|---|
| coups par mesure : kick (coups) | 2,51 | 3,72 | 1,77 | 0,65 |
| coups par mesure : snare (coups) | 3,66 | 4,41 | 2,06 | 0,45 |
| coups par mesure : sidestick (coups) | 0,00 | 0,13 | 0,51 | 0,54 |
| coups par mesure : hat_closed (coups) | 3,78 | 6,00 | 6,17 | 1,20 |
| coups par mesure : hat_pedal (coups) | 0,97 | 1,27 | 0,76 | 0,28 |
| coups par mesure : hat_open (coups) | 0,01 | 0,56 | 0,53 | 1,60 |
| coups par mesure : ride (coups) | 3,38 | 0,94 | 0,98 | 2,09 |
| coups par mesure : ride_bell (coups) | 0,00 | 0,31 | 0,08 | 0,78 |
| coups par mesure : crash (coups) | 0,00 | 0,18 | 0,40 | 1,87 |
| coups par mesure : tom (coups) | 0,73 | 0,32 | 0,41 | 1,00 |
| probabilité par pas : kick | vecteur | d 0,12 | d 0,11 | 0,62 |
| probabilité par pas : snare | vecteur | d 0,09 | d 0,15 | 0,55 |
| probabilité par pas : hat_closed | vecteur | d 0,16 | d 0,16 | 0,88 |
| probabilité par pas : hat_pedal | vecteur | d 0,06 | d 0,08 | 0,53 |
| probabilité par pas : hat_open | vecteur | d 0,03 | d 0,03 | 1,22 |
| probabilité par pas : ride | vecteur | d 0,17 | d 0,19 | 1,95 |
| rôle qui porte la pulsation | distribution | d 0,45 | d 0,49 | 1,24 |
| figure de la pulsation | distribution | d 0,25 | d 0,26 | 0,65 |
| mesures couvertes par les motifs de grosse caisse de la banque | 0,96 | 0,58 | 0,78 | 0,79 |
| mesures couvertes par les motifs de caisse claire de la banque | 0,81 | 0,50 | 0,78 | 0,68 |
| mesures couvertes par les couples grosse caisse / caisse claire de la banque | 0,62 | 0,30 | 0,52 | 1,47 |
| répétition du couple grosse caisse / caisse claire (retards 1, 2, 4, 8) | vecteur | d 0,26 | d 0,18 | 1,93 |
| vélocité moyenne : kick (MIDI) | 74,7 | 45,1 | 104 | 1,39 |
| vélocité moyenne : snare (MIDI) | 85,5 | 70,7 | 94,5 | 0,64 |
| vélocité moyenne : hat_closed (MIDI) | 61,7 | 68,9 | 84,0 | 1,42 |
| vélocité moyenne : hat_pedal (MIDI) | 60,0 | 65,0 | 79,5 | 1,11 |
| vélocité moyenne : hat_open (MIDI) | — | 92,6 | 88,0 | — |
| vélocité moyenne : ride (MIDI) | 71,3 | 53,9 | 81,5 | 1,86 |
| vélocité moyenne : crash (MIDI) | — | 83,1 | 83,6 | — |
| vélocité moyenne : tom (MIDI) | 81,1 | 79,3 | 93,7 | 0,70 |

**mise en place, tempo, swing**

| métrique | généré | `gmd` | `lmd` | écart |
|---|---|---|---|---|
| tempo, médiane (BPM) | 102 | 102 | 103 | 0,04 |
| graines dans la plage p10–p90 de la référence | 0,88 | 0,80 | 0,80 | 0,55 |
| position de la croche retardée, médiane | 0,47 | 0,50 | 0,50 | 0,46 |
| pièces en grille ternaire | 0,00 | 0,07 | 0,15 | 0,33 |
| batterie : écart à la grille, écart type (ms) | 7,77 | 28,1 | — | 4,00 |
| batterie : écart à la grille, médiane (ms) | -16,8 | -13,1 | — | 0,71 |
| kick : écart médian à la grille (ms) | -18,4 | -15,5 | — | 0,72 |
| snare : écart médian à la grille (ms) | -13,6 | -11,7 | — | 0,30 |
| hat_closed : écart médian à la grille (ms) | -10,5 | -8,90 | — | 0,23 |

## `pop` — profil `gmd_pop`

Distance moyenne **1,18** (grille par défaut), 1,25 (grille utilisateur). Tempos générés 83–142 BPM, 0 graines sur 16 détectées ternaires. Percussion hors rôles GMD : 0 % des coups.

### Distance par couche et par source

| couche | `gmd` | `lmd` | `pop909` | `rwc` | couche | grille utilisateur |
|---|---|---|---|---|---|---|
| basse | — | 1,60 (19) | — | 0,95 (19) | **1,28** | 1,48 |
| comping | — | 1,50 (25) | 1,20 (25) | 1,34 (25) | **1,35** | 1,49 |
| batterie | 0,69 (28) | 1,85 (28) | — | 1,62 (28) | **1,39** | 1,34 |
| mise en place, tempo, swing | 0,47 (9) | 0,43 (4) | 1,20 (4) | 0,67 (4) | **0,69** | 0,69 |

Entre parenthèses : nombre de métriques comparées à cette source.

### Les plus grands écarts

1. **comping — notes fantômes (< 60 % de la médiane)** (écart : 6,75 × l'écart typique entre deux styles) : généré 0,16, cible 0,06 (lmd) ; valeur par source : lmd 0,06, pop909 0,03, rwc 0,01.
   Réglé par : `harmonium/profiles/gmd_pop/profile.toml` → `accompaniment.chords.comping` (8 entrées).
2. **comping — tierce présente** (écart : 5,37 × l'écart typique entre deux styles) : généré 0,97, cible 0,56 (lmd) ; valeur par source : lmd 0,56, pop909 0,32, rwc 0,54.
   Réglé par : `harmonium/profiles/gmd_pop/profile.toml` → `accompaniment.chords.voicing` ('close_triad') ; `harmonium/profiles/gmd_pop/profile.toml` → `accompaniment.chords.color` (table de 3 champs).
3. **mise en place, tempo, swing — batterie : écart à la grille, écart type** (écart : 3,50 × l'écart typique entre deux styles) : généré 9,06 ms, cible 24,9 ms (gmd) ; valeur par source : gmd 24,9.
   Réglé par : `harmonium/profiles/gmd_pop/profile.toml` → `performance.tracks.PercussionHigh.voices` (6 entrées) ; `harmonium/profiles/gmd_pop/profile.toml` → `performance.tracks.PercussionLow.voices` (1 entrées).
4. **comping — notes par attaque** (écart : 2,77 × l'écart typique entre deux styles) : écart moyen 0,48 vs rwc ; plus grands écarts : classe 1 : généré 0,00 pour cible 0,29; classe 4 : généré 0,47 pour cible 0,23; classe 3 : généré 0,53 pour cible 0,29.
   Réglé par : `harmonium/profiles/gmd_pop/profile.toml` → `accompaniment.chords.voicing` ('close_triad') ; `harmonium/profiles/gmd_pop/profile.toml` → `accompaniment.chords.color` (table de 3 champs).
5. **batterie — coups par mesure : hat_open** (écart : 2,59 × l'écart typique entre deux styles) : généré 0,00 coups, cible 0,31 coups (gmd) ; valeur par source : gmd 0,31, lmd 1,09, rwc 1,20.
   Réglé par : `harmonium/profiles/gmd_pop/percussion.toml` → `patterns` (20 entrées) ; `harmonium/profiles/gmd_pop/percussion.toml` → `phrases` (36 entrées) ; `harmonium/profiles/gmd_pop/percussion.toml` → `voices` (10 entrées (kick, bell, hat, pedal, ride, sidestick…)) ; `harmonium/profiles/gmd_pop/dynamics.toml` → `percussion_intensity` ([[0.0, -1.0], [0.5, 0.0], [1.0, 1.0]]) ; `harmonium/profiles/gmd_pop/dynamics.toml` → `density_percussion` ([[0.0, -1.0], [0.5, 0.0], [1.0, 1.0]]) ; `harmonium/profiles/gmd_pop/session.toml` → `variants[group=kit]` (4 entrées (standard, room, electronique, 808)).

Grille utilisateur, plus grands écarts : comping — tierce et septième ensemble (12,1) ; comping — septième présente (9,67) ; comping — notes fantômes (< 60 % de la médiane) (5,36) ; mise en place, tempo, swing — batterie : écart à la grille, écart type (3,56) ; batterie — coups par mesure : hat_open (2,59).

### Métriques : généré et références (grille par défaut)

Cellules : valeur de la source ; `d x` = distance de la distribution ou du vecteur au généré ; « écart » = moyenne des écarts normalisés sur les sources.


**basse**

| métrique | généré | `lmd` | `rwc` | écart |
|---|---|---|---|---|
| notes par mesure (moyenne) (notes) | 5,24 | 7,23 | 6,74 | 1,03 |
| probabilité d'attaque par pas | vecteur | d 0,19 | d 0,19 | 1,26 |
| mesures couvertes par les motifs x/. de la banque | 0,61 | 0,42 | 0,34 | 0,45 |
| répétition du rythme (retards 1, 2, 4, 8) | vecteur | d 0,34 | d 0,21 | 1,74 |
| répétition rythme + contour (retards 1, 2, 4, 8) | vecteur | d 0,16 | d 0,11 | 0,75 |
| degrés au premier temps | distribution | d 0,41 | d 0,38 | 2,39 |
| degrés aux autres temps | distribution | d 0,44 | d 0,44 | 1,78 |
| degrés hors temps | distribution | d 0,41 | d 0,44 | 1,92 |
| intervalle à la fondamentale | distribution | d 0,43 | d 0,44 | 2,42 |
| approche de l'accord suivant | distribution | d 0,11 | d 0,15 | 0,95 |
| arrivée sur un changement d'accord | distribution | d 0,46 | d 0,45 | 2,09 |
| intervalles mélodiques | distribution | d 0,36 | d 0,29 | 0,93 |
| registre, médiane (MIDI) | 36,0 | 40,0 | 36,0 | 0,52 |
| registre, étendue p5–p95 (demi-tons) | 19,0 | 41,0 | 20,0 | 1,20 |
| durée médiane (temps) | 0,50 | 0,32 | 0,42 | 0,38 |
| durée / temps jusqu'à l'attaque suivante, médiane | 0,99 | 0,78 | 0,88 | 1,78 |
| part de notes détachées (< 0,5) | 0,01 | 0,29 | 0,10 | 2,38 |
| vélocité moyenne (MIDI) | 86,9 | 93,9 | 110 | 1,54 |
| vélocité, écart type (MIDI) | 13,2 | 24,5 | 12,0 | 1,18 |

**comping**

| métrique | généré | `lmd` | `pop909` | `rwc` | écart |
|---|---|---|---|---|---|
| attaques par mesure (moyenne) (attaques) | 4,24 | 7,87 | 8,24 | 7,34 | 1,32 |
| probabilité d'attaque par pas | vecteur | d 0,26 | d 0,26 | d 0,21 | 1,23 |
| mesures couvertes par les motifs x/. de la banque | 0,67 | 0,35 | 0,43 | 0,39 | 0,61 |
| part d'attaques hors temps | 0,36 | 0,62 | 0,58 | 0,59 | 2,44 |
| part d'anticipations (dernière croche) | 0,12 | 0,12 | 0,11 | 0,13 | 0,59 |
| répétition du rythme (retards 1, 2, 4, 8) | vecteur | d 0,12 | d 0,15 | d 0,15 | 0,45 |
| répétition rythme + classes de hauteur (retards 1, 2, 4, 8) | vecteur | d 0,12 | d 0,03 | d 0,14 | 1,15 |
| notes par attaque | distribution | d 0,63 | d 0,81 | d 0,48 | 2,77 |
| étendue d'un voicing, médiane (demi-tons) | 14,0 | 9,00 | 0,00 | 8,00 | 2,03 |
| attaques multi-notes dans les empilements les plus vus de la banque | 0,51 | 0,39 | 0,62 | 0,61 | 0,51 |
| tierce présente | 0,97 | 0,56 | 0,32 | 0,54 | 4,00 |
| septième présente | 0,00 | 0,16 | 0,03 | 0,22 | 2,09 |
| fondamentale présente | 0,97 | 0,69 | 0,55 | 0,68 | 2,55 |
| tierce et septième ensemble | 0,00 | 0,10 | 0,01 | 0,16 | 1,62 |
| tension diatonique présente | 0,11 | 0,09 | 0,03 | 0,10 | 0,43 |
| intervalles à la fondamentale présents | distribution | d 0,66 | d 0,82 | d 0,73 | 2,16 |
| registre moyen d'un voicing, médiane (MIDI) | 63,7 | 58,7 | 57,0 | 59,3 | 0,88 |
| note la plus grave, médiane (MIDI) | 57,0 | 51,0 | 55,0 | 55,0 | 0,60 |
| note la plus aiguë, médiane (MIDI) | 71,0 | 66,0 | 59,0 | 64,0 | 1,19 |
| durée médiane (temps) | 0,50 | 0,29 | 0,59 | 0,33 | 0,68 |
| durée / écart à l'attaque suivante, médiane | 1,00 | 0,92 | 1,28 | 0,92 | 0,63 |
| part d'attaques détachées (< 0,5) | 0,03 | 0,25 | 0,10 | 0,28 | 1,01 |
| vélocité moyenne (MIDI) | 71,6 | 86,2 | 81,5 | 95,0 | 1,93 |
| vélocité, écart type (MIDI) | 16,1 | 24,4 | 16,2 | 16,1 | 1,17 |
| notes fantômes (< 60 % de la médiane) | 0,16 | 0,06 | 0,03 | 0,01 | 4,00 |

**batterie**

| métrique | généré | `gmd` | `lmd` | `rwc` | écart |
|---|---|---|---|---|---|
| coups par mesure : kick (coups) | 2,35 | 2,76 | 2,18 | 2,43 | 0,15 |
| coups par mesure : snare (coups) | 2,53 | 2,68 | 2,37 | 3,09 | 0,11 |
| coups par mesure : sidestick (coups) | 0,00 | 0,13 | 0,25 | 0,13 | 0,29 |
| coups par mesure : hat_closed (coups) | 2,83 | 4,47 | 5,22 | 5,14 | 1,10 |
| coups par mesure : hat_pedal (coups) | 1,67 | 1,05 | 1,08 | 0,23 | 0,96 |
| coups par mesure : hat_open (coups) | 0,00 | 0,31 | 1,09 | 1,20 | 2,59 |
| coups par mesure : ride (coups) | 2,79 | 1,04 | 0,63 | 0,41 | 1,81 |
| coups par mesure : ride_bell (coups) | 0,72 | 0,46 | 0,12 | 0,15 | 1,92 |
| coups par mesure : crash (coups) | 0,00 | 0,23 | 0,55 | 0,40 | 2,54 |
| coups par mesure : tom (coups) | 0,15 | 0,60 | 0,67 | 0,27 | 1,00 |
| probabilité par pas : kick | vecteur | d 0,05 | d 0,11 | d 0,08 | 0,45 |
| probabilité par pas : snare | vecteur | d 0,09 | d 0,06 | d 0,08 | 0,35 |
| probabilité par pas : hat_closed | vecteur | d 0,13 | d 0,15 | d 0,15 | 0,77 |
| probabilité par pas : hat_pedal | vecteur | d 0,06 | d 0,12 | d 0,10 | 0,70 |
| probabilité par pas : hat_open | vecteur | d 0,02 | d 0,07 | d 0,08 | 2,08 |
| probabilité par pas : ride | vecteur | d 0,12 | d 0,15 | d 0,15 | 1,53 |
| rôle qui porte la pulsation | distribution | d 0,34 | d 0,53 | d 0,53 | 1,24 |
| figure de la pulsation | distribution | d 0,24 | d 0,36 | d 0,24 | 0,72 |
| mesures couvertes par les motifs de grosse caisse de la banque | 0,68 | 0,58 | 0,75 | 0,65 | 0,57 |
| mesures couvertes par les motifs de caisse claire de la banque | 0,75 | 0,63 | 0,75 | 0,74 | 0,73 |
| mesures couvertes par les couples grosse caisse / caisse claire de la banque | 0,51 | 0,33 | 0,50 | 0,36 | 0,90 |
| répétition du couple grosse caisse / caisse claire (retards 1, 2, 4, 8) | vecteur | d 0,05 | d 0,43 | d 0,32 | 2,34 |
| vélocité moyenne : kick (MIDI) | 86,5 | 52,1 | 109 | 104 | 1,17 |
| vélocité moyenne : snare (MIDI) | 87,3 | 86,2 | 95,0 | 93,8 | 0,28 |
| vélocité moyenne : hat_closed (MIDI) | 68,4 | 72,3 | 82,1 | 84,9 | 1,09 |
| vélocité moyenne : hat_pedal (MIDI) | 63,3 | 61,4 | 80,2 | 94,3 | 1,51 |
| vélocité moyenne : hat_open (MIDI) | — | 76,3 | 84,1 | 90,1 | — |
| vélocité moyenne : ride (MIDI) | 77,6 | 59,5 | 86,1 | 89,8 | 1,74 |
| vélocité moyenne : crash (MIDI) | — | 86,8 | 78,0 | 90,9 | — |
| vélocité moyenne : tom (MIDI) | 87,5 | 90,3 | 94,9 | 93,4 | 0,53 |

**mise en place, tempo, swing**

| métrique | généré | `gmd` | `lmd` | `pop909` | `rwc` | écart |
|---|---|---|---|---|---|---|
| tempo, médiane (BPM) | 135 | 138 | 120 | 73,0 | 119 | 0,90 |
| graines dans la plage p10–p90 de la référence | 0,88 | 0,80 | 0,80 | 0,80 | 0,80 | 1,04 |
| position de la croche retardée, médiane | 0,47 | 0,49 | 0,50 | 0,50 | 0,50 | 0,42 |
| pièces en grille ternaire | 0,00 | 0,13 | 0,08 | 0,03 | 0,06 | 0,23 |
| batterie : écart à la grille, écart type (ms) | 9,06 | 24,9 | — | — | — | 3,50 |
| batterie : écart à la grille, médiane (ms) | -16,0 | -15,2 | — | — | — | 0,16 |
| kick : écart médian à la grille (ms) | -18,5 | -17,6 | — | — | — | 0,22 |
| snare : écart médian à la grille (ms) | -15,9 | -14,1 | — | — | — | 0,28 |
| hat_closed : écart médian à la grille (ms) | -15,1 | -14,2 | — | — | — | 0,13 |

## `blues_shuffle` — profil `gmd_blues_shuffle`

Distance moyenne **1,16** (grille par défaut), 1,18 (grille utilisateur). Tempos générés 78–133 BPM, 16 graines sur 16 détectées ternaires. Percussion hors rôles GMD : 0 % des coups.

### Distance par couche et par source

| couche | `gmd` | `lmd` | couche | grille utilisateur |
|---|---|---|---|---|
| basse | — | 1,12 (19) | **1,12** | 1,22 |
| comping | — | 1,12 (25) | **1,12** | 1,11 |
| batterie | 1,02 (28) | 1,93 (28) | **1,48** | 1,47 |
| mise en place, tempo, swing | 0,76 (9) | 1,06 (6) | **0,91** | 0,93 |

Entre parenthèses : nombre de métriques comparées à cette source.

### Les plus grands écarts

1. **comping — tierce et septième ensemble** (écart : 14,1 × l'écart typique entre deux styles) : généré 0,92, cible 0,15 (lmd) ; valeur par source : lmd 0,15.
   Réglé par : `harmonium/profiles/gmd_blues_shuffle/profile.toml` → `accompaniment.chords.voicing` ('guide_tones') ; `harmonium/profiles/gmd_blues_shuffle/profile.toml` → `accompaniment.chords.color` (table de 4 champs) ; `harmonium/profiles/gmd_blues_shuffle/profile.toml` → `accompaniment.chords.spread.up_note_count` (3) ; `harmonium/profiles/gmd_blues_shuffle/profile.toml` → `accompaniment.chords.spread.max_spread_ratio` (0.4).
2. **comping — septième présente** (écart : 11,2 × l'écart typique entre deux styles) : généré 0,96, cible 0,23 (lmd) ; valeur par source : lmd 0,23.
   Réglé par : `harmonium/profiles/gmd_blues_shuffle/profile.toml` → `accompaniment.chords.voicing` ('guide_tones') ; `harmonium/profiles/gmd_blues_shuffle/profile.toml` → `accompaniment.chords.color` (table de 4 champs) ; `harmonium/profiles/gmd_blues_shuffle/profile.toml` → `accompaniment.chords.spread.up_note_count` (3) ; `harmonium/profiles/gmd_blues_shuffle/profile.toml` → `accompaniment.chords.spread.max_spread_ratio` (0.4).
3. **mise en place, tempo, swing — batterie : écart à la grille, écart type** (écart : 7,69 × l'écart typique entre deux styles) : généré 6,86 ms, cible 41,7 ms (gmd) ; valeur par source : gmd 41,7.
   Réglé par : `harmonium/profiles/gmd_blues_shuffle/profile.toml` → `performance.tracks.PercussionHigh.voices` (6 entrées) ; `harmonium/profiles/gmd_blues_shuffle/profile.toml` → `performance.tracks.PercussionLow.voices` (1 entrées).
4. **mise en place, tempo, swing — comping : écart à la grille, écart type** (écart : 6,09 × l'écart typique entre deux styles) : généré 4,17 ms, cible 39,8 ms (lmd) ; valeur par source : lmd 39,8.
   Réglé par : `harmonium/profiles/gmd_blues_shuffle/profile.toml` → `performance.tracks.Chords.offsets` (12 valeurs) ; `harmonium/profiles/gmd_blues_shuffle/profile.toml` → `performance.tracks.Chords.jitter` (0.02).
5. **batterie — vélocité moyenne : hat_closed** (écart : 2,66 × l'écart typique entre deux styles) : généré 52,9 MIDI, cible 77,8 MIDI (gmd) ; valeur par source : gmd 77,8, lmd 83,2.
   Réglé par : `harmonium/profiles/gmd_blues_shuffle/percussion.toml` → `voices` (8 entrées (kick, hat, pedal, ride, sidestick, snare…)) ; `harmonium/profiles/gmd_blues_shuffle/dynamics.toml` → `percussion_velocity` ([[0.0, 0.6], [0.5, 1.0], [1.0, 1.3]]).

Grille utilisateur, plus grands écarts : comping — tierce et septième ensemble (9,44) ; mise en place, tempo, swing — batterie : écart à la grille, écart type (7,73) ; comping — septième présente (7,25) ; mise en place, tempo, swing — comping : écart à la grille, écart type (6,10) ; batterie — vélocité moyenne : hat_closed (2,87).

### Métriques : généré et références (grille par défaut)

Cellules : valeur de la source ; `d x` = distance de la distribution ou du vecteur au généré ; « écart » = moyenne des écarts normalisés sur les sources.


**basse**

| métrique | généré | `lmd` | écart |
|---|---|---|---|
| notes par mesure (moyenne) (notes) | 7,13 | 4,09 | 1,80 |
| probabilité d'attaque par pas | vecteur | d 0,27 | 1,78 |
| mesures couvertes par les motifs x/. de la banque | 0,96 | 0,61 | 1,40 |
| répétition du rythme (retards 1, 2, 4, 8) | vecteur | d 0,28 | 1,74 |
| répétition rythme + contour (retards 1, 2, 4, 8) | vecteur | d 0,01 | 0,06 |
| degrés au premier temps | distribution | d 0,31 | 1,90 |
| degrés aux autres temps | distribution | d 0,40 | 1,61 |
| degrés hors temps | distribution | d 0,38 | 1,73 |
| intervalle à la fondamentale | distribution | d 0,35 | 1,94 |
| approche de l'accord suivant | distribution | d 0,26 | 1,95 |
| arrivée sur un changement d'accord | distribution | d 0,36 | 1,65 |
| intervalles mélodiques | distribution | d 0,46 | 1,33 |
| registre, médiane (MIDI) | 41,0 | 39,0 | 0,52 |
| registre, étendue p5–p95 (demi-tons) | 18,0 | 16,0 | 0,21 |
| durée médiane (temps) | 0,64 | 0,74 | 0,29 |
| durée / temps jusqu'à l'attaque suivante, médiane | 1,00 | 0,87 | 1,45 |
| part de notes détachées (< 0,5) | 0,01 | 0,07 | 0,78 |
| vélocité moyenne (MIDI) | 88,3 | 100 | 1,23 |
| vélocité, écart type (MIDI) | 10,2 | 17,0 | 1,28 |

**comping**

| métrique | généré | `lmd` | écart |
|---|---|---|---|
| attaques par mesure (moyenne) (attaques) | 5,49 | 7,55 | 0,76 |
| probabilité d'attaque par pas | vecteur | d 0,17 | 0,87 |
| mesures couvertes par les motifs x/. de la banque | 0,69 | 0,60 | 0,37 |
| part d'attaques hors temps | 0,44 | 0,57 | 1,39 |
| part d'anticipations (dernière croche) | 0,12 | 0,09 | 1,80 |
| répétition du rythme (retards 1, 2, 4, 8) | vecteur | d 0,13 | 0,44 |
| répétition rythme + classes de hauteur (retards 1, 2, 4, 8) | vecteur | d 0,03 | 0,36 |
| notes par attaque | distribution | d 0,41 | 1,79 |
| étendue d'un voicing, médiane (demi-tons) | 9,00 | 7,00 | 0,49 |
| attaques multi-notes dans les empilements les plus vus de la banque | 0,13 | 0,46 | 1,31 |
| tierce présente | 0,95 | 0,56 | 4,00 |
| septième présente | 0,96 | 0,23 | 4,00 |
| fondamentale présente | 0,27 | 0,62 | 2,76 |
| tierce et septième ensemble | 0,92 | 0,15 | 4,00 |
| tension diatonique présente | 0,38 | 0,07 | 3,30 |
| intervalles à la fondamentale présents | distribution | d 1,17 | 3,42 |
| registre moyen d'un voicing, médiane (MIDI) | 61,2 | 59,8 | 0,25 |
| note la plus grave, médiane (MIDI) | 56,0 | 54,0 | 0,36 |
| note la plus aiguë, médiane (MIDI) | 66,0 | 68,0 | 0,30 |
| durée médiane (temps) | 0,65 | 0,24 | 1,77 |
| durée / écart à l'attaque suivante, médiane | 0,98 | 0,83 | 0,64 |
| part d'attaques détachées (< 0,5) | 0,08 | 0,32 | 1,33 |
| vélocité moyenne (MIDI) | 73,1 | 73,7 | 0,08 |
| vélocité, écart type (MIDI) | 17,9 | 22,9 | 2,09 |
| notes fantômes (< 60 % de la médiane) | 0,04 | 0,05 | 0,62 |

**batterie**

| métrique | généré | `gmd` | `lmd` | écart |
|---|---|---|---|---|
| coups par mesure : kick (coups) | 3,43 | 4,98 | 0,59 | 1,47 |
| coups par mesure : snare (coups) | 6,17 | 8,02 | 2,35 | 1,08 |
| coups par mesure : sidestick (coups) | 0,09 | 0,16 | 0,25 | 0,20 |
| coups par mesure : hat_closed (coups) | 2,83 | 1,76 | 3,39 | 0,42 |
| coups par mesure : hat_pedal (coups) | 1,33 | 3,06 | 0,85 | 1,20 |
| coups par mesure : hat_open (coups) | 0,00 | 1,02 | 0,49 | 2,25 |
| coups par mesure : ride (coups) | 3,44 | 2,38 | 3,39 | 0,48 |
| coups par mesure : ride_bell (coups) | 0,00 | 0,11 | 0,00 | 0,22 |
| coups par mesure : crash (coups) | 0,00 | 0,24 | 0,18 | 1,35 |
| coups par mesure : tom (coups) | 1,37 | 0,84 | 0,09 | 2,48 |
| probabilité par pas : kick | vecteur | d 0,14 | d 0,25 | 1,06 |
| probabilité par pas : snare | vecteur | d 0,10 | d 0,32 | 0,94 |
| probabilité par pas : hat_closed | vecteur | d 0,10 | d 0,09 | 0,51 |
| probabilité par pas : hat_pedal | vecteur | d 0,14 | d 0,10 | 0,89 |
| probabilité par pas : hat_open | vecteur | d 0,10 | d 0,04 | 2,55 |
| probabilité par pas : ride | vecteur | d 0,12 | d 0,20 | 1,76 |
| rôle qui porte la pulsation | distribution | d 0,23 | d 0,24 | 0,62 |
| figure de la pulsation | distribution | d 0,32 | d 0,19 | 0,66 |
| mesures couvertes par les motifs de grosse caisse de la banque | 0,35 | 0,50 | 0,83 | 1,62 |
| mesures couvertes par les motifs de caisse claire de la banque | 0,24 | 0,38 | 0,64 | 1,44 |
| mesures couvertes par les couples grosse caisse / caisse claire de la banque | 0,00 | 0,19 | 0,56 | 1,43 |
| répétition du couple grosse caisse / caisse claire (retards 1, 2, 4, 8) | vecteur | d 0,05 | d 0,53 | 2,20 |
| vélocité moyenne : kick (MIDI) | 82,3 | 49,7 | 108 | 1,39 |
| vélocité moyenne : snare (MIDI) | 84,0 | 55,2 | 92,0 | 0,99 |
| vélocité moyenne : hat_closed (MIDI) | 52,9 | 77,8 | 83,2 | 2,66 |
| vélocité moyenne : hat_pedal (MIDI) | 70,4 | 61,2 | 69,8 | 0,45 |
| vélocité moyenne : hat_open (MIDI) | — | 61,9 | 82,3 | — |
| vélocité moyenne : ride (MIDI) | 88,4 | 78,4 | 71,9 | 1,78 |
| vélocité moyenne : crash (MIDI) | — | 90,2 | 70,7 | — |
| vélocité moyenne : tom (MIDI) | 86,8 | 101 | 82,7 | 0,91 |

**mise en place, tempo, swing**

| métrique | généré | `gmd` | `lmd` | écart |
|---|---|---|---|---|
| tempo, médiane (BPM) | 113 | 112 | 103 | 0,21 |
| graines dans la plage p10–p90 de la référence | 0,88 | 0,80 | 0,80 | 0,42 |
| position de la croche retardée, médiane | 0,67 | 0,66 | 0,67 | 0,08 |
| pièces en grille ternaire | 1,00 | 0,60 | 1,00 | 0,61 |
| comping : écart à la grille, écart type (ms) | 4,17 | — | 39,8 | 4,00 |
| comping : écart à la grille, médiane (ms) | -7,48 | — | 0,00 | 1,44 |
| batterie : écart à la grille, écart type (ms) | 6,86 | 41,7 | — | 4,00 |
| batterie : écart à la grille, médiane (ms) | -10,0 | -8,65 | — | 0,27 |
| kick : écart médian à la grille (ms) | -14,9 | -6,70 | — | 2,04 |
| snare : écart médian à la grille (ms) | -10,1 | -5,80 | — | 0,67 |
| hat_closed : écart médian à la grille (ms) | -9,60 | -8,70 | — | 0,13 |

## `rock` — profil `gmd_rock`

Distance moyenne **1,12** (grille par défaut), 1,17 (grille utilisateur). Tempos générés 90–129 BPM, 0 graines sur 16 détectées ternaires. Percussion hors rôles GMD : 0 % des coups.

### Distance par couche et par source

| couche | `gmd` | `guitarset` | `lmd` | `rwc` | couche | grille utilisateur |
|---|---|---|---|---|---|---|
| basse | — | — | 1,31 (19) | 1,04 (19) | **1,17** | 1,28 |
| comping | — | 0,90 (22) | 1,03 (25) | 1,25 (25) | **1,06** | 1,26 |
| batterie | 0,73 (28) | — | 1,87 (28) | 1,67 (26) | **1,42** | 1,31 |
| mise en place, tempo, swing | 0,56 (9) | 1,45 (6) | 0,44 (4) | 0,88 (4) | **0,83** | 0,83 |

Entre parenthèses : nombre de métriques comparées à cette source.

### Les plus grands écarts

1. **mise en place, tempo, swing — batterie : écart à la grille, écart type** (écart : 4,56 × l'écart typique entre deux styles) : généré 9,69 ms, cible 30,4 ms (gmd) ; valeur par source : gmd 30,4.
   Réglé par : `harmonium/profiles/gmd_rock/profile.toml` → `performance.tracks.PercussionHigh.voices` (8 entrées) ; `harmonium/profiles/gmd_rock/profile.toml` → `performance.tracks.PercussionLow.voices` (1 entrées).
2. **mise en place, tempo, swing — comping : écart à la grille, écart type** (écart : 4,37 × l'écart typique entre deux styles) : généré 1,85 ms, cible 27,4 ms (guitarset) ; valeur par source : guitarset 27,4.
   Réglé par : `harmonium/profiles/gmd_rock/profile.toml` → `performance.tracks.Chords.offsets` (16 valeurs) ; `harmonium/profiles/gmd_rock/profile.toml` → `performance.tracks.Chords.jitter` (0.02).
3. **batterie — coups par mesure : crash** (écart : 3,96 × l'écart typique entre deux styles) : généré 0,00 coups, cible 0,55 coups (gmd) ; valeur par source : gmd 0,55, lmd 0,55, rwc 0,74.
   Réglé par : `harmonium/profiles/gmd_rock/percussion.toml` → `patterns` (22 entrées) ; `harmonium/profiles/gmd_rock/percussion.toml` → `phrases` (42 entrées) ; `harmonium/profiles/gmd_rock/percussion.toml` → `voices` (9 entrées (kick, hat, open, pedal, ride, snare…)) ; `harmonium/profiles/gmd_rock/dynamics.toml` → `percussion_intensity` ([[0.0, -1.0], [0.5, 0.0], [1.0, 1.0]]) ; `harmonium/profiles/gmd_rock/dynamics.toml` → `density_percussion` ([[0.0, -1.0], [0.5, 0.0], [1.0, 1.0]]) ; `harmonium/profiles/gmd_rock/session.toml` → `variants[group=kit]` (3 entrées (room, standard, power)).
4. **comping — notes par attaque** (écart : 2,98 × l'écart typique entre deux styles) : écart moyen 0,63 vs lmd ; plus grands écarts : classe 4 : généré 0,47 pour cible 0,12; classe 3 : généré 0,51 pour cible 0,23; classe 1 : généré 0,00 pour cible 0,27.
   Réglé par : `harmonium/profiles/gmd_rock/profile.toml` → `accompaniment.chords.voicing` ('close_triad') ; `harmonium/profiles/gmd_rock/profile.toml` → `accompaniment.chords.note_count` (4) ; `harmonium/profiles/gmd_rock/profile.toml` → `accompaniment.chords.color` (table de 3 champs) ; `harmonium/profiles/gmd_rock/profile.toml` → `accompaniment.chords.spread.up_note_count` (3) ; `harmonium/profiles/gmd_rock/profile.toml` → `accompaniment.chords.spread.max_spread_ratio` (0.4).
5. **comping — part d'anticipations (dernière croche)** (écart : 2,92 × l'écart typique entre deux styles) : généré 0,10, cible 0,12 (lmd) ; valeur par source : guitarset 0,14, lmd 0,12, rwc 0,14.
   Réglé par : `harmonium/profiles/gmd_rock/profile.toml` → `accompaniment.chords.comping` (8 entrées) ; `harmonium/profiles/gmd_rock/profile.toml` → `accompaniment.chords.patterns` (1 entrées) ; `harmonium/profiles/gmd_rock/profile.toml` → `accompaniment.chords.phrases` (12 entrées) ; `harmonium/profiles/gmd_rock/profile.toml` → `accompaniment.chords.default_pattern` (0).

Grille utilisateur, plus grands écarts : comping — tierce et septième ensemble (11,1) ; comping — septième présente (9,36) ; mise en place, tempo, swing — batterie : écart à la grille, écart type (4,69) ; mise en place, tempo, swing — comping : écart à la grille, écart type (4,37) ; batterie — coups par mesure : crash (3,96).

### Métriques : généré et références (grille par défaut)

Cellules : valeur de la source ; `d x` = distance de la distribution ou du vecteur au généré ; « écart » = moyenne des écarts normalisés sur les sources.


**basse**

| métrique | généré | `lmd` | `rwc` | écart |
|---|---|---|---|---|
| notes par mesure (moyenne) (notes) | 6,36 | 6,42 | 8,66 | 0,70 |
| probabilité d'attaque par pas | vecteur | d 0,13 | d 0,21 | 1,11 |
| mesures couvertes par les motifs x/. de la banque | 0,92 | 0,47 | 0,50 | 1,28 |
| répétition du rythme (retards 1, 2, 4, 8) | vecteur | d 0,07 | d 0,08 | 0,45 |
| répétition rythme + contour (retards 1, 2, 4, 8) | vecteur | d 0,13 | d 0,07 | 0,55 |
| degrés au premier temps | distribution | d 0,27 | d 0,62 | 2,67 |
| degrés aux autres temps | distribution | d 0,35 | d 0,70 | 2,11 |
| degrés hors temps | distribution | d 0,38 | d 0,55 | 2,11 |
| intervalle à la fondamentale | distribution | d 0,26 | d 0,49 | 2,07 |
| approche de l'accord suivant | distribution | d 0,26 | d 0,39 | 2,40 |
| arrivée sur un changement d'accord | distribution | d 0,45 | d 0,72 | 2,70 |
| intervalles mélodiques | distribution | d 0,40 | d 0,19 | 0,84 |
| registre, médiane (MIDI) | 33,0 | 38,0 | 36,0 | 1,03 |
| registre, étendue p5–p95 (demi-tons) | 10,0 | 39,0 | 20,0 | 2,03 |
| durée médiane (temps) | 0,50 | 0,44 | 0,42 | 0,20 |
| durée / temps jusqu'à l'attaque suivante, médiane | 1,00 | 0,93 | 1,00 | 0,39 |
| part de notes détachées (< 0,5) | 0,00 | 0,20 | 0,03 | 1,42 |
| vélocité moyenne (MIDI) | 90,1 | 97,5 | 103 | 1,05 |
| vélocité, écart type (MIDI) | 11,3 | 22,3 | 14,2 | 1,32 |

**comping**

| métrique | généré | `guitarset` | `lmd` | `rwc` | écart |
|---|---|---|---|---|---|
| attaques par mesure (moyenne) (attaques) | 4,37 | 9,66 | 7,77 | 5,56 | 1,22 |
| probabilité d'attaque par pas | vecteur | d 0,33 | d 0,22 | d 0,13 | 1,16 |
| mesures couvertes par les motifs x/. de la banque | 0,27 | 0,34 | 0,40 | 0,43 | 0,58 |
| part d'attaques hors temps | 0,34 | 0,59 | 0,58 | 0,53 | 2,34 |
| part d'anticipations (dernière croche) | 0,10 | 0,14 | 0,12 | 0,14 | 2,92 |
| répétition du rythme (retards 1, 2, 4, 8) | vecteur | d 0,24 | d 0,08 | d 0,05 | 0,40 |
| répétition rythme + classes de hauteur (retards 1, 2, 4, 8) | vecteur | d 0,05 | d 0,11 | d 0,10 | 1,01 |
| notes par attaque | distribution | d 0,65 | d 0,63 | d 0,79 | 2,98 |
| étendue d'un voicing, médiane (demi-tons) | 12,0 | 7,00 | 9,00 | 7,00 | 1,06 |
| attaques multi-notes dans les empilements les plus vus de la banque | 0,60 | 0,70 | 0,46 | 1,00 | 1,04 |
| tierce présente | 0,62 | 0,39 | 0,49 | 0,43 | 1,97 |
| septième présente | 0,00 | 0,04 | 0,14 | 0,29 | 2,30 |
| fondamentale présente | 0,76 | 0,75 | 0,66 | 0,44 | 1,16 |
| tierce et septième ensemble | 0,00 | 0,02 | 0,09 | 0,25 | 2,02 |
| tension diatonique présente | 0,32 | 0,12 | 0,07 | 0,09 | 2,43 |
| intervalles à la fondamentale présents | distribution | d 0,37 | d 0,40 | d 1,00 | 1,72 |
| registre moyen d'un voicing, médiane (MIDI) | 58,3 | 55,3 | 56,5 | 48,3 | 0,81 |
| note la plus grave, médiane (MIDI) | 52,0 | 50,0 | 50,0 | 45,0 | 0,66 |
| note la plus aiguë, médiane (MIDI) | 64,0 | 60,0 | 64,0 | 53,0 | 0,75 |
| durée médiane (temps) | 0,50 | 0,48 | 0,42 | 0,50 | 0,14 |
| durée / écart à l'attaque suivante, médiane | 1,00 | 1,02 | 0,98 | 0,99 | 0,07 |
| part d'attaques détachées (< 0,5) | 0,00 | 0,04 | 0,20 | 0,08 | 0,61 |
| vélocité moyenne (MIDI) | 82,3 | — | 88,3 | 103 | 1,63 |
| vélocité, écart type (MIDI) | 16,2 | — | 23,3 | 17,9 | 1,83 |
| notes fantômes (< 60 % de la médiane) | 0,04 | — | 0,05 | 0,04 | 0,34 |

**batterie**

| métrique | généré | `gmd` | `lmd` | `rwc` | écart |
|---|---|---|---|---|---|
| coups par mesure : kick (coups) | 2,25 | 3,60 | 2,03 | 2,97 | 0,51 |
| coups par mesure : snare (coups) | 4,64 | 3,72 | 2,34 | 3,61 | 0,54 |
| coups par mesure : sidestick (coups) | 0,00 | 0,09 | 0,26 | 0,01 | 0,20 |
| coups par mesure : hat_closed (coups) | 2,44 | 2,88 | 4,21 | 3,51 | 0,57 |
| coups par mesure : hat_pedal (coups) | 0,80 | 1,75 | 0,59 | 0,08 | 0,68 |
| coups par mesure : hat_open (coups) | 0,00 | 0,77 | 0,89 | 1,25 | 2,90 |
| coups par mesure : ride (coups) | 2,98 | 2,51 | 1,00 | 0,96 | 1,29 |
| coups par mesure : ride_bell (coups) | 0,00 | 0,18 | 0,14 | 0,00 | 0,43 |
| coups par mesure : crash (coups) | 0,00 | 0,55 | 0,55 | 0,74 | 3,70 |
| coups par mesure : tom (coups) | 1,40 | 1,45 | 0,51 | 0,36 | 1,81 |
| probabilité par pas : kick | vecteur | d 0,09 | d 0,06 | d 0,10 | 0,44 |
| probabilité par pas : snare | vecteur | d 0,08 | d 0,14 | d 0,18 | 0,62 |
| probabilité par pas : hat_closed | vecteur | d 0,06 | d 0,13 | d 0,16 | 0,64 |
| probabilité par pas : hat_pedal | vecteur | d 0,07 | d 0,06 | d 0,05 | 0,46 |
| probabilité par pas : hat_open | vecteur | d 0,04 | d 0,06 | d 0,08 | 2,23 |
| probabilité par pas : ride | vecteur | d 0,08 | d 0,14 | d 0,13 | 1,26 |
| rôle qui porte la pulsation | distribution | d 0,13 | d 0,39 | d 0,38 | 0,80 |
| figure de la pulsation | distribution | d 0,33 | d 0,05 | d 0,26 | 0,55 |
| mesures couvertes par les motifs de grosse caisse de la banque | 0,42 | 0,31 | 0,72 | 0,40 | 0,81 |
| mesures couvertes par les motifs de caisse claire de la banque | 0,56 | 0,46 | 0,75 | 0,68 | 0,61 |
| mesures couvertes par les couples grosse caisse / caisse claire de la banque | 0,17 | 0,11 | 0,45 | — | 0,69 |
| répétition du couple grosse caisse / caisse claire (retards 1, 2, 4, 8) | vecteur | d 0,07 | d 0,48 | d 0,41 | 2,74 |
| vélocité moyenne : kick (MIDI) | 101 | 70,5 | 105 | 93,2 | 0,66 |
| vélocité moyenne : snare (MIDI) | 85,7 | 81,2 | 100 | 102 | 0,64 |
| vélocité moyenne : hat_closed (MIDI) | 63,1 | 74,8 | 84,8 | 67,3 | 1,21 |
| vélocité moyenne : hat_pedal (MIDI) | 78,3 | 74,5 | 88,5 | — | 0,64 |
| vélocité moyenne : hat_open (MIDI) | — | 66,8 | 89,8 | 86,7 | — |
| vélocité moyenne : ride (MIDI) | 77,9 | 71,2 | 91,1 | 81,8 | 1,07 |
| vélocité moyenne : crash (MIDI) | — | 85,0 | 92,9 | 98,5 | — |
| vélocité moyenne : tom (MIDI) | 80,8 | 81,9 | 96,6 | 90,7 | 0,87 |

**mise en place, tempo, swing**

| métrique | généré | `gmd` | `guitarset` | `lmd` | `rwc` | écart |
|---|---|---|---|---|---|---|
| tempo, médiane (BPM) | 106 | 100 | 124 | 118 | 120 | 0,45 |
| graines dans la plage p10–p90 de la référence | 1,00 | 0,80 | 0,80 | 0,80 | 0,80 | 1,27 |
| position de la croche retardée, médiane | 0,52 | 0,52 | 0,55 | 0,50 | 0,50 | 0,27 |
| pièces en grille ternaire | 0,00 | 0,13 | 0,08 | 0,07 | 0,00 | 0,22 |
| comping : écart à la grille, écart type (ms) | 1,85 | — | 27,4 | — | — | 4,00 |
| comping : écart à la grille, médiane (ms) | -5,21 | — | 8,14 | — | — | 2,57 |
| batterie : écart à la grille, écart type (ms) | 9,69 | 30,4 | — | — | — | 4,00 |
| batterie : écart à la grille, médiane (ms) | -2,27 | -3,41 | — | — | — | 0,22 |
| kick : écart médian à la grille (ms) | -4,10 | -6,10 | — | — | — | 0,50 |
| snare : écart médian à la grille (ms) | -3,00 | -3,70 | — | — | — | 0,11 |
| hat_closed : écart médian à la grille (ms) | -7,40 | -7,40 | — | — | — | 0,00 |

## `baiao` — profil `gmd_latin_brazilian_baiao`

Distance moyenne **0,92** (grille par défaut), 0,89 (grille utilisateur). Tempos générés 95–110 BPM, 0 graines sur 16 détectées ternaires. Percussion hors rôles GMD : 24 % des coups (hauteurs 80, 81, 68).

### Distance par couche et par source

| couche | `gmd` | couche | grille utilisateur |
|---|---|---|---|
| basse | — | **—** | — |
| comping | — | **—** | — |
| batterie | 1,36 (28) | **1,36** | 1,29 |
| mise en place, tempo, swing | 0,48 (9) | **0,48** | 0,48 |

Entre parenthèses : nombre de métriques comparées à cette source.

### Les plus grands écarts

1. **mise en place, tempo, swing — batterie : écart à la grille, écart type** (écart : 4,70 × l'écart typique entre deux styles) : généré 5,06 ms, cible 26,4 ms (gmd) ; valeur par source : gmd 26,4.
   Réglé par : `harmonium/profiles/gmd_latin_brazilian_baiao/profile.toml` → `performance.tracks.PercussionHigh.voices` (7 entrées) ; `harmonium/profiles/gmd_latin_brazilian_baiao/profile.toml` → `performance.tracks.PercussionLow.voices` (1 entrées).
2. **batterie — vélocité moyenne : tom** (écart : 3,02 × l'écart typique entre deux styles) : généré 55,4 MIDI, cible 86,2 MIDI (gmd) ; valeur par source : gmd 86,2.
   Réglé par : `harmonium/profiles/gmd_latin_brazilian_baiao/percussion.toml` → `voices` (12 entrées (kick, hat, pedal, ride, sidestick, snare…)) ; `harmonium/profiles/gmd_latin_brazilian_baiao/dynamics.toml` → `percussion_velocity` ([[0.0, 0.7], [0.5, 1.0], [1.0, 1.3]]).
3. **batterie — vélocité moyenne : kick** (écart : 2,33 × l'écart typique entre deux styles) : généré 86,7 MIDI, cible 37,4 MIDI (gmd) ; valeur par source : gmd 37,4.
   Réglé par : `harmonium/profiles/gmd_latin_brazilian_baiao/percussion.toml` → `voices` (12 entrées (kick, hat, pedal, ride, sidestick, snare…)) ; `harmonium/profiles/gmd_latin_brazilian_baiao/dynamics.toml` → `percussion_velocity` ([[0.0, 0.7], [0.5, 1.0], [1.0, 1.3]]).
4. **batterie — coups par mesure : snare** (écart : 2,21 × l'écart typique entre deux styles) : généré 4,22 coups, cible 10,1 coups (gmd) ; valeur par source : gmd 10,1.
   Réglé par : `harmonium/profiles/gmd_latin_brazilian_baiao/percussion.toml` → `patterns` (9 entrées) ; `harmonium/profiles/gmd_latin_brazilian_baiao/percussion.toml` → `phrases` (18 entrées) ; `harmonium/profiles/gmd_latin_brazilian_baiao/percussion.toml` → `voices` (12 entrées (kick, hat, pedal, ride, sidestick, snare…)) ; `harmonium/profiles/gmd_latin_brazilian_baiao/dynamics.toml` → `percussion_intensity` ([[0.0, -1.0], [0.5, 0.0], [1.0, 1.0]]) ; `harmonium/profiles/gmd_latin_brazilian_baiao/dynamics.toml` → `density_percussion` ([[0.0, -1.0], [0.5, 0.0], [1.0, 1.0]]) ; `harmonium/profiles/gmd_latin_brazilian_baiao/session.toml` → `variants[group=kit]` (4 entrées (standard, salle, jazz, balais)).
5. **batterie — coups par mesure : hat_pedal** (écart : 2,06 × l'écart typique entre deux styles) : généré 1,68 coups, cible 3,58 coups (gmd) ; valeur par source : gmd 3,58.
   Réglé par : `harmonium/profiles/gmd_latin_brazilian_baiao/percussion.toml` → `patterns` (9 entrées) ; `harmonium/profiles/gmd_latin_brazilian_baiao/percussion.toml` → `phrases` (18 entrées) ; `harmonium/profiles/gmd_latin_brazilian_baiao/percussion.toml` → `voices` (12 entrées (kick, hat, pedal, ride, sidestick, snare…)) ; `harmonium/profiles/gmd_latin_brazilian_baiao/dynamics.toml` → `percussion_intensity` ([[0.0, -1.0], [0.5, 0.0], [1.0, 1.0]]) ; `harmonium/profiles/gmd_latin_brazilian_baiao/dynamics.toml` → `density_percussion` ([[0.0, -1.0], [0.5, 0.0], [1.0, 1.0]]) ; `harmonium/profiles/gmd_latin_brazilian_baiao/session.toml` → `variants[group=kit]` (4 entrées (standard, salle, jazz, balais)).

Grille utilisateur, plus grands écarts : mise en place, tempo, swing — batterie : écart à la grille, écart type (4,70) ; batterie — vélocité moyenne : tom (2,78) ; batterie — vélocité moyenne : kick (2,36) ; batterie — coups par mesure : snare (2,19) ; batterie — coups par mesure : hat_pedal (2,07).

### Métriques : généré et références (grille par défaut)

Cellules : valeur de la source ; `d x` = distance de la distribution ou du vecteur au généré ; « écart » = moyenne des écarts normalisés sur les sources.


**batterie**

| métrique | généré | `gmd` | écart |
|---|---|---|---|
| coups par mesure : kick (coups) | 4,34 | 5,44 | 0,74 |
| coups par mesure : snare (coups) | 4,22 | 10,1 | 2,21 |
| coups par mesure : sidestick (coups) | 0,91 | 1,39 | 0,81 |
| coups par mesure : hat_closed (coups) | 4,27 | 1,43 | 1,47 |
| coups par mesure : hat_pedal (coups) | 1,68 | 3,58 | 2,06 |
| coups par mesure : hat_open (coups) | 0,00 | 0,13 | 0,39 |
| coups par mesure : ride (coups) | 3,53 | 4,51 | 0,85 |
| coups par mesure : ride_bell (coups) | 0,00 | 0,48 | 1,93 |
| coups par mesure : crash (coups) | 0,00 | 0,05 | 0,32 |
| coups par mesure : tom (coups) | 0,81 | 0,77 | 0,11 |
| probabilité par pas : kick | vecteur | d 0,07 | 0,37 |
| probabilité par pas : snare | vecteur | d 0,36 | 1,66 |
| probabilité par pas : hat_closed | vecteur | d 0,18 | 0,98 |
| probabilité par pas : hat_pedal | vecteur | d 0,12 | 0,89 |
| probabilité par pas : hat_open | vecteur | d 0,01 | 0,31 |
| probabilité par pas : ride | vecteur | d 0,06 | 0,70 |
| rôle qui porte la pulsation | distribution | d 0,32 | 0,85 |
| figure de la pulsation | distribution | d 0,33 | 0,84 |
| mesures couvertes par les motifs de grosse caisse de la banque | 0,98 | 0,77 | 0,85 |
| mesures couvertes par les motifs de caisse claire de la banque | 0,41 | 0,34 | 0,28 |
| mesures couvertes par les couples grosse caisse / caisse claire de la banque | 0,01 | 0,12 | 0,47 |
| répétition du couple grosse caisse / caisse claire (retards 1, 2, 4, 8) | vecteur | d 0,22 | 1,92 |
| vélocité moyenne : kick (MIDI) | 86,7 | 37,4 | 2,33 |
| vélocité moyenne : snare (MIDI) | 56,6 | 43,3 | 0,72 |
| vélocité moyenne : hat_closed (MIDI) | 72,4 | 51,0 | 2,06 |
| vélocité moyenne : hat_pedal (MIDI) | 83,4 | 66,3 | 1,55 |
| vélocité moyenne : ride (MIDI) | 68,8 | 65,4 | 0,46 |
| vélocité moyenne : tom (MIDI) | 55,4 | 86,2 | 3,01 |

**mise en place, tempo, swing**

| métrique | généré | `gmd` | écart |
|---|---|---|---|
| tempo, médiane (BPM) | 103 | 95,0 | 0,30 |
| graines dans la plage p10–p90 de la référence | 0,75 | 0,80 | 0,20 |
| position de la croche retardée, médiane | 0,47 | 0,48 | 0,15 |
| pièces en grille ternaire | 0,00 | 0,00 | 0,00 |
| batterie : écart à la grille, écart type (ms) | 5,06 | 26,4 | 4,00 |
| batterie : écart à la grille, médiane (ms) | -16,1 | -15,9 | 0,03 |
| kick : écart médian à la grille (ms) | -17,2 | -11,8 | 1,34 |
| snare : écart médian à la grille (ms) | -16,8 | -15,8 | 0,16 |
| hat_closed : écart médian à la grille (ms) | -14,4 | -14,5 | 0,01 |
