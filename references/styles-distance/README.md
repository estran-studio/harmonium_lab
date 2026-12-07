# Distance du généré à la banque de référence (021, L3)

Moteur `18764f4` (`TUNING_VERSION` 35), 16 graines × 48 mesures par profil, hors ligne et sans audio ; banque : `references/styles` (L1-021-1, L2-021-1). Lecture, constats et recommandations : [`LECTURE.md`](LECTURE.md).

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
| 1 | `baiao` | `gmd_latin_brazilian_baiao` | 1,68 | 1,98 | 1,70 | 0,87 | **1,55** | 1,58 | 24 % | comping : notes fantômes (< 60 % de la médiane) |
| 2 | `afrocuban` | `gmd_afrocuban` | 1,43 | 1,45 | 2,16 | 1,09 | **1,53** | 1,51 | 51 % | batterie : coups par mesure : ride_bell |
| 3 | `ballad` | `wjazzd_ballad` | 1,46 | 1,64 | 1,71 | 1,19 | **1,50** | 1,51 | 0 % | comping : tierce et septième ensemble |
| 4 | `reggae` | `gmd_reggae` | 1,50 | 1,70 | 1,49 | 1,01 | **1,42** | 1,44 | 0 % | comping : notes fantômes (< 60 % de la médiane) |
| 5 | `samba` | `gmd_latin_brazilian_samba` | 1,25 | 1,69 | 1,41 | 1,10 | **1,36** | 1,37 | 62 % | comping : tierce et septième ensemble |
| 6 | `jazz_waltz` | `gmd_jazz_waltz` | 1,02 | 1,69 | 1,83 | 0,88 | **1,36** | 1,31 | 0 % | comping : tierce et septième ensemble |
| 7 | `bossa` | `gmd_latin_brazilian_bossa` | 1,11 | 1,20 | 2,14 | 0,81 | **1,31** | 1,30 | 0 % | comping : tierce et septième ensemble |
| 8 | `funk` | `gmd_funk` | 1,43 | 1,46 | 1,61 | 0,73 | **1,31** | 1,33 | 0 % | comping : tierce et septième ensemble |
| 9 | `swing` | `wjazzd_swing` | 0,87 | 1,78 | 1,39 | 0,98 | **1,26** | 1,17 | 0 % | comping : tension diatonique présente |
| 10 | `pop` | `gmd_pop` | 1,14 | 1,33 | 1,46 | 0,81 | **1,19** | 1,23 | 0 % | comping : notes fantômes (< 60 % de la médiane) |
| 11 | `blues_shuffle` | `gmd_blues_shuffle` | 1,29 | 1,33 | 1,62 | 0,47 | **1,18** | 1,15 | 0 % | comping : tierce et septième ensemble |
| 12 | `rock` | `gmd_rock` | 1,26 | 1,00 | 1,47 | 0,76 | **1,12** | 1,15 | 0 % | comping : fondamentale présente |
| 13 | `soul` | `gmd_soul` | 1,30 | 1,38 | 1,22 | 0,45 | **1,09** | 1,08 | 0 % | comping : tierce et septième ensemble |

`*` : couche sans source directe admise, mesurée contre un proxy.

Distance moyenne par couche sur les styles : basse 1,29 ; comping 1,51 ; batterie 1,63 ; mise en place, tempo, swing 0,86.


## `baiao` — profil `gmd_latin_brazilian_baiao`

Distance moyenne **1,55** (grille par défaut), 1,58 (grille utilisateur). Tempos générés 95–110 BPM, 0 graines sur 16 détectées ternaires. Percussion hors rôles GMD : 24 % des coups (hauteurs 80, 81, 68). Accords du moteur non analysés : 0.

### Distance par couche et par source

| couche | `gmd` | `groove2groove` | couche | grille utilisateur |
|---|---|---|---|---|
| basse | — | 1,68 (19) | **1,68** | 1,68 |
| comping | — | 1,98 (25) | **1,98** | 2,07 |
| batterie | 1,55 (28) | 1,85 (25) | **1,70** | 1,70 |
| mise en place, tempo, swing | 0,28 (9) | 1,45 (8) | **0,87** | 0,86 |

Entre parenthèses : nombre de métriques comparées à cette source.

### Les plus grands écarts

1. **comping — notes fantômes (< 60 % de la médiane)** (écart : 5,67 × l'écart typique entre deux styles) : généré 0,12, cible 0,03 (groove2groove) ; valeur par source : groove2groove 0,03.
   Réglé par : `harmonium/profiles/gmd_latin_brazilian_baiao/profile.toml` → `accompaniment.chords.comping` (9 entrées).
2. **comping — part d'anticipations (dernière croche)** (écart : 5,36 × l'écart typique entre deux styles) : généré 0,17, cible 0,05 (groove2groove) ; valeur par source : groove2groove 0,05.
   Réglé par : `harmonium/profiles/gmd_latin_brazilian_baiao/profile.toml` → `accompaniment.chords.comping` (9 entrées) ; `harmonium/profiles/gmd_latin_brazilian_baiao/profile.toml` → `accompaniment.chords.patterns` (1 entrées) ; `harmonium/profiles/gmd_latin_brazilian_baiao/profile.toml` → `accompaniment.chords.phrases` (9 entrées) ; `harmonium/profiles/gmd_latin_brazilian_baiao/profile.toml` → `accompaniment.chords.default_pattern` (0).
3. **comping — tierce présente** (écart : 5,28 × l'écart typique entre deux styles) : généré 0,96, cible 0,56 (groove2groove) ; valeur par source : groove2groove 0,56.
   Réglé par : `harmonium/profiles/gmd_latin_brazilian_baiao/profile.toml` → `accompaniment.chords.voicing` ('drop2').
4. **comping — fondamentale présente** (écart : 4,82 × l'écart typique entre deux styles) : généré 0,86, cible 0,45 (groove2groove) ; valeur par source : groove2groove 0,45.
   Réglé par : `harmonium/profiles/gmd_latin_brazilian_baiao/profile.toml` → `accompaniment.chords.voicing` ('drop2').
5. **comping — probabilité d'attaque par pas** (écart : 4,29 × l'écart typique entre deux styles) : écart moyen 0,94 vs groove2groove ; plus grands écarts : pas 9 : généré 0,00 pour cible 1,84; pas 1 : généré 0,00 pour cible 1,83; pas 5 : généré 0,00 pour cible 1,83.
   Réglé par : `harmonium/profiles/gmd_latin_brazilian_baiao/profile.toml` → `accompaniment.chords.comping` (9 entrées) ; `harmonium/profiles/gmd_latin_brazilian_baiao/profile.toml` → `accompaniment.chords.patterns` (1 entrées) ; `harmonium/profiles/gmd_latin_brazilian_baiao/profile.toml` → `accompaniment.chords.phrases` (9 entrées) ; `harmonium/profiles/gmd_latin_brazilian_baiao/profile.toml` → `accompaniment.chords.default_pattern` (0).

Grille utilisateur, plus grands écarts : comping — tierce présente (4,93) ; comping — tierce et septième ensemble (4,92) ; comping — part d'anticipations (dernière croche) (4,46) ; comping — probabilité d'attaque par pas (4,31) ; batterie — coups par mesure : hat_pedal (4,01).

### Métriques : généré et références (grille par défaut)

Cellules : valeur de la source ; `d x` = distance de la distribution ou du vecteur au généré ; « écart » = moyenne des écarts normalisés sur les sources.


**basse**

| métrique | généré | `groove2groove` | écart |
|---|---|---|---|
| notes par mesure (moyenne) (notes) | 5,06 | 7,53 | 2,02 |
| probabilité d'attaque par pas | vecteur | d 0,22 | 1,53 |
| mesures couvertes par les motifs x/. de la banque | 0,02 | 0,96 | 3,76 |
| répétition du rythme (retards 1, 2, 4, 8) | vecteur | d 0,51 | 2,39 |
| répétition rythme + contour (retards 1, 2, 4, 8) | vecteur | d 0,10 | 0,54 |
| degrés au premier temps | distribution | d 0,26 | 1,26 |
| degrés aux autres temps | distribution | d 0,28 | 1,20 |
| degrés hors temps | distribution | d 0,31 | 1,63 |
| intervalle à la fondamentale | distribution | d 0,22 | 1,16 |
| approche de l'accord suivant | distribution | d 0,49 | 3,00 |
| arrivée sur un changement d'accord | distribution | d 0,27 | 1,15 |
| intervalles mélodiques | distribution | d 0,46 | 1,46 |
| registre, médiane (MIDI) | 41,0 | 40,0 | 0,26 |
| registre, étendue p5–p95 (demi-tons) | 16,0 | 21,0 | 1,07 |
| durée médiane (temps) | 0,50 | 0,30 | 0,91 |
| durée / temps jusqu'à l'attaque suivante, médiane | 0,97 | 0,60 | 3,52 |
| part de notes détachées (< 0,5) | 0,15 | 0,17 | 0,33 |
| vélocité moyenne (MIDI) | 83,2 | 59,1 | 2,45 |
| vélocité, écart type (MIDI) | 15,0 | 5,58 | 2,26 |

**comping**

| métrique | généré | `groove2groove` | écart |
|---|---|---|---|
| attaques par mesure (moyenne) (attaques) | 3,84 | 18,9 | 4,00 |
| probabilité d'attaque par pas | vecteur | d 0,94 | 4,00 |
| mesures couvertes par les motifs x/. de la banque | 0,30 | 0,95 | 2,59 |
| part d'attaques hors temps | 0,53 | 0,79 | 2,68 |
| part d'anticipations (dernière croche) | 0,17 | 0,05 | 4,00 |
| répétition du rythme (retards 1, 2, 4, 8) | vecteur | d 0,48 | 2,29 |
| répétition rythme + classes de hauteur (retards 1, 2, 4, 8) | vecteur | d 0,12 | 1,27 |
| notes par attaque | distribution | d 0,57 | 2,40 |
| étendue d'un voicing, médiane (demi-tons) | 15,0 | 3,00 | 2,99 |
| attaques multi-notes dans les empilements les plus vus de la banque | 0,11 | 0,69 | 2,30 |
| tierce présente | 0,96 | 0,56 | 4,00 |
| septième présente | 0,55 | 0,45 | 0,95 |
| fondamentale présente | 0,86 | 0,45 | 4,00 |
| tierce et septième ensemble | 0,54 | 0,29 | 3,43 |
| tension diatonique présente | 0,04 | 0,06 | 0,38 |
| intervalles à la fondamentale présents | distribution | d 1,07 | 2,61 |
| registre moyen d'un voicing, médiane (MIDI) | 54,2 | 58,5 | 0,71 |
| note la plus grave, médiane (MIDI) | 50,0 | 56,0 | 1,08 |
| note la plus aiguë, médiane (MIDI) | 64,0 | 63,0 | 0,15 |
| durée médiane (temps) | 0,50 | 0,24 | 1,89 |
| durée / écart à l'attaque suivante, médiane | 0,75 | 1,10 | 2,35 |
| part d'attaques détachées (< 0,5) | 0,19 | 0,20 | 0,08 |
| vélocité moyenne (MIDI) | 68,8 | 56,1 | 1,54 |
| vélocité, écart type (MIDI) | 15,3 | 14,3 | 0,37 |
| notes fantômes (< 60 % de la médiane) | 0,12 | 0,03 | 4,00 |

**batterie**

| métrique | généré | `gmd` | `groove2groove` | écart |
|---|---|---|---|---|
| coups par mesure : kick (coups) | 4,34 | 5,44 | 0,00 | 2,76 |
| coups par mesure : snare (coups) | 4,22 | 10,1 | 2,46 | 2,67 |
| coups par mesure : sidestick (coups) | 0,91 | 1,39 | 0,00 | 1,58 |
| coups par mesure : hat_closed (coups) | 4,27 | 1,43 | 7,56 | 1,56 |
| coups par mesure : hat_pedal (coups) | 1,68 | 3,58 | 0,00 | 3,88 |
| coups par mesure : hat_open (coups) | 0,00 | 0,13 | 0,00 | 0,25 |
| coups par mesure : ride (coups) | 3,53 | 4,51 | 0,00 | 2,51 |
| coups par mesure : ride_bell (coups) | 0,00 | 0,48 | 0,00 | 1,96 |
| coups par mesure : crash (coups) | 0,00 | 0,05 | 0,00 | 0,19 |
| coups par mesure : tom (coups) | 0,81 | 0,77 | 2,00 | 1,44 |
| probabilité par pas : kick | vecteur | d 0,07 | d 0,27 | 1,60 |
| probabilité par pas : snare | vecteur | d 0,36 | d 0,31 | 2,47 |
| probabilité par pas : hat_closed | vecteur | d 0,18 | d 0,38 | 1,54 |
| probabilité par pas : hat_pedal | vecteur | d 0,12 | d 0,11 | 1,44 |
| probabilité par pas : hat_open | vecteur | d 0,01 | d 0,00 | 0,14 |
| probabilité par pas : ride | vecteur | d 0,06 | d 0,22 | 2,49 |
| rôle qui porte la pulsation | distribution | d 0,32 | d 0,45 | 1,01 |
| figure de la pulsation | distribution | d 0,33 | d 1,00 | 1,89 |
| mesures couvertes par les motifs de grosse caisse de la banque | 0,98 | 0,77 | 1,00 | 2,42 |
| mesures couvertes par les motifs de caisse claire de la banque | 0,41 | 0,34 | 0,99 | 1,28 |
| mesures couvertes par les couples grosse caisse / caisse claire de la banque | 0,01 | 0,12 | 0,99 | 2,23 |
| répétition du couple grosse caisse / caisse claire (retards 1, 2, 4, 8) | vecteur | d 0,22 | d 0,38 | 1,68 |
| vélocité moyenne : kick (MIDI) | 86,7 | 37,4 | — | 3,32 |
| vélocité moyenne : snare (MIDI) | 56,6 | 43,3 | 67,8 | 1,07 |
| vélocité moyenne : hat_closed (MIDI) | 72,4 | 51,0 | 68,8 | 1,70 |
| vélocité moyenne : hat_pedal (MIDI) | 83,4 | 66,3 | — | 1,99 |
| vélocité moyenne : ride (MIDI) | 68,8 | 65,4 | — | 0,47 |
| vélocité moyenne : tom (MIDI) | 55,4 | 86,2 | 43,4 | 2,26 |

**mise en place, tempo, swing**

| métrique | généré | `gmd` | `groove2groove` | écart |
|---|---|---|---|---|
| tempo, médiane (BPM) | 103 | 95,0 | 95,0 | 0,35 |
| graines dans la plage p10–p90 de la référence | 0,75 | 0,80 | 0,80 | 1,70 |
| position de la croche retardée, médiane | 0,47 | 0,48 | 0,50 | 0,29 |
| pièces en grille ternaire | 0,00 | 0,00 | 0,00 | 0,00 |
| comping : écart à la grille, écart type (ms) | 2,43 | — | 22,5 | 1,64 |
| comping : écart à la grille, médiane (ms) | -14,8 | — | -5,26 | 2,57 |
| batterie : écart à la grille, écart type (ms) | 5,06 | 26,4 | — | 1,90 |
| batterie : écart à la grille, médiane (ms) | -16,1 | -15,9 | — | 0,02 |
| kick : écart médian à la grille (ms) | -17,2 | -11,8 | — | 0,42 |
| snare : écart médian à la grille (ms) | -16,8 | -15,8 | — | 0,10 |
| hat_closed : écart médian à la grille (ms) | -14,4 | -14,5 | — | 0,02 |
| comping − caisse claire, médiane (ms) | 2,34 | — | -5,26 | 2,43 |
| comping − caisse claire, écart type (ms) | 2,01 | — | 10,9 | 0,97 |

## `afrocuban` — profil `gmd_afrocuban`

Distance moyenne **1,53** (grille par défaut), 1,51 (grille utilisateur). Tempos générés 105–128 BPM, 6 graines sur 16 détectées ternaires. Percussion hors rôles GMD : 51 % des coups (hauteurs 82, 75, 64, 63, 62, 56, 61, 74). Accords du moteur non analysés : 0.

### Distance par couche et par source

| couche | `gmd` | `groove2groove` | `lmd` | couche | grille utilisateur |
|---|---|---|---|---|---|
| basse | — | 0,93 (19) | 1,93 (19) | **1,43** | 1,43 |
| comping | — | 1,23 (25) | 1,68 (25) | **1,45** | 1,43 |
| batterie | 1,40 (26) | 2,32 (26) | 2,77 (26) | **2,16** | 2,15 |
| mise en place, tempo, swing | 0,37 (8) | 1,53 (10) | 1,36 (4) | **1,09** | 1,03 |

Entre parenthèses : nombre de métriques comparées à cette source.

### Les plus grands écarts

1. **batterie — coups par mesure : ride_bell** (écart : 20,8 × l'écart typique entre deux styles) : généré 3,26 coups, cible 1,55 coups (gmd) ; valeur par source : gmd 1,55, groove2groove 0,47, lmd 0,11.
   Réglé par : `harmonium/profiles/gmd_afrocuban/percussion.toml` → `patterns` (36 entrées) ; `harmonium/profiles/gmd_afrocuban/percussion.toml` → `phrases` (72 entrées) ; `harmonium/profiles/gmd_afrocuban/percussion.toml` → `voices` (22 entrées (kick, hat_pedal, hat_closed, ride, ride_bell, snare…)) ; `harmonium/profiles/gmd_afrocuban/dynamics.toml` → `percussion_intensity` ([[0.0, -1.0], [0.5, 0.0], [1.0, 1.0]]) ; `harmonium/profiles/gmd_afrocuban/dynamics.toml` → `density_percussion` ([[0.0, 0.0], [1.0, 0.0]]) ; `harmonium/profiles/gmd_afrocuban/session.toml` → `variants[group=kit]` (4 entrées (standard, room, power, jazz)).
2. **comping — tierce et septième ensemble** (écart : 8,92 × l'écart typique entre deux styles) : généré 0,81, cible 0,22 (groove2groove) ; valeur par source : groove2groove 0,22, lmd 0,11.
   Réglé par : `harmonium/profiles/gmd_afrocuban/profile.toml` → `accompaniment.chords.voicing` ('drop2') ; `harmonium/profiles/gmd_afrocuban/profile.toml` → `accompaniment.chords.color` (table de 2 champs).
3. **comping — septième présente** (écart : 5,47 × l'écart typique entre deux styles) : généré 0,84, cible 0,39 (groove2groove) ; valeur par source : groove2groove 0,39, lmd 0,21.
   Réglé par : `harmonium/profiles/gmd_afrocuban/profile.toml` → `accompaniment.chords.voicing` ('drop2') ; `harmonium/profiles/gmd_afrocuban/profile.toml` → `accompaniment.chords.color` (table de 2 champs).
4. **mise en place, tempo, swing — comping : écart à la grille, médiane** (écart : 5,22 × l'écart typique entre deux styles) : généré -19,3 ms, cible 0,00 ms (groove2groove) ; valeur par source : groove2groove 0,00.
   Réglé par : `harmonium/profiles/gmd_afrocuban/profile.toml` → `performance.tracks.Chords.offsets` (16 valeurs) ; `harmonium/profiles/gmd_afrocuban/profile.toml` → `performance.tracks.Chords.jitter` (0.02).
5. **basse — registre, étendue p5–p95** (écart : 4,70 × l'écart typique entre deux styles) : généré 10,0 demi-tons, cible 18,0 demi-tons (groove2groove) ; valeur par source : groove2groove 18,0, lmd 46,0.
   Réglé par : `harmonium/profiles/gmd_afrocuban/profile.toml` → `accompaniment.bass.low` (35) ; `harmonium/profiles/gmd_afrocuban/profile.toml` → `accompaniment.bass.high` (46) ; `harmonium/profiles/gmd_afrocuban/profile.toml` → `accompaniment.bass.walk_low` (28) ; `harmonium/profiles/gmd_afrocuban/profile.toml` → `accompaniment.bass.walk_high` (53).

Grille utilisateur, plus grands écarts : batterie — coups par mesure : ride_bell (10,4) ; comping — tierce et septième ensemble (6,92) ; mise en place, tempo, swing — comping : écart à la grille, médiane (5,53) ; comping — tierce présente (4,96) ; basse — registre, étendue p5–p95 (4,92).

### Métriques : généré et références (grille par défaut)

Cellules : valeur de la source ; `d x` = distance de la distribution ou du vecteur au généré ; « écart » = moyenne des écarts normalisés sur les sources.


**basse**

| métrique | généré | `groove2groove` | `lmd` | écart |
|---|---|---|---|---|
| notes par mesure (moyenne) (notes) | 4,30 | 3,86 | 5,82 | 0,80 |
| probabilité d'attaque par pas | vecteur | d 0,16 | d 0,25 | 1,43 |
| mesures couvertes par les motifs x/. de la banque | 0,01 | 0,40 | 0,64 | 1,85 |
| répétition du rythme (retards 1, 2, 4, 8) | vecteur | d 0,08 | d 0,49 | 1,36 |
| répétition rythme + contour (retards 1, 2, 4, 8) | vecteur | d 0,02 | d 0,40 | 1,10 |
| degrés au premier temps | distribution | d 0,33 | d 0,51 | 2,09 |
| degrés aux autres temps | distribution | d 0,45 | d 0,38 | 1,78 |
| degrés hors temps | distribution | d 0,21 | d 0,40 | 1,62 |
| intervalle à la fondamentale | distribution | d 0,24 | d 0,21 | 1,20 |
| approche de l'accord suivant | distribution | d 0,50 | d 0,66 | 3,51 |
| arrivée sur un changement d'accord | distribution | d 0,58 | d 0,70 | 2,69 |
| intervalles mélodiques | distribution | d 0,27 | d 0,27 | 0,85 |
| registre, médiane (MIDI) | 41,0 | 37,0 | 41,0 | 0,53 |
| registre, étendue p5–p95 (demi-tons) | 10,0 | 18,0 | 46,0 | 2,85 |
| durée médiane (temps) | 0,50 | 0,70 | 0,34 | 0,82 |
| durée / temps jusqu'à l'attaque suivante, médiane | 0,91 | 0,87 | 0,71 | 1,14 |
| part de notes détachées (< 0,5) | 0,14 | 0,06 | 0,27 | 1,78 |
| vélocité moyenne (MIDI) | 87,8 | 83,6 | 99,1 | 0,79 |
| vélocité, écart type (MIDI) | 13,3 | 12,3 | 24,0 | 1,40 |

**comping**

| métrique | généré | `groove2groove` | `lmd` | écart |
|---|---|---|---|---|
| attaques par mesure (moyenne) (attaques) | 3,96 | 6,45 | 8,36 | 0,98 |
| probabilité d'attaque par pas | vecteur | d 0,16 | d 0,36 | 1,19 |
| mesures couvertes par les motifs x/. de la banque | 0,10 | 0,27 | 0,56 | 1,43 |
| part d'attaques hors temps | 0,49 | 0,65 | 0,56 | 1,14 |
| part d'anticipations (dernière croche) | 0,09 | 0,12 | 0,13 | 1,98 |
| répétition du rythme (retards 1, 2, 4, 8) | vecteur | d 0,14 | d 0,32 | 1,09 |
| répétition rythme + classes de hauteur (retards 1, 2, 4, 8) | vecteur | d 0,11 | d 0,08 | 1,03 |
| notes par attaque | distribution | d 0,81 | d 0,82 | 3,42 |
| étendue d'un voicing, médiane (demi-tons) | 15,0 | 12,0 | 9,00 | 1,12 |
| attaques multi-notes dans les empilements les plus vus de la banque | 0,02 | 0,43 | 0,49 | 1,60 |
| tierce présente | 0,97 | 0,48 | 0,65 | 4,00 |
| septième présente | 0,84 | 0,39 | 0,21 | 4,00 |
| fondamentale présente | 0,85 | 0,43 | 0,62 | 3,35 |
| tierce et septième ensemble | 0,81 | 0,22 | 0,11 | 4,00 |
| tension diatonique présente | 0,05 | 0,11 | 0,13 | 1,39 |
| intervalles à la fondamentale présents | distribution | d 0,99 | d 0,78 | 2,16 |
| registre moyen d'un voicing, médiane (MIDI) | 63,5 | 64,0 | 60,7 | 0,28 |
| note la plus grave, médiane (MIDI) | 57,0 | 57,0 | 56,0 | 0,09 |
| note la plus aiguë, médiane (MIDI) | 70,0 | 69,0 | 67,0 | 0,30 |
| durée médiane (temps) | 0,50 | 0,42 | 0,29 | 1,05 |
| durée / écart à l'attaque suivante, médiane | 0,50 | 0,89 | 0,87 | 2,55 |
| part d'attaques détachées (< 0,5) | 0,44 | 0,16 | 0,28 | 2,25 |
| vélocité moyenne (MIDI) | 66,6 | 65,5 | 92,5 | 1,63 |
| vélocité, écart type (MIDI) | 15,6 | 15,0 | 22,9 | 1,52 |
| notes fantômes (< 60 % de la médiane) | 0,04 | 0,02 | 0,02 | 0,94 |

**batterie**

| métrique | généré | `gmd` | `groove2groove` | `lmd` | écart |
|---|---|---|---|---|---|
| coups par mesure : kick (coups) | 1,75 | 3,92 | 1,13 | 1,74 | 1,29 |
| coups par mesure : snare (coups) | 1,58 | 4,32 | 0,76 | 1,98 | 1,00 |
| coups par mesure : sidestick (coups) | 1,66 | 1,11 | 0,61 | 0,61 | 2,01 |
| coups par mesure : hat_closed (coups) | 0,00 | 1,20 | 2,28 | 5,21 | 1,48 |
| coups par mesure : hat_pedal (coups) | 3,45 | 3,99 | 1,54 | 1,16 | 3,07 |
| coups par mesure : hat_open (coups) | 0,00 | 0,23 | 0,25 | 0,54 | 1,29 |
| coups par mesure : ride (coups) | 0,94 | 3,46 | 0,88 | 0,17 | 1,24 |
| coups par mesure : ride_bell (coups) | 3,26 | 1,55 | 0,47 | 0,11 | 4,00 |
| coups par mesure : crash (coups) | 0,00 | 0,12 | 0,02 | 0,51 | 1,62 |
| coups par mesure : tom (coups) | 0,02 | 1,77 | 0,68 | 0,68 | 2,36 |
| probabilité par pas : kick | vecteur | d 0,27 | d 0,15 | d 0,23 | 2,02 |
| probabilité par pas : snare | vecteur | d 0,20 | d 0,12 | d 0,18 | 1,25 |
| probabilité par pas : hat_closed | vecteur | d 0,11 | d 0,14 | d 0,39 | 1,17 |
| probabilité par pas : hat_pedal | vecteur | d 0,16 | d 0,15 | d 0,15 | 1,95 |
| probabilité par pas : hat_open | vecteur | d 0,02 | d 0,02 | d 0,04 | 0,86 |
| probabilité par pas : ride | vecteur | d 0,15 | d 0,06 | d 0,06 | 1,60 |
| rôle qui porte la pulsation | distribution | d 0,58 | d 0,72 | d 0,95 | 1,96 |
| figure de la pulsation | distribution | d 0,48 | d 0,55 | d 0,48 | 1,44 |
| mesures couvertes par les motifs de grosse caisse de la banque | 0,41 | 0,52 | 0,89 | 0,83 | 1,84 |
| mesures couvertes par les motifs de caisse claire de la banque | 0,04 | 0,16 | 0,84 | 0,73 | 2,17 |
| mesures couvertes par les couples grosse caisse / caisse claire de la banque | 0,01 | 0,03 | 0,62 | 0,48 | 1,47 |
| répétition du couple grosse caisse / caisse claire (retards 1, 2, 4, 8) | vecteur | d 0,09 | d 0,54 | d 0,62 | 2,32 |
| vélocité moyenne : kick (MIDI) | 54,0 | 42,9 | 76,6 | 102 | 1,84 |
| vélocité moyenne : snare (MIDI) | 45,0 | 58,6 | 77,0 | 75,2 | 2,20 |
| vélocité moyenne : hat_closed (MIDI) | — | 56,0 | 74,3 | 93,7 | — |
| vélocité moyenne : hat_pedal (MIDI) | 39,3 | 65,7 | 87,2 | 83,0 | 3,69 |
| vélocité moyenne : hat_open (MIDI) | — | 67,1 | 82,5 | 78,8 | — |
| vélocité moyenne : ride (MIDI) | 44,5 | 60,3 | 80,3 | 74,5 | 3,39 |
| vélocité moyenne : crash (MIDI) | — | 94,9 | 83,2 | 74,2 | — |
| vélocité moyenne : tom (MIDI) | — | 90,7 | 70,7 | 70,7 | — |

**mise en place, tempo, swing**

| métrique | généré | `gmd` | `groove2groove` | `lmd` | écart |
|---|---|---|---|---|---|
| tempo, médiane (BPM) | 110 | 110 | 125 | 135 | 0,58 |
| graines dans la plage p10–p90 de la référence | 0,75 | 0,80 | 0,80 | 0,80 | 0,57 |
| position de la croche retardée, médiane | 0,71 | 0,64 | 0,50 | 0,50 | 2,40 |
| pièces en grille ternaire | 0,38 | 0,29 | 0,00 | 0,22 | 0,59 |
| comping : écart à la grille, écart type (ms) | 32,2 | — | 14,9 | — | 1,41 |
| comping : écart à la grille, médiane (ms) | -19,3 | — | 0,00 | — | 4,00 |
| batterie : écart à la grille, écart type (ms) | 28,2 | 25,4 | — | — | 0,25 |
| batterie : écart à la grille, médiane (ms) | -19,5 | -19,3 | — | — | 0,03 |
| kick : écart médian à la grille (ms) | -23,9 | -15,0 | — | — | 0,69 |
| snare : écart médian à la grille (ms) | -22,7 | -18,1 | — | — | 0,46 |
| hat_closed : écart médian à la grille (ms) | — | -19,2 | — | — | — |
| basse − grosse caisse, médiane (ms) | 0,00 | — | 0,00 | — | 0,00 |
| basse − grosse caisse, écart type (ms) | 1,55 | — | 9,25 | — | 0,73 |
| comping − caisse claire, médiane (ms) | -2,27 | — | 0,00 | — | 0,73 |
| comping − caisse claire, écart type (ms) | 3,49 | — | 14,8 | — | 1,23 |

## `ballad` — profil `wjazzd_ballad`

Distance moyenne **1,50** (grille par défaut), 1,51 (grille utilisateur). Tempos générés 48–77 BPM, 5 graines sur 16 détectées ternaires. Percussion hors rôles GMD : 0 % des coups. Accords du moteur non analysés : 0.

### Distance par couche et par source

| couche | `groove2groove` | `lmd` | `mckenzie` | `wjazzd` | `xmidi` | couche | grille utilisateur |
|---|---|---|---|---|---|---|---|
| basse | 1,25 (17) | 1,98 (18) | 1,72 (18) | 0,73 (9) | 1,60 (18) | **1,46** | 1,42 |
| comping | 1,18 (24) | 1,89 (25) | 1,79 (25) | — | 1,69 (25) | **1,64** | 1,60 |
| batterie | 1,49 (21) | 2,25 (27) | 1,07 (27) | — | 2,05 (27) | **1,71** | 1,70 |
| mise en place, tempo, swing | 0,63 (8) | 1,34 (4) | 1,79 (14) | 1,37 (3) | 0,82 (4) | **1,19** | 1,33 |

Entre parenthèses : nombre de métriques comparées à cette source.

### Les plus grands écarts

1. **comping — tierce et septième ensemble** (écart : 8,16 × l'écart typique entre deux styles) : généré 0,80, cible 0,35 (groove2groove) ; valeur par source : groove2groove 0,35, lmd 0,12, mckenzie 0,19, xmidi 0,19.
   Réglé par : `harmonium/profiles/wjazzd_ballad/profile.toml` → `accompaniment.chords.voicing` ('drop2') ; `harmonium/profiles/wjazzd_ballad/profile.toml` → `accompaniment.chords.color` (table de 5 champs).
2. **comping — tension diatonique présente** (écart : 7,18 × l'écart typique entre deux styles) : généré 0,57, cible 0,34 (mckenzie) ; valeur par source : groove2groove 0,16, lmd 0,12, mckenzie 0,34, xmidi 0,20.
   Réglé par : `harmonium/profiles/wjazzd_ballad/profile.toml` → `accompaniment.chords.voicing` ('drop2') ; `harmonium/profiles/wjazzd_ballad/profile.toml` → `accompaniment.chords.color` (table de 5 champs).
3. **basse — durée médiane** (écart : 6,79 × l'écart typique entre deux styles) : généré 2,00 temps, cible 0,73 temps (groove2groove) ; valeur par source : groove2groove 0,73, lmd 0,31, mckenzie 0,47, xmidi 0,50.
   Réglé par : `harmonium/profiles/wjazzd_ballad/profile.toml` → `accompaniment.bass.walking` (table de 10 champs).
4. **mise en place, tempo, swing — kick : écart médian à la grille** (écart : 5,03 × l'écart typique entre deux styles) : généré -35,0 ms, cible 30,0 ms (mckenzie) ; valeur par source : mckenzie 30,0.
5. **comping — durée médiane** (écart : 4,27 × l'écart typique entre deux styles) : généré 1,00 temps, cible 0,84 temps (groove2groove) ; valeur par source : groove2groove 0,84, lmd 0,34, mckenzie 0,22, xmidi 0,25.
   Réglé par : `harmonium/profiles/wjazzd_ballad/profile.toml` → `accompaniment.chords.comping` (11 entrées) ; `harmonium/profiles/wjazzd_ballad/profile.toml` → `accompaniment.chords.patterns` (1 entrées) ; `harmonium/profiles/wjazzd_ballad/profile.toml` → `accompaniment.chords.phrases` (15 entrées) ; `harmonium/profiles/wjazzd_ballad/profile.toml` → `accompaniment.chords.default_pattern` (0).

Grille utilisateur, plus grands écarts : comping — tension diatonique présente (6,82) ; basse — durée médiane (6,79) ; comping — tierce et septième ensemble (5,86) ; mise en place, tempo, swing — kick : écart médian à la grille (5,03) ; comping — durée médiane (4,27).

### Métriques : généré et références (grille par défaut)

Cellules : valeur de la source ; `d x` = distance de la distribution ou du vecteur au généré ; « écart » = moyenne des écarts normalisés sur les sources.


**basse**

| métrique | généré | `groove2groove` | `lmd` | `mckenzie` | `wjazzd` | `xmidi` | écart |
|---|---|---|---|---|---|---|---|
| notes par mesure (moyenne) (notes) | 2,36 | 4,11 | 6,08 | 5,50 | — | 5,00 | 2,30 |
| probabilité d'attaque par pas | vecteur | grille ≠ | d 0,22 | d 0,25 | — | d 0,20 | 1,60 |
| mesures couvertes par les motifs x/. de la banque | 0,31 | 0,52 | 0,42 | 0,17 | — | 0,35 | 2,13 |
| répétition du rythme (retards 1, 2, 4, 8) | vecteur | d 0,76 | d 0,58 | d 0,91 | — | d 0,61 | 3,28 |
| répétition rythme + contour (retards 1, 2, 4, 8) | vecteur | d 0,12 | d 0,03 | d 0,16 | d 0,12 | d 0,02 | 0,46 |
| degrés au premier temps | distribution | d 0,14 | d 0,20 | d 0,41 | d 0,18 | d 0,17 | 1,08 |
| degrés aux autres temps | distribution | d 0,20 | d 0,34 | d 0,20 | d 0,31 | d 0,20 | 1,08 |
| degrés hors temps | distribution | grille ≠ | grille ≠ | grille ≠ | — | grille ≠ | — |
| intervalle à la fondamentale | distribution | d 0,18 | d 0,25 | d 0,29 | d 0,19 | d 0,15 | 1,13 |
| approche de l'accord suivant | distribution | d 0,25 | d 0,16 | d 0,39 | d 0,33 | d 0,24 | 1,67 |
| arrivée sur un changement d'accord | distribution | d 0,15 | d 0,21 | d 0,46 | d 0,15 | d 0,23 | 1,01 |
| intervalles mélodiques | distribution | d 0,23 | d 0,40 | d 0,33 | d 0,28 | d 0,21 | 0,91 |
| registre, médiane (MIDI) | 39,0 | 37,0 | 41,0 | 39,0 | 40,0 | 38,0 | 0,32 |
| registre, étendue p5–p95 (demi-tons) | 11,0 | 17,0 | 46,0 | 21,0 | 14,0 | 22,0 | 2,08 |
| durée médiane (temps) | 2,00 | 0,73 | 0,31 | 0,47 | — | 0,50 | 4,00 |
| durée / temps jusqu'à l'attaque suivante, médiane | 1,00 | 0,92 | 0,88 | 0,98 | — | 1,00 | 0,52 |
| part de notes détachées (< 0,5) | 0,00 | 0,10 | 0,25 | 0,10 | — | 0,08 | 2,14 |
| vélocité moyenne (MIDI) | 70,1 | 67,0 | 87,7 | 68,2 | — | 92,9 | 1,16 |
| vélocité, écart type (MIDI) | 14,8 | 12,9 | 22,1 | 20,7 | — | 22,3 | 1,35 |

**comping**

| métrique | généré | `groove2groove` | `lmd` | `mckenzie` | `xmidi` | écart |
|---|---|---|---|---|---|---|
| attaques par mesure (moyenne) (attaques) | 2,70 | 4,79 | 9,75 | 10,2 | 7,48 | 1,52 |
| probabilité d'attaque par pas | vecteur | grille ≠ | d 0,43 | d 0,48 | d 0,37 | 1,95 |
| mesures couvertes par les motifs x/. de la banque | 0,11 | 0,51 | 0,52 | 0,11 | 0,31 | 0,95 |
| part d'attaques hors temps | 0,34 | 0,32 | 0,61 | 0,66 | 0,56 | 2,13 |
| part d'anticipations (dernière croche) | 0,15 | 0,05 | 0,11 | 0,11 | 0,10 | 2,35 |
| répétition du rythme (retards 1, 2, 4, 8) | vecteur | d 0,10 | d 0,22 | d 0,24 | d 0,08 | 0,75 |
| répétition rythme + classes de hauteur (retards 1, 2, 4, 8) | vecteur | d 0,01 | d 0,06 | d 0,01 | d 0,04 | 0,31 |
| notes par attaque | distribution | d 0,73 | d 0,85 | d 0,82 | d 0,82 | 3,39 |
| étendue d'un voicing, médiane (demi-tons) | 15,0 | 8,00 | 7,00 | 4,00 | 7,00 | 2,12 |
| attaques multi-notes dans les empilements les plus vus de la banque | 0,03 | 0,27 | 0,35 | 0,22 | 0,49 | 1,18 |
| tierce présente | 0,93 | 0,56 | 0,57 | 0,37 | 0,54 | 4,00 |
| septième présente | 0,81 | 0,46 | 0,20 | 0,34 | 0,31 | 3,89 |
| fondamentale présente | 0,77 | 0,53 | 0,58 | 0,38 | 0,50 | 3,01 |
| tierce et septième ensemble | 0,80 | 0,35 | 0,12 | 0,19 | 0,19 | 4,00 |
| tension diatonique présente | 0,57 | 0,16 | 0,12 | 0,34 | 0,20 | 4,00 |
| intervalles à la fondamentale présents | distribution | d 0,81 | d 0,91 | d 1,02 | d 0,87 | 2,20 |
| registre moyen d'un voicing, médiane (MIDI) | 61,8 | 59,0 | 59,0 | 65,0 | 63,0 | 0,41 |
| note la plus grave, médiane (MIDI) | 53,0 | 54,0 | 54,0 | 58,0 | 59,0 | 0,58 |
| note la plus aiguë, médiane (MIDI) | 70,0 | 64,0 | 65,0 | 71,0 | 67,0 | 0,57 |
| durée médiane (temps) | 1,00 | 0,84 | 0,34 | 0,22 | 0,25 | 3,29 |
| durée / écart à l'attaque suivante, médiane | 0,98 | 0,95 | 1,00 | 0,73 | 1,00 | 0,54 |
| part d'attaques détachées (< 0,5) | 0,08 | 0,21 | 0,19 | 0,27 | 0,20 | 1,48 |
| vélocité moyenne (MIDI) | 54,7 | 47,4 | 80,1 | 51,5 | 79,4 | 1,84 |
| vélocité, écart type (MIDI) | 14,1 | 13,0 | 23,4 | 17,1 | 24,5 | 2,27 |
| notes fantômes (< 60 % de la médiane) | 0,00 | 0,02 | 0,05 | 0,08 | 0,02 | 2,35 |

**batterie**

| métrique | généré | `groove2groove` | `lmd` | `mckenzie` | `xmidi` | écart |
|---|---|---|---|---|---|---|
| coups par mesure : kick (coups) | 0,13 | 0,41 | 1,22 | 1,01 | 1,20 | 1,15 |
| coups par mesure : snare (coups) | 3,95 | 6,29 | 1,59 | 3,22 | 2,49 | 1,31 |
| coups par mesure : sidestick (coups) | 0,00 | 0,83 | 0,47 | 0,10 | 0,59 | 1,13 |
| coups par mesure : hat_closed (coups) | 0,00 | 0,97 | 5,29 | 0,17 | 4,51 | 1,39 |
| coups par mesure : hat_pedal (coups) | 1,74 | 1,10 | 0,20 | 1,62 | 0,88 | 1,77 |
| coups par mesure : hat_open (coups) | 0,00 | 0,36 | 0,17 | 0,42 | 0,46 | 1,34 |
| coups par mesure : ride (coups) | 0,53 | 2,84 | 2,74 | 4,64 | 2,12 | 2,70 |
| coups par mesure : ride_bell (coups) | 0,00 | 0,00 | 0,00 | 0,60 | 0,04 | 1,08 |
| coups par mesure : crash (coups) | 0,00 | 0,01 | 0,51 | 0,23 | 0,26 | 1,89 |
| coups par mesure : tom (coups) | 0,06 | 0,02 | 0,24 | 0,18 | 0,42 | 0,41 |
| probabilité par pas : kick | vecteur | grille ≠ | d 0,12 | d 0,05 | d 0,10 | 0,83 |
| probabilité par pas : snare | vecteur | grille ≠ | d 0,27 | d 0,24 | d 0,25 | 1,87 |
| probabilité par pas : hat_closed | vecteur | grille ≠ | d 0,37 | d 0,01 | d 0,29 | 1,22 |
| probabilité par pas : hat_pedal | vecteur | grille ≠ | d 0,12 | d 0,11 | d 0,13 | 1,50 |
| probabilité par pas : hat_open | vecteur | grille ≠ | d 0,01 | d 0,02 | d 0,04 | 0,79 |
| probabilité par pas : ride | vecteur | grille ≠ | d 0,13 | d 0,28 | d 0,08 | 2,53 |
| rôle qui porte la pulsation | distribution | d 0,41 | d 0,62 | d 0,09 | d 0,64 | 1,14 |
| figure de la pulsation | distribution | d 0,15 | d 0,48 | d 0,43 | d 0,39 | 1,04 |
| mesures couvertes par les motifs de grosse caisse de la banque | 0,91 | 0,99 | 0,87 | 0,73 | 0,85 | 0,36 |
| mesures couvertes par les motifs de caisse claire de la banque | 0,01 | 0,79 | 0,85 | 0,59 | 0,69 | 2,73 |
| mesures couvertes par les couples grosse caisse / caisse claire de la banque | 0,01 | 0,71 | 0,66 | 0,42 | 0,51 | 2,10 |
| répétition du couple grosse caisse / caisse claire (retards 1, 2, 4, 8) | vecteur | d 0,42 | d 0,51 | d 0,12 | d 0,36 | 1,96 |
| vélocité moyenne : kick (MIDI) | 30,4 | 42,7 | 96,2 | 38,4 | 97,8 | 2,34 |
| vélocité moyenne : snare (MIDI) | 46,2 | 39,1 | 90,9 | 36,0 | 82,0 | 2,13 |
| vélocité moyenne : hat_closed (MIDI) | — | 71,4 | 79,2 | 55,0 | 81,8 | — |
| vélocité moyenne : hat_pedal (MIDI) | 53,1 | 62,7 | 60,6 | 51,9 | 86,4 | 1,50 |
| vélocité moyenne : hat_open (MIDI) | — | 56,6 | 75,8 | 49,5 | 84,1 | — |
| vélocité moyenne : ride (MIDI) | 69,8 | 57,7 | 77,1 | 57,9 | 79,1 | 1,39 |
| vélocité moyenne : crash (MIDI) | — | 53,7 | 68,5 | 45,6 | 86,1 | — |
| vélocité moyenne : tom (MIDI) | 44,3 | 54,6 | 90,5 | 57,7 | 94,0 | 2,63 |

**mise en place, tempo, swing**

| métrique | généré | `groove2groove` | `lmd` | `mckenzie` | `wjazzd` | `xmidi` | écart |
|---|---|---|---|---|---|---|---|
| tempo, médiane (BPM) | 58,5 | 65,0 | 72,0 | 60,0 | 60,2 | 71,0 | 0,31 |
| graines dans la plage p10–p90 de la référence | 0,88 | 0,80 | 0,80 | 0,80 | 0,80 | 0,80 | 1,17 |
| position de la croche retardée, médiane | 0,70 | 0,69 | 0,50 | 0,57 | — | 0,62 | 1,54 |
| pièces en grille ternaire | 0,31 | 0,87 | 0,36 | 0,29 | 1,00 | 0,35 | 0,77 |
| basse : écart à la grille, écart type (ms) | 3,03 | — | — | 68,0 | — | — | 3,40 |
| basse : écart à la grille, médiane (ms) | 0,00 | — | — | 10,0 | — | — | 2,12 |
| comping : écart à la grille, écart type (ms) | 35,1 | 40,5 | — | 77,4 | — | — | 1,95 |
| comping : écart à la grille, médiane (ms) | 0,00 | 0,00 | — | 0,00 | — | — | 0,00 |
| batterie : écart à la grille, écart type (ms) | 31,1 | — | — | 67,1 | — | — | 3,21 |
| batterie : écart à la grille, médiane (ms) | 0,00 | — | — | 6,41 | — | — | 0,82 |
| kick : écart médian à la grille (ms) | -35,0 | — | — | 30,0 | — | — | 4,00 |
| snare : écart médian à la grille (ms) | 0,00 | — | — | 15,6 | — | — | 1,56 |
| hat_closed : écart médian à la grille (ms) | — | — | — | 2,90 | — | — | — |
| basse − grosse caisse, médiane (ms) | — | 0,00 | — | -13,8 | — | — | — |
| basse − grosse caisse, écart type (ms) | — | 9,03 | — | 60,9 | — | — | — |
| comping − caisse claire, médiane (ms) | 0,00 | 0,00 | — | 8,33 | — | — | 1,33 |
| comping − caisse claire, écart type (ms) | 9,09 | 30,2 | — | 58,7 | — | — | 3,15 |

## `reggae` — profil `gmd_reggae`

Distance moyenne **1,42** (grille par défaut), 1,44 (grille utilisateur). Tempos générés 83–121 BPM, 0 graines sur 16 détectées ternaires. Percussion hors rôles GMD : 0 % des coups. Accords du moteur non analysés : 0.

### Distance par couche et par source

| couche | `dubroom` | `gmd` | `groove2groove` | `lmd` | `midicaps` | `rwc` | couche | grille utilisateur |
|---|---|---|---|---|---|---|---|---|
| basse | 1,48 (19) | — | 1,32 (19) | 2,03 (19) | 1,40 (19) | 1,27 (19) | **1,50** | 1,53 |
| comping | 1,51 (25) | — | 1,52 (25) | 1,87 (25) | 1,80 (25) | 1,79 (24) | **1,70** | 1,86 |
| batterie | 1,39 (28) | 1,43 (28) | 1,66 (28) | 1,71 (28) | 1,32 (27) | 1,42 (28) | **1,49** | 1,37 |
| mise en place, tempo, swing | 1,26 (4) | 0,90 (9) | 1,38 (10) | 0,44 (4) | 1,37 (10) | 0,73 (4) | **1,01** | 1,00 |

Entre parenthèses : nombre de métriques comparées à cette source.

### Les plus grands écarts

1. **comping — notes fantômes (< 60 % de la médiane)** (écart : 7,12 × l'écart typique entre deux styles) : généré 0,19, cible 0,16 (dubroom) ; valeur par source : dubroom 0,16, groove2groove 0,03, lmd 0,05, midicaps 0,09, rwc 0,02.
   Réglé par : `harmonium/profiles/gmd_reggae/profile.toml` → `accompaniment.chords.comping` (8 entrées) ; `harmonium/profiles/gmd_reggae/profile.toml` → `accompaniment.chords.spread.velocity_jitter` (4).
2. **comping — part d'anticipations (dernière croche)** (écart : 6,43 × l'écart typique entre deux styles) : généré 0,29, cible 0,24 (rwc) ; valeur par source : dubroom 0,13, groove2groove 0,13, lmd 0,13, midicaps 0,13, rwc 0,24.
   Réglé par : `harmonium/profiles/gmd_reggae/profile.toml` → `accompaniment.chords.comping` (8 entrées) ; `harmonium/profiles/gmd_reggae/profile.toml` → `accompaniment.chords.patterns` (1 entrées) ; `harmonium/profiles/gmd_reggae/profile.toml` → `accompaniment.chords.phrases` (12 entrées) ; `harmonium/profiles/gmd_reggae/profile.toml` → `accompaniment.chords.default_pattern` (0).
3. **batterie — vélocité moyenne : hat_open** (écart : 5,06 × l'écart typique entre deux styles) : généré 122 MIDI, cible 113 MIDI (rwc) ; valeur par source : dubroom 67,3, gmd 64,0, groove2groove 79,2, lmd 94,5, rwc 113.
   Réglé par : `harmonium/profiles/gmd_reggae/percussion.toml` → `voices` (8 entrées (kick, hat, open, pedal, sidestick, snare…)) ; `harmonium/profiles/gmd_reggae/dynamics.toml` → `percussion_velocity` ([[0.0, 0.7], [0.5, 1.0], [1.0, 1.3]]).
4. **mise en place, tempo, swing — comping : écart à la grille, médiane** (écart : 4,52 × l'écart typique entre deux styles) : généré -21,1 ms, cible -8,68 ms (midicaps) ; valeur par source : groove2groove 0,00, midicaps -8,68.
   Réglé par : `harmonium/profiles/gmd_reggae/profile.toml` → `performance.tracks.Chords.offsets` (16 valeurs) ; `harmonium/profiles/gmd_reggae/profile.toml` → `performance.tracks.Chords.jitter` (0.02).
5. **batterie — vélocité moyenne : hat_pedal** (écart : 4,18 × l'écart typique entre deux styles) : généré 121 MIDI, cible 125 MIDI (midicaps) ; valeur par source : dubroom 108, gmd 44,7, groove2groove 78,1, lmd 80,0, midicaps 125, rwc 83,6.
   Réglé par : `harmonium/profiles/gmd_reggae/percussion.toml` → `voices` (8 entrées (kick, hat, open, pedal, sidestick, snare…)) ; `harmonium/profiles/gmd_reggae/dynamics.toml` → `percussion_velocity` ([[0.0, 0.7], [0.5, 1.0], [1.0, 1.3]]).

Grille utilisateur, plus grands écarts : comping — notes fantômes (< 60 % de la médiane) (8,23) ; comping — part d'anticipations (dernière croche) (7,37) ; batterie — vélocité moyenne : hat_open (5,13) ; mise en place, tempo, swing — comping : écart à la grille, médiane (4,51) ; batterie — vélocité moyenne : hat_pedal (4,22).

### Métriques : généré et références (grille par défaut)

Cellules : valeur de la source ; `d x` = distance de la distribution ou du vecteur au généré ; « écart » = moyenne des écarts normalisés sur les sources.


**basse**

| métrique | généré | `dubroom` | `groove2groove` | `lmd` | `midicaps` | `rwc` | écart |
|---|---|---|---|---|---|---|---|
| notes par mesure (moyenne) (notes) | 3,76 | 4,86 | 5,07 | 7,18 | 4,71 | 4,41 | 1,21 |
| probabilité d'attaque par pas | vecteur | d 0,12 | d 0,20 | d 0,28 | d 0,12 | d 0,25 | 1,37 |
| mesures couvertes par les motifs x/. de la banque | 0,21 | 0,41 | 0,24 | 0,45 | 0,76 | 0,05 | 1,00 |
| répétition du rythme (retards 1, 2, 4, 8) | vecteur | d 0,41 | d 0,05 | d 0,40 | d 0,09 | d 0,35 | 1,22 |
| répétition rythme + contour (retards 1, 2, 4, 8) | vecteur | d 0,36 | d 0,11 | d 0,16 | d 0,06 | d 0,19 | 0,92 |
| degrés au premier temps | distribution | d 0,52 | d 0,26 | d 0,28 | d 0,36 | d 0,11 | 1,51 |
| degrés aux autres temps | distribution | d 0,29 | d 0,26 | d 0,32 | d 0,41 | d 0,54 | 1,58 |
| degrés hors temps | distribution | d 0,54 | d 0,35 | d 0,42 | d 0,60 | d 0,41 | 2,46 |
| intervalle à la fondamentale | distribution | d 0,37 | d 0,27 | d 0,30 | d 0,43 | d 0,33 | 1,82 |
| approche de l'accord suivant | distribution | d 0,24 | d 0,24 | d 0,23 | d 0,27 | d 0,20 | 1,42 |
| arrivée sur un changement d'accord | distribution | d 0,41 | d 0,26 | d 0,36 | d 0,45 | d 0,33 | 1,53 |
| intervalles mélodiques | distribution | d 0,36 | d 0,31 | d 0,41 | d 0,43 | d 0,55 | 1,29 |
| registre, médiane (MIDI) | 35,0 | 33,0 | 36,0 | 38,0 | 33,0 | 36,0 | 0,48 |
| registre, étendue p5–p95 (demi-tons) | 17,0 | 20,0 | 15,0 | 38,0 | 10,0 | 16,0 | 1,36 |
| durée médiane (temps) | 1,00 | 0,44 | 0,29 | 0,29 | 0,50 | 0,39 | 2,80 |
| durée / temps jusqu'à l'attaque suivante, médiane | 1,00 | 0,74 | 0,61 | 0,79 | 0,50 | 0,80 | 2,82 |
| part de notes détachées (< 0,5) | 0,02 | 0,10 | 0,36 | 0,26 | 0,25 | 0,16 | 3,13 |
| vélocité moyenne (MIDI) | 91,4 | 97,8 | 79,2 | 94,9 | 97,0 | 106 | 0,86 |
| vélocité, écart type (MIDI) | 11,2 | 22,1 | 15,0 | 25,8 | 10,6 | 6,58 | 1,65 |

**comping**

| métrique | généré | `dubroom` | `groove2groove` | `lmd` | `midicaps` | `rwc` | écart |
|---|---|---|---|---|---|---|---|
| attaques par mesure (moyenne) (attaques) | 4,10 | 6,85 | 5,82 | 8,46 | 11,7 | 5,30 | 1,00 |
| probabilité d'attaque par pas | vecteur | d 0,24 | d 0,17 | d 0,33 | d 0,49 | d 0,26 | 1,35 |
| mesures couvertes par les motifs x/. de la banque | 0,32 | 0,50 | 0,41 | 0,52 | 0,78 | — | 1,24 |
| part d'attaques hors temps | 0,98 | 0,66 | 0,67 | 0,65 | 0,72 | 0,58 | 3,32 |
| part d'anticipations (dernière croche) | 0,29 | 0,13 | 0,13 | 0,13 | 0,13 | 0,24 | 3,65 |
| répétition du rythme (retards 1, 2, 4, 8) | vecteur | d 0,15 | d 0,08 | d 0,18 | d 0,43 | d 0,54 | 1,30 |
| répétition rythme + classes de hauteur (retards 1, 2, 4, 8) | vecteur | d 0,22 | d 0,06 | d 0,10 | d 0,09 | d 0,30 | 1,70 |
| notes par attaque | distribution | d 0,13 | d 0,74 | d 0,75 | d 0,66 | d 0,53 | 2,37 |
| étendue d'un voicing, médiane (demi-tons) | 8,00 | 7,00 | 7,00 | 9,00 | 17,0 | 5,00 | 0,75 |
| attaques multi-notes dans les empilements les plus vus de la banque | 0,81 | 0,95 | 0,50 | 0,40 | 0,41 | 1,00 | 0,98 |
| tierce présente | 0,94 | 0,91 | 0,64 | 0,52 | 0,97 | 0,71 | 2,36 |
| septième présente | 0,00 | 0,11 | 0,52 | 0,16 | 0,05 | 0,08 | 1,61 |
| fondamentale présente | 0,99 | 0,87 | 0,51 | 0,65 | 0,87 | 0,65 | 2,91 |
| tierce et septième ensemble | 0,00 | 0,09 | 0,44 | 0,11 | 0,04 | 0,01 | 1,49 |
| tension diatonique présente | 0,03 | 0,05 | 0,07 | 0,10 | 0,07 | 0,01 | 0,70 |
| intervalles à la fondamentale présents | distribution | d 0,45 | d 1,16 | d 0,84 | d 0,80 | d 0,61 | 1,88 |
| registre moyen d'un voicing, médiane (MIDI) | 65,7 | 60,3 | 61,5 | 55,6 | 52,8 | 64,0 | 1,13 |
| note la plus grave, médiane (MIDI) | 61,0 | 56,0 | 57,0 | 47,0 | 41,0 | 61,0 | 1,55 |
| note la plus aiguë, médiane (MIDI) | 69,0 | 64,0 | 65,0 | 64,0 | 62,0 | 67,0 | 0,69 |
| durée médiane (temps) | 0,50 | 0,17 | 0,24 | 0,24 | 0,15 | 0,17 | 2,22 |
| durée / écart à l'attaque suivante, médiane | 0,50 | 0,38 | 0,52 | 0,74 | 0,50 | 0,20 | 0,91 |
| part d'attaques détachées (< 0,5) | 0,50 | 0,62 | 0,48 | 0,31 | 0,48 | 0,72 | 1,17 |
| vélocité moyenne (MIDI) | 75,7 | 85,6 | 56,2 | 88,5 | 78,4 | 84,4 | 1,30 |
| vélocité, écart type (MIDI) | 20,5 | 37,9 | 15,9 | 25,1 | 25,4 | 18,3 | 2,04 |
| notes fantômes (< 60 % de la médiane) | 0,19 | 0,16 | 0,03 | 0,05 | 0,09 | 0,02 | 3,60 |

**batterie**

| métrique | généré | `dubroom` | `gmd` | `groove2groove` | `lmd` | `midicaps` | `rwc` | écart |
|---|---|---|---|---|---|---|---|---|
| coups par mesure : kick (coups) | 2,44 | 1,45 | 2,67 | 0,99 | 2,08 | 1,21 | 1,77 | 1,14 |
| coups par mesure : snare (coups) | 1,56 | 1,40 | 3,98 | 1,95 | 2,18 | 1,03 | 1,10 | 0,58 |
| coups par mesure : sidestick (coups) | 1,98 | 0,63 | 1,21 | 0,46 | 0,96 | 1,57 | 0,40 | 2,52 |
| coups par mesure : hat_closed (coups) | 5,51 | 6,73 | 5,71 | 7,11 | 6,90 | 8,48 | 3,25 | 0,82 |
| coups par mesure : hat_pedal (coups) | 0,60 | 0,01 | 0,86 | 0,42 | 1,28 | 0,08 | 0,87 | 0,93 |
| coups par mesure : hat_open (coups) | 0,60 | 0,63 | 1,48 | 0,47 | 0,68 | 0,00 | 0,11 | 1,40 |
| coups par mesure : ride (coups) | 0,00 | 0,00 | 0,00 | 0,60 | 0,58 | 0,00 | 0,48 | 0,31 |
| coups par mesure : ride_bell (coups) | 0,00 | 0,00 | 0,00 | 0,22 | 0,01 | 0,00 | 0,00 | 0,31 |
| coups par mesure : crash (coups) | 0,00 | 0,09 | 0,13 | 0,04 | 0,26 | 0,16 | 0,31 | 1,23 |
| coups par mesure : tom (coups) | 0,42 | 0,32 | 0,46 | 0,50 | 0,73 | 0,82 | 0,11 | 0,48 |
| probabilité par pas : kick | vecteur | d 0,12 | d 0,07 | d 0,14 | d 0,14 | d 0,15 | d 0,16 | 1,23 |
| probabilité par pas : snare | vecteur | d 0,11 | d 0,18 | d 0,14 | d 0,12 | d 0,09 | d 0,08 | 0,88 |
| probabilité par pas : hat_closed | vecteur | d 0,10 | d 0,20 | d 0,23 | d 0,18 | d 0,19 | d 0,17 | 0,97 |
| probabilité par pas : hat_pedal | vecteur | d 0,04 | d 0,04 | d 0,05 | d 0,11 | d 0,04 | d 0,06 | 0,72 |
| probabilité par pas : hat_open | vecteur | d 0,07 | d 0,10 | d 0,05 | d 0,06 | d 0,04 | d 0,04 | 1,98 |
| probabilité par pas : ride | vecteur | d 0,00 | d 0,00 | d 0,07 | d 0,03 | d 0,00 | d 0,03 | 0,39 |
| rôle qui porte la pulsation | distribution | d 0,00 | d 0,16 | d 0,12 | d 0,12 | d 0,00 | d 0,13 | 0,24 |
| figure de la pulsation | distribution | d 0,38 | d 0,27 | d 0,35 | d 0,65 | d 0,39 | d 0,57 | 1,24 |
| mesures couvertes par les motifs de grosse caisse de la banque | 0,28 | 0,90 | 0,50 | 0,91 | 0,84 | 1,00 | 0,60 | 1,52 |
| mesures couvertes par les motifs de caisse claire de la banque | 0,24 | 0,73 | 0,14 | 0,64 | 0,77 | 0,50 | 0,38 | 1,47 |
| mesures couvertes par les couples grosse caisse / caisse claire de la banque | 0,12 | 0,57 | 0,07 | 0,53 | 0,55 | 0,48 | 0,02 | 1,30 |
| répétition du couple grosse caisse / caisse claire (retards 1, 2, 4, 8) | vecteur | d 0,43 | d 0,10 | d 0,35 | d 0,53 | d 0,39 | d 0,33 | 1,99 |
| vélocité moyenne : kick (MIDI) | 114 | 107 | 37,2 | 79,6 | 109 | 108 | 89,6 | 1,55 |
| vélocité moyenne : snare (MIDI) | 86,9 | 91,0 | 50,6 | 71,9 | 96,6 | 88,8 | 104 | 1,21 |
| vélocité moyenne : hat_closed (MIDI) | 81,0 | 83,2 | 56,2 | 73,5 | 88,2 | 72,5 | 94,6 | 1,44 |
| vélocité moyenne : hat_pedal (MIDI) | 121 | 108 | 44,7 | 78,1 | 80,0 | 125 | 83,6 | 2,98 |
| vélocité moyenne : hat_open (MIDI) | 122 | 67,3 | 64,0 | 79,2 | 94,5 | — | 113 | 3,37 |
| vélocité moyenne : ride (MIDI) | — | — | — | 66,9 | 67,0 | — | 102 | — |
| vélocité moyenne : crash (MIDI) | — | 104 | 97,1 | 87,2 | 88,3 | 53,3 | 94,4 | — |
| vélocité moyenne : tom (MIDI) | 75,5 | 82,0 | 92,9 | 61,7 | 77,0 | 52,4 | 80,7 | 1,19 |

**mise en place, tempo, swing**

| métrique | généré | `dubroom` | `gmd` | `groove2groove` | `lmd` | `midicaps` | `rwc` | écart |
|---|---|---|---|---|---|---|---|---|
| tempo, médiane (BPM) | 101 | 134 | 102 | 115 | 104 | 136 | 130 | 0,85 |
| graines dans la plage p10–p90 de la référence | 0,06 | 0,80 | 0,80 | 0,80 | 0,80 | 0,80 | 0,80 | 1,10 |
| position de la croche retardée, médiane | 0,47 | 0,50 | 0,58 | 0,50 | 0,50 | 0,50 | 0,58 | 0,83 |
| pièces en grille ternaire | 0,00 | 0,08 | 0,25 | 0,40 | 0,12 | 0,00 | 0,00 | 0,41 |
| comping : écart à la grille, écart type (ms) | 2,98 | — | — | 39,2 | — | 25,2 | — | 2,39 |
| comping : écart à la grille, médiane (ms) | -21,1 | — | — | 0,00 | — | -8,68 | — | 3,67 |
| batterie : écart à la grille, écart type (ms) | 7,59 | — | 28,3 | — | — | — | — | 1,85 |
| batterie : écart à la grille, médiane (ms) | -19,1 | — | -11,2 | — | — | — | — | 1,00 |
| kick : écart médian à la grille (ms) | -15,4 | — | -11,7 | — | — | — | — | 0,29 |
| snare : écart médian à la grille (ms) | -20,3 | — | -12,9 | — | — | — | — | 0,74 |
| hat_closed : écart médian à la grille (ms) | -19,2 | — | -8,00 | — | — | — | — | 1,71 |
| basse − grosse caisse, médiane (ms) | 0,00 | — | — | 0,00 | — | 3,57 | — | 0,76 |
| basse − grosse caisse, écart type (ms) | 5,47 | — | — | 7,37 | — | 1,75 | — | 0,27 |
| comping − caisse claire, médiane (ms) | 2,58 | — | — | 0,00 | — | -3,57 | — | 1,39 |
| comping − caisse claire, écart type (ms) | 6,06 | — | — | 16,7 | — | 18,1 | — | 1,23 |

## `samba` — profil `gmd_latin_brazilian_samba`

Distance moyenne **1,36** (grille par défaut), 1,37 (grille utilisateur). Tempos générés 89–116 BPM, 0 graines sur 16 détectées ternaires. Percussion hors rôles GMD : 62 % des coups (hauteurs 82, 76, 67, 68, 54). Accords du moteur non analysés : 0.

### Distance par couche et par source

| couche | `gmd` | `groove2groove` | `lmd` | `pdmx` | `rwc` | couche | grille utilisateur |
|---|---|---|---|---|---|---|---|
| basse | — | 0,93 (19) | — | — | 1,56 (19) | **1,25** | 1,34 |
| comping | — | 0,83 (25) | 1,90 (18) | — | 2,34 (25) | **1,69** | 1,58 |
| batterie | 1,55 (24) | 1,22 (24) | — | 1,83 (16) | 1,05 (24) | **1,41** | 1,46 |
| mise en place, tempo, swing | 0,70 (8) | 1,44 (10) | 0,66 (4) | — | 1,59 (8) | **1,10** | 1,10 |

Entre parenthèses : nombre de métriques comparées à cette source.

### Les plus grands écarts

1. **comping — tierce et septième ensemble** (écart : 7,80 × l'écart typique entre deux styles) : généré 0,76, cible 0,33 (groove2groove) ; valeur par source : groove2groove 0,33, rwc 0,06.
   Réglé par : `harmonium/profiles/gmd_latin_brazilian_samba/profile.toml` → `accompaniment.chords.voicing` ('guide_tones') ; `harmonium/profiles/gmd_latin_brazilian_samba/profile.toml` → `accompaniment.chords.spread.up_note_count` (2) ; `harmonium/profiles/gmd_latin_brazilian_samba/profile.toml` → `accompaniment.chords.spread.max_spread_ratio` (0.4).
2. **comping — tierce présente** (écart : 6,02 × l'écart typique entre deux styles) : généré 0,90, cible 0,53 (groove2groove) ; valeur par source : groove2groove 0,53, rwc 0,36.
   Réglé par : `harmonium/profiles/gmd_latin_brazilian_samba/profile.toml` → `accompaniment.chords.voicing` ('guide_tones') ; `harmonium/profiles/gmd_latin_brazilian_samba/profile.toml` → `accompaniment.chords.spread.up_note_count` (2) ; `harmonium/profiles/gmd_latin_brazilian_samba/profile.toml` → `accompaniment.chords.spread.max_spread_ratio` (0.4).
3. **batterie — coups par mesure : tom** (écart : 4,63 × l'écart typique entre deux styles) : généré 1,85 coups, cible 2,10 coups (gmd) ; valeur par source : gmd 2,10, groove2groove 0,74, pdmx 6,94, rwc 0,38.
   Réglé par : `harmonium/profiles/gmd_latin_brazilian_samba/percussion.toml` → `patterns` (18 entrées) ; `harmonium/profiles/gmd_latin_brazilian_samba/percussion.toml` → `phrases` (90 entrées) ; `harmonium/profiles/gmd_latin_brazilian_samba/percussion.toml` → `voices` (12 entrées (kick, surdo, caixa, bois, pedale, tom_aigu…)) ; `harmonium/profiles/gmd_latin_brazilian_samba/dynamics.toml` → `percussion_intensity` ([[0.0, -1.0], [0.5, 0.0], [1.0, 1.0]]) ; `harmonium/profiles/gmd_latin_brazilian_samba/dynamics.toml` → `density_percussion` ([[0.0, -1.0], [0.5, 0.0], [1.0, 1.0]]) ; `harmonium/profiles/gmd_latin_brazilian_samba/session.toml` → `variants[group=kit]` (4 entrées (standard, room, jazz, balais)).
4. **batterie — coups par mesure : kick** (écart : 3,12 × l'écart typique entre deux styles) : généré 4,81 coups, cible 4,23 coups (rwc) ; valeur par source : gmd 7,37, groove2groove 1,95, pdmx 1,80, rwc 4,23.
   Réglé par : `harmonium/profiles/gmd_latin_brazilian_samba/percussion.toml` → `patterns` (18 entrées) ; `harmonium/profiles/gmd_latin_brazilian_samba/percussion.toml` → `phrases` (90 entrées) ; `harmonium/profiles/gmd_latin_brazilian_samba/percussion.toml` → `voices` (12 entrées (kick, surdo, caixa, bois, pedale, tom_aigu…)) ; `harmonium/profiles/gmd_latin_brazilian_samba/dynamics.toml` → `percussion_intensity` ([[0.0, -1.0], [0.5, 0.0], [1.0, 1.0]]) ; `harmonium/profiles/gmd_latin_brazilian_samba/dynamics.toml` → `density_percussion` ([[0.0, -1.0], [0.5, 0.0], [1.0, 1.0]]) ; `harmonium/profiles/gmd_latin_brazilian_samba/session.toml` → `variants[group=kit]` (4 entrées (standard, room, jazz, balais)).
5. **basse — vélocité, écart type** (écart : 2,66 × l'écart typique entre deux styles) : généré 18,5 MIDI, cible 11,1 MIDI (groove2groove) ; valeur par source : groove2groove 11,1, rwc 3,62.
   Réglé par : `harmonium/profiles/gmd_latin_brazilian_samba/profile.toml` → `accompaniment.bass.motifs` (2 entrées) ; `harmonium/profiles/gmd_latin_brazilian_samba/profile.toml` → `performance.tracks.Bass.velocity_min` (32) ; `harmonium/profiles/gmd_latin_brazilian_samba/profile.toml` → `performance.tracks.Bass.velocity_max` (118) ; `harmonium/profiles/gmd_latin_brazilian_samba/dynamics.toml` → `bass_velocity` ([[0.0, 0.75], [0.5, 1.0], [1.0, 1.2]]).

Grille utilisateur, plus grands écarts : comping — tierce et septième ensemble (6,31) ; comping — tierce présente (5,75) ; batterie — coups par mesure : tom (4,63) ; batterie — coups par mesure : kick (2,93) ; basse — approche de l'accord suivant (2,75).

### Métriques : généré et références (grille par défaut)

Cellules : valeur de la source ; `d x` = distance de la distribution ou du vecteur au généré ; « écart » = moyenne des écarts normalisés sur les sources.


**basse**

| métrique | généré | `groove2groove` | `rwc` | écart |
|---|---|---|---|---|
| notes par mesure (moyenne) (notes) | 4,52 | 4,00 | 4,34 | 0,28 |
| probabilité d'attaque par pas | vecteur | d 0,14 | d 0,12 | 0,92 |
| mesures couvertes par les motifs x/. de la banque | 0,42 | 0,63 | 0,55 | 0,91 |
| répétition du rythme (retards 1, 2, 4, 8) | vecteur | d 0,10 | d 0,56 | 1,55 |
| répétition rythme + contour (retards 1, 2, 4, 8) | vecteur | d 0,05 | d 0,37 | 1,09 |
| degrés au premier temps | distribution | d 0,35 | d 0,44 | 1,95 |
| degrés aux autres temps | distribution | d 0,28 | d 0,37 | 1,43 |
| degrés hors temps | distribution | d 0,29 | d 0,33 | 1,64 |
| intervalle à la fondamentale | distribution | d 0,24 | d 0,32 | 1,48 |
| approche de l'accord suivant | distribution | d 0,41 | d 0,41 | 2,49 |
| arrivée sur un changement d'accord | distribution | d 0,42 | d 0,42 | 1,78 |
| intervalles mélodiques | distribution | d 0,29 | d 0,26 | 0,86 |
| registre, médiane (MIDI) | 40,0 | 37,0 | 37,0 | 0,79 |
| registre, étendue p5–p95 (demi-tons) | 12,0 | 16,0 | 14,0 | 0,64 |
| durée médiane (temps) | 0,75 | 0,68 | 0,74 | 0,18 |
| durée / temps jusqu'à l'attaque suivante, médiane | 0,99 | 0,86 | 0,98 | 0,67 |
| part de notes détachées (< 0,5) | 0,03 | 0,10 | 0,23 | 2,29 |
| vélocité moyenne (MIDI) | 86,3 | 80,4 | 108 | 1,39 |
| vélocité, écart type (MIDI) | 18,5 | 11,1 | 3,62 | 2,66 |

**comping**

| métrique | généré | `groove2groove` | `lmd` | `rwc` | écart |
|---|---|---|---|---|---|
| attaques par mesure (moyenne) (attaques) | 5,37 | 7,86 | 9,37 | 15,6 | 1,59 |
| probabilité d'attaque par pas | vecteur | d 0,23 | grille ≠ | d 0,64 | 1,98 |
| mesures couvertes par les motifs x/. de la banque | 0,31 | 0,37 | 0,85 | 0,79 | 2,22 |
| part d'attaques hors temps | 0,57 | 0,71 | 0,75 | 0,75 | 1,71 |
| part d'anticipations (dernière croche) | 0,16 | 0,13 | 0,21 | 0,13 | 1,70 |
| répétition du rythme (retards 1, 2, 4, 8) | vecteur | d 0,03 | d 0,63 | d 0,64 | 2,07 |
| répétition rythme + classes de hauteur (retards 1, 2, 4, 8) | vecteur | d 0,03 | d 0,03 | d 0,04 | 0,37 |
| notes par attaque | distribution | d 0,67 | d 0,90 | d 0,51 | 2,92 |
| étendue d'un voicing, médiane (demi-tons) | 6,00 | 6,00 | 38,0 | 20,0 | 2,50 |
| attaques multi-notes dans les empilements les plus vus de la banque | 0,57 | 0,47 | 0,07 | 0,77 | 0,66 |
| tierce présente | 0,90 | 0,53 | — | 0,36 | 4,00 |
| septième présente | 0,78 | 0,45 | — | 0,24 | 3,71 |
| fondamentale présente | 0,15 | 0,47 | — | 0,20 | 2,10 |
| tierce et septième ensemble | 0,76 | 0,33 | — | 0,06 | 4,00 |
| tension diatonique présente | 0,07 | 0,10 | — | 0,38 | 2,27 |
| intervalles à la fondamentale présents | distribution | d 0,76 | — | d 0,90 | 2,03 |
| registre moyen d'un voicing, médiane (MIDI) | 60,5 | 60,3 | 57,1 | 72,0 | 0,83 |
| note la plus grave, médiane (MIDI) | 57,0 | 56,0 | 36,0 | 61,0 | 1,56 |
| note la plus aiguë, médiane (MIDI) | 64,0 | 64,0 | 74,0 | 82,0 | 1,41 |
| durée médiane (temps) | 0,50 | 0,42 | 0,25 | 0,02 | 1,96 |
| durée / écart à l'attaque suivante, médiane | 0,99 | 1,00 | 1,00 | 0,27 | 1,38 |
| part d'attaques détachées (< 0,5) | 0,13 | 0,15 | 0,15 | 0,66 | 1,48 |
| vélocité moyenne (MIDI) | 67,3 | 55,2 | 76,4 | 71,6 | 1,03 |
| vélocité, écart type (MIDI) | 16,6 | 13,7 | 24,2 | 21,9 | 2,01 |
| notes fantômes (< 60 % de la médiane) | 0,05 | 0,04 | 0,10 | 0,08 | 1,67 |

**batterie**

| métrique | généré | `gmd` | `groove2groove` | `pdmx` | `rwc` | écart |
|---|---|---|---|---|---|---|
| coups par mesure : kick (coups) | 4,81 | 7,37 | 1,95 | 1,80 | 4,23 | 3,08 |
| coups par mesure : snare (coups) | 2,57 | 12,4 | 1,67 | 6,15 | 3,57 | 2,04 |
| coups par mesure : sidestick (coups) | 0,00 | 1,77 | 0,55 | 0,00 | 0,26 | 1,46 |
| coups par mesure : hat_closed (coups) | 0,00 | 0,35 | 3,27 | 0,00 | 6,44 | 1,28 |
| coups par mesure : hat_pedal (coups) | 2,00 | 3,80 | 1,64 | 0,00 | 1,46 | 2,50 |
| coups par mesure : hat_open (coups) | 0,00 | 0,19 | 0,27 | 0,00 | 0,21 | 0,64 |
| coups par mesure : ride (coups) | 0,00 | 2,11 | 0,89 | 1,61 | 0,77 | 1,50 |
| coups par mesure : ride_bell (coups) | 0,00 | 0,27 | 0,24 | 0,01 | 0,00 | 1,06 |
| coups par mesure : crash (coups) | 0,00 | 0,08 | 0,01 | 0,00 | 0,16 | 0,47 |
| coups par mesure : tom (coups) | 1,85 | 2,10 | 0,74 | 6,94 | 0,38 | 2,65 |
| probabilité par pas : kick | vecteur | d 0,16 | d 0,24 | grille ≠ | d 0,07 | 1,49 |
| probabilité par pas : snare | vecteur | d 0,61 | d 0,10 | grille ≠ | d 0,13 | 1,91 |
| probabilité par pas : hat_closed | vecteur | d 0,02 | d 0,20 | grille ≠ | d 0,40 | 1,14 |
| probabilité par pas : hat_pedal | vecteur | d 0,11 | d 0,14 | grille ≠ | d 0,03 | 1,22 |
| probabilité par pas : hat_open | vecteur | d 0,01 | d 0,02 | grille ≠ | d 0,01 | 0,47 |
| probabilité par pas : ride | vecteur | d 0,13 | d 0,06 | grille ≠ | d 0,05 | 1,37 |
| rôle qui porte la pulsation | distribution | grille ≠ | grille ≠ | grille ≠ | grille ≠ | — |
| figure de la pulsation | distribution | grille ≠ | grille ≠ | grille ≠ | grille ≠ | — |
| mesures couvertes par les motifs de grosse caisse de la banque | 0,38 | 0,84 | 0,99 | 0,12 | 0,31 | 1,35 |
| mesures couvertes par les motifs de caisse claire de la banque | 0,75 | 0,48 | 0,81 | 0,08 | 0,52 | 1,18 |
| mesures couvertes par les couples grosse caisse / caisse claire de la banque | 0,02 | 0,39 | 0,73 | — | 0,24 | 1,36 |
| répétition du couple grosse caisse / caisse claire (retards 1, 2, 4, 8) | vecteur | d 0,19 | d 0,25 | d 0,58 | d 0,10 | 1,58 |
| vélocité moyenne : kick (MIDI) | 58,7 | 30,5 | 69,4 | 80,0 | 68,8 | 1,18 |
| vélocité moyenne : snare (MIDI) | 66,9 | 50,2 | 69,5 | 67,0 | 57,0 | 0,64 |
| vélocité moyenne : hat_closed (MIDI) | — | 48,2 | 63,5 | — | 77,9 | — |
| vélocité moyenne : hat_pedal (MIDI) | 59,7 | 64,3 | 62,6 | — | 94,2 | 1,62 |
| vélocité moyenne : hat_open (MIDI) | — | 49,9 | 69,9 | — | 99,5 | — |
| vélocité moyenne : ride (MIDI) | — | 69,4 | 76,1 | 80,0 | 79,0 | — |
| vélocité moyenne : crash (MIDI) | — | 84,0 | 83,5 | — | 89,7 | — |
| vélocité moyenne : tom (MIDI) | 72,3 | 86,1 | 60,7 | 87,0 | 71,0 | 1,10 |

**mise en place, tempo, swing**

| métrique | généré | `gmd` | `groove2groove` | `lmd` | `rwc` | écart |
|---|---|---|---|---|---|---|
| tempo, médiane (BPM) | 92,0 | 93,0 | 210 | 93,0 | 120 | 1,33 |
| graines dans la plage p10–p90 de la référence | 0,88 | 0,80 | 0,80 | 0,80 | 0,80 | 1,60 |
| position de la croche retardée, médiane | 0,49 | 0,49 | 0,50 | 0,62 | 0,71 | 1,32 |
| pièces en grille ternaire | 0,00 | 0,00 | 0,00 | 0,00 | 0,00 | 0,00 |
| comping : écart à la grille, écart type (ms) | 1,96 | — | 16,0 | — | — | 1,15 |
| comping : écart à la grille, médiane (ms) | -5,39 | — | 2,38 | — | — | 2,10 |
| batterie : écart à la grille, écart type (ms) | 2,60 | 31,5 | — | — | — | 2,58 |
| batterie : écart à la grille, médiane (ms) | -4,17 | -21,1 | — | — | — | 2,17 |
| kick : écart médian à la grille (ms) | -1,40 | -16,9 | — | — | — | 1,20 |
| snare : écart médian à la grille (ms) | -7,30 | -25,0 | — | — | — | 1,77 |
| hat_closed : écart médian à la grille (ms) | — | -22,6 | — | — | — | — |
| basse − grosse caisse, médiane (ms) | 0,00 | — | 0,00 | — | 0,00 | 0,00 |
| basse − grosse caisse, écart type (ms) | 1,81 | — | 3,15 | — | 3,03 | 0,12 |
| comping − caisse claire, médiane (ms) | 1,37 | — | 0,00 | — | -8,93 | 1,86 |
| comping − caisse claire, écart type (ms) | 2,02 | — | 14,4 | — | 23,1 | 1,82 |

## `jazz_waltz` — profil `gmd_jazz_waltz`

Distance moyenne **1,36** (grille par défaut), 1,31 (grille utilisateur). Tempos générés 118–194 BPM, 13 graines sur 16 détectées ternaires. Percussion hors rôles GMD : 0 % des coups. Accords du moteur non analysés : 0.

### Distance par couche et par source

| couche | `lmd` | `mckenzie` | `pdmx` | `wjazzd` | couche | grille utilisateur |
|---|---|---|---|---|---|---|
| basse | 0,90 (18) | 1,31 (19) | — | 0,84 (9) | **1,02** | 0,97 |
| comping | 1,80 (24) | 1,70 (25) | 1,57 (24) | — | **1,69** | 1,56 |
| batterie | 2,52 (20) | 1,00 (26) | 1,96 (19) | — | **1,83** | 1,81 |
| mise en place, tempo, swing | 1,25 (4) | 0,77 (12) | — | 0,63 (3) | **0,88** | 0,89 |

Entre parenthèses : nombre de métriques comparées à cette source.

### Les plus grands écarts

1. **comping — tierce et septième ensemble** (écart : 7,25 × l'écart typique entre deux styles) : généré 0,76, cible 0,42 (pdmx) ; valeur par source : lmd 0,15, mckenzie 0,14, pdmx 0,42.
   Réglé par : `harmonium/profiles/gmd_jazz_waltz/profile.toml` → `accompaniment.chords.voicing` ('rootless') ; `harmonium/profiles/gmd_jazz_waltz/profile.toml` → `accompaniment.chords.color` (table de 5 champs).
2. **comping — tension diatonique présente** (écart : 6,59 × l'écart typique entre deux styles) : généré 0,50, cible 0,28 (mckenzie) ; valeur par source : lmd 0,15, mckenzie 0,28, pdmx 0,07.
   Réglé par : `harmonium/profiles/gmd_jazz_waltz/profile.toml` → `accompaniment.chords.voicing` ('rootless') ; `harmonium/profiles/gmd_jazz_waltz/profile.toml` → `accompaniment.chords.color` (table de 5 champs).
3. **comping — part d'anticipations (dernière croche)** (écart : 4,57 × l'écart typique entre deux styles) : généré 0,20, cible 0,13 (mckenzie) ; valeur par source : lmd 0,12, mckenzie 0,13, pdmx 0,05.
   Réglé par : `harmonium/profiles/gmd_jazz_waltz/profile.toml` → `accompaniment.chords.comping` (10 entrées) ; `harmonium/profiles/gmd_jazz_waltz/profile.toml` → `accompaniment.chords.patterns` (1 entrées) ; `harmonium/profiles/gmd_jazz_waltz/profile.toml` → `accompaniment.chords.phrases` (12 entrées) ; `harmonium/profiles/gmd_jazz_waltz/profile.toml` → `accompaniment.chords.default_pattern` (0).
4. **batterie — vélocité moyenne : hat_pedal** (écart : 3,76 × l'écart typique entre deux styles) : généré 54,2 MIDI, cible 50,5 MIDI (mckenzie) ; valeur par source : lmd 115, mckenzie 50,5.
   Réglé par : `harmonium/profiles/gmd_jazz_waltz/percussion.toml` → `voices` (7 entrées (kick, pedal, ride, snare, swirl, tap…)) ; `harmonium/profiles/gmd_jazz_waltz/dynamics.toml` → `percussion_velocity` ([[0.0, 0.8], [0.5, 1.0], [1.0, 1.2]]).
5. **batterie — vélocité moyenne : ride** (écart : 3,06 × l'écart typique entre deux styles) : généré 48,8 MIDI, cible 59,0 MIDI (mckenzie) ; valeur par source : lmd 86,4, mckenzie 59,0, pdmx 67,8.
   Réglé par : `harmonium/profiles/gmd_jazz_waltz/percussion.toml` → `voices` (7 entrées (kick, pedal, ride, snare, swirl, tap…)) ; `harmonium/profiles/gmd_jazz_waltz/dynamics.toml` → `percussion_velocity` ([[0.0, 0.8], [0.5, 1.0], [1.0, 1.2]]).

Grille utilisateur, plus grands écarts : comping — tension diatonique présente (5,54) ; comping — tierce et septième ensemble (5,22) ; batterie — vélocité moyenne : hat_pedal (3,76) ; comping — part d'anticipations (dernière croche) (3,18) ; batterie — vélocité moyenne : ride (3,03).

### Métriques : généré et références (grille par défaut)

Cellules : valeur de la source ; `d x` = distance de la distribution ou du vecteur au généré ; « écart » = moyenne des écarts normalisés sur les sources.


**basse**

| métrique | généré | `lmd` | `mckenzie` | `wjazzd` | écart |
|---|---|---|---|---|---|
| notes par mesure (moyenne) (notes) | 1,96 | 1,83 | 3,03 | — | 0,49 |
| probabilité d'attaque par pas | vecteur | grille ≠ | d 0,18 | — | 1,26 |
| mesures couvertes par les motifs x/. de la banque | 0,63 | 0,89 | 0,53 | — | 1,06 |
| répétition du rythme (retards 1, 2, 4, 8) | vecteur | d 0,06 | d 0,54 | — | 1,41 |
| répétition rythme + contour (retards 1, 2, 4, 8) | vecteur | d 0,19 | d 0,26 | d 0,07 | 0,90 |
| degrés au premier temps | distribution | d 0,27 | d 0,36 | d 0,20 | 1,37 |
| degrés aux autres temps | distribution | d 0,16 | d 0,15 | d 0,27 | 0,84 |
| degrés hors temps | distribution | d 0,32 | d 0,13 | — | 1,19 |
| intervalle à la fondamentale | distribution | d 0,24 | d 0,29 | d 0,15 | 1,20 |
| approche de l'accord suivant | distribution | d 0,27 | d 0,31 | d 0,34 | 1,87 |
| arrivée sur un changement d'accord | distribution | d 0,33 | d 0,43 | d 0,21 | 1,36 |
| intervalles mélodiques | distribution | d 0,21 | d 0,32 | d 0,40 | 0,98 |
| registre, médiane (MIDI) | 40,0 | 41,0 | 41,0 | 40,0 | 0,18 |
| registre, étendue p5–p95 (demi-tons) | 11,0 | 20,0 | 23,0 | 20,0 | 2,14 |
| durée médiane (temps) | 1,00 | 1,27 | 0,88 | — | 0,88 |
| durée / temps jusqu'à l'attaque suivante, médiane | 1,00 | 0,97 | 0,97 | — | 0,29 |
| part de notes détachées (< 0,5) | 0,01 | 0,03 | 0,12 | — | 1,14 |
| vélocité moyenne (MIDI) | 76,6 | 96,2 | 66,6 | — | 1,51 |
| vélocité, écart type (MIDI) | 14,8 | 16,9 | 20,2 | — | 0,91 |

**comping**

| métrique | généré | `lmd` | `mckenzie` | `pdmx` | écart |
|---|---|---|---|---|---|
| attaques par mesure (moyenne) (attaques) | 1,82 | 4,03 | 5,25 | 2,32 | 0,58 |
| probabilité d'attaque par pas | vecteur | grille ≠ | d 0,39 | grille ≠ | 1,77 |
| mesures couvertes par les motifs x/. de la banque | 0,01 | 0,58 | 0,24 | 0,77 | 2,00 |
| part d'attaques hors temps | 0,24 | 0,44 | 0,58 | 0,18 | 2,08 |
| part d'anticipations (dernière croche) | 0,20 | 0,12 | 0,13 | 0,05 | 3,57 |
| répétition du rythme (retards 1, 2, 4, 8) | vecteur | d 0,22 | d 0,21 | d 0,37 | 1,27 |
| répétition rythme + classes de hauteur (retards 1, 2, 4, 8) | vecteur | d 0,09 | d 0,02 | d 0,10 | 0,77 |
| notes par attaque | distribution | d 0,69 | d 0,76 | d 0,78 | 3,12 |
| étendue d'un voicing, médiane (demi-tons) | 12,0 | 3,00 | 0,00 | 6,00 | 2,24 |
| attaques multi-notes dans les empilements les plus vus de la banque | 0,09 | 0,60 | 0,27 | 0,77 | 1,87 |
| tierce présente | 0,95 | 0,41 | 0,32 | 0,90 | 2,90 |
| septième présente | 0,77 | 0,29 | 0,28 | 0,42 | 3,86 |
| fondamentale présente | 0,43 | 0,45 | 0,36 | 1,00 | 1,67 |
| tierce et septième ensemble | 0,76 | 0,15 | 0,14 | 0,42 | 4,00 |
| tension diatonique présente | 0,50 | 0,15 | 0,28 | 0,07 | 4,00 |
| intervalles à la fondamentale présents | distribution | d 0,84 | d 0,96 | d 1,18 | 2,43 |
| registre moyen d'un voicing, médiane (MIDI) | 61,2 | 62,6 | 65,0 | 62,0 | 0,32 |
| note la plus grave, médiane (MIDI) | 54,0 | 58,0 | 59,0 | 59,0 | 0,84 |
| note la plus aiguë, médiane (MIDI) | 67,0 | 67,0 | 69,0 | 65,0 | 0,20 |
| durée médiane (temps) | 0,87 | 0,72 | 0,35 | 0,95 | 1,82 |
| durée / écart à l'attaque suivante, médiane | 0,50 | 1,00 | 0,80 | 0,95 | 2,80 |
| part d'attaques détachées (< 0,5) | 0,34 | 0,08 | 0,25 | 0,14 | 1,90 |
| vélocité moyenne (MIDI) | 56,0 | 85,8 | 50,5 | 74,3 | 2,17 |
| vélocité, écart type (MIDI) | 16,4 | 22,9 | 18,5 | 16,8 | 1,14 |
| notes fantômes (< 60 % de la médiane) | 0,00 | 0,00 | 0,10 | 0,00 | 1,40 |

**batterie**

| métrique | généré | `lmd` | `mckenzie` | `pdmx` | écart |
|---|---|---|---|---|---|
| coups par mesure : kick (coups) | 0,38 | 1,17 | 0,34 | 0,10 | 0,51 |
| coups par mesure : snare (coups) | 3,06 | 0,71 | 2,17 | 2,99 | 0,84 |
| coups par mesure : sidestick (coups) | 0,00 | 0,89 | 0,11 | 0,00 | 0,76 |
| coups par mesure : hat_closed (coups) | 0,00 | 1,28 | 0,00 | 0,23 | 0,26 |
| coups par mesure : hat_pedal (coups) | 1,57 | 0,45 | 1,01 | 0,00 | 2,43 |
| coups par mesure : hat_open (coups) | 0,00 | 0,04 | 0,18 | 0,00 | 0,28 |
| coups par mesure : ride (coups) | 1,14 | 2,30 | 2,75 | 1,32 | 1,09 |
| coups par mesure : ride_bell (coups) | 0,00 | 0,04 | 0,48 | 0,00 | 1,41 |
| coups par mesure : crash (coups) | 0,00 | 0,14 | 0,04 | 0,06 | 0,60 |
| coups par mesure : tom (coups) | 0,01 | 0,02 | 0,09 | 0,01 | 0,07 |
| probabilité par pas : kick | vecteur | grille ≠ | d 0,04 | grille ≠ | 0,38 |
| probabilité par pas : snare | vecteur | grille ≠ | d 0,26 | grille ≠ | 1,90 |
| probabilité par pas : hat_closed | vecteur | grille ≠ | d 0,00 | grille ≠ | 0,00 |
| probabilité par pas : hat_pedal | vecteur | grille ≠ | d 0,10 | grille ≠ | 1,32 |
| probabilité par pas : hat_open | vecteur | grille ≠ | d 0,02 | grille ≠ | 0,57 |
| probabilité par pas : ride | vecteur | grille ≠ | d 0,14 | grille ≠ | 2,46 |
| rôle qui porte la pulsation | distribution | d 0,29 | d 0,05 | d 0,23 | 0,50 |
| figure de la pulsation | distribution | d 0,53 | d 0,25 | d 0,59 | 1,30 |
| mesures couvertes par les motifs de grosse caisse de la banque | 0,87 | 0,88 | 0,85 | 0,62 | 0,81 |
| mesures couvertes par les motifs de caisse claire de la banque | 0,06 | 0,91 | 0,71 | 0,36 | 2,46 |
| mesures couvertes par les couples grosse caisse / caisse claire de la banque | 0,01 | 0,73 | 0,58 | 0,29 | 2,03 |
| répétition du couple grosse caisse / caisse claire (retards 1, 2, 4, 8) | vecteur | d 0,58 | d 0,23 | d 0,64 | 2,71 |
| vélocité moyenne : kick (MIDI) | 29,5 | 97,0 | 25,4 | 71,6 | 2,37 |
| vélocité moyenne : snare (MIDI) | 41,9 | 94,7 | 37,8 | 66,2 | 2,16 |
| vélocité moyenne : hat_closed (MIDI) | — | 73,0 | — | 80,0 | — |
| vélocité moyenne : hat_pedal (MIDI) | 54,2 | 115 | 50,5 | — | 2,22 |
| vélocité moyenne : hat_open (MIDI) | — | 82,4 | 49,4 | — | — |
| vélocité moyenne : ride (MIDI) | 48,8 | 86,4 | 59,0 | 67,8 | 2,67 |
| vélocité moyenne : crash (MIDI) | — | 96,6 | 48,7 | — | — |
| vélocité moyenne : tom (MIDI) | — | 86,7 | 33,5 | — | — |

**mise en place, tempo, swing**

| métrique | généré | `lmd` | `mckenzie` | `wjazzd` | écart |
|---|---|---|---|---|---|
| tempo, médiane (BPM) | 157 | 97,0 | 130 | 178 | 1,58 |
| graines dans la plage p10–p90 de la référence | 0,62 | 0,80 | 0,80 | 0,80 | 0,70 |
| position de la croche retardée, médiane | 0,69 | 0,67 | 0,67 | — | 0,29 |
| pièces en grille ternaire | 0,81 | 0,33 | 0,91 | 0,57 | 0,78 |
| basse : écart à la grille, écart type (ms) | 3,41 | — | 26,7 | — | 1,22 |
| basse : écart à la grille, médiane (ms) | 0,00 | — | 0,00 | — | 0,00 |
| comping : écart à la grille, écart type (ms) | 8,98 | — | 42,9 | — | 2,77 |
| comping : écart à la grille, médiane (ms) | 0,00 | — | 6,25 | — | 1,69 |
| batterie : écart à la grille, écart type (ms) | 19,4 | — | 28,6 | — | 0,82 |
| batterie : écart à la grille, médiane (ms) | 0,00 | — | 0,00 | — | 0,00 |
| kick : écart médian à la grille (ms) | 5,20 | — | 8,20 | — | 0,23 |
| snare : écart médian à la grille (ms) | 0,00 | — | 0,00 | — | 0,00 |
| basse − grosse caisse, médiane (ms) | — | — | -4,82 | — | — |
| basse − grosse caisse, écart type (ms) | — | — | 32,1 | — | — |
| comping − caisse claire, médiane (ms) | — | — | 6,87 | — | — |
| comping − caisse claire, écart type (ms) | — | — | 37,0 | — | — |

## `bossa` — profil `gmd_latin_brazilian_bossa`

Distance moyenne **1,31** (grille par défaut), 1,30 (grille utilisateur). Tempos générés 104–176 BPM, 0 graines sur 16 détectées ternaires. Percussion hors rôles GMD : 0 % des coups. Accords du moteur non analysés : 0.

### Distance par couche et par source

| couche | `groove2groove` | `guitarset` | `lmd` | `pdmx` | `rwc` | couche | grille utilisateur |
|---|---|---|---|---|---|---|---|
| basse | 0,99 (19) | — | 1,23 (19) | 1,10 (19) | 1,10 (19) | **1,11** | 1,08 |
| comping | 1,04 (25) | 1,18 (22) | 1,33 (25) | 1,16 (25) | 1,27 (25) | **1,20** | 1,14 |
| batterie | 1,89 (28) | — | 2,52 (28) | 2,02 (26) | — | **2,14** | 2,15 |
| mise en place, tempo, swing | 1,00 (10) | 1,38 (6) | 0,18 (4) | 0,70 (4) | — | **0,81** | 0,82 |

Entre parenthèses : nombre de métriques comparées à cette source.

### Les plus grands écarts

1. **comping — tierce et septième ensemble** (écart : 6,45 × l'écart typique entre deux styles) : généré 0,72, cible 0,36 (pdmx) ; valeur par source : groove2groove 0,26, guitarset 0,04, lmd 0,26, pdmx 0,36, rwc 0,34.
   Réglé par : `harmonium/profiles/gmd_latin_brazilian_bossa/profile.toml` → `accompaniment.chords.voicing` ('guide_tones') ; `harmonium/profiles/gmd_latin_brazilian_bossa/profile.toml` → `accompaniment.chords.color` (table de 5 champs) ; `harmonium/profiles/gmd_latin_brazilian_bossa/profile.toml` → `accompaniment.chords.spread.up_note_count` (2) ; `harmonium/profiles/gmd_latin_brazilian_bossa/profile.toml` → `accompaniment.chords.spread.max_spread_ratio` (0.4).
2. **basse — approche de l'accord suivant** (écart : 5,26 × l'écart typique entre deux styles) : écart moyen 0,78 vs pdmx ; plus grands écarts : classe same_root : généré 1,00 pour cible 0,21; classe other : généré 0,00 pour cible 0,25; classe fifth : généré 0,00 pour cible 0,15.
   Réglé par : `harmonium/profiles/gmd_latin_brazilian_bossa/profile.toml` → `accompaniment.bass.passing.none_weight` (599) ; `harmonium/profiles/gmd_latin_brazilian_bossa/profile.toml` → `accompaniment.bass.passing.rules` (2 entrées) ; `harmonium/profiles/gmd_latin_brazilian_bossa/profile.toml` → `accompaniment.bass.templates` (3 entrées).
3. **comping — septième présente** (écart : 4,64 × l'écart typique entre deux styles) : généré 0,79, cible 0,46 (pdmx) ; valeur par source : groove2groove 0,36, guitarset 0,05, lmd 0,33, pdmx 0,46, rwc 0,45.
   Réglé par : `harmonium/profiles/gmd_latin_brazilian_bossa/profile.toml` → `accompaniment.chords.voicing` ('guide_tones') ; `harmonium/profiles/gmd_latin_brazilian_bossa/profile.toml` → `accompaniment.chords.color` (table de 5 champs) ; `harmonium/profiles/gmd_latin_brazilian_bossa/profile.toml` → `accompaniment.chords.spread.up_note_count` (2) ; `harmonium/profiles/gmd_latin_brazilian_bossa/profile.toml` → `accompaniment.chords.spread.max_spread_ratio` (0.4).
4. **mise en place, tempo, swing — comping : écart à la grille, médiane** (écart : 4,56 × l'écart typique entre deux styles) : généré -11,0 ms, cible 3,85 ms (groove2groove) ; valeur par source : groove2groove 3,85, guitarset 7,87.
   Réglé par : `harmonium/profiles/gmd_latin_brazilian_bossa/profile.toml` → `performance.tracks.Chords.offsets` (16 valeurs) ; `harmonium/profiles/gmd_latin_brazilian_bossa/profile.toml` → `performance.tracks.Chords.jitter` (0.02).
5. **batterie — coups par mesure : kick** (écart : 4,37 × l'écart typique entre deux styles) : généré 4,40 coups, cible 1,58 coups (lmd) ; valeur par source : groove2groove 0,61, lmd 1,58, pdmx 1,54.
   Réglé par : `harmonium/profiles/gmd_latin_brazilian_bossa/percussion.toml` → `patterns` (9 entrées) ; `harmonium/profiles/gmd_latin_brazilian_bossa/percussion.toml` → `phrases` (30 entrées) ; `harmonium/profiles/gmd_latin_brazilian_bossa/percussion.toml` → `voices` (8 entrées (kick, sidestick, snare, hat, pedal, ride…)) ; `harmonium/profiles/gmd_latin_brazilian_bossa/dynamics.toml` → `percussion_intensity` ([[0.0, -1.0], [0.5, 0.0], [1.0, 1.0]]) ; `harmonium/profiles/gmd_latin_brazilian_bossa/dynamics.toml` → `density_percussion` ([[0.0, 0.0], [1.0, 0.0]]) ; `harmonium/profiles/gmd_latin_brazilian_bossa/session.toml` → `variants[group=kit]` (4 entrées (standard, room, jazz, balais)).

Grille utilisateur, plus grands écarts : basse — approche de l'accord suivant (4,80) ; mise en place, tempo, swing — comping : écart à la grille, médiane (4,63) ; batterie — coups par mesure : kick (4,43) ; comping — tierce et septième ensemble (3,98) ; batterie — coups par mesure : hat_pedal (3,73).

### Métriques : généré et références (grille par défaut)

Cellules : valeur de la source ; `d x` = distance de la distribution ou du vecteur au généré ; « écart » = moyenne des écarts normalisés sur les sources.


**basse**

| métrique | généré | `groove2groove` | `lmd` | `pdmx` | `rwc` | écart |
|---|---|---|---|---|---|---|
| notes par mesure (moyenne) (notes) | 4,51 | 3,48 | 4,20 | 3,53 | 3,95 | 0,59 |
| probabilité d'attaque par pas | vecteur | d 0,07 | d 0,09 | d 0,10 | d 0,06 | 0,58 |
| mesures couvertes par les motifs x/. de la banque | 0,77 | 0,82 | 0,66 | 0,57 | 0,77 | 0,81 |
| répétition du rythme (retards 1, 2, 4, 8) | vecteur | d 0,19 | d 0,33 | d 0,36 | d 0,27 | 1,36 |
| répétition rythme + contour (retards 1, 2, 4, 8) | vecteur | d 0,05 | d 0,24 | d 0,23 | d 0,15 | 0,88 |
| degrés au premier temps | distribution | d 0,31 | d 0,29 | d 0,52 | d 0,22 | 1,66 |
| degrés aux autres temps | distribution | d 0,16 | d 0,29 | d 0,36 | d 0,18 | 1,08 |
| degrés hors temps | distribution | d 0,54 | d 0,60 | d 0,52 | d 0,47 | 2,82 |
| intervalle à la fondamentale | distribution | d 0,25 | d 0,26 | d 0,21 | d 0,21 | 1,24 |
| approche de l'accord suivant | distribution | d 0,85 | d 0,90 | d 0,78 | d 0,93 | 4,00 |
| arrivée sur un changement d'accord | distribution | d 0,40 | d 0,30 | d 0,57 | d 0,27 | 1,63 |
| intervalles mélodiques | distribution | d 0,16 | d 0,21 | d 0,23 | d 0,19 | 0,62 |
| registre, médiane (MIDI) | 40,0 | 36,0 | 37,0 | 38,0 | 36,0 | 0,86 |
| registre, étendue p5–p95 (demi-tons) | 11,0 | 15,0 | 20,0 | 14,2 | 18,0 | 1,24 |
| durée médiane (temps) | 0,50 | 0,95 | 0,52 | 0,50 | 0,50 | 0,53 |
| durée / temps jusqu'à l'attaque suivante, médiane | 1,00 | 0,85 | 0,94 | 1,00 | 0,83 | 0,90 |
| part de notes détachées (< 0,5) | 0,00 | 0,10 | 0,17 | 0,11 | 0,13 | 2,18 |
| vélocité moyenne (MIDI) | 83,4 | 77,2 | 92,8 | 73,0 | 93,0 | 0,91 |
| vélocité, écart type (MIDI) | 11,1 | 11,3 | 15,4 | 13,8 | 13,4 | 0,56 |

**comping**

| métrique | généré | `groove2groove` | `guitarset` | `lmd` | `pdmx` | `rwc` | écart |
|---|---|---|---|---|---|---|---|
| attaques par mesure (moyenne) (attaques) | 3,50 | 5,73 | 6,02 | 6,96 | 3,87 | 6,12 | 0,64 |
| probabilité d'attaque par pas | vecteur | d 0,15 | d 0,17 | d 0,20 | d 0,08 | d 0,18 | 0,71 |
| mesures couvertes par les motifs x/. de la banque | 0,26 | 0,54 | 0,37 | 0,53 | 0,33 | 0,67 | 1,47 |
| part d'attaques hors temps | 0,48 | 0,55 | 0,55 | 0,60 | 0,48 | 0,47 | 0,58 |
| part d'anticipations (dernière croche) | 0,16 | 0,14 | 0,12 | 0,16 | 0,12 | 0,13 | 1,31 |
| répétition du rythme (retards 1, 2, 4, 8) | vecteur | d 0,14 | d 0,12 | d 0,12 | d 0,09 | d 0,18 | 0,61 |
| répétition rythme + classes de hauteur (retards 1, 2, 4, 8) | vecteur | d 0,03 | d 0,01 | d 0,02 | d 0,09 | d 0,17 | 0,69 |
| notes par attaque | distribution | d 0,52 | d 0,52 | d 0,50 | d 0,44 | d 0,34 | 1,95 |
| étendue d'un voicing, médiane (demi-tons) | 7,00 | 3,00 | 5,00 | 12,0 | 9,00 | 6,00 | 0,70 |
| attaques multi-notes dans les empilements les plus vus de la banque | 0,56 | 0,57 | 0,63 | 0,25 | 0,58 | 0,78 | 0,82 |
| tierce présente | 0,85 | 0,45 | 0,45 | 0,60 | 0,55 | 0,46 | 3,83 |
| septième présente | 0,79 | 0,36 | 0,05 | 0,33 | 0,46 | 0,45 | 3,76 |
| fondamentale présente | 0,25 | 0,41 | 0,59 | 0,58 | 0,58 | 0,49 | 3,23 |
| tierce et septième ensemble | 0,72 | 0,26 | 0,04 | 0,26 | 0,36 | 0,34 | 4,00 |
| tension diatonique présente | 0,34 | 0,12 | 0,31 | 0,14 | 0,28 | 0,16 | 2,65 |
| intervalles à la fondamentale présents | distribution | d 0,67 | d 0,81 | d 0,78 | d 0,63 | d 0,68 | 1,74 |
| registre moyen d'un voicing, médiane (MIDI) | 60,5 | 59,0 | 56,3 | 56,5 | 60,0 | 59,0 | 0,39 |
| note la plus grave, médiane (MIDI) | 56,0 | 55,0 | 52,0 | 46,0 | 55,0 | 54,0 | 0,65 |
| note la plus aiguë, médiane (MIDI) | 65,0 | 62,0 | 60,0 | 66,0 | 66,0 | 65,0 | 0,30 |
| durée médiane (temps) | 0,75 | 0,78 | 0,61 | 0,31 | 0,50 | 0,44 | 1,70 |
| durée / écart à l'attaque suivante, médiane | 0,67 | 1,07 | 1,01 | 0,84 | 0,95 | 0,50 | 1,83 |
| part d'attaques détachées (< 0,5) | 0,20 | 0,15 | 0,13 | 0,22 | 0,18 | 0,39 | 0,75 |
| vélocité moyenne (MIDI) | 68,7 | 55,5 | — | 71,4 | 87,1 | 76,1 | 1,26 |
| vélocité, écart type (MIDI) | 15,4 | 13,4 | — | 21,4 | 16,5 | 16,8 | 1,01 |
| notes fantômes (< 60 % de la médiane) | 0,03 | 0,02 | — | 0,06 | 0,07 | 0,02 | 1,30 |

**batterie**

| métrique | généré | `groove2groove` | `lmd` | `pdmx` | écart |
|---|---|---|---|---|---|
| coups par mesure : kick (coups) | 4,40 | 0,61 | 1,58 | 1,54 | 3,96 |
| coups par mesure : snare (coups) | 0,33 | 2,05 | 1,21 | 0,53 | 0,71 |
| coups par mesure : sidestick (coups) | 1,30 | 1,69 | 2,17 | 1,84 | 1,36 |
| coups par mesure : hat_closed (coups) | 2,58 | 2,95 | 5,31 | 4,21 | 0,80 |
| coups par mesure : hat_pedal (coups) | 2,07 | 0,97 | 0,22 | 0,00 | 3,49 |
| coups par mesure : hat_open (coups) | 0,00 | 0,04 | 0,20 | 0,03 | 0,34 |
| coups par mesure : ride (coups) | 4,52 | 1,80 | 1,15 | 0,29 | 3,59 |
| coups par mesure : ride_bell (coups) | 0,00 | 0,13 | 0,18 | 0,00 | 0,84 |
| coups par mesure : crash (coups) | 0,00 | 0,01 | 0,52 | 0,19 | 1,80 |
| coups par mesure : tom (coups) | 0,25 | 0,13 | 0,40 | 0,04 | 0,37 |
| probabilité par pas : kick | vecteur | d 0,25 | d 0,21 | d 0,22 | 2,14 |
| probabilité par pas : snare | vecteur | d 0,13 | d 0,09 | d 0,04 | 0,62 |
| probabilité par pas : hat_closed | vecteur | d 0,04 | d 0,19 | d 0,10 | 0,60 |
| probabilité par pas : hat_pedal | vecteur | d 0,11 | d 0,13 | d 0,13 | 1,57 |
| probabilité par pas : hat_open | vecteur | d 0,00 | d 0,01 | d 0,00 | 0,20 |
| probabilité par pas : ride | vecteur | d 0,18 | d 0,21 | d 0,27 | 3,58 |
| rôle qui porte la pulsation | distribution | d 0,31 | d 0,48 | d 0,56 | 1,18 |
| figure de la pulsation | distribution | d 0,25 | d 0,45 | d 0,18 | 0,83 |
| mesures couvertes par les motifs de grosse caisse de la banque | 0,39 | 0,99 | 0,92 | 0,51 | 2,14 |
| mesures couvertes par les motifs de caisse claire de la banque | 0,44 | 0,79 | 0,82 | 0,37 | 1,29 |
| mesures couvertes par les couples grosse caisse / caisse claire de la banque | 0,11 | 0,72 | 0,63 | 0,04 | 1,66 |
| répétition du couple grosse caisse / caisse claire (retards 1, 2, 4, 8) | vecteur | d 0,56 | d 0,71 | d 0,64 | 3,57 |
| vélocité moyenne : kick (MIDI) | 46,4 | 65,2 | 97,0 | 72,5 | 2,15 |
| vélocité moyenne : snare (MIDI) | 40,9 | 61,1 | 82,7 | 74,2 | 2,77 |
| vélocité moyenne : hat_closed (MIDI) | 72,0 | 66,2 | 78,7 | 75,2 | 0,71 |
| vélocité moyenne : hat_pedal (MIDI) | 72,9 | 59,3 | 67,6 | — | 1,10 |
| vélocité moyenne : hat_open (MIDI) | — | 64,7 | 66,5 | — | — |
| vélocité moyenne : ride (MIDI) | 90,9 | 63,9 | 64,1 | 78,0 | 3,06 |
| vélocité moyenne : crash (MIDI) | — | 56,5 | 60,1 | 78,8 | — |
| vélocité moyenne : tom (MIDI) | 60,3 | 65,6 | 68,3 | — | 0,70 |

**mise en place, tempo, swing**

| métrique | généré | `groove2groove` | `guitarset` | `lmd` | `pdmx` | écart |
|---|---|---|---|---|---|---|
| tempo, médiane (BPM) | 128 | 130 | 139 | 120 | 150 | 0,46 |
| graines dans la plage p10–p90 de la référence | 0,56 | 0,80 | 0,80 | 0,80 | 0,80 | 1,01 |
| position de la croche retardée, médiane | 0,49 | 0,50 | 0,54 | 0,50 | 0,50 | 0,29 |
| pièces en grille ternaire | 0,00 | 0,00 | 0,11 | 0,00 | 0,00 | 0,08 |
| comping : écart à la grille, écart type (ms) | 4,89 | 16,9 | 23,9 | — | — | 1,27 |
| comping : écart à la grille, médiane (ms) | -11,0 | 3,85 | 7,87 | — | — | 4,00 |
| basse − grosse caisse, médiane (ms) | 0,00 | 0,00 | — | — | — | 0,00 |
| basse − grosse caisse, écart type (ms) | 1,38 | 3,28 | — | — | — | 0,18 |
| comping − caisse claire, médiane (ms) | -3,70 | 3,57 | — | — | — | 2,32 |
| comping − caisse claire, écart type (ms) | 4,80 | 16,0 | — | — | — | 1,22 |

## `funk` — profil `gmd_funk`

Distance moyenne **1,31** (grille par défaut), 1,33 (grille utilisateur). Tempos générés 80–126 BPM, 0 graines sur 16 détectées ternaires. Percussion hors rôles GMD : 0 % des coups. Accords du moteur non analysés : 0.

### Distance par couche et par source

| couche | `gmd` | `groove2groove` | `guitarset` | `lmd` | `pdmx` | `rwc` | couche | grille utilisateur |
|---|---|---|---|---|---|---|---|---|
| basse | — | 1,01 (19) | — | 1,98 (19) | 1,11 (19) | 1,63 (18) | **1,43** | 1,47 |
| comping | — | 1,32 (25) | 1,07 (22) | 1,68 (25) | 1,57 (25) | 1,68 (24) | **1,46** | 1,43 |
| batterie | 0,95 (29) | 1,35 (29) | — | 1,96 (29) | 1,92 (28) | 1,86 (26) | **1,61** | 1,68 |
| mise en place, tempo, swing | 0,29 (9) | 1,03 (10) | 1,32 (6) | 0,41 (4) | 0,29 (4) | 1,04 (4) | **0,73** | 0,73 |

Entre parenthèses : nombre de métriques comparées à cette source.

### Les plus grands écarts

1. **comping — tierce et septième ensemble** (écart : 7,11 × l'écart typique entre deux styles) : généré 0,80, cible 0,52 (rwc) ; valeur par source : groove2groove 0,34, guitarset 0,04, lmd 0,15, pdmx 0,40, rwc 0,52.
   Réglé par : `harmonium/profiles/gmd_funk/profile.toml` → `accompaniment.chords.voicing` ('guide_tones') ; `harmonium/profiles/gmd_funk/profile.toml` → `accompaniment.chords.color` (table de 5 champs) ; `harmonium/profiles/gmd_funk/profile.toml` → `accompaniment.chords.spread.up_note_count` (2) ; `harmonium/profiles/gmd_funk/profile.toml` → `accompaniment.chords.spread.max_spread_ratio` (0.4).
2. **batterie — vélocité moyenne : hat_open** (écart : 6,99 × l'écart typique entre deux styles) : généré 34,4 MIDI, cible 75,5 MIDI (groove2groove) ; valeur par source : gmd 97,7, groove2groove 75,5, lmd 82,0, pdmx 85,3, rwc 98,6.
   Réglé par : `harmonium/profiles/gmd_funk/percussion.toml` → `voices` (9 entrées (kick, hat, open, pedal, ride, sidestick…)) ; `harmonium/profiles/gmd_funk/dynamics.toml` → `percussion_velocity` ([[0.0, 0.6], [0.5, 1.0], [1.0, 1.3]]).
3. **comping — septième présente** (écart : 5,41 × l'écart typique entre deux styles) : généré 0,90, cible 0,56 (rwc) ; valeur par source : groove2groove 0,46, guitarset 0,05, lmd 0,27, pdmx 0,49, rwc 0,56.
   Réglé par : `harmonium/profiles/gmd_funk/profile.toml` → `accompaniment.chords.voicing` ('guide_tones') ; `harmonium/profiles/gmd_funk/profile.toml` → `accompaniment.chords.color` (table de 5 champs) ; `harmonium/profiles/gmd_funk/profile.toml` → `accompaniment.chords.spread.up_note_count` (2) ; `harmonium/profiles/gmd_funk/profile.toml` → `accompaniment.chords.spread.max_spread_ratio` (0.4).
4. **batterie — vélocité moyenne : tom** (écart : 5,08 × l'écart typique entre deux styles) : généré 37,2 MIDI, cible 62,7 MIDI (groove2groove) ; valeur par source : gmd 104, groove2groove 62,7, lmd 90,7, pdmx 83,1.
   Réglé par : `harmonium/profiles/gmd_funk/percussion.toml` → `voices` (9 entrées (kick, hat, open, pedal, ride, sidestick…)) ; `harmonium/profiles/gmd_funk/dynamics.toml` → `percussion_velocity` ([[0.0, 0.6], [0.5, 1.0], [1.0, 1.3]]).
5. **comping — notes fantômes (< 60 % de la médiane)** (écart : 3,28 × l'écart typique entre deux styles) : généré 0,09, cible 0,06 (rwc) ; valeur par source : groove2groove 0,04, lmd 0,05, pdmx 0,00, rwc 0,06.
   Réglé par : `harmonium/profiles/gmd_funk/profile.toml` → `accompaniment.chords.comping` (12 entrées) ; `harmonium/profiles/gmd_funk/profile.toml` → `accompaniment.chords.spread.velocity_jitter` (4).

Grille utilisateur, plus grands écarts : batterie — vélocité moyenne : hat_open (7,07) ; comping — fondamentale présente (5,03) ; batterie — vélocité moyenne : tom (4,64) ; comping — tierce et septième ensemble (4,63) ; comping — notes fantômes (< 60 % de la médiane) (3,79).

### Métriques : généré et références (grille par défaut)

Cellules : valeur de la source ; `d x` = distance de la distribution ou du vecteur au généré ; « écart » = moyenne des écarts normalisés sur les sources.


**basse**

| métrique | généré | `groove2groove` | `lmd` | `pdmx` | `rwc` | écart |
|---|---|---|---|---|---|---|
| notes par mesure (moyenne) (notes) | 5,74 | 5,37 | 7,38 | 5,91 | 7,70 | 0,85 |
| probabilité d'attaque par pas | vecteur | d 0,19 | d 0,20 | d 0,22 | d 0,25 | 1,53 |
| mesures couvertes par les motifs x/. de la banque | 0,19 | 0,22 | 0,44 | 0,16 | — | 0,60 |
| répétition du rythme (retards 1, 2, 4, 8) | vecteur | d 0,08 | d 0,39 | d 0,24 | d 0,41 | 1,31 |
| répétition rythme + contour (retards 1, 2, 4, 8) | vecteur | d 0,03 | d 0,24 | d 0,19 | d 0,44 | 1,18 |
| degrés au premier temps | distribution | d 0,33 | d 0,57 | d 0,62 | d 0,31 | 2,25 |
| degrés aux autres temps | distribution | d 0,34 | d 0,44 | d 0,65 | d 0,57 | 2,18 |
| degrés hors temps | distribution | d 0,34 | d 0,48 | d 0,60 | d 0,45 | 2,47 |
| intervalle à la fondamentale | distribution | d 0,33 | d 0,48 | d 0,62 | d 0,45 | 2,50 |
| approche de l'accord suivant | distribution | d 0,29 | d 0,28 | d 0,30 | d 0,56 | 2,17 |
| arrivée sur un changement d'accord | distribution | d 0,37 | d 0,61 | d 0,62 | d 0,74 | 2,46 |
| intervalles mélodiques | distribution | d 0,39 | d 0,53 | d 0,71 | d 0,57 | 1,73 |
| registre, médiane (MIDI) | 38,0 | 36,0 | 41,0 | 36,0 | 32,0 | 0,86 |
| registre, étendue p5–p95 (demi-tons) | 20,0 | 16,0 | 41,0 | 19,0 | 12,0 | 1,69 |
| durée médiane (temps) | 0,50 | 0,26 | 0,29 | 0,33 | 0,25 | 0,99 |
| durée / temps jusqu'à l'attaque suivante, médiane | 0,99 | 0,75 | 0,71 | 0,99 | 1,00 | 1,26 |
| part de notes détachées (< 0,5) | 0,09 | 0,30 | 0,31 | 0,21 | 0,18 | 2,78 |
| vélocité moyenne (MIDI) | 85,3 | 84,4 | 95,5 | 81,1 | 96,3 | 0,67 |
| vélocité, écart type (MIDI) | 11,2 | 15,3 | 22,5 | 5,29 | 14,3 | 1,45 |

**comping**

| métrique | généré | `groove2groove` | `guitarset` | `lmd` | `pdmx` | `rwc` | écart |
|---|---|---|---|---|---|---|---|
| attaques par mesure (moyenne) (attaques) | 6,25 | 6,48 | 7,81 | 6,77 | 3,65 | 7,55 | 0,35 |
| probabilité d'attaque par pas | vecteur | d 0,11 | d 0,12 | d 0,10 | d 0,20 | d 0,19 | 0,66 |
| mesures couvertes par les motifs x/. de la banque | 0,24 | 0,20 | 0,15 | 0,46 | 0,35 | — | 0,37 |
| part d'attaques hors temps | 0,65 | 0,65 | 0,68 | 0,63 | 0,61 | 0,69 | 0,28 |
| part d'anticipations (dernière croche) | 0,15 | 0,08 | 0,12 | 0,11 | 0,08 | 0,09 | 2,68 |
| répétition du rythme (retards 1, 2, 4, 8) | vecteur | d 0,04 | d 0,14 | d 0,33 | d 0,25 | d 0,34 | 1,03 |
| répétition rythme + classes de hauteur (retards 1, 2, 4, 8) | vecteur | d 0,04 | d 0,05 | d 0,21 | d 0,20 | d 0,46 | 1,88 |
| notes par attaque | distribution | d 0,49 | d 0,50 | d 0,55 | d 0,70 | d 0,39 | 2,22 |
| étendue d'un voicing, médiane (demi-tons) | 6,00 | 5,00 | 7,00 | 9,00 | 8,00 | 9,00 | 0,50 |
| attaques multi-notes dans les empilements les plus vus de la banque | 0,69 | 0,53 | 0,59 | 0,54 | 0,74 | 1,00 | 1,37 |
| tierce présente | 0,87 | 0,55 | 0,47 | 0,53 | 0,55 | 0,77 | 3,46 |
| septième présente | 0,90 | 0,46 | 0,05 | 0,27 | 0,49 | 0,56 | 3,89 |
| fondamentale présente | 0,17 | 0,47 | 0,58 | 0,59 | 0,66 | 0,63 | 3,90 |
| tierce et septième ensemble | 0,80 | 0,34 | 0,04 | 0,15 | 0,40 | 0,52 | 3,99 |
| tension diatonique présente | 0,32 | 0,10 | 0,30 | 0,16 | 0,11 | 0,45 | 2,86 |
| intervalles à la fondamentale présents | distribution | d 0,94 | d 1,07 | d 1,13 | d 1,08 | d 0,95 | 2,52 |
| registre moyen d'un voicing, médiane (MIDI) | 67,0 | 59,5 | 61,0 | 60,3 | 65,2 | 62,5 | 0,88 |
| note la plus grave, médiane (MIDI) | 64,0 | 56,0 | 56,0 | 56,0 | 63,0 | 57,0 | 1,15 |
| note la plus aiguë, médiane (MIDI) | 71,0 | 63,0 | 65,0 | 67,0 | 67,0 | 71,0 | 0,66 |
| durée médiane (temps) | 0,25 | 0,21 | 0,32 | 0,23 | 0,25 | 0,25 | 0,19 |
| durée / écart à l'attaque suivante, médiane | 0,97 | 0,69 | 0,94 | 0,62 | 0,94 | 0,50 | 1,56 |
| part d'attaques détachées (< 0,5) | 0,30 | 0,40 | 0,22 | 0,40 | 0,42 | 0,43 | 1,09 |
| vélocité moyenne (MIDI) | 69,2 | 58,8 | — | 89,4 | 81,5 | 84,7 | 1,78 |
| vélocité, écart type (MIDI) | 17,6 | 15,7 | — | 22,6 | 11,3 | 18,9 | 1,39 |
| notes fantômes (< 60 % de la médiane) | 0,09 | 0,04 | — | 0,05 | 0,00 | 0,06 | 2,91 |

**batterie**

| métrique | généré | `gmd` | `groove2groove` | `lmd` | `pdmx` | `rwc` | écart |
|---|---|---|---|---|---|---|---|
| coups par mesure : kick (coups) | 2,79 | 4,12 | 1,16 | 3,25 | 1,76 | 2,16 | 1,41 |
| coups par mesure : snare (coups) | 7,03 | 6,72 | 2,70 | 2,82 | 1,70 | 2,04 | 2,90 |
| coups par mesure : sidestick (coups) | 0,00 | 0,22 | 0,14 | 0,41 | 0,23 | 0,01 | 0,46 |
| coups par mesure : hat_closed (coups) | 6,54 | 6,15 | 6,13 | 6,52 | 6,81 | 7,08 | 0,17 |
| coups par mesure : hat_pedal (coups) | 0,96 | 2,03 | 0,98 | 1,55 | 0,05 | 0,43 | 1,40 |
| coups par mesure : hat_open (coups) | 0,20 | 0,96 | 0,77 | 0,65 | 1,00 | 0,83 | 2,44 |
| coups par mesure : ride (coups) | 0,68 | 1,19 | 0,97 | 0,69 | 0,11 | 0,00 | 0,46 |
| coups par mesure : ride_bell (coups) | 0,00 | 0,13 | 0,50 | 0,27 | 0,59 | 0,00 | 2,25 |
| coups par mesure : crash (coups) | 0,00 | 0,16 | 0,15 | 0,34 | 0,89 | 0,22 | 2,10 |
| coups par mesure : tom (coups) | 0,15 | 0,34 | 0,55 | 0,31 | 1,71 | 0,07 | 1,12 |
| probabilité par pas : kick | vecteur | d 0,10 | d 0,16 | d 0,18 | d 0,14 | d 0,15 | 1,39 |
| probabilité par pas : snare | vecteur | d 0,10 | d 0,29 | d 0,30 | d 0,34 | d 0,31 | 1,98 |
| probabilité par pas : hat_closed | vecteur | d 0,10 | d 0,10 | d 0,10 | d 0,18 | d 0,12 | 0,66 |
| probabilité par pas : hat_pedal | vecteur | d 0,07 | d 0,07 | d 0,13 | d 0,06 | d 0,04 | 0,94 |
| probabilité par pas : hat_open | vecteur | d 0,05 | d 0,03 | d 0,04 | d 0,05 | d 0,05 | 1,49 |
| probabilité par pas : ride | vecteur | d 0,03 | d 0,02 | d 0,02 | d 0,04 | d 0,04 | 0,49 |
| rôle qui porte la pulsation | distribution | d 0,09 | d 0,09 | d 0,03 | d 0,12 | d 0,10 | 0,23 |
| figure de la pulsation | distribution | d 0,24 | d 0,11 | d 0,23 | d 0,40 | d 0,28 | 0,72 |
| mesures couvertes par les motifs de grosse caisse de la banque | 0,24 | 0,37 | 0,83 | 0,77 | 0,61 | 0,35 | 1,76 |
| mesures couvertes par les motifs de caisse claire de la banque | 0,22 | 0,37 | 0,62 | 0,82 | 0,83 | 0,37 | 1,92 |
| mesures couvertes par les couples grosse caisse / caisse claire de la banque | 0,11 | 0,24 | 0,47 | 0,59 | 0,52 | — | 1,71 |
| répétition du couple grosse caisse / caisse claire (retards 1, 2, 4, 8) | vecteur | d 0,03 | d 0,23 | d 0,38 | d 0,37 | d 0,49 | 1,68 |
| vélocité moyenne : kick (MIDI) | 84,5 | 58,9 | 80,4 | 105 | 80,0 | 97,4 | 0,91 |
| vélocité moyenne : snare (MIDI) | 64,9 | 66,7 | 75,4 | 95,3 | 83,0 | 97,6 | 1,63 |
| vélocité moyenne : hat_closed (MIDI) | 70,3 | 62,7 | 76,3 | 91,0 | 61,5 | 87,2 | 1,63 |
| vélocité moyenne : hat_pedal (MIDI) | 67,6 | 54,1 | 61,7 | 100 | — | 89,8 | 2,16 |
| vélocité moyenne : hat_open (MIDI) | 34,4 | 97,7 | 75,5 | 82,0 | 85,3 | 98,6 | 4,00 |
| vélocité moyenne : ride (MIDI) | 75,2 | 73,9 | 72,6 | 86,9 | 75,3 | — | 0,54 |
| vélocité moyenne : crash (MIDI) | — | 67,5 | 71,4 | 89,7 | 77,5 | 99,6 | — |
| vélocité moyenne : tom (MIDI) | 37,2 | 104 | 62,7 | 90,7 | 83,1 | — | 3,67 |

**mise en place, tempo, swing**

| métrique | généré | `gmd` | `groove2groove` | `guitarset` | `lmd` | `pdmx` | `rwc` | écart |
|---|---|---|---|---|---|---|---|---|
| tempo, médiane (BPM) | 101 | 100 | 120 | 110 | 113 | 114 | 120 | 0,53 |
| graines dans la plage p10–p90 de la référence | 0,88 | 0,80 | 0,80 | 0,80 | 0,80 | 0,80 | 0,80 | 1,05 |
| position de la croche retardée, médiane | 0,49 | 0,51 | 0,50 | 0,54 | 0,50 | 0,50 | 0,50 | 0,27 |
| pièces en grille ternaire | 0,00 | 0,02 | 0,22 | 0,00 | 0,10 | 0,00 | 0,00 | 0,16 |
| comping : écart à la grille, écart type (ms) | 2,32 | — | 45,2 | 24,9 | — | — | — | 2,68 |
| comping : écart à la grille, médiane (ms) | -5,43 | — | 0,00 | 10,3 | — | — | — | 2,73 |
| batterie : écart à la grille, écart type (ms) | 4,84 | 28,8 | — | — | — | — | — | 2,13 |
| batterie : écart à la grille, médiane (ms) | -5,90 | -7,89 | — | — | — | — | — | 0,26 |
| kick : écart médian à la grille (ms) | -7,50 | -7,80 | — | — | — | — | — | 0,02 |
| snare : écart médian à la grille (ms) | -2,80 | -4,60 | — | — | — | — | — | 0,18 |
| hat_closed : écart médian à la grille (ms) | -5,80 | -6,30 | — | — | — | — | — | 0,08 |
| basse − grosse caisse, médiane (ms) | 0,00 | — | 0,00 | — | — | — | — | 0,00 |
| basse − grosse caisse, écart type (ms) | 1,81 | — | 6,18 | — | — | — | — | 0,41 |
| comping − caisse claire, médiane (ms) | 0,00 | — | 0,00 | — | — | — | — | 0,00 |
| comping − caisse claire, écart type (ms) | 3,11 | — | 17,1 | — | — | — | — | 1,53 |

## `swing` — profil `wjazzd_swing`

Distance moyenne **1,26** (grille par défaut), 1,17 (grille utilisateur). Tempos générés 106–259 BPM, 10 graines sur 16 détectées ternaires. Percussion hors rôles GMD : 0 % des coups. Accords du moteur non analysés : 0.

### Distance par couche et par source

| couche | `filobass` | `gmd` | `groove2groove` | `jtd` | `lmd` | `mckenzie` | `pdmx` | `rwc` | `wjazzd` | `xmidi` | couche | grille utilisateur |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| basse | 0,88 (17) | — | 0,76 (19) | — | 1,30 (19) | 0,99 (19) | 0,84 (19) | 0,73 (19) | 0,58 (9) | 0,87 (19) | **0,87** | 0,86 |
| comping | — | — | 1,60 (25) | 1,96 (19) | 1,94 (25) | 1,62 (25) | 1,83 (25) | 1,75 (25) | — | 1,80 (25) | **1,78** | 1,69 |
| batterie | — | 1,90 (21) | 0,91 (27) | — | 1,46 (27) | 1,22 (27) | 1,50 (27) | 1,34 (27) | — | 1,43 (27) | **1,39** | 1,25 |
| mise en place, tempo, swing | 1,34 (4) | 1,13 (8) | 0,67 (10) | 0,92 (6) | 0,71 (10) | 1,10 (16) | 0,77 (4) | 0,85 (4) | 0,98 (3) | 1,37 (6) | **0,98** | 0,89 |

Entre parenthèses : nombre de métriques comparées à cette source.

### Les plus grands écarts

1. **comping — tension diatonique présente** (écart : 7,27 × l'écart typique entre deux styles) : généré 0,55, cible 0,29 (mckenzie) ; valeur par source : groove2groove 0,16, lmd 0,17, mckenzie 0,29, pdmx 0,12, rwc 0,19, xmidi 0,17.
   Réglé par : `harmonium/profiles/wjazzd_swing/profile.toml` → `accompaniment.chords.voicing` ('rootless') ; `harmonium/profiles/wjazzd_swing/profile.toml` → `accompaniment.chords.color` (table de 5 champs).
2. **comping — notes fantômes (< 60 % de la médiane)** (écart : 6,72 × l'écart typique entre deux styles) : généré 0,15, cible 0,09 (mckenzie) ; valeur par source : groove2groove 0,02, jtd 0,03, lmd 0,04, mckenzie 0,09, pdmx 0,00, rwc 0,04, xmidi 0,02.
   Réglé par : `harmonium/profiles/wjazzd_swing/profile.toml` → `accompaniment.chords.comping` (15 entrées).
3. **comping — part d'anticipations (dernière croche)** (écart : 5,65 × l'écart typique entre deux styles) : généré 0,21, cible 0,12 (rwc) ; valeur par source : groove2groove 0,06, jtd 0,11, lmd 0,09, mckenzie 0,10, pdmx 0,06, rwc 0,12, xmidi 0,07.
   Réglé par : `harmonium/profiles/wjazzd_swing/profile.toml` → `accompaniment.chords.comping` (15 entrées) ; `harmonium/profiles/wjazzd_swing/profile.toml` → `accompaniment.chords.patterns` (1 entrées) ; `harmonium/profiles/wjazzd_swing/profile.toml` → `accompaniment.chords.phrases` (24 entrées) ; `harmonium/profiles/wjazzd_swing/profile.toml` → `accompaniment.chords.default_pattern` (0).
4. **comping — tierce et septième ensemble** (écart : 4,86 × l'écart typique entre deux styles) : généré 0,59, cible 0,37 (pdmx) ; valeur par source : groove2groove 0,32, lmd 0,19, mckenzie 0,13, pdmx 0,37, rwc 0,24, xmidi 0,20.
   Réglé par : `harmonium/profiles/wjazzd_swing/profile.toml` → `accompaniment.chords.voicing` ('rootless') ; `harmonium/profiles/wjazzd_swing/profile.toml` → `accompaniment.chords.color` (table de 5 champs).
5. **comping — durée médiane** (écart : 4,00 × l'écart typique entre deux styles) : généré 1,00 temps, cible 0,63 temps (pdmx) ; valeur par source : groove2groove 0,50, jtd 0,42, lmd 0,42, mckenzie 0,29, pdmx 0,63, rwc 0,50, xmidi 0,38.
   Réglé par : `harmonium/profiles/wjazzd_swing/profile.toml` → `accompaniment.chords.comping` (15 entrées) ; `harmonium/profiles/wjazzd_swing/profile.toml` → `accompaniment.chords.patterns` (1 entrées) ; `harmonium/profiles/wjazzd_swing/profile.toml` → `accompaniment.chords.phrases` (24 entrées) ; `harmonium/profiles/wjazzd_swing/profile.toml` → `accompaniment.chords.default_pattern` (0).

Grille utilisateur, plus grands écarts : comping — part d'anticipations (dernière croche) (6,80) ; comping — notes fantômes (< 60 % de la médiane) (6,54) ; comping — tension diatonique présente (6,10) ; comping — tierce présente (4,60) ; comping — durée médiane (4,00).

### Métriques : généré et références (grille par défaut)

Cellules : valeur de la source ; `d x` = distance de la distribution ou du vecteur au généré ; « écart » = moyenne des écarts normalisés sur les sources.


**basse**

| métrique | généré | `filobass` | `groove2groove` | `lmd` | `mckenzie` | `pdmx` | `rwc` | `wjazzd` | `xmidi` | écart |
|---|---|---|---|---|---|---|---|---|---|---|
| notes par mesure (moyenne) (notes) | 3,78 | 4,30 | 3,53 | 5,21 | 4,71 | 3,98 | 3,69 | — | 4,13 | 0,44 |
| probabilité d'attaque par pas | vecteur | d 0,06 | d 0,10 | d 0,12 | d 0,15 | d 0,06 | d 0,04 | — | d 0,11 | 0,64 |
| mesures couvertes par les motifs x/. de la banque | 0,50 | 0,88 | 0,74 | 0,63 | 0,43 | 0,75 | 0,79 | — | 0,60 | 0,70 |
| répétition du rythme (retards 1, 2, 4, 8) | vecteur | d 0,01 | d 0,16 | d 0,10 | d 0,41 | d 0,13 | d 0,04 | — | d 0,13 | 0,66 |
| répétition rythme + contour (retards 1, 2, 4, 8) | vecteur | d 0,02 | d 0,02 | d 0,09 | d 0,03 | d 0,15 | d 0,03 | d 0,02 | d 0,09 | 0,30 |
| degrés au premier temps | distribution | d 0,19 | d 0,16 | d 0,28 | d 0,39 | d 0,23 | d 0,25 | d 0,38 | d 0,20 | 1,28 |
| degrés aux autres temps | distribution | d 0,13 | d 0,23 | d 0,21 | d 0,08 | d 0,29 | d 0,14 | d 0,18 | d 0,20 | 0,79 |
| degrés hors temps | distribution | d 0,16 | d 0,29 | d 0,25 | d 0,11 | d 0,25 | d 0,17 | — | d 0,23 | 1,10 |
| intervalle à la fondamentale | distribution | d 0,11 | d 0,18 | d 0,17 | d 0,19 | d 0,22 | d 0,16 | d 0,22 | d 0,15 | 0,93 |
| approche de l'accord suivant | distribution | d 0,24 | d 0,06 | d 0,13 | d 0,18 | d 0,25 | d 0,12 | d 0,13 | d 0,09 | 0,91 |
| arrivée sur un changement d'accord | distribution | d 0,24 | d 0,16 | d 0,34 | d 0,52 | d 0,29 | d 0,31 | d 0,35 | d 0,26 | 1,30 |
| intervalles mélodiques | distribution | d 0,18 | d 0,32 | d 0,31 | d 0,24 | d 0,18 | d 0,15 | d 0,10 | d 0,22 | 0,67 |
| registre, médiane (MIDI) | 41,0 | 53,0 | 36,0 | 40,0 | 39,0 | 41,0 | 41,0 | 42,0 | 38,0 | 0,79 |
| registre, étendue p5–p95 (demi-tons) | 11,0 | 21,0 | 16,0 | 43,0 | 19,0 | 18,0 | 17,0 | 15,0 | 20,0 | 1,81 |
| durée médiane (temps) | 1,00 | 1,00 | 0,89 | 0,69 | 0,86 | 1,00 | 0,92 | — | 0,88 | 0,49 |
| durée / temps jusqu'à l'attaque suivante, médiane | 1,00 | 1,00 | 0,90 | 0,92 | 0,95 | 1,00 | 0,92 | — | 0,94 | 0,50 |
| part de notes détachées (< 0,5) | 0,00 | 0,00 | 0,07 | 0,19 | 0,12 | 0,12 | 0,07 | — | 0,08 | 1,53 |
| vélocité moyenne (MIDI) | 73,7 | — | 75,2 | 87,0 | 64,2 | 87,8 | 96,2 | — | 90,6 | 1,32 |
| vélocité, écart type (MIDI) | 17,2 | — | 12,6 | 24,8 | 19,9 | 12,4 | 13,3 | — | 19,7 | 1,04 |

**comping**

| métrique | généré | `groove2groove` | `jtd` | `lmd` | `mckenzie` | `pdmx` | `rwc` | `xmidi` | écart |
|---|---|---|---|---|---|---|---|---|---|
| attaques par mesure (moyenne) (attaques) | 1,77 | 4,29 | 10,3 | 6,36 | 8,08 | 2,98 | 4,68 | 5,49 | 1,21 |
| probabilité d'attaque par pas | vecteur | d 0,27 | d 0,71 | d 0,38 | d 0,53 | d 0,16 | d 0,23 | d 0,33 | 1,70 |
| mesures couvertes par les motifs x/. de la banque | 0,53 | 0,65 | 0,13 | 0,49 | 0,13 | 0,65 | 0,37 | 0,36 | 0,74 |
| part d'attaques hors temps | 0,57 | 0,22 | 0,62 | 0,45 | 0,58 | 0,31 | 0,47 | 0,43 | 1,54 |
| part d'anticipations (dernière croche) | 0,21 | 0,06 | 0,11 | 0,09 | 0,10 | 0,06 | 0,12 | 0,07 | 4,00 |
| répétition du rythme (retards 1, 2, 4, 8) | vecteur | d 0,19 | d 0,21 | d 0,10 | d 0,21 | d 0,34 | d 0,11 | d 0,09 | 0,85 |
| répétition rythme + classes de hauteur (retards 1, 2, 4, 8) | vecteur | d 0,03 | d 0,02 | d 0,02 | d 0,02 | d 0,17 | d 0,01 | d 0,02 | 0,47 |
| notes par attaque | distribution | d 0,45 | d 0,67 | d 0,54 | d 0,64 | d 0,38 | d 0,57 | d 0,53 | 2,27 |
| étendue d'un voicing, médiane (demi-tons) | 12,0 | 9,00 | 0,00 | 7,00 | 0,00 | 8,00 | 7,00 | 7,00 | 1,64 |
| attaques multi-notes dans les empilements les plus vus de la banque | 0,22 | 0,41 | 0,47 | 0,40 | 0,27 | 0,77 | 0,36 | 0,40 | 1,04 |
| tierce présente | 0,80 | 0,55 | — | 0,51 | 0,31 | 0,73 | 0,50 | 0,48 | 3,32 |
| septième présente | 0,65 | 0,46 | — | 0,28 | 0,28 | 0,45 | 0,34 | 0,31 | 3,01 |
| fondamentale présente | 0,27 | 0,54 | — | 0,55 | 0,35 | 0,68 | 0,51 | 0,50 | 2,83 |
| tierce et septième ensemble | 0,59 | 0,32 | — | 0,19 | 0,13 | 0,37 | 0,24 | 0,20 | 3,81 |
| tension diatonique présente | 0,55 | 0,16 | — | 0,17 | 0,29 | 0,12 | 0,19 | 0,17 | 4,00 |
| intervalles à la fondamentale présents | distribution | d 0,87 | — | d 0,94 | d 1,03 | d 0,93 | d 0,88 | d 0,90 | 2,26 |
| registre moyen d'un voicing, médiane (MIDI) | 61,5 | 58,0 | 66,5 | 59,3 | 64,3 | 64,0 | 61,8 | 61,8 | 0,39 |
| note la plus grave, médiane (MIDI) | 55,0 | 53,0 | 64,0 | 54,0 | 58,0 | 61,0 | 57,0 | 57,0 | 0,64 |
| note la plus aiguë, médiane (MIDI) | 67,0 | 62,0 | 70,0 | 65,0 | 69,0 | 67,0 | 67,0 | 66,0 | 0,28 |
| durée médiane (temps) | 1,00 | 0,50 | 0,42 | 0,42 | 0,29 | 0,63 | 0,50 | 0,38 | 3,71 |
| durée / écart à l'attaque suivante, médiane | 0,50 | 0,90 | 1,40 | 0,94 | 0,78 | 0,94 | 0,88 | 0,88 | 2,80 |
| part d'attaques détachées (< 0,5) | 0,43 | 0,37 | 0,13 | 0,21 | 0,25 | 0,33 | 0,27 | 0,23 | 1,77 |
| vélocité moyenne (MIDI) | 56,3 | 53,4 | 69,5 | 79,5 | 54,3 | 76,4 | 86,5 | 79,2 | 1,99 |
| vélocité, écart type (MIDI) | 16,2 | 14,1 | 14,9 | 22,9 | 19,3 | 15,4 | 20,9 | 22,2 | 1,35 |
| notes fantômes (< 60 % de la médiane) | 0,15 | 0,02 | 0,03 | 0,04 | 0,09 | 0,00 | 0,04 | 0,02 | 3,92 |

**batterie**

| métrique | généré | `gmd` | `groove2groove` | `lmd` | `mckenzie` | `pdmx` | `rwc` | `xmidi` | écart |
|---|---|---|---|---|---|---|---|---|---|
| coups par mesure : kick (coups) | 0,20 | 2,25 | 0,16 | 0,97 | 0,69 | 1,01 | 0,71 | 0,65 | 1,01 |
| coups par mesure : snare (coups) | 2,89 | 3,17 | 3,29 | 1,91 | 1,25 | 1,25 | 2,14 | 1,66 | 0,75 |
| coups par mesure : sidestick (coups) | 0,00 | 0,03 | 0,55 | 0,35 | 0,21 | 0,10 | 0,01 | 0,57 | 0,59 |
| coups par mesure : hat_closed (coups) | 0,00 | 0,35 | 1,86 | 2,80 | 0,11 | 1,37 | 0,78 | 2,77 | 0,73 |
| coups par mesure : hat_pedal (coups) | 0,52 | 2,16 | 0,79 | 0,54 | 1,17 | 0,90 | 1,10 | 0,51 | 1,14 |
| coups par mesure : hat_open (coups) | 0,00 | 0,34 | 0,33 | 0,30 | 0,21 | 0,79 | 0,34 | 0,40 | 1,47 |
| coups par mesure : ride (coups) | 3,25 | 3,14 | 2,90 | 3,29 | 4,49 | 2,27 | 3,22 | 3,05 | 0,47 |
| coups par mesure : ride_bell (coups) | 0,00 | 0,09 | 0,06 | 0,00 | 0,32 | 0,00 | 0,04 | 0,09 | 0,70 |
| coups par mesure : crash (coups) | 0,00 | 0,18 | 0,02 | 0,73 | 0,11 | 0,20 | 0,22 | 0,25 | 1,62 |
| coups par mesure : tom (coups) | 0,47 | 2,08 | 0,14 | 0,17 | 0,10 | 0,39 | 0,08 | 0,21 | 1,12 |
| probabilité par pas : kick | vecteur | grille ≠ | d 0,03 | d 0,09 | d 0,05 | d 0,10 | d 0,07 | d 0,06 | 0,61 |
| probabilité par pas : snare | vecteur | grille ≠ | d 0,17 | d 0,12 | d 0,06 | d 0,12 | d 0,08 | d 0,09 | 0,78 |
| probabilité par pas : hat_closed | vecteur | grille ≠ | d 0,16 | d 0,23 | d 0,01 | d 0,11 | d 0,07 | d 0,23 | 0,74 |
| probabilité par pas : hat_pedal | vecteur | grille ≠ | d 0,03 | d 0,01 | d 0,06 | d 0,04 | d 0,05 | d 0,03 | 0,46 |
| probabilité par pas : hat_open | vecteur | grille ≠ | d 0,03 | d 0,02 | d 0,02 | d 0,07 | d 0,03 | d 0,03 | 1,12 |
| probabilité par pas : ride | vecteur | grille ≠ | d 0,18 | d 0,13 | d 0,12 | d 0,21 | d 0,12 | d 0,19 | 2,78 |
| rôle qui porte la pulsation | distribution | d 0,22 | d 0,39 | d 0,35 | d 0,03 | d 0,48 | d 0,25 | d 0,41 | 0,80 |
| figure de la pulsation | distribution | d 0,31 | d 0,08 | d 0,30 | d 0,26 | d 0,29 | d 0,34 | d 0,25 | 0,75 |
| mesures couvertes par les motifs de grosse caisse de la banque | 0,91 | 0,51 | 0,98 | 0,96 | 0,84 | 0,97 | 0,89 | 0,91 | 1,29 |
| mesures couvertes par les motifs de caisse claire de la banque | 0,47 | 0,35 | 0,64 | 0,75 | 0,68 | 0,91 | 0,62 | 0,69 | 0,97 |
| mesures couvertes par les couples grosse caisse / caisse claire de la banque | 0,47 | 0,13 | 0,61 | 0,65 | 0,46 | 0,76 | 0,45 | 0,55 | 0,77 |
| répétition du couple grosse caisse / caisse claire (retards 1, 2, 4, 8) | vecteur | d 0,55 | d 0,11 | d 0,14 | d 0,41 | d 0,11 | d 0,37 | d 0,14 | 1,46 |
| vélocité moyenne : kick (MIDI) | 29,0 | 82,1 | 59,7 | 96,1 | 44,1 | 87,8 | 59,7 | 93,8 | 2,96 |
| vélocité moyenne : snare (MIDI) | 44,1 | 72,9 | 56,5 | 89,3 | 41,3 | 83,9 | 52,0 | 78,6 | 2,13 |
| vélocité moyenne : hat_closed (MIDI) | — | 91,9 | 66,4 | 89,4 | 62,9 | 85,1 | 59,6 | 79,0 | — |
| vélocité moyenne : hat_pedal (MIDI) | 66,1 | 64,4 | 79,5 | 92,2 | 63,0 | 81,7 | 85,7 | 85,5 | 1,64 |
| vélocité moyenne : hat_open (MIDI) | — | 99,6 | 62,4 | 58,5 | 51,5 | 86,4 | 70,2 | 76,8 | — |
| vélocité moyenne : ride (MIDI) | 71,9 | 69,9 | 72,7 | 75,4 | 64,6 | 82,4 | 73,3 | 81,9 | 0,70 |
| vélocité moyenne : crash (MIDI) | — | 99,9 | 59,4 | 66,7 | 56,6 | 83,2 | 65,9 | 79,2 | — |
| vélocité moyenne : tom (MIDI) | 36,0 | 86,6 | 53,5 | 69,2 | 54,3 | 81,1 | 79,7 | 84,5 | 3,33 |

**mise en place, tempo, swing**

| métrique | généré | `filobass` | `gmd` | `groove2groove` | `jtd` | `lmd` | `mckenzie` | `pdmx` | `rwc` | `wjazzd` | `xmidi` | écart |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| tempo, médiane (BPM) | 154 | 172 | 200 | 165 | 195 | 132 | 134 | 140 | 194 | 176 | 119 | 1,18 |
| graines dans la plage p10–p90 de la référence | 0,62 | 0,80 | 0,80 | 0,80 | 0,80 | 0,80 | 0,80 | 0,80 | 0,80 | 0,80 | 0,80 | 0,91 |
| position de la croche retardée, médiane | 0,69 | 0,50 | 0,61 | 0,70 | 0,64 | 0,68 | 0,69 | 0,60 | 0,67 | — | 0,62 | 0,85 |
| pièces en grille ternaire | 0,62 | 1,00 | 0,44 | 1,00 | 0,89 | 1,00 | 1,00 | 1,00 | 0,85 | 1,00 | 1,00 | 0,94 |
| basse : écart à la grille, écart type (ms) | 4,53 | — | — | — | — | — | 28,2 | — | — | — | — | 1,24 |
| basse : écart à la grille, médiane (ms) | 0,00 | — | — | — | — | — | 0,00 | — | — | — | — | 0,00 |
| comping : écart à la grille, écart type (ms) | 12,6 | — | — | 20,5 | 28,9 | 29,5 | 40,4 | — | — | — | 35,4 | 1,50 |
| comping : écart à la grille, médiane (ms) | 0,00 | — | — | 3,70 | -0,83 | 0,00 | 4,00 | — | — | — | 0,00 | 0,46 |
| batterie : écart à la grille, écart type (ms) | 11,3 | — | 29,3 | — | — | — | 29,5 | — | — | — | — | 1,61 |
| batterie : écart à la grille, médiane (ms) | 0,00 | — | -8,78 | — | — | — | 0,00 | — | — | — | — | 0,56 |
| kick : écart médian à la grille (ms) | -6,20 | — | -9,90 | — | — | — | 4,20 | — | — | — | — | 0,55 |
| snare : écart médian à la grille (ms) | 0,00 | — | -7,10 | — | — | — | 0,00 | — | — | — | — | 0,35 |
| hat_closed : écart médian à la grille (ms) | — | — | 2,90 | — | — | — | -20,8 | — | — | — | — | — |
| basse − grosse caisse, médiane (ms) | -2,36 | — | — | 0,00 | — | 0,00 | -6,25 | — | — | — | — | 1,23 |
| basse − grosse caisse, écart type (ms) | 5,65 | — | — | 8,31 | — | 10,4 | 25,0 | — | — | — | — | 0,84 |
| comping − caisse claire, médiane (ms) | -1,10 | — | — | 0,00 | — | 0,00 | 6,25 | — | — | — | — | 1,02 |
| comping − caisse claire, écart type (ms) | 5,85 | — | — | 17,6 | — | 15,5 | 28,7 | — | — | — | — | 1,61 |

## `pop` — profil `gmd_pop`

Distance moyenne **1,19** (grille par défaut), 1,23 (grille utilisateur). Tempos générés 83–142 BPM, 0 graines sur 16 détectées ternaires. Percussion hors rôles GMD : 0 % des coups. Accords du moteur non analysés : 0.

### Distance par couche et par source

| couche | `gmd` | `groove2groove` | `lmd` | `pdmx` | `pop909` | `rwc` | `xmidi` | couche | grille utilisateur |
|---|---|---|---|---|---|---|---|---|---|
| basse | — | 0,81 (19) | 1,66 (19) | 1,08 (19) | — | 0,97 (19) | 1,20 (19) | **1,14** | 1,32 |
| comping | — | 1,30 (25) | 1,47 (25) | 1,16 (25) | 1,28 (25) | 1,41 (25) | 1,36 (25) | **1,33** | 1,47 |
| batterie | 0,80 (28) | 1,43 (28) | 1,65 (28) | 1,62 (28) | — | 1,62 (28) | 1,64 (28) | **1,46** | 1,34 |
| mise en place, tempo, swing | 0,31 (9) | 1,13 (10) | 0,55 (4) | 0,54 (4) | 1,30 (4) | 0,69 (4) | 1,15 (4) | **0,81** | 0,81 |

Entre parenthèses : nombre de métriques comparées à cette source.

### Les plus grands écarts

1. **comping — notes fantômes (< 60 % de la médiane)** (écart : 7,38 × l'écart typique entre deux styles) : généré 0,16, cible 0,07 (lmd) ; valeur par source : groove2groove 0,03, lmd 0,07, pdmx 0,01, pop909 0,03, rwc 0,01, xmidi 0,02.
   Réglé par : `harmonium/profiles/gmd_pop/profile.toml` → `accompaniment.chords.comping` (8 entrées).
2. **comping — tierce présente** (écart : 5,94 × l'écart typique entre deux styles) : généré 0,97, cible 0,61 (pdmx) ; valeur par source : groove2groove 0,55, lmd 0,54, pdmx 0,61, pop909 0,32, rwc 0,54, xmidi 0,58.
   Réglé par : `harmonium/profiles/gmd_pop/profile.toml` → `accompaniment.chords.voicing` ('close_triad') ; `harmonium/profiles/gmd_pop/profile.toml` → `accompaniment.chords.color` (table de 3 champs).
3. **batterie — coups par mesure : ride_bell** (écart : 4,41 × l'écart typique entre deux styles) : généré 0,72 coups, cible 0,46 coups (gmd) ; valeur par source : gmd 0,46, groove2groove 0,17, lmd 0,13, pdmx 0,06, rwc 0,15, xmidi 0,11.
   Réglé par : `harmonium/profiles/gmd_pop/percussion.toml` → `patterns` (20 entrées) ; `harmonium/profiles/gmd_pop/percussion.toml` → `phrases` (36 entrées) ; `harmonium/profiles/gmd_pop/percussion.toml` → `voices` (10 entrées (kick, bell, hat, pedal, ride, sidestick…)) ; `harmonium/profiles/gmd_pop/dynamics.toml` → `percussion_intensity` ([[0.0, -1.0], [0.5, 0.0], [1.0, 1.0]]) ; `harmonium/profiles/gmd_pop/dynamics.toml` → `density_percussion` ([[0.0, -1.0], [0.5, 0.0], [1.0, 1.0]]) ; `harmonium/profiles/gmd_pop/session.toml` → `variants[group=kit]` (4 entrées (standard, room, electronique, 808)).
4. **comping — fondamentale présente** (écart : 4,19 × l'écart typique entre deux styles) : généré 0,97, cible 0,68 (rwc) ; valeur par source : groove2groove 0,50, lmd 0,66, pdmx 0,65, pop909 0,55, rwc 0,68, xmidi 0,62.
   Réglé par : `harmonium/profiles/gmd_pop/profile.toml` → `accompaniment.chords.voicing` ('close_triad') ; `harmonium/profiles/gmd_pop/profile.toml` → `accompaniment.chords.color` (table de 3 champs).
5. **mise en place, tempo, swing — comping : écart à la grille, médiane** (écart : 3,60 × l'écart typique entre deux styles) : généré -13,3 ms, cible 0,00 ms (groove2groove) ; valeur par source : groove2groove 0,00.
   Réglé par : `harmonium/profiles/gmd_pop/profile.toml` → `performance.tracks.Chords.offsets` (16 valeurs) ; `harmonium/profiles/gmd_pop/profile.toml` → `performance.tracks.Chords.jitter` (0.02).

Grille utilisateur, plus grands écarts : comping — tierce et septième ensemble (8,55) ; comping — tierce présente (6,10) ; comping — notes fantômes (< 60 % de la médiane) (5,89) ; batterie — coups par mesure : ride_bell (4,81) ; mise en place, tempo, swing — comping : écart à la grille, médiane (3,60).

### Métriques : généré et références (grille par défaut)

Cellules : valeur de la source ; `d x` = distance de la distribution ou du vecteur au généré ; « écart » = moyenne des écarts normalisés sur les sources.


**basse**

| métrique | généré | `groove2groove` | `lmd` | `pdmx` | `rwc` | `xmidi` | écart |
|---|---|---|---|---|---|---|---|
| notes par mesure (moyenne) (notes) | 5,24 | 4,71 | 6,58 | 4,98 | 6,74 | 5,67 | 0,66 |
| probabilité d'attaque par pas | vecteur | d 0,14 | d 0,17 | d 0,14 | d 0,19 | d 0,15 | 1,11 |
| mesures couvertes par les motifs x/. de la banque | 0,61 | 0,37 | 0,43 | 0,47 | 0,34 | 0,33 | 0,88 |
| répétition du rythme (retards 1, 2, 4, 8) | vecteur | d 0,11 | d 0,29 | d 0,26 | d 0,21 | d 0,27 | 1,08 |
| répétition rythme + contour (retards 1, 2, 4, 8) | vecteur | d 0,04 | d 0,14 | d 0,18 | d 0,11 | d 0,15 | 0,65 |
| degrés au premier temps | distribution | d 0,29 | d 0,37 | d 0,39 | d 0,38 | d 0,37 | 1,78 |
| degrés aux autres temps | distribution | d 0,36 | d 0,45 | d 0,50 | d 0,44 | d 0,47 | 1,93 |
| degrés hors temps | distribution | d 0,38 | d 0,42 | d 0,40 | d 0,44 | d 0,43 | 2,19 |
| intervalle à la fondamentale | distribution | d 0,36 | d 0,42 | d 0,44 | d 0,44 | d 0,44 | 2,23 |
| approche de l'accord suivant | distribution | d 0,15 | d 0,13 | d 0,14 | d 0,15 | d 0,12 | 0,84 |
| arrivée sur un changement d'accord | distribution | d 0,33 | d 0,41 | d 0,45 | d 0,45 | d 0,44 | 1,76 |
| intervalles mélodiques | distribution | d 0,26 | d 0,37 | d 0,26 | d 0,29 | d 0,30 | 0,93 |
| registre, médiane (MIDI) | 36,0 | 36,0 | 39,0 | 39,0 | 36,0 | 36,0 | 0,32 |
| registre, étendue p5–p95 (demi-tons) | 19,0 | 18,0 | 42,0 | 25,0 | 20,0 | 24,0 | 1,36 |
| durée médiane (temps) | 0,50 | 0,42 | 0,40 | 0,50 | 0,42 | 0,38 | 0,34 |
| durée / temps jusqu'à l'attaque suivante, médiane | 0,99 | 0,81 | 0,83 | 1,00 | 0,88 | 0,75 | 1,33 |
| part de notes détachées (< 0,5) | 0,01 | 0,17 | 0,25 | 0,23 | 0,10 | 0,11 | 2,79 |
| vélocité moyenne (MIDI) | 86,9 | 79,4 | 95,2 | 82,2 | 110 | 101 | 1,17 |
| vélocité, écart type (MIDI) | 13,2 | 14,2 | 24,7 | 17,3 | 12,0 | 17,8 | 1,08 |

**comping**

| métrique | généré | `groove2groove` | `lmd` | `pdmx` | `pop909` | `rwc` | `xmidi` | écart |
|---|---|---|---|---|---|---|---|---|
| attaques par mesure (moyenne) (attaques) | 4,24 | 6,77 | 7,84 | 4,60 | 8,24 | 7,34 | 7,43 | 0,80 |
| probabilité d'attaque par pas | vecteur | d 0,18 | d 0,23 | d 0,09 | d 0,26 | d 0,21 | d 0,24 | 0,92 |
| mesures couvertes par les motifs x/. de la banque | 0,67 | 0,30 | 0,36 | 0,45 | 0,43 | 0,39 | 0,30 | 0,93 |
| part d'attaques hors temps | 0,36 | 0,57 | 0,59 | 0,48 | 0,58 | 0,59 | 0,61 | 2,14 |
| part d'anticipations (dernière croche) | 0,12 | 0,11 | 0,12 | 0,11 | 0,11 | 0,13 | 0,12 | 0,29 |
| répétition du rythme (retards 1, 2, 4, 8) | vecteur | d 0,13 | d 0,10 | d 0,13 | d 0,15 | d 0,15 | d 0,10 | 0,60 |
| répétition rythme + classes de hauteur (retards 1, 2, 4, 8) | vecteur | d 0,03 | d 0,10 | d 0,17 | d 0,03 | d 0,14 | d 0,10 | 1,02 |
| notes par attaque | distribution | d 0,62 | d 0,65 | d 0,56 | d 0,81 | d 0,48 | d 0,56 | 2,57 |
| étendue d'un voicing, médiane (demi-tons) | 14,0 | 6,00 | 9,00 | 7,00 | 0,00 | 8,00 | 7,00 | 1,95 |
| attaques multi-notes dans les empilements les plus vus de la banque | 0,46 | 0,42 | 0,39 | 0,81 | 0,62 | 0,61 | 0,58 | 0,56 |
| tierce présente | 0,97 | 0,55 | 0,54 | 0,61 | 0,32 | 0,54 | 0,58 | 4,00 |
| septième présente | 0,00 | 0,44 | 0,15 | 0,18 | 0,03 | 0,22 | 0,20 | 1,98 |
| fondamentale présente | 0,97 | 0,50 | 0,66 | 0,65 | 0,55 | 0,68 | 0,62 | 3,78 |
| tierce et septième ensemble | 0,00 | 0,32 | 0,09 | 0,13 | 0,01 | 0,16 | 0,12 | 1,85 |
| tension diatonique présente | 0,11 | 0,09 | 0,09 | 0,06 | 0,03 | 0,10 | 0,10 | 0,71 |
| intervalles à la fondamentale présents | distribution | d 1,00 | d 0,69 | d 0,72 | d 0,82 | d 0,73 | d 0,72 | 1,90 |
| registre moyen d'un voicing, médiane (MIDI) | 63,7 | 60,0 | 58,4 | 66,0 | 57,0 | 59,3 | 61,5 | 0,68 |
| note la plus grave, médiane (MIDI) | 57,0 | 56,0 | 52,0 | 63,0 | 55,0 | 55,0 | 57,0 | 0,48 |
| note la plus aiguë, médiane (MIDI) | 71,0 | 64,0 | 65,0 | 69,0 | 59,0 | 64,0 | 66,0 | 0,98 |
| durée médiane (temps) | 0,50 | 0,39 | 0,36 | 0,50 | 0,59 | 0,33 | 0,25 | 0,92 |
| durée / écart à l'attaque suivante, médiane | 1,00 | 0,96 | 0,96 | 0,95 | 1,28 | 0,92 | 1,00 | 0,55 |
| part d'attaques détachées (< 0,5) | 0,03 | 0,23 | 0,23 | 0,19 | 0,10 | 0,28 | 0,18 | 1,78 |
| vélocité moyenne (MIDI) | 71,6 | 56,6 | 85,5 | 80,6 | 81,5 | 95,0 | 86,7 | 1,75 |
| vélocité, écart type (MIDI) | 16,1 | 16,4 | 24,9 | 16,1 | 16,2 | 16,1 | 21,8 | 0,94 |
| notes fantômes (< 60 % de la médiane) | 0,16 | 0,03 | 0,07 | 0,01 | 0,03 | 0,01 | 0,02 | 4,00 |

**batterie**

| métrique | généré | `gmd` | `groove2groove` | `lmd` | `pdmx` | `rwc` | `xmidi` | écart |
|---|---|---|---|---|---|---|---|---|
| coups par mesure : kick (coups) | 2,35 | 2,76 | 1,41 | 2,11 | 1,20 | 2,43 | 1,86 | 0,76 |
| coups par mesure : snare (coups) | 2,53 | 2,68 | 2,44 | 2,27 | 2,13 | 3,09 | 2,33 | 0,21 |
| coups par mesure : sidestick (coups) | 0,00 | 0,13 | 0,54 | 0,29 | 0,57 | 0,13 | 0,31 | 0,75 |
| coups par mesure : hat_closed (coups) | 2,83 | 4,47 | 5,45 | 5,10 | 2,87 | 5,14 | 5,58 | 0,99 |
| coups par mesure : hat_pedal (coups) | 1,67 | 1,05 | 0,68 | 0,98 | 0,45 | 0,23 | 1,01 | 2,10 |
| coups par mesure : hat_open (coups) | 0,00 | 0,31 | 0,49 | 0,77 | 0,36 | 1,20 | 1,05 | 2,56 |
| coups par mesure : ride (coups) | 2,79 | 1,04 | 0,88 | 0,85 | 0,38 | 0,41 | 0,64 | 2,33 |
| coups par mesure : ride_bell (coups) | 0,72 | 0,46 | 0,17 | 0,13 | 0,06 | 0,15 | 0,11 | 3,69 |
| coups par mesure : crash (coups) | 0,00 | 0,23 | 0,11 | 0,50 | 0,50 | 0,40 | 0,27 | 2,51 |
| coups par mesure : tom (coups) | 0,15 | 0,60 | 0,26 | 0,51 | 0,83 | 0,27 | 0,38 | 0,76 |
| probabilité par pas : kick | vecteur | d 0,05 | d 0,09 | d 0,10 | d 0,09 | d 0,08 | d 0,11 | 0,82 |
| probabilité par pas : snare | vecteur | d 0,09 | d 0,07 | d 0,07 | d 0,08 | d 0,08 | d 0,08 | 0,56 |
| probabilité par pas : hat_closed | vecteur | d 0,13 | d 0,17 | d 0,14 | d 0,07 | d 0,15 | d 0,18 | 0,76 |
| probabilité par pas : hat_pedal | vecteur | d 0,06 | d 0,10 | d 0,12 | d 0,11 | d 0,10 | d 0,12 | 1,30 |
| probabilité par pas : hat_open | vecteur | d 0,02 | d 0,04 | d 0,05 | d 0,02 | d 0,08 | d 0,07 | 1,54 |
| probabilité par pas : ride | vecteur | d 0,12 | d 0,14 | d 0,14 | d 0,16 | d 0,15 | d 0,15 | 2,50 |
| rôle qui porte la pulsation | distribution | d 0,34 | d 0,47 | d 0,48 | d 0,48 | d 0,53 | d 0,52 | 1,23 |
| figure de la pulsation | distribution | d 0,24 | d 0,37 | d 0,30 | d 0,32 | d 0,24 | d 0,40 | 0,89 |
| mesures couvertes par les motifs de grosse caisse de la banque | 0,68 | 0,58 | 0,78 | 0,73 | 0,84 | 0,65 | 0,74 | 0,69 |
| mesures couvertes par les motifs de caisse claire de la banque | 0,75 | 0,63 | 0,69 | 0,76 | 0,75 | 0,74 | 0,68 | 0,73 |
| mesures couvertes par les couples grosse caisse / caisse claire de la banque | 0,51 | 0,33 | 0,45 | 0,49 | 0,54 | 0,36 | 0,45 | 1,19 |
| répétition du couple grosse caisse / caisse claire (retards 1, 2, 4, 8) | vecteur | d 0,05 | d 0,37 | d 0,42 | d 0,47 | d 0,32 | d 0,43 | 1,93 |
| vélocité moyenne : kick (MIDI) | 86,5 | 52,1 | 76,9 | 106 | 90,0 | 104 | 105 | 1,15 |
| vélocité moyenne : snare (MIDI) | 87,3 | 86,2 | 72,5 | 94,6 | 84,9 | 93,8 | 91,8 | 0,53 |
| vélocité moyenne : hat_closed (MIDI) | 68,4 | 72,3 | 67,9 | 80,8 | 79,9 | 84,9 | 80,7 | 1,29 |
| vélocité moyenne : hat_pedal (MIDI) | 63,3 | 61,4 | 67,7 | 82,9 | 80,1 | 94,3 | 87,1 | 1,89 |
| vélocité moyenne : hat_open (MIDI) | — | 76,3 | 71,1 | 86,9 | 83,1 | 90,1 | 82,1 | — |
| vélocité moyenne : ride (MIDI) | 77,6 | 59,5 | 71,2 | 86,2 | 76,3 | 89,8 | 80,7 | 1,14 |
| vélocité moyenne : crash (MIDI) | — | 86,8 | 59,4 | 82,7 | 82,2 | 90,9 | 80,7 | — |
| vélocité moyenne : tom (MIDI) | 87,5 | 90,3 | 62,9 | 94,2 | 94,1 | 93,4 | 88,8 | 0,84 |

**mise en place, tempo, swing**

| métrique | généré | `gmd` | `groove2groove` | `lmd` | `pdmx` | `pop909` | `rwc` | `xmidi` | écart |
|---|---|---|---|---|---|---|---|---|---|
| tempo, médiane (BPM) | 135 | 138 | 110 | 116 | 120 | 73,0 | 119 | 119 | 0,98 |
| graines dans la plage p10–p90 de la référence | 0,88 | 0,80 | 0,80 | 0,80 | 0,80 | 0,80 | 0,80 | 0,80 | 1,26 |
| position de la croche retardée, médiane | 0,47 | 0,49 | 0,50 | 0,50 | 0,50 | 0,50 | 0,50 | 0,50 | 0,42 |
| pièces en grille ternaire | 0,00 | 0,13 | 0,23 | 0,08 | 0,09 | 0,03 | 0,06 | 0,09 | 0,29 |
| comping : écart à la grille, écart type (ms) | 3,96 | — | 26,3 | — | — | — | — | — | 1,83 |
| comping : écart à la grille, médiane (ms) | -13,3 | — | 0,00 | — | — | — | — | — | 3,60 |
| batterie : écart à la grille, écart type (ms) | 9,06 | 24,9 | — | — | — | — | — | — | 1,41 |
| batterie : écart à la grille, médiane (ms) | -16,0 | -15,2 | — | — | — | — | — | — | 0,11 |
| kick : écart médian à la grille (ms) | -18,5 | -17,6 | — | — | — | — | — | — | 0,07 |
| snare : écart médian à la grille (ms) | -15,9 | -14,1 | — | — | — | — | — | — | 0,18 |
| hat_closed : écart médian à la grille (ms) | -15,1 | -14,2 | — | — | — | — | — | — | 0,14 |
| basse − grosse caisse, médiane (ms) | 0,00 | — | 0,00 | — | — | — | — | — | 0,00 |
| basse − grosse caisse, écart type (ms) | 5,05 | — | 6,68 | — | — | — | — | — | 0,15 |
| comping − caisse claire, médiane (ms) | 1,42 | — | 0,00 | — | — | — | — | — | 0,45 |
| comping − caisse claire, écart type (ms) | 5,90 | — | 17,9 | — | — | — | — | — | 1,30 |

## `blues_shuffle` — profil `gmd_blues_shuffle`

Distance moyenne **1,18** (grille par défaut), 1,15 (grille utilisateur). Tempos générés 78–133 BPM, 16 graines sur 16 détectées ternaires. Percussion hors rôles GMD : 0 % des coups. Accords du moteur non analysés : 0.

### Distance par couche et par source

| couche | `gmd` | `groove2groove` | `lmd` | `pdmx` | couche | grille utilisateur |
|---|---|---|---|---|---|---|
| basse | — | 1,24 (19) | 1,34 (19) | — | **1,29** | 1,26 |
| comping | — | 1,24 (25) | 1,35 (25) | 1,40 (19) | **1,33** | 1,33 |
| batterie | 1,29 (28) | 1,65 (28) | 1,92 (28) | — | **1,62** | 1,49 |
| mise en place, tempo, swing | 0,57 (9) | 0,38 (8) | 0,45 (4) | — | **0,47** | 0,51 |

Entre parenthèses : nombre de métriques comparées à cette source.

### Les plus grands écarts

1. **comping — tierce et septième ensemble** (écart : 9,08 × l'écart typique entre deux styles) : généré 0,92, cible 0,34 (groove2groove) ; valeur par source : groove2groove 0,34, lmd 0,19.
   Réglé par : `harmonium/profiles/gmd_blues_shuffle/profile.toml` → `accompaniment.chords.voicing` ('guide_tones') ; `harmonium/profiles/gmd_blues_shuffle/profile.toml` → `accompaniment.chords.color` (table de 4 champs) ; `harmonium/profiles/gmd_blues_shuffle/profile.toml` → `accompaniment.chords.spread.up_note_count` (3) ; `harmonium/profiles/gmd_blues_shuffle/profile.toml` → `accompaniment.chords.spread.max_spread_ratio` (0.4).
2. **comping — septième présente** (écart : 6,07 × l'écart typique entre deux styles) : généré 0,96, cible 0,44 (groove2groove) ; valeur par source : groove2groove 0,44, lmd 0,28.
   Réglé par : `harmonium/profiles/gmd_blues_shuffle/profile.toml` → `accompaniment.chords.voicing` ('guide_tones') ; `harmonium/profiles/gmd_blues_shuffle/profile.toml` → `accompaniment.chords.color` (table de 4 champs) ; `harmonium/profiles/gmd_blues_shuffle/profile.toml` → `accompaniment.chords.spread.up_note_count` (3) ; `harmonium/profiles/gmd_blues_shuffle/profile.toml` → `accompaniment.chords.spread.max_spread_ratio` (0.4).
3. **mise en place, tempo, swing — batterie : écart à la grille, écart type** (écart : 3,11 × l'écart typique entre deux styles) : généré 6,86 ms, cible 41,7 ms (gmd) ; valeur par source : gmd 41,7.
   Réglé par : `harmonium/profiles/gmd_blues_shuffle/profile.toml` → `performance.tracks.PercussionHigh.voices` (6 entrées) ; `harmonium/profiles/gmd_blues_shuffle/profile.toml` → `performance.tracks.PercussionLow.voices` (1 entrées).
4. **batterie — coups par mesure : kick** (écart : 2,85 × l'écart typique entre deux styles) : généré 3,43 coups, cible 4,98 coups (gmd) ; valeur par source : gmd 4,98, groove2groove 1,24, lmd 0,99.
   Réglé par : `harmonium/profiles/gmd_blues_shuffle/percussion.toml` → `patterns` (18 entrées) ; `harmonium/profiles/gmd_blues_shuffle/percussion.toml` → `phrases` (24 entrées) ; `harmonium/profiles/gmd_blues_shuffle/percussion.toml` → `voices` (8 entrées (kick, hat, pedal, ride, sidestick, snare…)) ; `harmonium/profiles/gmd_blues_shuffle/dynamics.toml` → `percussion_intensity` ([[0.0, -1.0], [0.5, 0.0], [1.0, 1.0]]) ; `harmonium/profiles/gmd_blues_shuffle/dynamics.toml` → `density_percussion` ([[0.0, 0.0], [1.0, 0.0]]) ; `harmonium/profiles/gmd_blues_shuffle/session.toml` → `variants[group=kit]` (5 entrées (standard, room, jazz, power, balais)).
5. **batterie — vélocité moyenne : hat_closed** (écart : 2,79 × l'écart typique entre deux styles) : généré 52,9 MIDI, cible 71,2 MIDI (groove2groove) ; valeur par source : gmd 77,8, groove2groove 71,2, lmd 71,3.
   Réglé par : `harmonium/profiles/gmd_blues_shuffle/percussion.toml` → `voices` (8 entrées (kick, hat, pedal, ride, sidestick, snare…)) ; `harmonium/profiles/gmd_blues_shuffle/dynamics.toml` → `percussion_velocity` ([[0.0, 0.6], [0.5, 1.0], [1.0, 1.3]]).

Grille utilisateur, plus grands écarts : comping — tierce et septième ensemble (5,57) ; comping — tierce présente (4,52) ; mise en place, tempo, swing — batterie : écart à la grille, écart type (3,13) ; batterie — vélocité moyenne : hat_closed (3,08) ; batterie — coups par mesure : kick (2,64).

### Métriques : généré et références (grille par défaut)

Cellules : valeur de la source ; `d x` = distance de la distribution ou du vecteur au généré ; « écart » = moyenne des écarts normalisés sur les sources.


**basse**

| métrique | généré | `groove2groove` | `lmd` | écart |
|---|---|---|---|---|
| notes par mesure (moyenne) (notes) | 7,13 | 4,80 | 5,50 | 1,61 |
| probabilité d'attaque par pas | vecteur | d 0,20 | d 0,21 | 1,43 |
| mesures couvertes par les motifs x/. de la banque | 0,96 | 0,70 | 0,64 | 1,22 |
| répétition du rythme (retards 1, 2, 4, 8) | vecteur | d 0,22 | d 0,20 | 1,00 |
| répétition rythme + contour (retards 1, 2, 4, 8) | vecteur | d 0,05 | d 0,02 | 0,19 |
| degrés au premier temps | distribution | d 0,34 | d 0,33 | 1,65 |
| degrés aux autres temps | distribution | d 0,33 | d 0,42 | 1,63 |
| degrés hors temps | distribution | d 0,39 | d 0,40 | 2,07 |
| intervalle à la fondamentale | distribution | d 0,35 | d 0,38 | 1,93 |
| approche de l'accord suivant | distribution | d 0,28 | d 0,26 | 1,65 |
| arrivée sur un changement d'accord | distribution | d 0,36 | d 0,34 | 1,48 |
| intervalles mélodiques | distribution | d 0,45 | d 0,40 | 1,33 |
| registre, médiane (MIDI) | 41,0 | 36,0 | 38,0 | 1,06 |
| registre, étendue p5–p95 (demi-tons) | 18,0 | 15,0 | 31,0 | 1,71 |
| durée médiane (temps) | 0,64 | 0,48 | 0,49 | 0,70 |
| durée / temps jusqu'à l'attaque suivante, médiane | 1,00 | 0,78 | 0,88 | 1,62 |
| part de notes détachées (< 0,5) | 0,01 | 0,12 | 0,16 | 2,28 |
| vélocité moyenne (MIDI) | 88,3 | 78,3 | 95,0 | 0,85 |
| vélocité, écart type (MIDI) | 10,2 | 15,0 | 17,2 | 1,40 |

**comping**

| métrique | généré | `groove2groove` | `lmd` | `pdmx` | écart |
|---|---|---|---|---|---|
| attaques par mesure (moyenne) (attaques) | 5,49 | 5,33 | 9,31 | 4,20 | 0,50 |
| probabilité d'attaque par pas | vecteur | d 0,07 | d 0,32 | d 0,20 | 0,90 |
| mesures couvertes par les motifs x/. de la banque | 0,75 | 0,55 | 0,62 | 0,19 | 0,66 |
| part d'attaques hors temps | 0,44 | 0,50 | 0,58 | 0,54 | 1,01 |
| part d'anticipations (dernière croche) | 0,12 | 0,10 | 0,09 | 0,10 | 0,91 |
| répétition du rythme (retards 1, 2, 4, 8) | vecteur | d 0,04 | d 0,13 | d 0,04 | 0,34 |
| répétition rythme + classes de hauteur (retards 1, 2, 4, 8) | vecteur | d 0,01 | d 0,06 | d 0,11 | 0,65 |
| notes par attaque | distribution | d 0,31 | d 0,48 | d 0,44 | 1,71 |
| étendue d'un voicing, médiane (demi-tons) | 9,00 | 7,00 | 8,00 | 8,00 | 0,33 |
| attaques multi-notes dans les empilements les plus vus de la banque | 0,38 | 0,50 | 0,42 | 0,95 | 1,33 |
| tierce présente | 0,95 | 0,53 | 0,66 | — | 3,92 |
| septième présente | 0,96 | 0,44 | 0,28 | — | 4,00 |
| fondamentale présente | 0,27 | 0,61 | 0,59 | — | 3,88 |
| tierce et septième ensemble | 0,92 | 0,34 | 0,19 | — | 4,00 |
| tension diatonique présente | 0,38 | 0,10 | 0,08 | — | 4,00 |
| intervalles à la fondamentale présents | distribution | d 1,28 | d 1,29 | — | 3,14 |
| registre moyen d'un voicing, médiane (MIDI) | 61,2 | 58,0 | 60,2 | 71,5 | 0,80 |
| note la plus grave, médiane (MIDI) | 56,0 | 53,0 | 55,0 | 70,0 | 1,08 |
| note la plus aiguë, médiane (MIDI) | 66,0 | 62,0 | 68,0 | 75,5 | 0,78 |
| durée médiane (temps) | 0,65 | 0,30 | 0,24 | 0,38 | 2,49 |
| durée / écart à l'attaque suivante, médiane | 0,98 | 0,65 | 0,79 | 0,94 | 1,25 |
| part d'attaques détachées (< 0,5) | 0,08 | 0,39 | 0,30 | 0,27 | 2,43 |
| vélocité moyenne (MIDI) | 73,1 | 61,1 | 78,7 | 84,3 | 1,17 |
| vélocité, écart type (MIDI) | 17,9 | 17,0 | 23,5 | 11,2 | 1,69 |
| notes fantômes (< 60 % de la médiane) | 0,04 | 0,03 | 0,05 | 0,00 | 1,18 |

**batterie**

| métrique | généré | `gmd` | `groove2groove` | `lmd` | écart |
|---|---|---|---|---|---|
| coups par mesure : kick (coups) | 3,43 | 4,98 | 1,24 | 0,99 | 2,85 |
| coups par mesure : snare (coups) | 6,17 | 8,02 | 2,57 | 1,99 | 2,44 |
| coups par mesure : sidestick (coups) | 0,09 | 0,16 | 0,14 | 0,67 | 0,53 |
| coups par mesure : hat_closed (coups) | 2,83 | 1,76 | 3,32 | 4,77 | 0,59 |
| coups par mesure : hat_pedal (coups) | 1,33 | 3,06 | 0,43 | 0,59 | 2,52 |
| coups par mesure : hat_open (coups) | 0,00 | 1,02 | 0,50 | 0,30 | 2,31 |
| coups par mesure : ride (coups) | 3,44 | 2,38 | 2,99 | 2,60 | 0,87 |
| coups par mesure : ride_bell (coups) | 0,00 | 0,11 | 0,06 | 0,01 | 0,49 |
| coups par mesure : crash (coups) | 0,00 | 0,24 | 0,06 | 0,41 | 1,77 |
| coups par mesure : tom (coups) | 1,37 | 0,84 | 0,09 | 0,19 | 2,33 |
| probabilité par pas : kick | vecteur | d 0,14 | d 0,18 | d 0,21 | 1,68 |
| probabilité par pas : snare | vecteur | d 0,10 | d 0,30 | d 0,35 | 1,83 |
| probabilité par pas : hat_closed | vecteur | d 0,10 | d 0,10 | d 0,16 | 0,65 |
| probabilité par pas : hat_pedal | vecteur | d 0,14 | d 0,08 | d 0,08 | 1,31 |
| probabilité par pas : hat_open | vecteur | d 0,10 | d 0,04 | d 0,02 | 1,83 |
| probabilité par pas : ride | vecteur | d 0,12 | d 0,11 | d 0,15 | 2,26 |
| rôle qui porte la pulsation | distribution | d 0,23 | d 0,22 | d 0,34 | 0,69 |
| figure de la pulsation | distribution | d 0,32 | d 0,16 | d 0,05 | 0,51 |
| mesures couvertes par les motifs de grosse caisse de la banque | 0,35 | 0,50 | 0,95 | 0,97 | 1,38 |
| mesures couvertes par les motifs de caisse claire de la banque | 0,24 | 0,38 | 0,74 | 0,78 | 1,76 |
| mesures couvertes par les couples grosse caisse / caisse claire de la banque | 0,00 | 0,19 | 0,60 | 0,66 | 1,84 |
| répétition du couple grosse caisse / caisse claire (retards 1, 2, 4, 8) | vecteur | d 0,05 | d 0,44 | d 0,50 | 1,86 |
| vélocité moyenne : kick (MIDI) | 82,3 | 49,7 | 77,8 | 96,2 | 1,15 |
| vélocité moyenne : snare (MIDI) | 84,0 | 55,2 | 73,6 | 92,3 | 1,38 |
| vélocité moyenne : hat_closed (MIDI) | 52,9 | 77,8 | 71,2 | 71,3 | 2,78 |
| vélocité moyenne : hat_pedal (MIDI) | 70,4 | 61,2 | 67,0 | 76,2 | 0,71 |
| vélocité moyenne : hat_open (MIDI) | — | 61,9 | 72,1 | 82,4 | — |
| vélocité moyenne : ride (MIDI) | 88,4 | 78,4 | 74,2 | 79,1 | 1,53 |
| vélocité moyenne : crash (MIDI) | — | 90,2 | 85,7 | 69,2 | — |
| vélocité moyenne : tom (MIDI) | 86,8 | 101 | 72,0 | 71,7 | 1,57 |

**mise en place, tempo, swing**

| métrique | généré | `gmd` | `groove2groove` | `lmd` | écart |
|---|---|---|---|---|---|
| tempo, médiane (BPM) | 113 | 112 | 120 | 78,5 | 0,62 |
| graines dans la plage p10–p90 de la référence | 0,88 | 0,80 | 0,80 | 0,80 | 0,47 |
| position de la croche retardée, médiane | 0,67 | 0,66 | 0,67 | 0,67 | 0,05 |
| pièces en grille ternaire | 1,00 | 0,60 | 1,00 | 1,00 | 0,38 |
| batterie : écart à la grille, écart type (ms) | 6,86 | 41,7 | — | — | 3,11 |
| batterie : écart à la grille, médiane (ms) | -10,0 | -8,65 | — | — | 0,18 |
| kick : écart médian à la grille (ms) | -14,9 | -6,70 | — | — | 0,63 |
| snare : écart médian à la grille (ms) | -10,1 | -5,80 | — | — | 0,43 |
| hat_closed : écart médian à la grille (ms) | -9,60 | -8,70 | — | — | 0,14 |
| basse − grosse caisse, médiane (ms) | 0,00 | — | 0,00 | — | 0,00 |
| basse − grosse caisse, écart type (ms) | 2,23 | — | 6,76 | — | 0,43 |
| comping − caisse claire, médiane (ms) | 2,19 | — | 0,00 | — | 0,70 |
| comping − caisse claire, écart type (ms) | 3,10 | — | 14,4 | — | 1,24 |

## `rock` — profil `gmd_rock`

Distance moyenne **1,12** (grille par défaut), 1,15 (grille utilisateur). Tempos générés 90–129 BPM, 0 graines sur 16 détectées ternaires. Percussion hors rôles GMD : 0 % des coups. Accords du moteur non analysés : 0.

### Distance par couche et par source

| couche | `gmd` | `groove2groove` | `guitarset` | `lmd` | `pdmx` | `rwc` | `xmidi` | couche | grille utilisateur |
|---|---|---|---|---|---|---|---|---|---|
| basse | — | 1,11 (19) | — | 1,56 (19) | 1,26 (19) | 1,22 (19) | 1,15 (19) | **1,26** | 1,27 |
| comping | — | 1,02 (25) | 0,89 (22) | 1,02 (25) | 1,00 (25) | 1,16 (25) | 0,92 (25) | **1,00** | 1,25 |
| batterie | 0,87 (28) | 1,30 (28) | — | 1,72 (28) | 1,88 (28) | 1,49 (26) | 1,58 (28) | **1,47** | 1,32 |
| mise en place, tempo, swing | 0,39 (9) | 0,71 (10) | 1,32 (6) | 0,45 (4) | 0,49 (4) | 0,90 (4) | 1,07 (4) | **0,76** | 0,77 |

Entre parenthèses : nombre de métriques comparées à cette source.

### Les plus grands écarts

1. **comping — fondamentale présente** (écart : 4,44 × l'écart typique entre deux styles) : généré 0,98, cible 0,75 (guitarset) ; valeur par source : groove2groove 0,55, guitarset 0,75, lmd 0,64, pdmx 0,63, rwc 0,44, xmidi 0,59.
   Réglé par : `harmonium/profiles/gmd_rock/profile.toml` → `accompaniment.chords.voicing` ('close_triad') ; `harmonium/profiles/gmd_rock/profile.toml` → `accompaniment.chords.note_count` (4) ; `harmonium/profiles/gmd_rock/profile.toml` → `accompaniment.chords.color` (table de 3 champs) ; `harmonium/profiles/gmd_rock/profile.toml` → `accompaniment.chords.spread.up_note_count` (3) ; `harmonium/profiles/gmd_rock/profile.toml` → `accompaniment.chords.spread.max_spread_ratio` (0.4).
2. **batterie — coups par mesure : crash** (écart : 3,83 × l'écart typique entre deux styles) : généré 0,00 coups, cible 0,15 coups (groove2groove) ; valeur par source : gmd 0,55, groove2groove 0,15, lmd 0,51, pdmx 0,56, rwc 0,74, xmidi 0,56.
   Réglé par : `harmonium/profiles/gmd_rock/percussion.toml` → `patterns` (22 entrées) ; `harmonium/profiles/gmd_rock/percussion.toml` → `phrases` (42 entrées) ; `harmonium/profiles/gmd_rock/percussion.toml` → `voices` (9 entrées (kick, hat, open, pedal, ride, snare…)) ; `harmonium/profiles/gmd_rock/dynamics.toml` → `percussion_intensity` ([[0.0, -1.0], [0.5, 0.0], [1.0, 1.0]]) ; `harmonium/profiles/gmd_rock/dynamics.toml` → `density_percussion` ([[0.0, -1.0], [0.5, 0.0], [1.0, 1.0]]) ; `harmonium/profiles/gmd_rock/session.toml` → `variants[group=kit]` (3 entrées (room, standard, power)).
3. **batterie — coups par mesure : hat_open** (écart : 3,23 × l'écart typique entre deux styles) : généré 0,00 coups, cible 0,53 coups (pdmx) ; valeur par source : gmd 0,77, groove2groove 0,87, lmd 0,80, pdmx 0,53, rwc 1,25, xmidi 0,87.
   Réglé par : `harmonium/profiles/gmd_rock/percussion.toml` → `patterns` (22 entrées) ; `harmonium/profiles/gmd_rock/percussion.toml` → `phrases` (42 entrées) ; `harmonium/profiles/gmd_rock/percussion.toml` → `voices` (9 entrées (kick, hat, open, pedal, ride, snare…)) ; `harmonium/profiles/gmd_rock/dynamics.toml` → `percussion_intensity` ([[0.0, -1.0], [0.5, 0.0], [1.0, 1.0]]) ; `harmonium/profiles/gmd_rock/dynamics.toml` → `density_percussion` ([[0.0, -1.0], [0.5, 0.0], [1.0, 1.0]]) ; `harmonium/profiles/gmd_rock/session.toml` → `variants[group=kit]` (3 entrées (room, standard, power)).
4. **basse — registre, étendue p5–p95** (écart : 2,91 × l'écart typique entre deux styles) : généré 10,0 demi-tons, cible 14,0 demi-tons (groove2groove) ; valeur par source : groove2groove 14,0, lmd 39,0, pdmx 23,0, rwc 20,0, xmidi 22,0.
   Réglé par : `harmonium/profiles/gmd_rock/profile.toml` → `accompaniment.bass.low` (28) ; `harmonium/profiles/gmd_rock/profile.toml` → `accompaniment.bass.high` (39).
5. **basse — degrés hors temps** (écart : 2,82 × l'écart typique entre deux styles) : écart moyen 0,42 vs groove2groove ; plus grands écarts : classe root : généré 0,94 pour cible 0,52; classe fifth : généré 0,02 pour cible 0,17; classe third : généré 0,00 pour cible 0,10.
   Réglé par : `harmonium/profiles/gmd_rock/profile.toml` → `accompaniment.bass.motifs` (6 entrées) ; `harmonium/profiles/gmd_rock/profile.toml` → `accompaniment.bass.templates` (1 entrées).

Grille utilisateur, plus grands écarts : comping — tierce et septième ensemble (8,11) ; comping — tierce présente (6,66) ; batterie — coups par mesure : crash (3,83) ; batterie — coups par mesure : hat_open (3,23) ; basse — degrés hors temps (2,87).

### Métriques : généré et références (grille par défaut)

Cellules : valeur de la source ; `d x` = distance de la distribution ou du vecteur au généré ; « écart » = moyenne des écarts normalisés sur les sources.


**basse**

| métrique | généré | `groove2groove` | `lmd` | `pdmx` | `rwc` | `xmidi` | écart |
|---|---|---|---|---|---|---|---|
| notes par mesure (moyenne) (notes) | 6,36 | 5,07 | 6,15 | 5,10 | 8,66 | 5,46 | 0,97 |
| probabilité d'attaque par pas | vecteur | d 0,13 | d 0,13 | d 0,12 | d 0,21 | d 0,14 | 1,02 |
| mesures couvertes par les motifs x/. de la banque | 0,92 | 0,39 | 0,43 | 0,53 | 0,50 | 0,39 | 1,70 |
| répétition du rythme (retards 1, 2, 4, 8) | vecteur | d 0,14 | d 0,05 | d 0,10 | d 0,08 | d 0,03 | 0,37 |
| répétition rythme + contour (retards 1, 2, 4, 8) | vecteur | d 0,11 | d 0,11 | d 0,19 | d 0,07 | d 0,10 | 0,60 |
| degrés au premier temps | distribution | d 0,32 | d 0,39 | d 0,45 | d 0,72 | d 0,41 | 2,26 |
| degrés aux autres temps | distribution | d 0,40 | d 0,50 | d 0,55 | d 0,82 | d 0,51 | 2,42 |
| degrés hors temps | distribution | d 0,42 | d 0,50 | d 0,58 | d 0,65 | d 0,52 | 2,82 |
| intervalle à la fondamentale | distribution | d 0,39 | d 0,48 | d 0,54 | d 0,70 | d 0,50 | 2,79 |
| approche de l'accord suivant | distribution | d 0,27 | d 0,24 | d 0,29 | d 0,37 | d 0,22 | 1,70 |
| arrivée sur un changement d'accord | distribution | d 0,37 | d 0,45 | d 0,48 | d 0,72 | d 0,49 | 2,11 |
| intervalles mélodiques | distribution | d 0,31 | d 0,41 | d 0,36 | d 0,19 | d 0,34 | 1,01 |
| registre, médiane (MIDI) | 33,0 | 36,0 | 38,0 | 38,0 | 36,0 | 36,0 | 1,01 |
| registre, étendue p5–p95 (demi-tons) | 10,0 | 14,0 | 39,0 | 23,0 | 20,0 | 22,0 | 2,47 |
| durée médiane (temps) | 0,50 | 0,44 | 0,44 | 0,50 | 0,42 | 0,50 | 0,18 |
| durée / temps jusqu'à l'attaque suivante, médiane | 1,00 | 0,81 | 0,89 | 1,00 | 1,00 | 1,00 | 0,57 |
| part de notes détachées (< 0,5) | 0,00 | 0,15 | 0,21 | 0,12 | 0,03 | 0,06 | 1,90 |
| vélocité moyenne (MIDI) | 90,1 | 84,6 | 97,2 | 85,3 | 103 | 100 | 0,82 |
| vélocité, écart type (MIDI) | 11,3 | 14,3 | 22,6 | 15,3 | 14,2 | 17,6 | 1,33 |

**comping**

| métrique | généré | `groove2groove` | `guitarset` | `lmd` | `pdmx` | `rwc` | `xmidi` | écart |
|---|---|---|---|---|---|---|---|---|
| attaques par mesure (moyenne) (attaques) | 4,37 | 6,30 | 9,66 | 7,72 | 5,09 | 5,56 | 7,37 | 0,74 |
| probabilité d'attaque par pas | vecteur | d 0,14 | d 0,33 | d 0,21 | d 0,10 | d 0,13 | d 0,20 | 0,85 |
| mesures couvertes par les motifs x/. de la banque | 0,73 | 0,29 | 0,34 | 0,40 | 0,44 | 0,43 | 0,36 | 1,11 |
| part d'attaques hors temps | 0,34 | 0,53 | 0,59 | 0,56 | 0,48 | 0,53 | 0,57 | 2,08 |
| part d'anticipations (dernière croche) | 0,10 | 0,11 | 0,14 | 0,12 | 0,11 | 0,14 | 0,12 | 1,22 |
| répétition du rythme (retards 1, 2, 4, 8) | vecteur | d 0,15 | d 0,24 | d 0,07 | d 0,15 | d 0,05 | d 0,05 | 0,55 |
| répétition rythme + classes de hauteur (retards 1, 2, 4, 8) | vecteur | d 0,04 | d 0,05 | d 0,09 | d 0,18 | d 0,10 | d 0,08 | 0,97 |
| notes par attaque | distribution | d 0,59 | d 0,65 | d 0,63 | d 0,64 | d 0,79 | d 0,62 | 2,74 |
| étendue d'un voicing, médiane (demi-tons) | 12,0 | 7,00 | 7,00 | 8,00 | 7,00 | 7,00 | 7,00 | 1,20 |
| attaques multi-notes dans les empilements les plus vus de la banque | 0,51 | 0,43 | 0,70 | 0,44 | 0,79 | 1,00 | 0,55 | 0,82 |
| tierce présente | 0,50 | 0,51 | 0,39 | 0,51 | 0,50 | 0,43 | 0,45 | 0,57 |
| septième présente | 0,00 | 0,42 | 0,04 | 0,16 | 0,17 | 0,29 | 0,18 | 2,11 |
| fondamentale présente | 0,98 | 0,55 | 0,75 | 0,64 | 0,63 | 0,44 | 0,59 | 3,78 |
| tierce et septième ensemble | 0,00 | 0,30 | 0,02 | 0,10 | 0,10 | 0,25 | 0,11 | 2,00 |
| tension diatonique présente | 0,04 | 0,10 | 0,12 | 0,08 | 0,07 | 0,09 | 0,11 | 1,08 |
| intervalles à la fondamentale présents | distribution | d 0,93 | d 0,49 | d 0,63 | d 0,73 | d 1,24 | d 0,75 | 1,94 |
| registre moyen d'un voicing, médiane (MIDI) | 58,3 | 59,0 | 55,3 | 57,0 | 62,0 | 48,3 | 58,5 | 0,52 |
| note la plus grave, médiane (MIDI) | 52,0 | 55,0 | 50,0 | 50,0 | 59,0 | 45,0 | 53,0 | 0,66 |
| note la plus aiguë, médiane (MIDI) | 64,0 | 64,0 | 60,0 | 64,0 | 66,0 | 53,0 | 64,0 | 0,43 |
| durée médiane (temps) | 0,50 | 0,45 | 0,48 | 0,42 | 0,50 | 0,50 | 0,38 | 0,33 |
| durée / écart à l'attaque suivante, médiane | 1,00 | 0,96 | 1,02 | 0,98 | 0,95 | 0,99 | 1,00 | 0,16 |
| part d'attaques détachées (< 0,5) | 0,00 | 0,20 | 0,04 | 0,22 | 0,21 | 0,08 | 0,10 | 1,45 |
| vélocité moyenne (MIDI) | 82,3 | 65,2 | — | 88,0 | 84,2 | 103 | 90,2 | 1,30 |
| vélocité, écart type (MIDI) | 16,2 | 18,5 | — | 23,6 | 17,3 | 17,9 | 21,2 | 1,33 |
| notes fantômes (< 60 % de la médiane) | 0,04 | 0,03 | — | 0,05 | 0,01 | 0,04 | 0,02 | 0,71 |

**batterie**

| métrique | généré | `gmd` | `groove2groove` | `lmd` | `pdmx` | `rwc` | `xmidi` | écart |
|---|---|---|---|---|---|---|---|---|
| coups par mesure : kick (coups) | 2,25 | 3,60 | 1,60 | 1,98 | 1,42 | 2,97 | 1,96 | 0,95 |
| coups par mesure : snare (coups) | 4,64 | 3,72 | 2,90 | 2,28 | 1,77 | 3,61 | 2,56 | 1,39 |
| coups par mesure : sidestick (coups) | 0,00 | 0,09 | 0,29 | 0,24 | 0,56 | 0,01 | 0,20 | 0,53 |
| coups par mesure : hat_closed (coups) | 2,44 | 2,88 | 4,84 | 4,50 | 1,97 | 3,51 | 3,60 | 0,65 |
| coups par mesure : hat_pedal (coups) | 0,80 | 1,75 | 0,72 | 0,57 | 1,66 | 0,08 | 0,61 | 1,13 |
| coups par mesure : hat_open (coups) | 0,00 | 0,77 | 0,87 | 0,80 | 0,53 | 1,25 | 0,87 | 3,10 |
| coups par mesure : ride (coups) | 2,98 | 2,51 | 1,33 | 0,96 | 0,71 | 0,96 | 0,91 | 1,95 |
| coups par mesure : ride_bell (coups) | 0,00 | 0,18 | 0,23 | 0,14 | 0,14 | 0,00 | 0,15 | 1,14 |
| coups par mesure : crash (coups) | 0,00 | 0,55 | 0,15 | 0,51 | 0,56 | 0,74 | 0,56 | 3,49 |
| coups par mesure : tom (coups) | 1,40 | 1,45 | 0,33 | 0,50 | 0,92 | 0,36 | 0,54 | 1,71 |
| probabilité par pas : kick | vecteur | d 0,09 | d 0,06 | d 0,06 | d 0,06 | d 0,10 | d 0,07 | 0,68 |
| probabilité par pas : snare | vecteur | d 0,08 | d 0,11 | d 0,15 | d 0,17 | d 0,18 | d 0,13 | 1,02 |
| probabilité par pas : hat_closed | vecteur | d 0,06 | d 0,17 | d 0,13 | d 0,06 | d 0,16 | d 0,09 | 0,61 |
| probabilité par pas : hat_pedal | vecteur | d 0,07 | d 0,06 | d 0,06 | d 0,07 | d 0,05 | d 0,06 | 0,81 |
| probabilité par pas : hat_open | vecteur | d 0,04 | d 0,05 | d 0,05 | d 0,04 | d 0,08 | d 0,06 | 1,80 |
| probabilité par pas : ride | vecteur | d 0,08 | d 0,13 | d 0,14 | d 0,15 | d 0,13 | d 0,14 | 2,25 |
| rôle qui porte la pulsation | distribution | d 0,13 | d 0,36 | d 0,40 | d 0,32 | d 0,38 | d 0,39 | 0,87 |
| figure de la pulsation | distribution | d 0,33 | d 0,12 | d 0,07 | d 0,16 | d 0,26 | d 0,10 | 0,49 |
| mesures couvertes par les motifs de grosse caisse de la banque | 0,42 | 0,31 | 0,78 | 0,73 | 0,81 | 0,40 | 0,70 | 1,16 |
| mesures couvertes par les motifs de caisse claire de la banque | 0,56 | 0,46 | 0,62 | 0,75 | 0,82 | 0,68 | 0,67 | 0,58 |
| mesures couvertes par les couples grosse caisse / caisse claire de la banque | 0,17 | 0,11 | 0,40 | 0,45 | 0,58 | — | 0,39 | 1,13 |
| répétition du couple grosse caisse / caisse claire (retards 1, 2, 4, 8) | vecteur | d 0,07 | d 0,32 | d 0,48 | d 0,57 | d 0,41 | d 0,43 | 2,13 |
| vélocité moyenne : kick (MIDI) | 101 | 70,5 | 84,8 | 106 | 90,5 | 93,2 | 102 | 0,80 |
| vélocité moyenne : snare (MIDI) | 85,7 | 81,2 | 81,4 | 99,6 | 88,3 | 102 | 96,3 | 0,76 |
| vélocité moyenne : hat_closed (MIDI) | 63,1 | 74,8 | 74,0 | 83,8 | 87,1 | 67,3 | 83,7 | 2,08 |
| vélocité moyenne : hat_pedal (MIDI) | 78,3 | 74,5 | 77,9 | 88,5 | 83,8 | — | 87,8 | 0,68 |
| vélocité moyenne : hat_open (MIDI) | — | 66,8 | 78,4 | 91,5 | 86,6 | 86,7 | 88,7 | — |
| vélocité moyenne : ride (MIDI) | 77,9 | 71,2 | 83,5 | 91,4 | 94,3 | 81,8 | 87,2 | 1,27 |
| vélocité moyenne : crash (MIDI) | — | 85,0 | 89,8 | 89,9 | 93,0 | 98,5 | 90,7 | — |
| vélocité moyenne : tom (MIDI) | 80,8 | 81,9 | 66,4 | 94,0 | 93,7 | 90,7 | 92,8 | 1,12 |

**mise en place, tempo, swing**

| métrique | généré | `gmd` | `groove2groove` | `guitarset` | `lmd` | `pdmx` | `rwc` | `xmidi` | écart |
|---|---|---|---|---|---|---|---|---|---|
| tempo, médiane (BPM) | 106 | 100 | 120 | 124 | 116 | 121 | 120 | 119 | 0,54 |
| graines dans la plage p10–p90 de la référence | 1,00 | 0,80 | 0,80 | 0,80 | 0,80 | 0,80 | 0,80 | 0,80 | 1,41 |
| position de la croche retardée, médiane | 0,52 | 0,52 | 0,50 | 0,55 | 0,50 | 0,50 | 0,50 | 0,50 | 0,27 |
| pièces en grille ternaire | 0,00 | 0,13 | 0,05 | 0,08 | 0,10 | 0,08 | 0,00 | 0,09 | 0,22 |
| comping : écart à la grille, écart type (ms) | 1,85 | — | 21,1 | 27,4 | — | — | — | — | 1,83 |
| comping : écart à la grille, médiane (ms) | -5,21 | — | 0,00 | 8,14 | — | — | — | — | 2,51 |
| batterie : écart à la grille, écart type (ms) | 9,69 | 30,4 | — | — | — | — | — | — | 1,84 |
| batterie : écart à la grille, médiane (ms) | -2,27 | -3,41 | — | — | — | — | — | — | 0,15 |
| kick : écart médian à la grille (ms) | -4,10 | -6,10 | — | — | — | — | — | — | 0,15 |
| snare : écart médian à la grille (ms) | -3,00 | -3,70 | — | — | — | — | — | — | 0,07 |
| hat_closed : écart médian à la grille (ms) | -7,40 | -7,40 | — | — | — | — | — | — | 0,00 |
| basse − grosse caisse, médiane (ms) | 0,00 | — | 0,00 | — | — | — | — | — | 0,00 |
| basse − grosse caisse, écart type (ms) | 6,04 | — | 6,30 | — | — | — | — | — | 0,02 |
| comping − caisse claire, médiane (ms) | -1,36 | — | 0,00 | — | — | — | — | — | 0,43 |
| comping − caisse claire, écart type (ms) | 6,18 | — | 17,8 | — | — | — | — | — | 1,27 |

## `soul` — profil `gmd_soul`

Distance moyenne **1,09** (grille par défaut), 1,08 (grille utilisateur). Tempos générés 80–105 BPM, 0 graines sur 16 détectées ternaires. Percussion hors rôles GMD : 0 % des coups. Accords du moteur non analysés : 0.

### Distance par couche et par source

| couche | `gmd` | `groove2groove` | `lmd` | couche | grille utilisateur |
|---|---|---|---|---|---|
| basse | — | 0,97 (19) | 1,64 (19) | **1,30** | 1,40 |
| comping | — | 1,20 (25) | 1,56 (25) | **1,38** | 1,40 |
| batterie | 1,33 (28) | 1,15 (28) | 1,18 (28) | **1,22** | 1,11 |
| mise en place, tempo, swing | 0,36 (9) | 0,55 (8) | 0,44 (4) | **0,45** | 0,41 |

Entre parenthèses : nombre de métriques comparées à cette source.

### Les plus grands écarts

1. **comping — tierce et septième ensemble** (écart : 9,11 × l'écart typique entre deux styles) : généré 0,91, cible 0,38 (groove2groove) ; valeur par source : groove2groove 0,38, lmd 0,13.
   Réglé par : `harmonium/profiles/gmd_soul/profile.toml` → `accompaniment.chords.voicing` ('drop2') ; `harmonium/profiles/gmd_soul/profile.toml` → `accompaniment.chords.color` (table de 5 champs).
2. **comping — tension diatonique présente** (écart : 8,86 × l'écart typique entre deux styles) : généré 0,56, cible 0,12 (lmd) ; valeur par source : groove2groove 0,12, lmd 0,12.
   Réglé par : `harmonium/profiles/gmd_soul/profile.toml` → `accompaniment.chords.voicing` ('drop2') ; `harmonium/profiles/gmd_soul/profile.toml` → `accompaniment.chords.color` (table de 5 champs).
3. **basse — part de notes détachées (< 0,5)** (écart : 3,92 × l'écart typique entre deux styles) : généré 0,01, cible 0,23 (groove2groove) ; valeur par source : groove2groove 0,23, lmd 0,24.
   Réglé par : `harmonium/profiles/gmd_soul/profile.toml` → `accompaniment.bass.motifs` (5 entrées) ; `harmonium/profiles/gmd_soul/profile.toml` → `accompaniment.bass.templates` (1 entrées).
4. **batterie — probabilité par pas : ride** (écart : 3,14 × l'écart typique entre deux styles) : écart moyen 0,17 vs gmd ; plus grands écarts : pas 14 : généré 0,48 pour cible 0,10; pas 12 : généré 0,48 pour cible 0,10; pas 10 : généré 0,48 pour cible 0,11.
   Réglé par : `harmonium/profiles/gmd_soul/percussion.toml` → `patterns` (16 entrées) ; `harmonium/profiles/gmd_soul/percussion.toml` → `phrases` (23 entrées) ; `harmonium/profiles/gmd_soul/percussion.toml` → `voices` (10 entrées (kick, crash, hat, open, pedal, ride…)) ; `harmonium/profiles/gmd_soul/dynamics.toml` → `percussion_intensity` ([[0.0, -1.0], [0.5, 0.0], [1.0, 1.0]]) ; `harmonium/profiles/gmd_soul/dynamics.toml` → `density_percussion` ([[0.0, -1.0], [0.5, 0.0], [1.0, 1.0]]) ; `harmonium/profiles/gmd_soul/session.toml` → `variants[group=kit]` (3 entrées (standard, room, balais)).
5. **basse — registre, étendue p5–p95** (écart : 2,78 × l'écart typique entre deux styles) : généré 19,0 demi-tons, cible 15,0 demi-tons (groove2groove) ; valeur par source : groove2groove 15,0, lmd 41,0.
   Réglé par : `harmonium/profiles/gmd_soul/profile.toml` → `accompaniment.bass.low` (28) ; `harmonium/profiles/gmd_soul/profile.toml` → `accompaniment.bass.high` (39).

Grille utilisateur, plus grands écarts : comping — tension diatonique présente (7,73) ; comping — tierce et septième ensemble (6,80) ; basse — part de notes détachées (< 0,5) (3,77) ; basse — registre, étendue p5–p95 (2,78) ; comping — notes fantômes (< 60 % de la médiane) (2,67).

### Métriques : généré et références (grille par défaut)

Cellules : valeur de la source ; `d x` = distance de la distribution ou du vecteur au généré ; « écart » = moyenne des écarts normalisés sur les sources.


**basse**

| métrique | généré | `groove2groove` | `lmd` | écart |
|---|---|---|---|---|
| notes par mesure (moyenne) (notes) | 5,00 | 4,43 | 5,83 | 0,57 |
| probabilité d'attaque par pas | vecteur | d 0,19 | d 0,17 | 1,25 |
| mesures couvertes par les motifs x/. de la banque | 0,20 | 0,29 | 0,38 | 0,52 |
| répétition du rythme (retards 1, 2, 4, 8) | vecteur | d 0,05 | d 0,29 | 0,80 |
| répétition rythme + contour (retards 1, 2, 4, 8) | vecteur | d 0,05 | d 0,15 | 0,50 |
| degrés au premier temps | distribution | d 0,27 | d 0,34 | 1,52 |
| degrés aux autres temps | distribution | d 0,32 | d 0,38 | 1,53 |
| degrés hors temps | distribution | d 0,38 | d 0,48 | 2,29 |
| intervalle à la fondamentale | distribution | d 0,30 | d 0,37 | 1,77 |
| approche de l'accord suivant | distribution | d 0,22 | d 0,18 | 1,23 |
| arrivée sur un changement d'accord | distribution | d 0,31 | d 0,41 | 1,52 |
| intervalles mélodiques | distribution | d 0,39 | d 0,47 | 1,36 |
| registre, médiane (MIDI) | 36,0 | 36,0 | 39,0 | 0,40 |
| registre, étendue p5–p95 (demi-tons) | 19,0 | 15,0 | 41,0 | 2,43 |
| durée médiane (temps) | 0,75 | 0,42 | 0,42 | 1,50 |
| durée / temps jusqu'à l'attaque suivante, médiane | 0,99 | 0,77 | 0,83 | 1,81 |
| part de notes détachées (< 0,5) | 0,01 | 0,23 | 0,24 | 3,92 |
| vélocité moyenne (MIDI) | 89,4 | 85,4 | 93,1 | 0,39 |
| vélocité, écart type (MIDI) | 11,1 | 13,1 | 22,0 | 1,55 |

**comping**

| métrique | généré | `groove2groove` | `lmd` | écart |
|---|---|---|---|---|
| attaques par mesure (moyenne) (attaques) | 4,45 | 5,19 | 7,65 | 0,56 |
| probabilité d'attaque par pas | vecteur | d 0,14 | d 0,22 | 0,82 |
| mesures couvertes par les motifs x/. de la banque | 0,25 | 0,28 | 0,30 | 0,14 |
| part d'attaques hors temps | 0,55 | 0,58 | 0,59 | 0,35 |
| part d'anticipations (dernière croche) | 0,17 | 0,11 | 0,12 | 2,46 |
| répétition du rythme (retards 1, 2, 4, 8) | vecteur | d 0,13 | d 0,13 | 0,61 |
| répétition rythme + classes de hauteur (retards 1, 2, 4, 8) | vecteur | d 0,00 | d 0,11 | 0,61 |
| notes par attaque | distribution | d 0,48 | d 0,60 | 2,27 |
| étendue d'un voicing, médiane (demi-tons) | 15,0 | 8,00 | 9,00 | 1,62 |
| attaques multi-notes dans les empilements les plus vus de la banque | 0,17 | 0,38 | 0,35 | 0,89 |
| tierce présente | 0,95 | 0,59 | 0,52 | 4,00 |
| septième présente | 0,94 | 0,49 | 0,21 | 4,00 |
| fondamentale présente | 0,67 | 0,55 | 0,60 | 1,19 |
| tierce et septième ensemble | 0,91 | 0,38 | 0,13 | 4,00 |
| tension diatonique présente | 0,56 | 0,12 | 0,12 | 4,00 |
| intervalles à la fondamentale présents | distribution | d 0,81 | d 0,99 | 2,20 |
| registre moyen d'un voicing, médiane (MIDI) | 63,5 | 59,5 | 58,5 | 0,75 |
| note la plus grave, médiane (MIDI) | 56,0 | 56,0 | 52,0 | 0,36 |
| note la plus aiguë, médiane (MIDI) | 72,0 | 64,0 | 66,0 | 1,06 |
| durée médiane (temps) | 0,50 | 0,38 | 0,35 | 0,98 |
| durée / écart à l'attaque suivante, médiane | 1,00 | 0,90 | 0,94 | 0,54 |
| part d'attaques détachées (< 0,5) | 0,07 | 0,26 | 0,26 | 1,91 |
| vélocité moyenne (MIDI) | 69,6 | 59,7 | 86,4 | 1,62 |
| vélocité, écart type (MIDI) | 13,3 | 16,2 | 23,6 | 2,51 |
| notes fantômes (< 60 % de la médiane) | 0,00 | 0,05 | 0,05 | 2,67 |

**batterie**

| métrique | généré | `gmd` | `groove2groove` | `lmd` | écart |
|---|---|---|---|---|---|
| coups par mesure : kick (coups) | 2,51 | 3,72 | 0,28 | 1,61 | 2,00 |
| coups par mesure : snare (coups) | 3,66 | 4,41 | 1,98 | 2,05 | 1,02 |
| coups par mesure : sidestick (coups) | 0,00 | 0,13 | 0,35 | 0,45 | 0,70 |
| coups par mesure : hat_closed (coups) | 3,78 | 6,00 | 6,91 | 5,65 | 1,23 |
| coups par mesure : hat_pedal (coups) | 0,97 | 1,27 | 0,52 | 0,65 | 0,80 |
| coups par mesure : hat_open (coups) | 0,01 | 0,56 | 0,44 | 0,41 | 1,75 |
| coups par mesure : ride (coups) | 3,38 | 0,94 | 1,32 | 1,20 | 2,48 |
| coups par mesure : ride_bell (coups) | 0,00 | 0,31 | 0,07 | 0,09 | 1,28 |
| coups par mesure : crash (coups) | 0,00 | 0,18 | 0,02 | 0,31 | 1,27 |
| coups par mesure : tom (coups) | 0,73 | 0,32 | 0,32 | 0,36 | 0,93 |
| probabilité par pas : kick | vecteur | d 0,12 | d 0,15 | d 0,10 | 1,18 |
| probabilité par pas : snare | vecteur | d 0,09 | d 0,16 | d 0,15 | 0,99 |
| probabilité par pas : hat_closed | vecteur | d 0,16 | d 0,20 | d 0,16 | 0,94 |
| probabilité par pas : hat_pedal | vecteur | d 0,06 | d 0,08 | d 0,08 | 0,94 |
| probabilité par pas : hat_open | vecteur | d 0,03 | d 0,02 | d 0,02 | 0,85 |
| probabilité par pas : ride | vecteur | d 0,17 | d 0,19 | d 0,18 | 3,14 |
| rôle qui porte la pulsation | distribution | d 0,45 | d 0,46 | d 0,44 | 1,17 |
| figure de la pulsation | distribution | d 0,25 | d 0,24 | d 0,25 | 0,70 |
| mesures couvertes par les motifs de grosse caisse de la banque | 0,96 | 0,58 | 1,00 | 0,78 | 1,43 |
| mesures couvertes par les motifs de caisse claire de la banque | 0,81 | 0,50 | 0,85 | 0,77 | 0,51 |
| mesures couvertes par les couples grosse caisse / caisse claire de la banque | 0,62 | 0,30 | 0,81 | 0,49 | 1,89 |
| répétition du couple grosse caisse / caisse claire (retards 1, 2, 4, 8) | vecteur | d 0,26 | d 0,16 | d 0,16 | 1,09 |
| vélocité moyenne : kick (MIDI) | 74,7 | 45,1 | 81,2 | 101 | 1,40 |
| vélocité moyenne : snare (MIDI) | 85,5 | 70,7 | 84,7 | 93,1 | 0,67 |
| vélocité moyenne : hat_closed (MIDI) | 61,7 | 68,9 | 69,3 | 81,3 | 1,56 |
| vélocité moyenne : hat_pedal (MIDI) | 60,0 | 65,0 | 66,2 | 79,4 | 1,19 |
| vélocité moyenne : hat_open (MIDI) | — | 92,6 | 75,6 | 83,1 | — |
| vélocité moyenne : ride (MIDI) | 71,3 | 53,9 | 72,1 | 76,0 | 1,05 |
| vélocité moyenne : crash (MIDI) | — | 83,1 | 91,9 | 84,0 | — |
| vélocité moyenne : tom (MIDI) | 81,1 | 79,3 | 55,4 | 89,0 | 1,25 |

**mise en place, tempo, swing**

| métrique | généré | `gmd` | `groove2groove` | `lmd` | écart |
|---|---|---|---|---|---|
| tempo, médiane (BPM) | 102 | 102 | 120 | 99,0 | 0,31 |
| graines dans la plage p10–p90 de la référence | 0,88 | 0,80 | 0,80 | 0,80 | 0,63 |
| position de la croche retardée, médiane | 0,47 | 0,50 | 0,50 | 0,50 | 0,44 |
| pièces en grille ternaire | 0,00 | 0,07 | 0,09 | 0,14 | 0,29 |
| batterie : écart à la grille, écart type (ms) | 7,77 | 28,1 | — | — | 1,82 |
| batterie : écart à la grille, médiane (ms) | -16,8 | -13,1 | — | — | 0,48 |
| kick : écart médian à la grille (ms) | -18,4 | -15,5 | — | — | 0,22 |
| snare : écart médian à la grille (ms) | -13,6 | -11,7 | — | — | 0,19 |
| hat_closed : écart médian à la grille (ms) | -10,5 | -8,90 | — | — | 0,24 |
| basse − grosse caisse, médiane (ms) | 0,00 | — | 0,00 | — | 0,00 |
| basse − grosse caisse, écart type (ms) | 4,49 | — | 2,30 | — | 0,21 |
| comping − caisse claire, médiane (ms) | 1,56 | — | 0,00 | — | 0,50 |
| comping − caisse claire, écart type (ms) | 4,74 | — | 16,1 | — | 1,24 |
