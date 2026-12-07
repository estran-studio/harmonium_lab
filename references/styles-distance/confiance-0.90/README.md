# Distance du généré à la banque de référence (021, L3)

Moteur `18764f4` (`TUNING_VERSION` 35), 16 graines × 48 mesures par profil, hors ligne et sans audio ; banque : références restreintes, voir ci-dessous (L2-021-1). Lecture, constats et recommandations : [`LECTURE.md`](../LECTURE.md).

**Variante restreinte aux étiquettes fines** : références remesurées par `python -m harmonium_lab.styles.build --all --offline --min-confidence 0.90 --out <dossier>` (pièces classées par vote à confiance ≥ 0,90 ; les sources à étiquette native — GMD, WJazzD, JTD, FiloBass, GuitarSet, POP909, Dubroom, RWC — sont conservées ; XMIDI, PDMX et MidiCaps, plafonnés à 0,60 par le vote, disparaissent). Ces références (≈ 20 min de calcul) et les JSON de distance de cette variante ne sont pas versionnés ; la comparaison des classements est dans [`LECTURE.md`](../LECTURE.md).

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
| 1 | `baiao` | `gmd_latin_brazilian_baiao` | 1,62 | 1,89 | 1,48 | 1,14 | **1,53** | 1,56 | 24 % | comping : notes fantômes (< 60 % de la médiane) |
| 2 | `afrocuban` | `gmd_afrocuban` | 1,46 | 1,56 | 1,63 | 1,44 | **1,52** | 1,51 | 51 % | batterie : coups par mesure : ride_bell |
| 3 | `jazz_waltz` | `gmd_jazz_waltz` | 0,87 | 1,80 | 2,23 | 0,82 | **1,43** | 1,39 | 0 % | comping : tierce et septième ensemble |
| 4 | `ballad` | `wjazzd_ballad` | 0,99 | 1,51 | 1,93 | 1,08 | **1,38** | 1,37 | 0 % | comping : tierce et septième ensemble |
| 5 | `samba` | `gmd_latin_brazilian_samba` | 1,22 | 1,54 | 1,08 | 1,55 | **1,35** | 1,37 | 62 % | comping : tierce et septième ensemble |
| 6 | `reggae` | `gmd_reggae` | 1,48 | 1,57 | 1,31 | 0,99 | **1,34** | 1,35 | 0 % | comping : notes fantômes (< 60 % de la médiane) |
| 7 | `bossa` | `gmd_latin_brazilian_bossa` | 1,04 | 1,04 | 1,94 | 1,21 | **1,31** | 1,31 | 0 % | comping : tierce et septième ensemble |
| 8 | `swing` | `wjazzd_swing` | 0,87 | 1,78 | 1,30 | 1,16 | **1,28** | 1,18 | 0 % | comping : notes fantômes (< 60 % de la médiane) |
| 9 | `funk` | `gmd_funk` | 1,23 | 1,40 | 1,22 | 1,07 | **1,23** | 1,24 | 0 % | comping : tierce et septième ensemble |
| 10 | `blues_shuffle` | `gmd_blues_shuffle` | 1,31 | 1,23 | 1,45 | 0,89 | **1,22** | 1,17 | 0 % | comping : tierce et septième ensemble |
| 11 | `pop` | `gmd_pop` | 1,10 | 1,30 | 1,14 | 0,94 | **1,12** | 1,16 | 0 % | comping : notes fantômes (< 60 % de la médiane) |
| 12 | `rock` | `gmd_rock` | 1,24 | 0,96 | 1,16 | 0,85 | **1,05** | 1,08 | 0 % | mise en place, tempo, swing : batterie : écart à la grille, écart type |
| 13 | `soul` | `gmd_soul` | 1,28 | 1,15 | 1,16 | 0,54 | **1,03** | 1,02 | 0 % | comping : tierce et septième ensemble |

`*` : couche sans source directe admise, mesurée contre un proxy.

Distance moyenne par couche sur les styles : basse 1,21 ; comping 1,44 ; batterie 1,46 ; mise en place, tempo, swing 1,05.


## `baiao` — profil `gmd_latin_brazilian_baiao`

Distance moyenne **1,53** (grille par défaut), 1,56 (grille utilisateur). Tempos générés 95–110 BPM, 0 graines sur 16 détectées ternaires. Percussion hors rôles GMD : 24 % des coups (hauteurs 80, 81, 68). Accords du moteur non analysés : 0.

### Distance par couche et par source

| couche | `gmd` | `groove2groove` | couche | grille utilisateur |
|---|---|---|---|---|
| basse | — | 1,62 (19) | **1,62** | 1,61 |
| comping | — | 1,89 (25) | **1,89** | 1,99 |
| batterie | 1,31 (28) | 1,65 (25) | **1,48** | 1,48 |
| mise en place, tempo, swing | 0,48 (9) | 1,81 (8) | **1,14** | 1,14 |

Entre parenthèses : nombre de métriques comparées à cette source.

### Les plus grands écarts

1. **comping — notes fantômes (< 60 % de la médiane)** (écart : 6,93 × l'écart typique entre deux styles) : généré 0,12, cible 0,03 (groove2groove) ; valeur par source : groove2groove 0,03.
   Réglé par : `harmonium/profiles/gmd_latin_brazilian_baiao/profile.toml` → `accompaniment.chords.comping` (9 entrées).
2. **comping — part d'anticipations (dernière croche)** (écart : 5,67 × l'écart typique entre deux styles) : généré 0,17, cible 0,05 (groove2groove) ; valeur par source : groove2groove 0,05.
   Réglé par : `harmonium/profiles/gmd_latin_brazilian_baiao/profile.toml` → `accompaniment.chords.comping` (9 entrées) ; `harmonium/profiles/gmd_latin_brazilian_baiao/profile.toml` → `accompaniment.chords.patterns` (1 entrées) ; `harmonium/profiles/gmd_latin_brazilian_baiao/profile.toml` → `accompaniment.chords.phrases` (9 entrées) ; `harmonium/profiles/gmd_latin_brazilian_baiao/profile.toml` → `accompaniment.chords.default_pattern` (0).
3. **comping — tierce présente** (écart : 4,81 × l'écart typique entre deux styles) : généré 0,96, cible 0,56 (groove2groove) ; valeur par source : groove2groove 0,56.
   Réglé par : `harmonium/profiles/gmd_latin_brazilian_baiao/profile.toml` → `accompaniment.chords.voicing` ('drop2').
4. **mise en place, tempo, swing — batterie : écart à la grille, écart type** (écart : 4,70 × l'écart typique entre deux styles) : généré 5,06 ms, cible 26,4 ms (gmd) ; valeur par source : gmd 26,4.
   Réglé par : `harmonium/profiles/gmd_latin_brazilian_baiao/profile.toml` → `performance.tracks.PercussionHigh.voices` (7 entrées) ; `harmonium/profiles/gmd_latin_brazilian_baiao/profile.toml` → `performance.tracks.PercussionLow.voices` (1 entrées).
5. **comping — probabilité d'attaque par pas** (écart : 4,65 × l'écart typique entre deux styles) : écart moyen 0,94 vs groove2groove ; plus grands écarts : pas 9 : généré 0,00 pour cible 1,84; pas 1 : généré 0,00 pour cible 1,83; pas 5 : généré 0,00 pour cible 1,83.
   Réglé par : `harmonium/profiles/gmd_latin_brazilian_baiao/profile.toml` → `accompaniment.chords.comping` (9 entrées) ; `harmonium/profiles/gmd_latin_brazilian_baiao/profile.toml` → `accompaniment.chords.patterns` (1 entrées) ; `harmonium/profiles/gmd_latin_brazilian_baiao/profile.toml` → `accompaniment.chords.phrases` (9 entrées) ; `harmonium/profiles/gmd_latin_brazilian_baiao/profile.toml` → `accompaniment.chords.default_pattern` (0).

Grille utilisateur, plus grands écarts : comping — tierce et septième ensemble (4,82) ; comping — part d'anticipations (dernière croche) (4,72) ; mise en place, tempo, swing — batterie : écart à la grille, écart type (4,70) ; comping — probabilité d'attaque par pas (4,67) ; comping — notes fantômes (< 60 % de la médiane) (4,55).

### Métriques : généré et références (grille par défaut)

Cellules : valeur de la source ; `d x` = distance de la distribution ou du vecteur au généré ; « écart » = moyenne des écarts normalisés sur les sources.


**basse**

| métrique | généré | `groove2groove` | écart |
|---|---|---|---|
| notes par mesure (moyenne) (notes) | 5,06 | 7,53 | 1,65 |
| probabilité d'attaque par pas | vecteur | d 0,22 | 1,24 |
| mesures couvertes par les motifs x/. de la banque | 0,02 | 0,96 | 3,76 |
| répétition du rythme (retards 1, 2, 4, 8) | vecteur | d 0,51 | 2,28 |
| répétition rythme + contour (retards 1, 2, 4, 8) | vecteur | d 0,10 | 0,49 |
| degrés au premier temps | distribution | d 0,26 | 1,24 |
| degrés aux autres temps | distribution | d 0,28 | 0,97 |
| degrés hors temps | distribution | d 0,31 | 1,49 |
| intervalle à la fondamentale | distribution | d 0,22 | 1,02 |
| approche de l'accord suivant | distribution | d 0,49 | 2,52 |
| arrivée sur un changement d'accord | distribution | d 0,27 | 1,02 |
| intervalles mélodiques | distribution | d 0,46 | 1,42 |
| registre, médiane (MIDI) | 41,0 | 40,0 | 0,27 |
| registre, étendue p5–p95 (demi-tons) | 16,0 | 21,0 | 1,27 |
| durée médiane (temps) | 0,50 | 0,30 | 0,78 |
| durée / temps jusqu'à l'attaque suivante, médiane | 0,97 | 0,60 | 3,71 |
| part de notes détachées (< 0,5) | 0,15 | 0,17 | 0,31 |
| vélocité moyenne (MIDI) | 83,2 | 59,1 | 2,34 |
| vélocité, écart type (MIDI) | 15,0 | 5,58 | 2,40 |

**comping**

| métrique | généré | `groove2groove` | écart |
|---|---|---|---|
| attaques par mesure (moyenne) (attaques) | 3,84 | 18,9 | 4,00 |
| probabilité d'attaque par pas | vecteur | d 0,94 | 4,00 |
| mesures couvertes par les motifs x/. de la banque | 0,30 | 0,95 | 2,59 |
| part d'attaques hors temps | 0,53 | 0,79 | 2,76 |
| part d'anticipations (dernière croche) | 0,17 | 0,05 | 4,00 |
| répétition du rythme (retards 1, 2, 4, 8) | vecteur | d 0,48 | 1,77 |
| répétition rythme + classes de hauteur (retards 1, 2, 4, 8) | vecteur | d 0,12 | 1,29 |
| notes par attaque | distribution | d 0,57 | 2,32 |
| étendue d'un voicing, médiane (demi-tons) | 15,0 | 3,00 | 4,00 |
| attaques multi-notes dans les empilements les plus vus de la banque | 0,11 | 0,69 | 2,30 |
| tierce présente | 0,96 | 0,56 | 4,00 |
| septième présente | 0,55 | 0,45 | 1,00 |
| fondamentale présente | 0,86 | 0,45 | 4,00 |
| tierce et septième ensemble | 0,54 | 0,29 | 3,36 |
| tension diatonique présente | 0,04 | 0,06 | 0,26 |
| intervalles à la fondamentale présents | distribution | d 1,07 | 2,47 |
| registre moyen d'un voicing, médiane (MIDI) | 54,2 | 58,5 | 0,70 |
| note la plus grave, médiane (MIDI) | 50,0 | 56,0 | 1,07 |
| note la plus aiguë, médiane (MIDI) | 64,0 | 63,0 | 0,15 |
| durée médiane (temps) | 0,50 | 0,24 | 1,88 |
| durée / écart à l'attaque suivante, médiane | 0,75 | 1,10 | 1,80 |
| part d'attaques détachées (< 0,5) | 0,19 | 0,20 | 0,05 |
| vélocité moyenne (MIDI) | 68,8 | 56,1 | 1,07 |
| vélocité, écart type (MIDI) | 15,3 | 14,3 | 0,40 |
| notes fantômes (< 60 % de la médiane) | 0,12 | 0,03 | 4,00 |

**batterie**

| métrique | généré | `gmd` | `groove2groove` | écart |
|---|---|---|---|---|
| coups par mesure : kick (coups) | 4,34 | 5,44 | 0,00 | 2,58 |
| coups par mesure : snare (coups) | 4,22 | 10,1 | 2,46 | 2,69 |
| coups par mesure : sidestick (coups) | 0,91 | 1,39 | 0,00 | 0,80 |
| coups par mesure : hat_closed (coups) | 4,27 | 1,43 | 7,56 | 1,74 |
| coups par mesure : hat_pedal (coups) | 1,68 | 3,58 | 0,00 | 2,71 |
| coups par mesure : hat_open (coups) | 0,00 | 0,13 | 0,00 | 0,23 |
| coups par mesure : ride (coups) | 3,53 | 4,51 | 0,00 | 2,46 |
| coups par mesure : ride_bell (coups) | 0,00 | 0,48 | 0,00 | 2,00 |
| coups par mesure : crash (coups) | 0,00 | 0,05 | 0,00 | 0,08 |
| coups par mesure : tom (coups) | 0,81 | 0,77 | 2,00 | 1,78 |
| probabilité par pas : kick | vecteur | d 0,07 | d 0,27 | 1,23 |
| probabilité par pas : snare | vecteur | d 0,36 | d 0,31 | 2,08 |
| probabilité par pas : hat_closed | vecteur | d 0,18 | d 0,38 | 1,45 |
| probabilité par pas : hat_pedal | vecteur | d 0,12 | d 0,11 | 1,03 |
| probabilité par pas : hat_open | vecteur | d 0,01 | d 0,00 | 0,13 |
| probabilité par pas : ride | vecteur | d 0,06 | d 0,22 | 1,57 |
| rôle qui porte la pulsation | distribution | d 0,32 | d 0,45 | 1,11 |
| figure de la pulsation | distribution | d 0,33 | d 1,00 | 1,61 |
| mesures couvertes par les motifs de grosse caisse de la banque | 0,98 | 0,77 | 1,00 | 2,42 |
| mesures couvertes par les motifs de caisse claire de la banque | 0,41 | 0,34 | 0,99 | 1,28 |
| mesures couvertes par les couples grosse caisse / caisse claire de la banque | 0,01 | 0,12 | 0,99 | 2,23 |
| répétition du couple grosse caisse / caisse claire (retards 1, 2, 4, 8) | vecteur | d 0,22 | d 0,38 | 1,50 |
| vélocité moyenne : kick (MIDI) | 86,7 | 37,4 | — | 2,74 |
| vélocité moyenne : snare (MIDI) | 56,6 | 43,3 | 67,8 | 0,86 |
| vélocité moyenne : hat_closed (MIDI) | 72,4 | 51,0 | 68,8 | 1,35 |
| vélocité moyenne : hat_pedal (MIDI) | 83,4 | 66,3 | — | 1,13 |
| vélocité moyenne : ride (MIDI) | 68,8 | 65,4 | — | 0,35 |
| vélocité moyenne : tom (MIDI) | 55,4 | 86,2 | 43,4 | 1,99 |

**mise en place, tempo, swing**

| métrique | généré | `gmd` | `groove2groove` | écart |
|---|---|---|---|---|
| tempo, médiane (BPM) | 103 | 95,0 | 95,0 | 0,30 |
| graines dans la plage p10–p90 de la référence | 0,75 | 0,80 | 0,80 | 1,70 |
| position de la croche retardée, médiane | 0,47 | 0,48 | 0,50 | 0,26 |
| pièces en grille ternaire | 0,00 | 0,00 | 0,00 | 0,00 |
| comping : écart à la grille, écart type (ms) | 2,43 | — | 22,5 | 2,19 |
| comping : écart à la grille, médiane (ms) | -14,8 | — | -5,26 | 2,96 |
| batterie : écart à la grille, écart type (ms) | 5,06 | 26,4 | — | 4,00 |
| batterie : écart à la grille, médiane (ms) | -16,1 | -15,9 | — | 0,03 |
| kick : écart médian à la grille (ms) | -17,2 | -11,8 | — | 1,34 |
| snare : écart médian à la grille (ms) | -16,8 | -15,8 | — | 0,16 |
| hat_closed : écart médian à la grille (ms) | -14,4 | -14,5 | — | 0,01 |
| comping − caisse claire, médiane (ms) | 2,34 | — | -5,26 | 2,65 |
| comping − caisse claire, écart type (ms) | 2,01 | — | 10,9 | 2,83 |

## `afrocuban` — profil `gmd_afrocuban`

Distance moyenne **1,52** (grille par défaut), 1,51 (grille utilisateur). Tempos générés 105–128 BPM, 6 graines sur 16 détectées ternaires. Percussion hors rôles GMD : 51 % des coups (hauteurs 82, 75, 64, 63, 62, 56, 61, 74). Accords du moteur non analysés : 0.

### Distance par couche et par source

| couche | `gmd` | `groove2groove` | `lmd` | couche | grille utilisateur |
|---|---|---|---|---|---|
| basse | — | 0,87 (19) | 2,05 (16) | **1,46** | 1,42 |
| comping | — | 1,16 (25) | 1,97 (21) | **1,56** | 1,57 |
| batterie | 1,14 (26) | 1,99 (26) | 1,77 (19) | **1,63** | 1,62 |
| mise en place, tempo, swing | 0,52 (8) | 2,08 (10) | 1,73 (8) | **1,44** | 1,44 |

Entre parenthèses : nombre de métriques comparées à cette source.

### Les plus grands écarts

1. **batterie — coups par mesure : ride_bell** (écart : 22,5 × l'écart typique entre deux styles) : généré 3,26 coups, cible 1,55 coups (gmd) ; valeur par source : gmd 1,55, groove2groove 0,42, lmd 0,00.
   Réglé par : `harmonium/profiles/gmd_afrocuban/percussion.toml` → `patterns` (36 entrées) ; `harmonium/profiles/gmd_afrocuban/percussion.toml` → `phrases` (72 entrées) ; `harmonium/profiles/gmd_afrocuban/percussion.toml` → `voices` (22 entrées (kick, hat_pedal, hat_closed, ride, ride_bell, snare…)) ; `harmonium/profiles/gmd_afrocuban/dynamics.toml` → `percussion_intensity` ([[0.0, -1.0], [0.5, 0.0], [1.0, 1.0]]) ; `harmonium/profiles/gmd_afrocuban/dynamics.toml` → `density_percussion` ([[0.0, 0.0], [1.0, 0.0]]) ; `harmonium/profiles/gmd_afrocuban/session.toml` → `variants[group=kit]` (4 entrées (standard, room, power, jazz)).
2. **comping — tierce et septième ensemble** (écart : 6,27 × l'écart typique entre deux styles) : généré 0,81, cible 0,47 (lmd) ; valeur par source : groove2groove 0,23, lmd 0,47.
   Réglé par : `harmonium/profiles/gmd_afrocuban/profile.toml` → `accompaniment.chords.voicing` ('drop2') ; `harmonium/profiles/gmd_afrocuban/profile.toml` → `accompaniment.chords.color` (table de 2 champs).
3. **mise en place, tempo, swing — comping : écart à la grille, médiane** (écart : 6,01 × l'écart typique entre deux styles) : généré -19,3 ms, cible 0,00 ms (groove2groove) ; valeur par source : groove2groove 0,00.
   Réglé par : `harmonium/profiles/gmd_afrocuban/profile.toml` → `performance.tracks.Chords.offsets` (16 valeurs) ; `harmonium/profiles/gmd_afrocuban/profile.toml` → `performance.tracks.Chords.jitter` (0.02).
4. **comping — tierce présente** (écart : 5,04 × l'écart typique entre deux styles) : généré 0,97, cible 0,61 (lmd) ; valeur par source : groove2groove 0,49, lmd 0,61.
   Réglé par : `harmonium/profiles/gmd_afrocuban/profile.toml` → `accompaniment.chords.voicing` ('drop2') ; `harmonium/profiles/gmd_afrocuban/profile.toml` → `accompaniment.chords.color` (table de 2 champs).
5. **comping — répétition rythme + classes de hauteur (retards 1, 2, 4, 8)** (écart : 3,95 × l'écart typique entre deux styles) : écart moyen 0,11 vs groove2groove ; plus grands écarts : retard 8 : généré 0,22 pour cible 0,00; retard 4 : généré 0,14 pour cible 0,00; retard 2 : généré 0,07 pour cible 0,01.
   Réglé par : `harmonium/profiles/gmd_afrocuban/profile.toml` → `accompaniment.chords.comping` (12 entrées) ; `harmonium/profiles/gmd_afrocuban/profile.toml` → `accompaniment.chords.patterns` (1 entrées) ; `harmonium/profiles/gmd_afrocuban/profile.toml` → `accompaniment.chords.phrases` (42 entrées) ; `harmonium/profiles/gmd_afrocuban/profile.toml` → `accompaniment.chords.default_pattern` (0) ; `harmonium/profiles/gmd_afrocuban/profile.toml` → `accompaniment.chords.voicing` ('drop2') ; `harmonium/profiles/gmd_afrocuban/profile.toml` → `accompaniment.chords.color` (table de 2 champs).

Grille utilisateur, plus grands écarts : batterie — coups par mesure : ride_bell (11,4) ; mise en place, tempo, swing — comping : écart à la grille, médiane (6,36) ; comping — tierce présente (4,73) ; comping — fondamentale présente (4,67) ; comping — répétition rythme + classes de hauteur (retards 1, 2, 4, 8) (3,96).

### Métriques : généré et références (grille par défaut)

Cellules : valeur de la source ; `d x` = distance de la distribution ou du vecteur au généré ; « écart » = moyenne des écarts normalisés sur les sources.


**basse**

| métrique | généré | `groove2groove` | `lmd` | écart |
|---|---|---|---|---|
| notes par mesure (moyenne) (notes) | 4,30 | 3,93 | 2,96 | 0,57 |
| probabilité d'attaque par pas | vecteur | d 0,16 | grille ≠ | 0,92 |
| mesures couvertes par les motifs x/. de la banque | 0,01 | 0,36 | 0,66 | 2,01 |
| répétition du rythme (retards 1, 2, 4, 8) | vecteur | d 0,08 | d 0,75 | 1,86 |
| répétition rythme + contour (retards 1, 2, 4, 8) | vecteur | d 0,02 | d 0,59 | 1,46 |
| degrés au premier temps | distribution | d 0,33 | d 1,00 | 2,80 |
| degrés aux autres temps | distribution | d 0,45 | d 0,36 | 1,42 |
| degrés hors temps | distribution | d 0,21 | d 0,67 | 2,13 |
| intervalle à la fondamentale | distribution | d 0,24 | d 0,53 | 1,79 |
| approche de l'accord suivant | distribution | d 0,50 | d 0,96 | 3,27 |
| arrivée sur un changement d'accord | distribution | d 0,58 | d 1,00 | 2,97 |
| intervalles mélodiques | distribution | d 0,27 | d 0,29 | 0,86 |
| registre, médiane (MIDI) | 41,0 | 37,0 | 39,0 | 0,80 |
| registre, étendue p5–p95 (demi-tons) | 10,0 | 18,0 | 7,00 | 1,40 |
| durée médiane (temps) | 0,50 | 0,67 | 0,91 | 1,13 |
| durée / temps jusqu'à l'attaque suivante, médiane | 0,91 | 0,85 | 0,63 | 1,71 |
| part de notes détachées (< 0,5) | 0,14 | 0,07 | 0,23 | 1,30 |
| vélocité moyenne (MIDI) | 87,8 | 84,0 | — | 0,37 |
| vélocité, écart type (MIDI) | 13,3 | 12,8 | — | 0,12 |

**comping**

| métrique | généré | `groove2groove` | `lmd` | écart |
|---|---|---|---|---|
| attaques par mesure (moyenne) (attaques) | 3,96 | 6,65 | 3,98 | 0,37 |
| probabilité d'attaque par pas | vecteur | d 0,17 | grille ≠ | 0,84 |
| mesures couvertes par les motifs x/. de la banque | 0,10 | 0,28 | 0,67 | 1,69 |
| part d'attaques hors temps | 0,49 | 0,65 | 0,50 | 0,87 |
| part d'anticipations (dernière croche) | 0,09 | 0,12 | 0,08 | 1,00 |
| répétition du rythme (retards 1, 2, 4, 8) | vecteur | d 0,14 | d 0,74 | 1,60 |
| répétition rythme + classes de hauteur (retards 1, 2, 4, 8) | vecteur | d 0,11 | d 0,60 | 2,60 |
| notes par attaque | distribution | d 0,81 | d 1,00 | 3,64 |
| étendue d'un voicing, médiane (demi-tons) | 15,0 | 12,0 | 5,00 | 2,25 |
| attaques multi-notes dans les empilements les plus vus de la banque | 0,02 | 0,42 | 1,00 | 2,80 |
| tierce présente | 0,97 | 0,49 | 0,61 | 4,00 |
| septième présente | 0,84 | 0,40 | 0,47 | 3,97 |
| fondamentale présente | 0,85 | 0,43 | 0,39 | 4,00 |
| tierce et septième ensemble | 0,81 | 0,23 | 0,47 | 4,00 |
| tension diatonique présente | 0,05 | 0,11 | 0,00 | 0,73 |
| intervalles à la fondamentale présents | distribution | d 0,98 | d 1,06 | 2,35 |
| registre moyen d'un voicing, médiane (MIDI) | 63,5 | 63,5 | 60,5 | 0,25 |
| note la plus grave, médiane (MIDI) | 57,0 | 57,0 | 58,0 | 0,09 |
| note la plus aiguë, médiane (MIDI) | 70,0 | 69,0 | 63,0 | 0,61 |
| durée médiane (temps) | 0,50 | 0,41 | 0,30 | 1,05 |
| durée / écart à l'attaque suivante, médiane | 0,50 | 0,90 | 0,41 | 1,26 |
| part d'attaques détachées (< 0,5) | 0,44 | 0,16 | 1,00 | 2,68 |
| vélocité moyenne (MIDI) | 66,6 | 64,8 | — | 0,15 |
| vélocité, écart type (MIDI) | 15,6 | 15,0 | — | 0,24 |
| notes fantômes (< 60 % de la médiane) | 0,04 | 0,02 | — | 1,32 |

**batterie**

| métrique | généré | `gmd` | `groove2groove` | `lmd` | écart |
|---|---|---|---|---|---|
| coups par mesure : kick (coups) | 1,75 | 3,92 | 0,91 | 1,55 | 1,13 |
| coups par mesure : snare (coups) | 1,58 | 4,32 | 0,86 | 2,00 | 1,02 |
| coups par mesure : sidestick (coups) | 1,66 | 1,11 | 0,70 | 0,00 | 1,21 |
| coups par mesure : hat_closed (coups) | 0,00 | 1,20 | 2,43 | 1,88 | 1,05 |
| coups par mesure : hat_pedal (coups) | 3,45 | 3,99 | 1,31 | 2,84 | 1,66 |
| coups par mesure : hat_open (coups) | 0,00 | 0,23 | 0,19 | 0,00 | 0,50 |
| coups par mesure : ride (coups) | 0,94 | 3,46 | 0,83 | 0,00 | 1,30 |
| coups par mesure : ride_bell (coups) | 3,26 | 1,55 | 0,42 | 0,00 | 4,00 |
| coups par mesure : crash (coups) | 0,00 | 0,12 | 0,02 | 0,09 | 0,26 |
| coups par mesure : tom (coups) | 0,02 | 1,77 | 0,78 | 0,00 | 2,08 |
| probabilité par pas : kick | vecteur | d 0,27 | d 0,13 | grille ≠ | 1,44 |
| probabilité par pas : snare | vecteur | d 0,20 | d 0,13 | grille ≠ | 1,03 |
| probabilité par pas : hat_closed | vecteur | d 0,11 | d 0,15 | grille ≠ | 0,66 |
| probabilité par pas : hat_pedal | vecteur | d 0,16 | d 0,16 | grille ≠ | 1,44 |
| probabilité par pas : hat_open | vecteur | d 0,02 | d 0,01 | grille ≠ | 0,48 |
| probabilité par pas : ride | vecteur | d 0,15 | d 0,06 | grille ≠ | 1,20 |
| rôle qui porte la pulsation | distribution | d 0,58 | d 0,74 | d 1,00 | 2,22 |
| figure de la pulsation | distribution | d 0,48 | d 0,57 | d 0,96 | 1,63 |
| mesures couvertes par les motifs de grosse caisse de la banque | 0,41 | 0,52 | 0,89 | 0,85 | 1,91 |
| mesures couvertes par les motifs de caisse claire de la banque | 0,04 | 0,16 | 0,82 | 0,72 | 2,15 |
| mesures couvertes par les couples grosse caisse / caisse claire de la banque | 0,01 | 0,03 | 0,63 | 0,64 | 1,69 |
| répétition du couple grosse caisse / caisse claire (retards 1, 2, 4, 8) | vecteur | d 0,09 | d 0,52 | d 0,46 | 1,79 |
| vélocité moyenne : kick (MIDI) | 54,0 | 42,9 | 74,3 | 51,0 | 0,64 |
| vélocité moyenne : snare (MIDI) | 45,0 | 58,6 | 75,8 | 54,2 | 1,25 |
| vélocité moyenne : hat_closed (MIDI) | — | 56,0 | 73,4 | 91,0 | — |
| vélocité moyenne : hat_pedal (MIDI) | 39,3 | 65,7 | 84,7 | 71,0 | 2,28 |
| vélocité moyenne : hat_open (MIDI) | — | 67,1 | 79,4 | — | — |
| vélocité moyenne : ride (MIDI) | 44,5 | 60,3 | 79,0 | — | 2,58 |
| vélocité moyenne : crash (MIDI) | — | 94,9 | 82,7 | 84,0 | — |
| vélocité moyenne : tom (MIDI) | — | 90,7 | 69,9 | — | — |

**mise en place, tempo, swing**

| métrique | généré | `gmd` | `groove2groove` | `lmd` | écart |
|---|---|---|---|---|---|
| tempo, médiane (BPM) | 110 | 110 | 125 | 173 | 0,98 |
| graines dans la plage p10–p90 de la référence | 0,75 | 0,80 | 0,80 | 0,80 | 1,87 |
| position de la croche retardée, médiane | 0,71 | 0,64 | 0,50 | 0,67 | 1,37 |
| pièces en grille ternaire | 0,38 | 0,29 | 0,00 | 1,00 | 1,02 |
| comping : écart à la grille, écart type (ms) | 32,2 | — | 15,0 | — | 1,88 |
| comping : écart à la grille, médiane (ms) | -19,3 | — | 0,00 | — | 4,00 |
| batterie : écart à la grille, écart type (ms) | 28,2 | 25,4 | — | — | 0,61 |
| batterie : écart à la grille, médiane (ms) | -19,5 | -19,3 | — | — | 0,04 |
| kick : écart médian à la grille (ms) | -23,9 | -15,0 | — | — | 2,21 |
| snare : écart médian à la grille (ms) | -22,7 | -18,1 | — | — | 0,72 |
| hat_closed : écart médian à la grille (ms) | — | -19,2 | — | — | — |
| basse − grosse caisse, médiane (ms) | 0,00 | — | 0,00 | -2,17 | 0,78 |
| basse − grosse caisse, écart type (ms) | 1,55 | — | 8,67 | 1,13 | 2,13 |
| comping − caisse claire, médiane (ms) | -2,27 | — | 0,00 | -7,23 | 1,26 |
| comping − caisse claire, écart type (ms) | 3,49 | — | 14,9 | 8,21 | 2,57 |

## `jazz_waltz` — profil `gmd_jazz_waltz`

Distance moyenne **1,43** (grille par défaut), 1,39 (grille utilisateur). Tempos générés 118–194 BPM, 13 graines sur 16 détectées ternaires. Percussion hors rôles GMD : 0 % des coups. Accords du moteur non analysés : 0.

### Distance par couche et par source

| couche | `lmd` | `wjazzd` | couche | grille utilisateur |
|---|---|---|---|---|
| basse | 0,88 (18) | 0,85 (9) | **0,87** | 0,87 |
| comping | 1,80 (24) | — | **1,80** | 1,68 |
| batterie | 2,23 (20) | — | **2,23** | 2,20 |
| mise en place, tempo, swing | 1,05 (4) | 0,59 (3) | **0,82** | 0,82 |

Entre parenthèses : nombre de métriques comparées à cette source.

### Les plus grands écarts

1. **comping — tierce et septième ensemble** (écart : 8,40 × l'écart typique entre deux styles) : généré 0,76, cible 0,14 (lmd) ; valeur par source : lmd 0,14.
   Réglé par : `harmonium/profiles/gmd_jazz_waltz/profile.toml` → `accompaniment.chords.voicing` ('rootless') ; `harmonium/profiles/gmd_jazz_waltz/profile.toml` → `accompaniment.chords.color` (table de 5 champs).
2. **comping — tierce présente** (écart : 7,27 × l'écart typique entre deux styles) : généré 0,95, cible 0,35 (lmd) ; valeur par source : lmd 0,35.
   Réglé par : `harmonium/profiles/gmd_jazz_waltz/profile.toml` → `accompaniment.chords.voicing` ('rootless') ; `harmonium/profiles/gmd_jazz_waltz/profile.toml` → `accompaniment.chords.color` (table de 5 champs).
3. **batterie — vélocité moyenne : ride** (écart : 5,55 × l'écart typique entre deux styles) : généré 48,8 MIDI, cible 103 MIDI (lmd) ; valeur par source : lmd 103.
   Réglé par : `harmonium/profiles/gmd_jazz_waltz/percussion.toml` → `voices` (7 entrées (kick, pedal, ride, snare, swirl, tap…)) ; `harmonium/profiles/gmd_jazz_waltz/dynamics.toml` → `percussion_velocity` ([[0.0, 0.8], [0.5, 1.0], [1.0, 1.2]]).
4. **comping — part d'anticipations (dernière croche)** (écart : 4,43 × l'écart typique entre deux styles) : généré 0,20, cible 0,11 (lmd) ; valeur par source : lmd 0,11.
   Réglé par : `harmonium/profiles/gmd_jazz_waltz/profile.toml` → `accompaniment.chords.comping` (10 entrées) ; `harmonium/profiles/gmd_jazz_waltz/profile.toml` → `accompaniment.chords.patterns` (1 entrées) ; `harmonium/profiles/gmd_jazz_waltz/profile.toml` → `accompaniment.chords.phrases` (12 entrées) ; `harmonium/profiles/gmd_jazz_waltz/profile.toml` → `accompaniment.chords.default_pattern` (0).
5. **batterie — vélocité moyenne : kick** (écart : 4,14 × l'écart typique entre deux styles) : généré 29,5 MIDI, cible 104 MIDI (lmd) ; valeur par source : lmd 104.
   Réglé par : `harmonium/profiles/gmd_jazz_waltz/percussion.toml` → `voices` (7 entrées (kick, pedal, ride, snare, swirl, tap…)) ; `harmonium/profiles/gmd_jazz_waltz/dynamics.toml` → `percussion_velocity` ([[0.0, 0.8], [0.5, 1.0], [1.0, 1.2]]).

Grille utilisateur, plus grands écarts : comping — tierce présente (7,09) ; comping — tierce et septième ensemble (6,41) ; batterie — vélocité moyenne : ride (5,53) ; batterie — vélocité moyenne : snare (3,96) ; comping — vélocité moyenne (3,78).

### Métriques : généré et références (grille par défaut)

Cellules : valeur de la source ; `d x` = distance de la distribution ou du vecteur au généré ; « écart » = moyenne des écarts normalisés sur les sources.


**basse**

| métrique | généré | `lmd` | `wjazzd` | écart |
|---|---|---|---|---|
| notes par mesure (moyenne) (notes) | 1,96 | 2,02 | — | 0,04 |
| probabilité d'attaque par pas | vecteur | grille ≠ | — | — |
| mesures couvertes par les motifs x/. de la banque | 0,63 | 0,86 | — | 0,95 |
| répétition du rythme (retards 1, 2, 4, 8) | vecteur | d 0,03 | — | 0,15 |
| répétition rythme + contour (retards 1, 2, 4, 8) | vecteur | d 0,21 | d 0,07 | 0,65 |
| degrés au premier temps | distribution | d 0,41 | d 0,20 | 1,50 |
| degrés aux autres temps | distribution | d 0,23 | d 0,27 | 0,88 |
| degrés hors temps | distribution | d 0,29 | — | 1,40 |
| intervalle à la fondamentale | distribution | d 0,36 | d 0,15 | 1,19 |
| approche de l'accord suivant | distribution | d 0,32 | d 0,34 | 1,70 |
| arrivée sur un changement d'accord | distribution | d 0,42 | d 0,21 | 1,18 |
| intervalles mélodiques | distribution | d 0,19 | d 0,40 | 0,91 |
| registre, médiane (MIDI) | 40,0 | 41,0 | 40,0 | 0,13 |
| registre, étendue p5–p95 (demi-tons) | 11,0 | 19,0 | 20,0 | 2,17 |
| durée médiane (temps) | 1,00 | 1,00 | — | 0,00 |
| durée / temps jusqu'à l'attaque suivante, médiane | 1,00 | 0,97 | — | 0,30 |
| part de notes détachées (< 0,5) | 0,01 | 0,05 | — | 0,65 |
| vélocité moyenne (MIDI) | 76,6 | 102 | — | 2,50 |
| vélocité, écart type (MIDI) | 14,8 | 13,7 | — | 0,27 |

**comping**

| métrique | généré | `lmd` | écart |
|---|---|---|---|
| attaques par mesure (moyenne) (attaques) | 1,82 | 3,92 | 0,57 |
| probabilité d'attaque par pas | vecteur | grille ≠ | — |
| mesures couvertes par les motifs x/. de la banque | 0,01 | 0,54 | 2,12 |
| part d'attaques hors temps | 0,24 | 0,46 | 2,31 |
| part d'anticipations (dernière croche) | 0,20 | 0,11 | 4,00 |
| répétition du rythme (retards 1, 2, 4, 8) | vecteur | d 0,12 | 0,43 |
| répétition rythme + classes de hauteur (retards 1, 2, 4, 8) | vecteur | d 0,09 | 0,98 |
| notes par attaque | distribution | d 0,70 | 2,85 |
| étendue d'un voicing, médiane (demi-tons) | 12,0 | 3,00 | 3,12 |
| attaques multi-notes dans les empilements les plus vus de la banque | 0,09 | 0,73 | 2,58 |
| tierce présente | 0,95 | 0,35 | 4,00 |
| septième présente | 0,77 | 0,33 | 4,00 |
| fondamentale présente | 0,43 | 0,40 | 0,29 |
| tierce et septième ensemble | 0,76 | 0,14 | 4,00 |
| tension diatonique présente | 0,50 | 0,25 | 3,34 |
| intervalles à la fondamentale présents | distribution | d 0,86 | 1,98 |
| registre moyen d'un voicing, médiane (MIDI) | 61,2 | 69,0 | 1,27 |
| note la plus grave, médiane (MIDI) | 54,0 | 67,0 | 2,31 |
| note la plus aiguë, médiane (MIDI) | 67,0 | 70,0 | 0,46 |
| durée médiane (temps) | 0,87 | 0,67 | 1,44 |
| durée / écart à l'attaque suivante, médiane | 0,50 | 1,00 | 2,57 |
| part d'attaques détachées (< 0,5) | 0,34 | 0,11 | 1,45 |
| vélocité moyenne (MIDI) | 56,0 | 102 | 3,86 |
| vélocité, écart type (MIDI) | 16,4 | 13,2 | 1,32 |
| notes fantômes (< 60 % de la médiane) | 0,00 | 0,00 | 0,17 |

**batterie**

| métrique | généré | `lmd` | écart |
|---|---|---|---|
| coups par mesure : kick (coups) | 0,38 | 1,75 | 1,45 |
| coups par mesure : snare (coups) | 3,06 | 0,90 | 1,70 |
| coups par mesure : sidestick (coups) | 0,00 | 0,79 | 0,91 |
| coups par mesure : hat_closed (coups) | 0,00 | 1,21 | 0,69 |
| coups par mesure : hat_pedal (coups) | 1,57 | 0,72 | 1,29 |
| coups par mesure : hat_open (coups) | 0,00 | 0,01 | 0,04 |
| coups par mesure : ride (coups) | 1,14 | 2,43 | 1,41 |
| coups par mesure : ride_bell (coups) | 0,00 | 0,08 | 0,69 |
| coups par mesure : crash (coups) | 0,00 | 0,21 | 0,70 |
| coups par mesure : tom (coups) | 0,01 | 0,02 | 0,03 |
| probabilité par pas : kick | vecteur | grille ≠ | — |
| probabilité par pas : snare | vecteur | grille ≠ | — |
| probabilité par pas : hat_closed | vecteur | grille ≠ | — |
| probabilité par pas : hat_pedal | vecteur | grille ≠ | — |
| probabilité par pas : hat_open | vecteur | grille ≠ | — |
| probabilité par pas : ride | vecteur | grille ≠ | — |
| rôle qui porte la pulsation | distribution | d 0,29 | 0,83 |
| figure de la pulsation | distribution | d 0,65 | 1,58 |
| mesures couvertes par les motifs de grosse caisse de la banque | 0,68 | 0,84 | 0,66 |
| mesures couvertes par les motifs de caisse claire de la banque | 0,16 | 0,82 | 2,66 |
| mesures couvertes par les couples grosse caisse / caisse claire de la banque | 0,00 | 0,69 | 2,77 |
| répétition du couple grosse caisse / caisse claire (retards 1, 2, 4, 8) | vecteur | d 0,48 | 2,40 |
| vélocité moyenne : kick (MIDI) | 29,5 | 104 | 4,00 |
| vélocité moyenne : snare (MIDI) | 41,9 | 96,5 | 3,83 |
| vélocité moyenne : hat_closed (MIDI) | — | 85,2 | — |
| vélocité moyenne : hat_pedal (MIDI) | 54,2 | 114 | 3,94 |
| vélocité moyenne : ride (MIDI) | 48,8 | 103 | 4,00 |
| vélocité moyenne : crash (MIDI) | — | 104 | — |

**mise en place, tempo, swing**

| métrique | généré | `lmd` | `wjazzd` | écart |
|---|---|---|---|---|
| tempo, médiane (BPM) | 157 | 105 | 178 | 1,39 |
| graines dans la plage p10–p90 de la référence | 0,62 | 0,80 | 0,80 | 0,45 |
| position de la croche retardée, médiane | 0,69 | 0,67 | — | 0,26 |
| pièces en grille ternaire | 0,81 | 0,36 | 0,57 | 0,97 |

## `ballad` — profil `wjazzd_ballad`

Distance moyenne **1,38** (grille par défaut), 1,37 (grille utilisateur). Tempos générés 48–77 BPM, 5 graines sur 16 détectées ternaires. Percussion hors rôles GMD : 0 % des coups. Accords du moteur non analysés : 0.

### Distance par couche et par source

| couche | `lmd` | `wjazzd` | couche | grille utilisateur |
|---|---|---|---|---|
| basse | 1,30 (18) | 0,69 (9) | **0,99** | 0,98 |
| comping | 1,51 (25) | — | **1,51** | 1,44 |
| batterie | 1,93 (27) | — | **1,93** | 1,79 |
| mise en place, tempo, swing | 0,83 (4) | 1,34 (3) | **1,08** | 1,28 |

Entre parenthèses : nombre de métriques comparées à cette source.

### Les plus grands écarts

1. **comping — tierce et septième ensemble** (écart : 7,96 × l'écart typique entre deux styles) : généré 0,80, cible 0,22 (lmd) ; valeur par source : lmd 0,22.
   Réglé par : `harmonium/profiles/wjazzd_ballad/profile.toml` → `accompaniment.chords.voicing` ('drop2') ; `harmonium/profiles/wjazzd_ballad/profile.toml` → `accompaniment.chords.color` (table de 5 champs).
2. **basse — durée médiane** (écart : 5,67 × l'écart typique entre deux styles) : généré 2,00 temps, cible 0,55 temps (lmd) ; valeur par source : lmd 0,55.
   Réglé par : `harmonium/profiles/wjazzd_ballad/profile.toml` → `accompaniment.bass.walking` (table de 10 champs).
3. **comping — tierce présente** (écart : 5,48 × l'écart typique entre deux styles) : généré 0,93, cible 0,48 (lmd) ; valeur par source : lmd 0,48.
   Réglé par : `harmonium/profiles/wjazzd_ballad/profile.toml` → `accompaniment.chords.voicing` ('drop2') ; `harmonium/profiles/wjazzd_ballad/profile.toml` → `accompaniment.chords.color` (table de 5 champs).
4. **batterie — vélocité moyenne : tom** (écart : 4,44 × l'écart typique entre deux styles) : généré 44,3 MIDI, cible 92,1 MIDI (lmd) ; valeur par source : lmd 92,1.
   Réglé par : `harmonium/profiles/wjazzd_ballad/percussion.toml` → `voices` (7 entrées (kick, pedal, ride, snare, swirl, tap…)) ; `harmonium/profiles/wjazzd_ballad/dynamics.toml` → `percussion_velocity` ([[0.0, 0.7], [0.5, 1.0], [1.0, 1.2]]).
5. **batterie — coups par mesure : crash** (écart : 3,99 × l'écart typique entre deux styles) : généré 0,00 coups, cible 1,19 coups (lmd) ; valeur par source : lmd 1,19.
   Réglé par : `harmonium/profiles/wjazzd_ballad/percussion.toml` → `patterns` (21 entrées) ; `harmonium/profiles/wjazzd_ballad/percussion.toml` → `phrases` (141 entrées) ; `harmonium/profiles/wjazzd_ballad/percussion.toml` → `voices` (7 entrées (kick, pedal, ride, snare, swirl, tap…)) ; `harmonium/profiles/wjazzd_ballad/dynamics.toml` → `percussion_intensity` ([[0.0, -1.0], [0.5, 0.0], [1.0, 1.0]]) ; `harmonium/profiles/wjazzd_ballad/dynamics.toml` → `density_percussion` ([[0.0, 0.0], [1.0, 0.0]]) ; `harmonium/profiles/wjazzd_ballad/session.toml` → `variants[group=kit]` (2 entrées (balais, baguettes_douces)).

Grille utilisateur, plus grands écarts : comping — tierce et septième ensemble (5,71) ; basse — durée médiane (5,67) ; comping — tierce présente (5,18) ; batterie — coups par mesure : crash (3,99) ; comping — durée médiane (3,61).

### Métriques : généré et références (grille par défaut)

Cellules : valeur de la source ; `d x` = distance de la distribution ou du vecteur au généré ; « écart » = moyenne des écarts normalisés sur les sources.


**basse**

| métrique | généré | `lmd` | `wjazzd` | écart |
|---|---|---|---|---|
| notes par mesure (moyenne) (notes) | 2,36 | 3,94 | — | 1,05 |
| probabilité d'attaque par pas | vecteur | d 0,19 | — | 1,09 |
| mesures couvertes par les motifs x/. de la banque | 0,32 | 0,44 | — | 0,50 |
| répétition du rythme (retards 1, 2, 4, 8) | vecteur | d 0,66 | — | 2,98 |
| répétition rythme + contour (retards 1, 2, 4, 8) | vecteur | d 0,03 | d 0,12 | 0,34 |
| degrés au premier temps | distribution | d 0,19 | d 0,18 | 0,89 |
| degrés aux autres temps | distribution | d 0,28 | d 0,31 | 1,03 |
| degrés hors temps | distribution | grille ≠ | — | — |
| intervalle à la fondamentale | distribution | d 0,20 | d 0,19 | 0,93 |
| approche de l'accord suivant | distribution | d 0,23 | d 0,33 | 1,43 |
| arrivée sur un changement d'accord | distribution | d 0,21 | d 0,15 | 0,68 |
| intervalles mélodiques | distribution | d 0,19 | d 0,28 | 0,73 |
| registre, médiane (MIDI) | 39,0 | 38,0 | 40,0 | 0,27 |
| registre, étendue p5–p95 (demi-tons) | 11,0 | 17,0 | 14,0 | 1,15 |
| durée médiane (temps) | 2,00 | 0,55 | — | 4,00 |
| durée / temps jusqu'à l'attaque suivante, médiane | 1,00 | 0,94 | — | 0,60 |
| part de notes détachées (< 0,5) | 0,00 | 0,06 | — | 0,96 |
| vélocité moyenne (MIDI) | 70,1 | 94,6 | — | 2,38 |
| vélocité, écart type (MIDI) | 14,8 | 18,7 | — | 1,01 |

**comping**

| métrique | généré | `lmd` | écart |
|---|---|---|---|
| attaques par mesure (moyenne) (attaques) | 2,70 | 6,88 | 1,15 |
| probabilité d'attaque par pas | vecteur | d 0,31 | 1,53 |
| mesures couvertes par les motifs x/. de la banque | 0,24 | 0,40 | 0,60 |
| part d'attaques hors temps | 0,34 | 0,59 | 2,62 |
| part d'anticipations (dernière croche) | 0,15 | 0,11 | 1,76 |
| répétition du rythme (retards 1, 2, 4, 8) | vecteur | d 0,08 | 0,28 |
| répétition rythme + classes de hauteur (retards 1, 2, 4, 8) | vecteur | d 0,02 | 0,22 |
| notes par attaque | distribution | d 0,86 | 3,48 |
| étendue d'un voicing, médiane (demi-tons) | 15,0 | 1,00 | 4,00 |
| attaques multi-notes dans les empilements les plus vus de la banque | 0,05 | 0,42 | 1,49 |
| tierce présente | 0,93 | 0,48 | 4,00 |
| septième présente | 0,81 | 0,33 | 4,00 |
| fondamentale présente | 0,77 | 0,43 | 3,36 |
| tierce et septième ensemble | 0,80 | 0,22 | 4,00 |
| tension diatonique présente | 0,57 | 0,23 | 4,00 |
| intervalles à la fondamentale présents | distribution | d 0,94 | 2,17 |
| registre moyen d'un voicing, médiane (MIDI) | 61,8 | 59,0 | 0,45 |
| note la plus grave, médiane (MIDI) | 53,0 | 55,0 | 0,36 |
| note la plus aiguë, médiane (MIDI) | 70,0 | 64,0 | 0,91 |
| durée médiane (temps) | 1,00 | 0,50 | 3,61 |
| durée / écart à l'attaque suivante, médiane | 0,98 | 1,00 | 0,10 |
| part d'attaques détachées (< 0,5) | 0,08 | 0,11 | 0,20 |
| vélocité moyenne (MIDI) | 54,7 | 79,5 | 2,09 |
| vélocité, écart type (MIDI) | 14,1 | 17,4 | 1,42 |
| notes fantômes (< 60 % de la médiane) | 0,00 | 0,04 | 2,43 |

**batterie**

| métrique | généré | `lmd` | écart |
|---|---|---|---|
| coups par mesure : kick (coups) | 0,13 | 1,39 | 1,33 |
| coups par mesure : snare (coups) | 3,95 | 1,33 | 2,07 |
| coups par mesure : sidestick (coups) | 0,00 | 0,22 | 0,25 |
| coups par mesure : hat_closed (coups) | 0,00 | 3,92 | 2,23 |
| coups par mesure : hat_pedal (coups) | 1,74 | 0,46 | 1,94 |
| coups par mesure : hat_open (coups) | 0,00 | 0,27 | 0,97 |
| coups par mesure : ride (coups) | 0,53 | 3,23 | 2,94 |
| coups par mesure : ride_bell (coups) | 0,00 | 0,02 | 0,17 |
| coups par mesure : crash (coups) | 0,00 | 1,19 | 3,99 |
| coups par mesure : tom (coups) | 0,06 | 0,39 | 0,95 |
| probabilité par pas : kick | vecteur | d 0,14 | 1,02 |
| probabilité par pas : snare | vecteur | d 0,25 | 1,58 |
| probabilité par pas : hat_closed | vecteur | d 0,31 | 1,58 |
| probabilité par pas : hat_pedal | vecteur | d 0,15 | 1,41 |
| probabilité par pas : hat_open | vecteur | d 0,01 | 0,31 |
| probabilité par pas : ride | vecteur | d 0,19 | 2,10 |
| rôle qui porte la pulsation | distribution | d 0,44 | 1,27 |
| figure de la pulsation | distribution | d 0,38 | 0,93 |
| mesures couvertes par les motifs de grosse caisse de la banque | 0,94 | 0,65 | 1,15 |
| mesures couvertes par les motifs de caisse claire de la banque | 0,12 | 0,80 | 2,71 |
| mesures couvertes par les couples grosse caisse / caisse claire de la banque | 0,12 | 0,45 | 1,29 |
| répétition du couple grosse caisse / caisse claire (retards 1, 2, 4, 8) | vecteur | d 0,48 | 2,43 |
| vélocité moyenne : kick (MIDI) | 30,4 | 100 | 3,87 |
| vélocité moyenne : snare (MIDI) | 46,2 | 86,9 | 2,85 |
| vélocité moyenne : hat_closed (MIDI) | — | 87,4 | — |
| vélocité moyenne : hat_pedal (MIDI) | 53,1 | 50,6 | 0,17 |
| vélocité moyenne : hat_open (MIDI) | — | 68,1 | — |
| vélocité moyenne : ride (MIDI) | 69,8 | 70,5 | 0,07 |
| vélocité moyenne : crash (MIDI) | — | 61,3 | — |
| vélocité moyenne : tom (MIDI) | 44,3 | 92,1 | 4,00 |

**mise en place, tempo, swing**

| métrique | généré | `lmd` | `wjazzd` | écart |
|---|---|---|---|---|
| tempo, médiane (BPM) | 58,5 | 68,0 | 60,2 | 0,21 |
| graines dans la plage p10–p90 de la référence | 0,25 | 0,80 | 0,80 | 1,82 |
| position de la croche retardée, médiane | 0,70 | 0,67 | — | 0,39 |
| pièces en grille ternaire | 0,31 | 0,44 | 1,00 | 1,15 |

## `samba` — profil `gmd_latin_brazilian_samba`

Distance moyenne **1,35** (grille par défaut), 1,37 (grille utilisateur). Tempos générés 89–116 BPM, 0 graines sur 16 détectées ternaires. Percussion hors rôles GMD : 62 % des coups (hauteurs 82, 76, 67, 68, 54). Accords du moteur non analysés : 0.

### Distance par couche et par source

| couche | `gmd` | `groove2groove` | `rwc` | couche | grille utilisateur |
|---|---|---|---|---|---|
| basse | — | 0,94 (19) | 1,50 (19) | **1,22** | 1,32 |
| comping | — | 0,81 (25) | 2,26 (25) | **1,54** | 1,48 |
| batterie | 1,30 (24) | 1,09 (24) | 0,87 (24) | **1,08** | 1,13 |
| mise en place, tempo, swing | 1,21 (8) | 1,73 (10) | 1,71 (8) | **1,55** | 1,55 |

Entre parenthèses : nombre de métriques comparées à cette source.

### Les plus grands écarts

1. **comping — tierce et septième ensemble** (écart : 7,62 × l'écart typique entre deux styles) : généré 0,76, cible 0,33 (groove2groove) ; valeur par source : groove2groove 0,33, rwc 0,06.
   Réglé par : `harmonium/profiles/gmd_latin_brazilian_samba/profile.toml` → `accompaniment.chords.voicing` ('guide_tones') ; `harmonium/profiles/gmd_latin_brazilian_samba/profile.toml` → `accompaniment.chords.spread.up_note_count` (2) ; `harmonium/profiles/gmd_latin_brazilian_samba/profile.toml` → `accompaniment.chords.spread.max_spread_ratio` (0.4).
2. **mise en place, tempo, swing — batterie : écart à la grille, écart type** (écart : 6,38 × l'écart typique entre deux styles) : généré 2,60 ms, cible 31,5 ms (gmd) ; valeur par source : gmd 31,5.
   Réglé par : `harmonium/profiles/gmd_latin_brazilian_samba/profile.toml` → `performance.tracks.PercussionHigh.voices` (2 entrées) ; `harmonium/profiles/gmd_latin_brazilian_samba/profile.toml` → `performance.tracks.PercussionLow.voices` (2 entrées).
3. **comping — tierce présente** (écart : 5,47 × l'écart typique entre deux styles) : généré 0,90, cible 0,54 (groove2groove) ; valeur par source : groove2groove 0,54, rwc 0,36.
   Réglé par : `harmonium/profiles/gmd_latin_brazilian_samba/profile.toml` → `accompaniment.chords.voicing` ('guide_tones') ; `harmonium/profiles/gmd_latin_brazilian_samba/profile.toml` → `accompaniment.chords.spread.up_note_count` (2) ; `harmonium/profiles/gmd_latin_brazilian_samba/profile.toml` → `accompaniment.chords.spread.max_spread_ratio` (0.4).
4. **mise en place, tempo, swing — comping − caisse claire, écart type** (écart : 5,39 × l'écart typique entre deux styles) : généré 2,02 ms, cible 14,7 ms (groove2groove) ; valeur par source : groove2groove 14,7, rwc 23,1.
   Réglé par : `harmonium/profiles/gmd_latin_brazilian_samba/profile.toml` → `performance.tracks.Chords.offsets` (16 valeurs) ; `harmonium/profiles/gmd_latin_brazilian_samba/profile.toml` → `performance.tracks.Chords.jitter` (0.02) ; `harmonium/profiles/gmd_latin_brazilian_samba/profile.toml` → `performance.tracks.PercussionHigh.voices` (2 entrées).
5. **mise en place, tempo, swing — kick : écart médian à la grille** (écart : 3,86 × l'écart typique entre deux styles) : généré -1,40 ms, cible -16,9 ms (gmd) ; valeur par source : gmd -16,9.
   Réglé par : `harmonium/profiles/gmd_latin_brazilian_samba/profile.toml` → `performance.tracks.PercussionLow.voices` (2 entrées).

Grille utilisateur, plus grands écarts : mise en place, tempo, swing — batterie : écart à la grille, écart type (6,37) ; comping — tierce et septième ensemble (6,17) ; mise en place, tempo, swing — comping − caisse claire, écart type (5,35) ; comping — tierce présente (5,22) ; mise en place, tempo, swing — kick : écart médian à la grille (3,86).

### Métriques : généré et références (grille par défaut)

Cellules : valeur de la source ; `d x` = distance de la distribution ou du vecteur au généré ; « écart » = moyenne des écarts normalisés sur les sources.


**basse**

| métrique | généré | `groove2groove` | `rwc` | écart |
|---|---|---|---|---|
| notes par mesure (moyenne) (notes) | 4,52 | 4,09 | 4,34 | 0,20 |
| probabilité d'attaque par pas | vecteur | d 0,15 | d 0,12 | 0,76 |
| mesures couvertes par les motifs x/. de la banque | 0,42 | 0,62 | 0,55 | 0,89 |
| répétition du rythme (retards 1, 2, 4, 8) | vecteur | d 0,11 | d 0,56 | 1,51 |
| répétition rythme + contour (retards 1, 2, 4, 8) | vecteur | d 0,05 | d 0,37 | 0,99 |
| degrés au premier temps | distribution | d 0,34 | d 0,44 | 1,92 |
| degrés aux autres temps | distribution | d 0,28 | d 0,37 | 1,15 |
| degrés hors temps | distribution | d 0,29 | d 0,33 | 1,50 |
| intervalle à la fondamentale | distribution | d 0,23 | d 0,32 | 1,30 |
| approche de l'accord suivant | distribution | d 0,41 | d 0,41 | 2,08 |
| arrivée sur un changement d'accord | distribution | d 0,42 | d 0,42 | 1,59 |
| intervalles mélodiques | distribution | d 0,28 | d 0,26 | 0,84 |
| registre, médiane (MIDI) | 40,0 | 36,0 | 37,0 | 0,93 |
| registre, étendue p5–p95 (demi-tons) | 12,0 | 16,0 | 14,0 | 0,76 |
| durée médiane (temps) | 0,75 | 0,64 | 0,74 | 0,23 |
| durée / temps jusqu'à l'attaque suivante, médiane | 0,99 | 0,85 | 0,98 | 0,75 |
| part de notes détachées (< 0,5) | 0,03 | 0,10 | 0,23 | 2,18 |
| vélocité moyenne (MIDI) | 86,3 | 80,1 | 108 | 1,34 |
| vélocité, écart type (MIDI) | 18,5 | 11,3 | 3,62 | 2,79 |

**comping**

| métrique | généré | `groove2groove` | `rwc` | écart |
|---|---|---|---|---|
| attaques par mesure (moyenne) (attaques) | 5,37 | 8,25 | 15,6 | 1,79 |
| probabilité d'attaque par pas | vecteur | d 0,25 | d 0,64 | 2,19 |
| mesures couvertes par les motifs x/. de la banque | 0,31 | 0,38 | 0,79 | 1,66 |
| part d'attaques hors temps | 0,57 | 0,73 | 0,75 | 1,79 |
| part d'anticipations (dernière croche) | 0,16 | 0,14 | 0,13 | 1,41 |
| répétition du rythme (retards 1, 2, 4, 8) | vecteur | d 0,04 | d 0,64 | 1,24 |
| répétition rythme + classes de hauteur (retards 1, 2, 4, 8) | vecteur | d 0,03 | d 0,04 | 0,39 |
| notes par attaque | distribution | d 0,67 | d 0,51 | 2,40 |
| étendue d'un voicing, médiane (demi-tons) | 6,00 | 6,00 | 20,0 | 2,00 |
| attaques multi-notes dans les empilements les plus vus de la banque | 0,57 | 0,48 | 0,77 | 0,83 |
| tierce présente | 0,90 | 0,54 | 0,36 | 4,00 |
| septième présente | 0,78 | 0,45 | 0,24 | 3,77 |
| fondamentale présente | 0,15 | 0,47 | 0,20 | 1,80 |
| tierce et septième ensemble | 0,76 | 0,33 | 0,06 | 4,00 |
| tension diatonique présente | 0,07 | 0,10 | 0,38 | 2,17 |
| intervalles à la fondamentale présents | distribution | d 0,76 | d 0,90 | 1,92 |
| registre moyen d'un voicing, médiane (MIDI) | 60,5 | 60,5 | 72,0 | 0,94 |
| note la plus grave, médiane (MIDI) | 57,0 | 56,0 | 61,0 | 0,44 |
| note la plus aiguë, médiane (MIDI) | 64,0 | 64,0 | 82,0 | 1,37 |
| durée médiane (temps) | 0,50 | 0,40 | 0,02 | 2,09 |
| durée / écart à l'attaque suivante, médiane | 0,99 | 1,00 | 0,27 | 1,88 |
| part d'attaques détachées (< 0,5) | 0,13 | 0,14 | 0,66 | 1,77 |
| vélocité moyenne (MIDI) | 67,3 | 54,8 | 71,6 | 0,71 |
| vélocité, écart type (MIDI) | 16,6 | 13,7 | 21,9 | 1,71 |
| notes fantômes (< 60 % de la médiane) | 0,05 | 0,04 | 0,08 | 1,37 |

**batterie**

| métrique | généré | `gmd` | `groove2groove` | `rwc` | écart |
|---|---|---|---|---|---|
| coups par mesure : kick (coups) | 4,81 | 7,37 | 2,02 | 4,23 | 2,09 |
| coups par mesure : snare (coups) | 2,57 | 12,4 | 1,65 | 3,57 | 1,84 |
| coups par mesure : sidestick (coups) | 0,00 | 1,77 | 0,62 | 0,26 | 1,02 |
| coups par mesure : hat_closed (coups) | 0,00 | 0,35 | 3,30 | 6,44 | 1,91 |
| coups par mesure : hat_pedal (coups) | 2,00 | 3,80 | 1,79 | 1,46 | 1,29 |
| coups par mesure : hat_open (coups) | 0,00 | 0,19 | 0,30 | 0,21 | 0,84 |
| coups par mesure : ride (coups) | 0,00 | 2,11 | 0,75 | 0,77 | 1,32 |
| coups par mesure : ride_bell (coups) | 0,00 | 0,27 | 0,23 | 0,00 | 1,44 |
| coups par mesure : crash (coups) | 0,00 | 0,08 | 0,01 | 0,16 | 0,28 |
| coups par mesure : tom (coups) | 1,85 | 2,10 | 0,83 | 0,38 | 2,56 |
| probabilité par pas : kick | vecteur | d 0,16 | d 0,24 | d 0,07 | 1,13 |
| probabilité par pas : snare | vecteur | d 0,61 | d 0,10 | d 0,13 | 1,76 |
| probabilité par pas : hat_closed | vecteur | d 0,02 | d 0,21 | d 0,40 | 1,08 |
| probabilité par pas : hat_pedal | vecteur | d 0,11 | d 0,14 | d 0,03 | 0,88 |
| probabilité par pas : hat_open | vecteur | d 0,01 | d 0,02 | d 0,01 | 0,45 |
| probabilité par pas : ride | vecteur | d 0,13 | d 0,05 | d 0,05 | 0,84 |
| rôle qui porte la pulsation | distribution | grille ≠ | grille ≠ | grille ≠ | — |
| figure de la pulsation | distribution | grille ≠ | grille ≠ | grille ≠ | — |
| mesures couvertes par les motifs de grosse caisse de la banque | 0,38 | 0,84 | 0,98 | 0,31 | 1,68 |
| mesures couvertes par les motifs de caisse claire de la banque | 0,75 | 0,48 | 0,84 | 0,52 | 0,79 |
| mesures couvertes par les couples grosse caisse / caisse claire de la banque | 0,02 | 0,39 | 0,76 | 0,24 | 1,40 |
| répétition du couple grosse caisse / caisse claire (retards 1, 2, 4, 8) | vecteur | d 0,19 | d 0,26 | d 0,10 | 0,92 |
| vélocité moyenne : kick (MIDI) | 58,7 | 30,5 | 70,1 | 68,8 | 0,92 |
| vélocité moyenne : snare (MIDI) | 66,9 | 50,2 | 70,2 | 57,0 | 0,70 |
| vélocité moyenne : hat_closed (MIDI) | — | 48,2 | 64,2 | 77,9 | — |
| vélocité moyenne : hat_pedal (MIDI) | 59,7 | 64,3 | 63,3 | 94,2 | 0,94 |
| vélocité moyenne : hat_open (MIDI) | — | 49,9 | 69,8 | 99,5 | — |
| vélocité moyenne : ride (MIDI) | — | 69,4 | 74,7 | 79,0 | — |
| vélocité moyenne : crash (MIDI) | — | 84,0 | 84,1 | 89,7 | — |
| vélocité moyenne : tom (MIDI) | 72,3 | 86,1 | 60,6 | 71,0 | 0,83 |

**mise en place, tempo, swing**

| métrique | généré | `gmd` | `groove2groove` | `rwc` | écart |
|---|---|---|---|---|---|
| tempo, médiane (BPM) | 92,0 | 93,0 | 210 | 120 | 1,70 |
| graines dans la plage p10–p90 de la référence | 0,88 | 0,80 | 0,80 | 0,80 | 1,90 |
| position de la croche retardée, médiane | 0,49 | 0,49 | 0,50 | 0,71 | 0,99 |
| pièces en grille ternaire | 0,00 | 0,00 | 0,00 | 0,00 | 0,00 |
| comping : écart à la grille, écart type (ms) | 1,96 | — | 16,3 | — | 1,56 |
| comping : écart à la grille, médiane (ms) | -5,39 | — | 2,38 | — | 2,42 |
| batterie : écart à la grille, écart type (ms) | 2,60 | 31,5 | — | — | 4,00 |
| batterie : écart à la grille, médiane (ms) | -4,17 | -21,1 | — | — | 3,23 |
| kick : écart médian à la grille (ms) | -1,40 | -16,9 | — | — | 3,86 |
| snare : écart médian à la grille (ms) | -7,30 | -25,0 | — | — | 2,76 |
| hat_closed : écart médian à la grille (ms) | — | -22,6 | — | — | — |
| basse − grosse caisse, médiane (ms) | 0,00 | — | 0,00 | 0,00 | 0,00 |
| basse − grosse caisse, écart type (ms) | 1,81 | — | 2,76 | 3,03 | 0,68 |
| comping − caisse claire, médiane (ms) | 1,37 | — | 0,00 | -8,93 | 2,04 |
| comping − caisse claire, écart type (ms) | 2,02 | — | 14,7 | 23,1 | 4,00 |

## `reggae` — profil `gmd_reggae`

Distance moyenne **1,34** (grille par défaut), 1,35 (grille utilisateur). Tempos générés 83–121 BPM, 0 graines sur 16 détectées ternaires. Percussion hors rôles GMD : 0 % des coups. Accords du moteur non analysés : 0.

### Distance par couche et par source

| couche | `dubroom` | `gmd` | `groove2groove` | `lmd` | `rwc` | couche | grille utilisateur |
|---|---|---|---|---|---|---|---|
| basse | 1,42 (19) | — | 1,27 (19) | 2,03 (19) | 1,18 (19) | **1,48** | 1,47 |
| comping | 1,47 (25) | — | 1,40 (25) | 1,76 (25) | 1,65 (24) | **1,57** | 1,69 |
| batterie | 1,20 (28) | 1,29 (28) | 1,41 (28) | 1,51 (28) | 1,14 (28) | **1,31** | 1,24 |
| mise en place, tempo, swing | 1,20 (4) | 1,11 (9) | 1,68 (10) | 0,33 (4) | 0,64 (4) | **0,99** | 0,98 |

Entre parenthèses : nombre de métriques comparées à cette source.

### Les plus grands écarts

1. **comping — notes fantômes (< 60 % de la médiane)** (écart : 9,51 × l'écart typique entre deux styles) : généré 0,19, cible 0,16 (dubroom) ; valeur par source : dubroom 0,16, groove2groove 0,02, lmd 0,04, rwc 0,02.
   Réglé par : `harmonium/profiles/gmd_reggae/profile.toml` → `accompaniment.chords.comping` (8 entrées) ; `harmonium/profiles/gmd_reggae/profile.toml` → `accompaniment.chords.spread.velocity_jitter` (4).
2. **mise en place, tempo, swing — comping : écart à la grille, médiane** (écart : 6,56 × l'écart typique entre deux styles) : généré -21,1 ms, cible 0,00 ms (groove2groove) ; valeur par source : groove2groove 0,00.
   Réglé par : `harmonium/profiles/gmd_reggae/profile.toml` → `performance.tracks.Chords.offsets` (16 valeurs) ; `harmonium/profiles/gmd_reggae/profile.toml` → `performance.tracks.Chords.jitter` (0.02).
3. **comping — part d'anticipations (dernière croche)** (écart : 6,43 × l'écart typique entre deux styles) : généré 0,29, cible 0,24 (rwc) ; valeur par source : dubroom 0,13, groove2groove 0,12, lmd 0,14, rwc 0,24.
   Réglé par : `harmonium/profiles/gmd_reggae/profile.toml` → `accompaniment.chords.comping` (8 entrées) ; `harmonium/profiles/gmd_reggae/profile.toml` → `accompaniment.chords.patterns` (1 entrées) ; `harmonium/profiles/gmd_reggae/profile.toml` → `accompaniment.chords.phrases` (12 entrées) ; `harmonium/profiles/gmd_reggae/profile.toml` → `accompaniment.chords.default_pattern` (0).
4. **mise en place, tempo, swing — batterie : écart à la grille, écart type** (écart : 4,58 × l'écart typique entre deux styles) : généré 7,59 ms, cible 28,3 ms (gmd) ; valeur par source : gmd 28,3.
   Réglé par : `harmonium/profiles/gmd_reggae/profile.toml` → `performance.tracks.PercussionHigh.voices` (5 entrées) ; `harmonium/profiles/gmd_reggae/profile.toml` → `performance.tracks.PercussionLow.voices` (1 entrées).
5. **batterie — vélocité moyenne : hat_open** (écart : 3,55 × l'écart typique entre deux styles) : généré 122 MIDI, cible 113 MIDI (rwc) ; valeur par source : dubroom 67,3, gmd 64,0, groove2groove 79,9, lmd 94,7, rwc 113.
   Réglé par : `harmonium/profiles/gmd_reggae/percussion.toml` → `voices` (8 entrées (kick, hat, open, pedal, sidestick, snare…)) ; `harmonium/profiles/gmd_reggae/dynamics.toml` → `percussion_velocity` ([[0.0, 0.7], [0.5, 1.0], [1.0, 1.3]]).

Grille utilisateur, plus grands écarts : comping — notes fantômes (< 60 % de la médiane) (10,9) ; comping — part d'anticipations (dernière croche) (7,42) ; mise en place, tempo, swing — comping : écart à la grille, médiane (6,54) ; mise en place, tempo, swing — batterie : écart à la grille, écart type (4,62) ; comping — septième présente (3,84).

### Métriques : généré et références (grille par défaut)

Cellules : valeur de la source ; `d x` = distance de la distribution ou du vecteur au généré ; « écart » = moyenne des écarts normalisés sur les sources.


**basse**

| métrique | généré | `dubroom` | `groove2groove` | `lmd` | `rwc` | écart |
|---|---|---|---|---|---|---|
| notes par mesure (moyenne) (notes) | 3,76 | 4,86 | 5,13 | 7,92 | 4,41 | 1,21 |
| probabilité d'attaque par pas | vecteur | d 0,12 | d 0,21 | d 0,29 | d 0,25 | 1,24 |
| mesures couvertes par les motifs x/. de la banque | 0,21 | 0,41 | 0,26 | 0,51 | 0,05 | 0,78 |
| répétition du rythme (retards 1, 2, 4, 8) | vecteur | d 0,41 | d 0,06 | d 0,44 | d 0,35 | 1,40 |
| répétition rythme + contour (retards 1, 2, 4, 8) | vecteur | d 0,36 | d 0,11 | d 0,20 | d 0,19 | 1,00 |
| degrés au premier temps | distribution | d 0,52 | d 0,24 | d 0,24 | d 0,11 | 1,36 |
| degrés aux autres temps | distribution | d 0,29 | d 0,26 | d 0,28 | d 0,54 | 1,20 |
| degrés hors temps | distribution | d 0,54 | d 0,33 | d 0,32 | d 0,41 | 1,93 |
| intervalle à la fondamentale | distribution | d 0,37 | d 0,25 | d 0,28 | d 0,33 | 1,45 |
| approche de l'accord suivant | distribution | d 0,24 | d 0,24 | d 0,19 | d 0,20 | 1,11 |
| arrivée sur un changement d'accord | distribution | d 0,41 | d 0,24 | d 0,24 | d 0,33 | 1,16 |
| intervalles mélodiques | distribution | d 0,36 | d 0,30 | d 0,41 | d 0,55 | 1,24 |
| registre, médiane (MIDI) | 35,0 | 33,0 | 36,0 | 40,0 | 36,0 | 0,60 |
| registre, étendue p5–p95 (demi-tons) | 17,0 | 20,0 | 15,0 | 39,0 | 16,0 | 1,38 |
| durée médiane (temps) | 1,00 | 0,44 | 0,29 | 0,25 | 0,39 | 2,57 |
| durée / temps jusqu'à l'attaque suivante, médiane | 1,00 | 0,74 | 0,60 | 0,75 | 0,80 | 2,78 |
| part de notes détachées (< 0,5) | 0,02 | 0,10 | 0,38 | 0,24 | 0,16 | 2,76 |
| vélocité moyenne (MIDI) | 91,4 | 97,8 | 78,5 | 89,9 | 106 | 0,85 |
| vélocité, écart type (MIDI) | 11,2 | 22,1 | 14,8 | 26,9 | 6,58 | 2,21 |

**comping**

| métrique | généré | `dubroom` | `groove2groove` | `lmd` | `rwc` | écart |
|---|---|---|---|---|---|---|
| attaques par mesure (moyenne) (attaques) | 4,10 | 6,85 | 5,90 | 8,83 | 5,30 | 0,72 |
| probabilité d'attaque par pas | vecteur | d 0,24 | d 0,17 | d 0,33 | d 0,26 | 1,22 |
| mesures couvertes par les motifs x/. de la banque | 0,32 | 0,50 | 0,41 | 0,65 | — | 0,79 |
| part d'attaques hors temps | 0,98 | 0,66 | 0,70 | 0,67 | 0,58 | 3,45 |
| part d'anticipations (dernière croche) | 0,29 | 0,13 | 0,12 | 0,14 | 0,24 | 3,59 |
| répétition du rythme (retards 1, 2, 4, 8) | vecteur | d 0,15 | d 0,09 | d 0,24 | d 0,54 | 0,93 |
| répétition rythme + classes de hauteur (retards 1, 2, 4, 8) | vecteur | d 0,22 | d 0,06 | d 0,13 | d 0,30 | 2,01 |
| notes par attaque | distribution | d 0,13 | d 0,73 | d 0,74 | d 0,53 | 2,18 |
| étendue d'un voicing, médiane (demi-tons) | 8,00 | 7,00 | 8,00 | 9,00 | 5,00 | 0,43 |
| attaques multi-notes dans les empilements les plus vus de la banque | 0,81 | 0,95 | 0,49 | 0,37 | 1,00 | 0,82 |
| tierce présente | 0,94 | 0,91 | 0,65 | 0,56 | 0,71 | 2,69 |
| septième présente | 0,00 | 0,11 | 0,54 | 0,12 | 0,08 | 1,84 |
| fondamentale présente | 0,99 | 0,87 | 0,50 | 0,70 | 0,65 | 2,83 |
| tierce et septième ensemble | 0,00 | 0,09 | 0,46 | 0,08 | 0,01 | 1,61 |
| tension diatonique présente | 0,03 | 0,05 | 0,08 | 0,08 | 0,01 | 0,43 |
| intervalles à la fondamentale présents | distribution | d 0,45 | d 1,16 | d 0,77 | d 0,61 | 1,73 |
| registre moyen d'un voicing, médiane (MIDI) | 65,7 | 60,3 | 62,0 | 55,0 | 64,0 | 0,88 |
| note la plus grave, médiane (MIDI) | 61,0 | 56,0 | 58,0 | 45,0 | 61,0 | 1,07 |
| note la plus aiguë, médiane (MIDI) | 69,0 | 64,0 | 65,0 | 65,0 | 67,0 | 0,57 |
| durée médiane (temps) | 0,50 | 0,17 | 0,23 | 0,24 | 0,17 | 2,15 |
| durée / écart à l'attaque suivante, médiane | 0,50 | 0,38 | 0,50 | 0,71 | 0,20 | 0,81 |
| part d'attaques détachées (< 0,5) | 0,50 | 0,62 | 0,50 | 0,31 | 0,72 | 0,84 |
| vélocité moyenne (MIDI) | 75,7 | 85,6 | 56,8 | 87,3 | 84,4 | 1,04 |
| vélocité, écart type (MIDI) | 20,5 | 37,9 | 16,1 | 23,3 | 18,3 | 1,98 |
| notes fantômes (< 60 % de la médiane) | 0,19 | 0,16 | 0,02 | 0,04 | 0,02 | 3,62 |

**batterie**

| métrique | généré | `dubroom` | `gmd` | `groove2groove` | `lmd` | `rwc` | écart |
|---|---|---|---|---|---|---|---|
| coups par mesure : kick (coups) | 2,44 | 1,45 | 2,67 | 0,88 | 2,48 | 1,77 | 0,74 |
| coups par mesure : snare (coups) | 1,56 | 1,40 | 3,98 | 1,80 | 2,82 | 1,10 | 0,72 |
| coups par mesure : sidestick (coups) | 1,98 | 0,63 | 1,21 | 0,48 | 1,10 | 0,40 | 1,40 |
| coups par mesure : hat_closed (coups) | 5,51 | 6,73 | 5,71 | 7,50 | 6,17 | 3,25 | 0,72 |
| coups par mesure : hat_pedal (coups) | 0,60 | 0,01 | 0,86 | 0,47 | 1,39 | 0,87 | 0,62 |
| coups par mesure : hat_open (coups) | 0,60 | 0,63 | 1,48 | 0,50 | 0,90 | 0,11 | 1,29 |
| coups par mesure : ride (coups) | 0,00 | 0,00 | 0,00 | 0,44 | 0,56 | 0,48 | 0,32 |
| coups par mesure : ride_bell (coups) | 0,00 | 0,00 | 0,00 | 0,17 | 0,01 | 0,00 | 0,31 |
| coups par mesure : crash (coups) | 0,00 | 0,09 | 0,13 | 0,04 | 0,19 | 0,31 | 0,51 |
| coups par mesure : tom (coups) | 0,42 | 0,32 | 0,46 | 0,52 | 1,12 | 0,11 | 0,72 |
| probabilité par pas : kick | vecteur | d 0,12 | d 0,07 | d 0,13 | d 0,16 | d 0,16 | 0,91 |
| probabilité par pas : snare | vecteur | d 0,11 | d 0,18 | d 0,13 | d 0,13 | d 0,08 | 0,78 |
| probabilité par pas : hat_closed | vecteur | d 0,10 | d 0,20 | d 0,24 | d 0,18 | d 0,17 | 0,92 |
| probabilité par pas : hat_pedal | vecteur | d 0,04 | d 0,04 | d 0,05 | d 0,11 | d 0,06 | 0,55 |
| probabilité par pas : hat_open | vecteur | d 0,07 | d 0,10 | d 0,05 | d 0,07 | d 0,04 | 1,97 |
| probabilité par pas : ride | vecteur | d 0,00 | d 0,00 | d 0,06 | d 0,04 | d 0,03 | 0,27 |
| rôle qui porte la pulsation | distribution | d 0,00 | d 0,16 | d 0,10 | d 0,11 | d 0,13 | 0,29 |
| figure de la pulsation | distribution | d 0,38 | d 0,27 | d 0,39 | d 0,73 | d 0,57 | 1,14 |
| mesures couvertes par les motifs de grosse caisse de la banque | 0,28 | 0,90 | 0,50 | 0,96 | 0,86 | 0,60 | 1,06 |
| mesures couvertes par les motifs de caisse claire de la banque | 0,24 | 0,73 | 0,14 | 0,69 | 0,78 | 0,38 | 1,48 |
| mesures couvertes par les couples grosse caisse / caisse claire de la banque | 0,12 | 0,57 | 0,07 | 0,58 | 0,58 | 0,02 | 1,25 |
| répétition du couple grosse caisse / caisse claire (retards 1, 2, 4, 8) | vecteur | d 0,43 | d 0,10 | d 0,38 | d 0,52 | d 0,33 | 1,77 |
| vélocité moyenne : kick (MIDI) | 114 | 107 | 37,2 | 84,4 | 104 | 89,6 | 1,60 |
| vélocité moyenne : snare (MIDI) | 86,9 | 91,0 | 50,6 | 75,9 | 94,6 | 104 | 1,06 |
| vélocité moyenne : hat_closed (MIDI) | 81,0 | 83,2 | 56,2 | 74,8 | 89,1 | 94,6 | 1,18 |
| vélocité moyenne : hat_pedal (MIDI) | 121 | 108 | 44,7 | 78,5 | 44,7 | 83,6 | 2,84 |
| vélocité moyenne : hat_open (MIDI) | 122 | 67,3 | 64,0 | 79,9 | 94,7 | 113 | 3,06 |
| vélocité moyenne : ride (MIDI) | — | — | — | 78,3 | 48,9 | 102 | — |
| vélocité moyenne : crash (MIDI) | — | 104 | 97,1 | 90,4 | 92,8 | 94,4 | — |
| vélocité moyenne : tom (MIDI) | 75,5 | 82,0 | 92,9 | 61,9 | 72,5 | 80,7 | 0,85 |

**mise en place, tempo, swing**

| métrique | généré | `dubroom` | `gmd` | `groove2groove` | `lmd` | `rwc` | écart |
|---|---|---|---|---|---|---|---|
| tempo, médiane (BPM) | 101 | 134 | 102 | 115 | 105 | 130 | 0,61 |
| graines dans la plage p10–p90 de la référence | 0,06 | 0,80 | 0,80 | 0,80 | 0,80 | 0,80 | 1,08 |
| position de la croche retardée, médiane | 0,47 | 0,50 | 0,58 | 0,50 | 0,50 | 0,58 | 0,80 |
| pièces en grille ternaire | 0,00 | 0,08 | 0,25 | 0,39 | 0,00 | 0,00 | 0,40 |
| comping : écart à la grille, écart type (ms) | 2,98 | — | — | 40,9 | — | — | 4,00 |
| comping : écart à la grille, médiane (ms) | -21,1 | — | — | 0,00 | — | — | 4,00 |
| batterie : écart à la grille, écart type (ms) | 7,59 | — | 28,3 | — | — | — | 4,00 |
| batterie : écart à la grille, médiane (ms) | -19,1 | — | -11,2 | — | — | — | 1,50 |
| kick : écart médian à la grille (ms) | -15,4 | — | -11,7 | — | — | — | 0,92 |
| snare : écart médian à la grille (ms) | -20,3 | — | -12,9 | — | — | — | 1,15 |
| hat_closed : écart médian à la grille (ms) | -19,2 | — | -8,00 | — | — | — | 1,63 |
| basse − grosse caisse, médiane (ms) | 0,00 | — | — | 0,00 | — | — | 0,00 |
| basse − grosse caisse, écart type (ms) | 5,47 | — | — | 6,81 | — | — | 0,83 |
| comping − caisse claire, médiane (ms) | 2,58 | — | — | 0,00 | — | — | 0,90 |
| comping − caisse claire, écart type (ms) | 6,06 | — | — | 17,0 | — | — | 3,48 |

## `bossa` — profil `gmd_latin_brazilian_bossa`

Distance moyenne **1,31** (grille par défaut), 1,31 (grille utilisateur). Tempos générés 104–176 BPM, 0 graines sur 16 détectées ternaires. Percussion hors rôles GMD : 0 % des coups. Accords du moteur non analysés : 0.

### Distance par couche et par source

| couche | `groove2groove` | `guitarset` | `lmd` | `rwc` | couche | grille utilisateur |
|---|---|---|---|---|---|---|
| basse | 0,94 (19) | — | 1,09 (19) | 1,09 (19) | **1,04** | 1,04 |
| comping | 0,95 (25) | 1,10 (22) | 0,94 (25) | 1,17 (25) | **1,04** | 1,02 |
| batterie | 1,61 (28) | — | 2,27 (26) | — | **1,94** | 1,94 |
| mise en place, tempo, swing | 1,26 (10) | 1,44 (6) | 0,94 (4) | — | **1,21** | 1,22 |

Entre parenthèses : nombre de métriques comparées à cette source.

### Les plus grands écarts

1. **comping — tierce et septième ensemble** (écart : 5,75 × l'écart typique entre deux styles) : généré 0,72, cible 0,54 (lmd) ; valeur par source : groove2groove 0,26, guitarset 0,04, lmd 0,54, rwc 0,34.
   Réglé par : `harmonium/profiles/gmd_latin_brazilian_bossa/profile.toml` → `accompaniment.chords.voicing` ('guide_tones') ; `harmonium/profiles/gmd_latin_brazilian_bossa/profile.toml` → `accompaniment.chords.color` (table de 5 champs) ; `harmonium/profiles/gmd_latin_brazilian_bossa/profile.toml` → `accompaniment.chords.spread.up_note_count` (2) ; `harmonium/profiles/gmd_latin_brazilian_bossa/profile.toml` → `accompaniment.chords.spread.max_spread_ratio` (0.4).
2. **mise en place, tempo, swing — comping : écart à la grille, médiane** (écart : 5,25 × l'écart typique entre deux styles) : généré -11,0 ms, cible 3,85 ms (groove2groove) ; valeur par source : groove2groove 3,85, guitarset 7,87.
   Réglé par : `harmonium/profiles/gmd_latin_brazilian_bossa/profile.toml` → `performance.tracks.Chords.offsets` (16 valeurs) ; `harmonium/profiles/gmd_latin_brazilian_bossa/profile.toml` → `performance.tracks.Chords.jitter` (0.02).
3. **basse — approche de l'accord suivant** (écart : 4,58 × l'écart typique entre deux styles) : écart moyen 0,85 vs groove2groove ; plus grands écarts : classe same_root : généré 1,00 pour cible 0,15; classe fifth : généré 0,00 pour cible 0,28; classe other : généré 0,00 pour cible 0,23.
   Réglé par : `harmonium/profiles/gmd_latin_brazilian_bossa/profile.toml` → `accompaniment.bass.passing.none_weight` (599) ; `harmonium/profiles/gmd_latin_brazilian_bossa/profile.toml` → `accompaniment.bass.passing.rules` (2 entrées) ; `harmonium/profiles/gmd_latin_brazilian_bossa/profile.toml` → `accompaniment.bass.templates` (3 entrées).
4. **comping — septième présente** (écart : 4,49 × l'écart typique entre deux styles) : généré 0,79, cible 0,61 (lmd) ; valeur par source : groove2groove 0,36, guitarset 0,05, lmd 0,61, rwc 0,45.
   Réglé par : `harmonium/profiles/gmd_latin_brazilian_bossa/profile.toml` → `accompaniment.chords.voicing` ('guide_tones') ; `harmonium/profiles/gmd_latin_brazilian_bossa/profile.toml` → `accompaniment.chords.color` (table de 5 champs) ; `harmonium/profiles/gmd_latin_brazilian_bossa/profile.toml` → `accompaniment.chords.spread.up_note_count` (2) ; `harmonium/profiles/gmd_latin_brazilian_bossa/profile.toml` → `accompaniment.chords.spread.max_spread_ratio` (0.4).
5. **batterie — coups par mesure : kick** (écart : 4,34 × l'écart typique entre deux styles) : généré 4,40 coups, cible 0,58 coups (groove2groove) ; valeur par source : groove2groove 0,58, lmd 0,00.
   Réglé par : `harmonium/profiles/gmd_latin_brazilian_bossa/percussion.toml` → `patterns` (9 entrées) ; `harmonium/profiles/gmd_latin_brazilian_bossa/percussion.toml` → `phrases` (30 entrées) ; `harmonium/profiles/gmd_latin_brazilian_bossa/percussion.toml` → `voices` (8 entrées (kick, sidestick, snare, hat, pedal, ride…)) ; `harmonium/profiles/gmd_latin_brazilian_bossa/dynamics.toml` → `percussion_intensity` ([[0.0, -1.0], [0.5, 0.0], [1.0, 1.0]]) ; `harmonium/profiles/gmd_latin_brazilian_bossa/dynamics.toml` → `density_percussion` ([[0.0, 0.0], [1.0, 0.0]]) ; `harmonium/profiles/gmd_latin_brazilian_bossa/session.toml` → `variants[group=kit]` (4 entrées (standard, room, jazz, balais)).

Grille utilisateur, plus grands écarts : mise en place, tempo, swing — comping : écart à la grille, médiane (5,33) ; batterie — coups par mesure : kick (4,39) ; basse — approche de l'accord suivant (4,20) ; mise en place, tempo, swing — comping − caisse claire, écart type (3,74) ; batterie — répétition du couple grosse caisse / caisse claire (retards 1, 2, 4, 8) (3,42).

### Métriques : généré et références (grille par défaut)

Cellules : valeur de la source ; `d x` = distance de la distribution ou du vecteur au généré ; « écart » = moyenne des écarts normalisés sur les sources.


**basse**

| métrique | généré | `groove2groove` | `lmd` | `rwc` | écart |
|---|---|---|---|---|---|
| notes par mesure (moyenne) (notes) | 4,51 | 3,47 | 3,33 | 3,95 | 0,62 |
| probabilité d'attaque par pas | vecteur | d 0,07 | d 0,08 | d 0,06 | 0,41 |
| mesures couvertes par les motifs x/. de la banque | 0,77 | 0,81 | 0,78 | 0,77 | 1,12 |
| répétition du rythme (retards 1, 2, 4, 8) | vecteur | d 0,19 | d 0,18 | d 0,27 | 0,95 |
| répétition rythme + contour (retards 1, 2, 4, 8) | vecteur | d 0,05 | d 0,15 | d 0,15 | 0,56 |
| degrés au premier temps | distribution | d 0,31 | d 0,29 | d 0,22 | 1,35 |
| degrés aux autres temps | distribution | d 0,16 | d 0,44 | d 0,18 | 0,92 |
| degrés hors temps | distribution | d 0,54 | d 0,66 | d 0,47 | 2,70 |
| intervalle à la fondamentale | distribution | d 0,25 | d 0,30 | d 0,21 | 1,20 |
| approche de l'accord suivant | distribution | d 0,85 | d 0,92 | d 0,93 | 4,00 |
| arrivée sur un changement d'accord | distribution | d 0,40 | d 0,29 | d 0,27 | 1,20 |
| intervalles mélodiques | distribution | d 0,16 | d 0,27 | d 0,19 | 0,63 |
| registre, médiane (MIDI) | 40,0 | 36,0 | 42,0 | 36,0 | 0,89 |
| registre, étendue p5–p95 (demi-tons) | 11,0 | 15,0 | 18,0 | 18,0 | 1,53 |
| durée médiane (temps) | 0,50 | 0,96 | 1,09 | 0,50 | 1,37 |
| durée / temps jusqu'à l'attaque suivante, médiane | 1,00 | 0,85 | 0,98 | 0,83 | 1,14 |
| part de notes détachées (< 0,5) | 0,00 | 0,10 | 0,05 | 0,13 | 1,47 |
| vélocité moyenne (MIDI) | 83,4 | 77,4 | 79,7 | 93,0 | 0,63 |
| vélocité, écart type (MIDI) | 11,1 | 11,4 | 8,79 | 13,4 | 0,41 |

**comping**

| métrique | généré | `groove2groove` | `guitarset` | `lmd` | `rwc` | écart |
|---|---|---|---|---|---|---|
| attaques par mesure (moyenne) (attaques) | 3,50 | 5,67 | 6,02 | 8,27 | 6,12 | 0,83 |
| probabilité d'attaque par pas | vecteur | d 0,15 | d 0,17 | d 0,30 | d 0,18 | 0,98 |
| mesures couvertes par les motifs x/. de la banque | 0,26 | 0,54 | 0,37 | 0,39 | 0,67 | 1,38 |
| part d'attaques hors temps | 0,48 | 0,55 | 0,55 | 0,58 | 0,47 | 0,68 |
| part d'anticipations (dernière croche) | 0,16 | 0,14 | 0,12 | 0,12 | 0,13 | 1,76 |
| répétition du rythme (retards 1, 2, 4, 8) | vecteur | d 0,13 | d 0,12 | d 0,10 | d 0,18 | 0,49 |
| répétition rythme + classes de hauteur (retards 1, 2, 4, 8) | vecteur | d 0,03 | d 0,01 | d 0,02 | d 0,17 | 0,64 |
| notes par attaque | distribution | d 0,52 | d 0,52 | d 0,44 | d 0,34 | 1,85 |
| étendue d'un voicing, médiane (demi-tons) | 7,00 | 3,00 | 5,00 | 11,0 | 6,00 | 0,95 |
| attaques multi-notes dans les empilements les plus vus de la banque | 0,54 | 0,57 | 0,63 | 0,27 | 0,78 | 0,68 |
| tierce présente | 0,85 | 0,46 | 0,45 | 0,67 | 0,46 | 3,54 |
| septième présente | 0,79 | 0,36 | 0,05 | 0,61 | 0,45 | 3,39 |
| fondamentale présente | 0,25 | 0,41 | 0,59 | 0,53 | 0,49 | 2,52 |
| tierce et septième ensemble | 0,72 | 0,26 | 0,04 | 0,54 | 0,34 | 3,62 |
| tension diatonique présente | 0,34 | 0,12 | 0,31 | 0,15 | 0,16 | 2,02 |
| intervalles à la fondamentale présents | distribution | d 0,67 | d 0,81 | d 0,67 | d 0,68 | 1,63 |
| registre moyen d'un voicing, médiane (MIDI) | 60,5 | 59,0 | 56,3 | 58,0 | 59,0 | 0,40 |
| note la plus grave, médiane (MIDI) | 56,0 | 55,0 | 52,0 | 49,0 | 54,0 | 0,62 |
| note la plus aiguë, médiane (MIDI) | 65,0 | 62,0 | 60,0 | 66,0 | 65,0 | 0,34 |
| durée médiane (temps) | 0,75 | 0,80 | 0,61 | 0,33 | 0,44 | 1,66 |
| durée / écart à l'attaque suivante, médiane | 0,67 | 1,07 | 1,01 | 0,80 | 0,50 | 1,34 |
| part d'attaques détachées (< 0,5) | 0,20 | 0,15 | 0,13 | 0,23 | 0,39 | 0,56 |
| vélocité moyenne (MIDI) | 68,7 | 55,8 | — | 66,9 | 76,1 | 0,62 |
| vélocité, écart type (MIDI) | 15,4 | 13,4 | — | 15,6 | 16,8 | 0,50 |
| notes fantômes (< 60 % de la médiane) | 0,03 | 0,02 | — | 0,03 | 0,02 | 0,44 |

**batterie**

| métrique | généré | `groove2groove` | `lmd` | écart |
|---|---|---|---|---|
| coups par mesure : kick (coups) | 4,40 | 0,58 | 0,00 | 4,00 |
| coups par mesure : snare (coups) | 0,33 | 2,00 | 2,74 | 1,61 |
| coups par mesure : sidestick (coups) | 1,30 | 1,75 | 5,26 | 2,26 |
| coups par mesure : hat_closed (coups) | 2,58 | 3,02 | 2,25 | 0,22 |
| coups par mesure : hat_pedal (coups) | 2,07 | 0,92 | 0,00 | 2,44 |
| coups par mesure : hat_open (coups) | 0,00 | 0,04 | 0,04 | 0,14 |
| coups par mesure : ride (coups) | 4,52 | 1,85 | 2,23 | 2,70 |
| coups par mesure : ride_bell (coups) | 0,00 | 0,13 | 0,00 | 0,56 |
| coups par mesure : crash (coups) | 0,00 | 0,01 | 0,08 | 0,15 |
| coups par mesure : tom (coups) | 0,25 | 0,11 | 0,27 | 0,23 |
| probabilité par pas : kick | vecteur | d 0,25 | d 0,27 | 1,90 |
| probabilité par pas : snare | vecteur | d 0,12 | d 0,17 | 0,93 |
| probabilité par pas : hat_closed | vecteur | d 0,04 | d 0,14 | 0,46 |
| probabilité par pas : hat_pedal | vecteur | d 0,11 | d 0,13 | 1,12 |
| probabilité par pas : hat_open | vecteur | d 0,00 | d 0,00 | 0,08 |
| probabilité par pas : ride | vecteur | d 0,18 | d 0,14 | 1,76 |
| rôle qui porte la pulsation | distribution | d 0,31 | d 0,35 | 0,94 |
| figure de la pulsation | distribution | d 0,25 | d 0,60 | 1,04 |
| mesures couvertes par les motifs de grosse caisse de la banque | 0,40 | 0,99 | 1,00 | 3,16 |
| mesures couvertes par les motifs de caisse claire de la banque | 0,49 | 0,81 | 0,67 | 1,54 |
| mesures couvertes par les couples grosse caisse / caisse claire de la banque | 0,11 | 0,74 | 0,67 | 2,60 |
| répétition du couple grosse caisse / caisse claire (retards 1, 2, 4, 8) | vecteur | d 0,56 | d 0,79 | 3,40 |
| vélocité moyenne : kick (MIDI) | 46,4 | 64,8 | — | 1,02 |
| vélocité moyenne : snare (MIDI) | 40,9 | 61,2 | 65,6 | 1,58 |
| vélocité moyenne : hat_closed (MIDI) | 72,0 | 66,2 | 58,8 | 1,02 |
| vélocité moyenne : hat_pedal (MIDI) | 72,9 | 59,2 | — | 0,91 |
| vélocité moyenne : hat_open (MIDI) | — | 64,7 | — | — |
| vélocité moyenne : ride (MIDI) | 90,9 | 63,9 | 56,0 | 3,17 |
| vélocité moyenne : crash (MIDI) | — | 56,4 | 45,8 | — |
| vélocité moyenne : tom (MIDI) | 60,3 | 62,4 | 50,2 | 0,57 |

**mise en place, tempo, swing**

| métrique | généré | `groove2groove` | `guitarset` | `lmd` | écart |
|---|---|---|---|---|---|
| tempo, médiane (BPM) | 128 | 130 | 139 | 140 | 0,30 |
| graines dans la plage p10–p90 de la référence | 0,56 | 0,80 | 0,80 | 0,80 | 1,78 |
| position de la croche retardée, médiane | 0,49 | 0,50 | 0,54 | 0,50 | 0,30 |
| pièces en grille ternaire | 0,00 | 0,00 | 0,11 | 0,00 | 0,10 |
| comping : écart à la grille, écart type (ms) | 4,89 | 17,0 | 23,9 | — | 1,69 |
| comping : écart à la grille, médiane (ms) | -11,0 | 3,85 | 7,87 | — | 4,00 |
| basse − grosse caisse, médiane (ms) | 0,00 | 0,00 | — | — | 0,00 |
| basse − grosse caisse, écart type (ms) | 1,38 | 3,33 | — | — | 1,21 |
| comping − caisse claire, médiane (ms) | -3,70 | 3,23 | — | — | 2,42 |
| comping − caisse claire, écart type (ms) | 4,80 | 16,1 | — | — | 3,61 |

## `swing` — profil `wjazzd_swing`

Distance moyenne **1,28** (grille par défaut), 1,18 (grille utilisateur). Tempos générés 106–259 BPM, 10 graines sur 16 détectées ternaires. Percussion hors rôles GMD : 0 % des coups. Accords du moteur non analysés : 0.

### Distance par couche et par source

| couche | `filobass` | `gmd` | `jtd` | `lmd` | `rwc` | `wjazzd` | couche | grille utilisateur |
|---|---|---|---|---|---|---|---|---|
| basse | 0,89 (17) | — | — | 1,32 (19) | 0,72 (19) | 0,57 (9) | **0,87** | 0,88 |
| comping | — | — | 1,90 (19) | 1,83 (25) | 1,61 (25) | — | **1,78** | 1,69 |
| batterie | — | 1,69 (21) | — | 1,07 (27) | 1,14 (27) | — | **1,30** | 1,06 |
| mise en place, tempo, swing | 1,22 (4) | 1,39 (8) | 0,94 (6) | 1,72 (10) | 0,77 (4) | 0,93 (3) | **1,16** | 1,10 |

Entre parenthèses : nombre de métriques comparées à cette source.

### Les plus grands écarts

1. **comping — notes fantômes (< 60 % de la médiane)** (écart : 7,78 × l'écart typique entre deux styles) : généré 0,15, cible 0,05 (lmd) ; valeur par source : jtd 0,03, lmd 0,05, rwc 0,04.
   Réglé par : `harmonium/profiles/wjazzd_swing/profile.toml` → `accompaniment.chords.comping` (15 entrées).
2. **mise en place, tempo, swing — comping − caisse claire, écart type** (écart : 4,89 × l'écart typique entre deux styles) : généré 5,85 ms, cible 21,2 ms (lmd) ; valeur par source : lmd 21,2.
   Réglé par : `harmonium/profiles/wjazzd_swing/profile.toml` → `performance.tracks.Chords.jitter` (0.02).
3. **comping — part d'anticipations (dernière croche)** (écart : 4,88 × l'écart typique entre deux styles) : généré 0,21, cible 0,12 (rwc) ; valeur par source : jtd 0,11, lmd 0,10, rwc 0,12.
   Réglé par : `harmonium/profiles/wjazzd_swing/profile.toml` → `accompaniment.chords.comping` (15 entrées) ; `harmonium/profiles/wjazzd_swing/profile.toml` → `accompaniment.chords.patterns` (1 entrées) ; `harmonium/profiles/wjazzd_swing/profile.toml` → `accompaniment.chords.phrases` (24 entrées) ; `harmonium/profiles/wjazzd_swing/profile.toml` → `accompaniment.chords.default_pattern` (0).
4. **comping — tension diatonique présente** (écart : 4,85 × l'écart typique entre deux styles) : généré 0,55, cible 0,19 (rwc) ; valeur par source : lmd 0,17, rwc 0,19.
   Réglé par : `harmonium/profiles/wjazzd_swing/profile.toml` → `accompaniment.chords.voicing` ('rootless') ; `harmonium/profiles/wjazzd_swing/profile.toml` → `accompaniment.chords.color` (table de 5 champs).
5. **comping — tierce et septième ensemble** (écart : 4,68 × l'écart typique entre deux styles) : généré 0,59, cible 0,26 (lmd) ; valeur par source : lmd 0,26, rwc 0,24.
   Réglé par : `harmonium/profiles/wjazzd_swing/profile.toml` → `accompaniment.chords.voicing` ('rootless') ; `harmonium/profiles/wjazzd_swing/profile.toml` → `accompaniment.chords.color` (table de 5 champs).

Grille utilisateur, plus grands écarts : comping — notes fantômes (< 60 % de la médiane) (7,56) ; comping — part d'anticipations (dernière croche) (6,09) ; mise en place, tempo, swing — comping − caisse claire, écart type (4,91) ; comping — tension diatonique présente (4,08) ; comping — durée médiane (4,02).

### Métriques : généré et références (grille par défaut)

Cellules : valeur de la source ; `d x` = distance de la distribution ou du vecteur au généré ; « écart » = moyenne des écarts normalisés sur les sources.


**basse**

| métrique | généré | `filobass` | `lmd` | `rwc` | `wjazzd` | écart |
|---|---|---|---|---|---|---|
| notes par mesure (moyenne) (notes) | 3,78 | 4,30 | 6,09 | 3,69 | — | 0,65 |
| probabilité d'attaque par pas | vecteur | d 0,06 | d 0,19 | d 0,04 | — | 0,54 |
| mesures couvertes par les motifs x/. de la banque | 0,50 | 0,88 | 0,63 | 0,79 | — | 0,92 |
| répétition du rythme (retards 1, 2, 4, 8) | vecteur | d 0,01 | d 0,31 | d 0,04 | — | 0,53 |
| répétition rythme + contour (retards 1, 2, 4, 8) | vecteur | d 0,02 | d 0,01 | d 0,03 | d 0,02 | 0,09 |
| degrés au premier temps | distribution | d 0,19 | d 0,26 | d 0,25 | d 0,38 | 1,32 |
| degrés aux autres temps | distribution | d 0,13 | d 0,16 | d 0,14 | d 0,18 | 0,53 |
| degrés hors temps | distribution | d 0,16 | d 0,25 | d 0,17 | — | 0,94 |
| intervalle à la fondamentale | distribution | d 0,11 | d 0,16 | d 0,16 | d 0,22 | 0,77 |
| approche de l'accord suivant | distribution | d 0,24 | d 0,17 | d 0,12 | d 0,13 | 0,84 |
| arrivée sur un changement d'accord | distribution | d 0,24 | d 0,34 | d 0,31 | d 0,35 | 1,16 |
| intervalles mélodiques | distribution | d 0,18 | d 0,37 | d 0,15 | d 0,10 | 0,61 |
| registre, médiane (MIDI) | 41,0 | 53,0 | 41,0 | 41,0 | 42,0 | 0,86 |
| registre, étendue p5–p95 (demi-tons) | 11,0 | 21,0 | 45,0 | 17,0 | 15,0 | 2,27 |
| durée médiane (temps) | 1,00 | 1,00 | 0,61 | 0,92 | — | 0,61 |
| durée / temps jusqu'à l'attaque suivante, médiane | 1,00 | 1,00 | 0,94 | 0,92 | — | 0,47 |
| part de notes détachées (< 0,5) | 0,00 | 0,00 | 0,19 | 0,07 | — | 1,33 |
| vélocité moyenne (MIDI) | 73,7 | — | 81,3 | 96,2 | — | 1,46 |
| vélocité, écart type (MIDI) | 17,2 | — | 25,6 | 13,3 | — | 1,56 |

**comping**

| métrique | généré | `jtd` | `lmd` | `rwc` | écart |
|---|---|---|---|---|---|
| attaques par mesure (moyenne) (attaques) | 1,77 | 10,3 | 7,78 | 4,68 | 1,59 |
| probabilité d'attaque par pas | vecteur | d 0,71 | d 0,50 | d 0,23 | 2,38 |
| mesures couvertes par les motifs x/. de la banque | 0,00 | 0,13 | 0,43 | 0,37 | 0,79 |
| part d'attaques hors temps | 0,57 | 0,62 | 0,50 | 0,47 | 0,83 |
| part d'anticipations (dernière croche) | 0,21 | 0,11 | 0,10 | 0,12 | 4,00 |
| répétition du rythme (retards 1, 2, 4, 8) | vecteur | d 0,21 | d 0,13 | d 0,11 | 0,55 |
| répétition rythme + classes de hauteur (retards 1, 2, 4, 8) | vecteur | d 0,02 | d 0,02 | d 0,01 | 0,22 |
| notes par attaque | distribution | d 0,67 | d 0,57 | d 0,57 | 2,46 |
| étendue d'un voicing, médiane (demi-tons) | 12,0 | 0,00 | 8,00 | 7,00 | 2,37 |
| attaques multi-notes dans les empilements les plus vus de la banque | 0,21 | 0,47 | 0,28 | 0,36 | 0,81 |
| tierce présente | 0,80 | — | 0,64 | 0,50 | 2,73 |
| septième présente | 0,65 | — | 0,33 | 0,34 | 3,36 |
| fondamentale présente | 0,27 | — | 0,66 | 0,51 | 3,15 |
| tierce et septième ensemble | 0,59 | — | 0,26 | 0,24 | 4,00 |
| tension diatonique présente | 0,55 | — | 0,17 | 0,19 | 4,00 |
| intervalles à la fondamentale présents | distribution | — | d 0,98 | d 0,88 | 2,15 |
| registre moyen d'un voicing, médiane (MIDI) | 61,5 | 66,5 | 57,0 | 61,8 | 0,53 |
| note la plus grave, médiane (MIDI) | 55,0 | 64,0 | 51,0 | 57,0 | 0,89 |
| note la plus aiguë, médiane (MIDI) | 67,0 | 70,0 | 64,0 | 67,0 | 0,30 |
| durée médiane (temps) | 1,00 | 0,42 | 0,41 | 0,50 | 3,87 |
| durée / écart à l'attaque suivante, médiane | 0,50 | 1,40 | 0,97 | 0,88 | 2,79 |
| part d'attaques détachées (< 0,5) | 0,43 | 0,13 | 0,18 | 0,27 | 1,51 |
| vélocité moyenne (MIDI) | 56,3 | 69,5 | 76,5 | 86,5 | 1,79 |
| vélocité, écart type (MIDI) | 16,2 | 14,9 | 21,4 | 20,9 | 1,56 |
| notes fantômes (< 60 % de la médiane) | 0,15 | 0,03 | 0,05 | 0,04 | 4,00 |

**batterie**

| métrique | généré | `gmd` | `lmd` | `rwc` | écart |
|---|---|---|---|---|---|
| coups par mesure : kick (coups) | 0,20 | 2,25 | 0,33 | 0,71 | 0,95 |
| coups par mesure : snare (coups) | 2,89 | 3,17 | 0,80 | 2,14 | 0,82 |
| coups par mesure : sidestick (coups) | 0,00 | 0,03 | 0,67 | 0,01 | 0,27 |
| coups par mesure : hat_closed (coups) | 0,00 | 0,35 | 2,41 | 0,78 | 0,67 |
| coups par mesure : hat_pedal (coups) | 0,52 | 2,16 | 0,08 | 1,10 | 1,34 |
| coups par mesure : hat_open (coups) | 0,00 | 0,34 | 0,06 | 0,34 | 0,88 |
| coups par mesure : ride (coups) | 3,25 | 3,14 | 3,86 | 3,22 | 0,27 |
| coups par mesure : ride_bell (coups) | 0,00 | 0,09 | 0,00 | 0,04 | 0,37 |
| coups par mesure : crash (coups) | 0,00 | 0,18 | 1,43 | 0,22 | 1,78 |
| coups par mesure : tom (coups) | 0,47 | 2,08 | 0,28 | 0,08 | 1,89 |
| probabilité par pas : kick | vecteur | grille ≠ | d 0,04 | d 0,07 | 0,40 |
| probabilité par pas : snare | vecteur | grille ≠ | d 0,06 | d 0,08 | 0,45 |
| probabilité par pas : hat_closed | vecteur | grille ≠ | d 0,20 | d 0,07 | 0,70 |
| probabilité par pas : hat_pedal | vecteur | grille ≠ | d 0,04 | d 0,05 | 0,40 |
| probabilité par pas : hat_open | vecteur | grille ≠ | d 0,00 | d 0,03 | 0,54 |
| probabilité par pas : ride | vecteur | grille ≠ | d 0,08 | d 0,12 | 1,12 |
| rôle qui porte la pulsation | distribution | d 0,22 | d 0,18 | d 0,25 | 0,62 |
| figure de la pulsation | distribution | d 0,31 | d 0,17 | d 0,34 | 0,66 |
| mesures couvertes par les motifs de grosse caisse de la banque | 0,91 | 0,51 | 0,99 | 0,89 | 1,14 |
| mesures couvertes par les motifs de caisse claire de la banque | 0,47 | 0,35 | 0,83 | 0,62 | 0,86 |
| mesures couvertes par les couples grosse caisse / caisse claire de la banque | 0,47 | 0,13 | 0,76 | 0,45 | 0,96 |
| répétition du couple grosse caisse / caisse claire (retards 1, 2, 4, 8) | vecteur | d 0,55 | d 0,09 | d 0,37 | 1,69 |
| vélocité moyenne : kick (MIDI) | 29,0 | 82,1 | 86,5 | 59,7 | 2,62 |
| vélocité moyenne : snare (MIDI) | 44,1 | 72,9 | 71,8 | 52,0 | 1,50 |
| vélocité moyenne : hat_closed (MIDI) | — | 91,9 | 102 | 59,6 | — |
| vélocité moyenne : hat_pedal (MIDI) | 66,1 | 64,4 | 93,7 | 85,7 | 1,08 |
| vélocité moyenne : hat_open (MIDI) | — | 99,6 | 104 | 70,2 | — |
| vélocité moyenne : ride (MIDI) | 71,9 | 69,9 | 80,5 | 73,3 | 0,41 |
| vélocité moyenne : crash (MIDI) | — | 99,9 | 68,4 | 65,9 | — |
| vélocité moyenne : tom (MIDI) | 36,0 | 86,6 | 61,9 | 79,7 | 3,47 |

**mise en place, tempo, swing**

| métrique | généré | `filobass` | `gmd` | `jtd` | `lmd` | `rwc` | `wjazzd` | écart |
|---|---|---|---|---|---|---|---|---|
| tempo, médiane (BPM) | 154 | 172 | 200 | 195 | 87,0 | 194 | 176 | 1,47 |
| graines dans la plage p10–p90 de la référence | 0,62 | 0,80 | 0,80 | 0,80 | 0,80 | 0,80 | 0,80 | 0,93 |
| position de la croche retardée, médiane | 0,69 | 0,50 | 0,61 | 0,64 | 0,70 | 0,67 | — | 0,90 |
| pièces en grille ternaire | 0,62 | 1,00 | 0,44 | 0,89 | 1,00 | 0,85 | 1,00 | 0,84 |
| comping : écart à la grille, écart type (ms) | 12,6 | — | — | 28,9 | 33,8 | — | — | 2,04 |
| comping : écart à la grille, médiane (ms) | 0,00 | — | — | -0,83 | -2,84 | — | — | 0,57 |
| batterie : écart à la grille, écart type (ms) | 11,3 | — | 29,3 | — | — | — | — | 3,96 |
| batterie : écart à la grille, médiane (ms) | 0,00 | — | -8,78 | — | — | — | — | 1,68 |
| kick : écart médian à la grille (ms) | -6,20 | — | -9,90 | — | — | — | — | 0,92 |
| snare : écart médian à la grille (ms) | 0,00 | — | -7,10 | — | — | — | — | 1,11 |
| hat_closed : écart médian à la grille (ms) | — | — | 2,90 | — | — | — | — | — |
| basse − grosse caisse, médiane (ms) | -2,36 | — | — | — | 4,17 | — | — | 4,00 |
| basse − grosse caisse, écart type (ms) | 5,65 | — | — | — | 7,32 | — | — | 1,04 |
| comping − caisse claire, médiane (ms) | -1,10 | — | — | — | -6,12 | — | — | 1,75 |
| comping − caisse claire, écart type (ms) | 5,85 | — | — | — | 21,2 | — | — | 4,00 |

## `funk` — profil `gmd_funk`

Distance moyenne **1,23** (grille par défaut), 1,24 (grille utilisateur). Tempos générés 80–126 BPM, 0 graines sur 16 détectées ternaires. Percussion hors rôles GMD : 0 % des coups. Accords du moteur non analysés : 0.

### Distance par couche et par source

| couche | `gmd` | `groove2groove` | `guitarset` | `lmd` | `rwc` | couche | grille utilisateur |
|---|---|---|---|---|---|---|---|
| basse | — | 0,94 (19) | — | — | 1,52 (18) | **1,23** | 1,26 |
| comping | — | 1,31 (25) | 1,03 (22) | 1,70 (25) | 1,57 (24) | **1,40** | 1,35 |
| batterie | 0,83 (29) | 1,24 (29) | — | — | 1,60 (26) | **1,22** | 1,27 |
| mise en place, tempo, swing | 0,43 (9) | 1,43 (10) | 1,40 (6) | — | 1,01 (4) | **1,07** | 1,07 |

Entre parenthèses : nombre de métriques comparées à cette source.

### Les plus grands écarts

1. **comping — tierce et septième ensemble** (écart : 7,77 × l'écart typique entre deux styles) : généré 0,80, cible 0,52 (rwc) ; valeur par source : groove2groove 0,36, guitarset 0,04, lmd 0,01, rwc 0,52.
   Réglé par : `harmonium/profiles/gmd_funk/profile.toml` → `accompaniment.chords.voicing` ('guide_tones') ; `harmonium/profiles/gmd_funk/profile.toml` → `accompaniment.chords.color` (table de 5 champs) ; `harmonium/profiles/gmd_funk/profile.toml` → `accompaniment.chords.spread.up_note_count` (2) ; `harmonium/profiles/gmd_funk/profile.toml` → `accompaniment.chords.spread.max_spread_ratio` (0.4).
2. **comping — septième présente** (écart : 6,44 × l'écart typique entre deux styles) : généré 0,90, cible 0,56 (rwc) ; valeur par source : groove2groove 0,48, guitarset 0,05, lmd 0,10, rwc 0,56.
   Réglé par : `harmonium/profiles/gmd_funk/profile.toml` → `accompaniment.chords.voicing` ('guide_tones') ; `harmonium/profiles/gmd_funk/profile.toml` → `accompaniment.chords.color` (table de 5 champs) ; `harmonium/profiles/gmd_funk/profile.toml` → `accompaniment.chords.spread.up_note_count` (2) ; `harmonium/profiles/gmd_funk/profile.toml` → `accompaniment.chords.spread.max_spread_ratio` (0.4).
3. **mise en place, tempo, swing — batterie : écart à la grille, écart type** (écart : 5,28 × l'écart typique entre deux styles) : généré 4,84 ms, cible 28,8 ms (gmd) ; valeur par source : gmd 28,8.
   Réglé par : `harmonium/profiles/gmd_funk/profile.toml` → `performance.tracks.PercussionHigh.voices` (11 entrées) ; `harmonium/profiles/gmd_funk/profile.toml` → `performance.tracks.PercussionLow.voices` (1 entrées).
4. **batterie — vélocité moyenne : hat_open** (écart : 5,14 × l'écart typique entre deux styles) : généré 34,4 MIDI, cible 73,8 MIDI (groove2groove) ; valeur par source : gmd 97,7, groove2groove 73,8, rwc 98,6.
   Réglé par : `harmonium/profiles/gmd_funk/percussion.toml` → `voices` (9 entrées (kick, hat, open, pedal, ride, sidestick…)) ; `harmonium/profiles/gmd_funk/dynamics.toml` → `percussion_velocity` ([[0.0, 0.6], [0.5, 1.0], [1.0, 1.3]]).
5. **batterie — vélocité moyenne : tom** (écart : 4,33 × l'écart typique entre deux styles) : généré 37,2 MIDI, cible 63,0 MIDI (groove2groove) ; valeur par source : gmd 104, groove2groove 63,0.
   Réglé par : `harmonium/profiles/gmd_funk/percussion.toml` → `voices` (9 entrées (kick, hat, open, pedal, ride, sidestick…)) ; `harmonium/profiles/gmd_funk/dynamics.toml` → `percussion_velocity` ([[0.0, 0.6], [0.5, 1.0], [1.0, 1.3]]).

Grille utilisateur, plus grands écarts : comping — tierce et septième ensemble (5,34) ; mise en place, tempo, swing — batterie : écart à la grille, écart type (5,29) ; batterie — vélocité moyenne : hat_open (5,19) ; comping — septième présente (4,10) ; mise en place, tempo, swing — comping − caisse claire, écart type (4,02).

### Métriques : généré et références (grille par défaut)

Cellules : valeur de la source ; `d x` = distance de la distribution ou du vecteur au généré ; « écart » = moyenne des écarts normalisés sur les sources.


**basse**

| métrique | généré | `groove2groove` | `rwc` | écart |
|---|---|---|---|---|
| notes par mesure (moyenne) (notes) | 5,74 | 5,62 | 7,70 | 0,69 |
| probabilité d'attaque par pas | vecteur | d 0,20 | d 0,25 | 1,30 |
| mesures couvertes par les motifs x/. de la banque | 0,09 | 0,20 | — | 0,43 |
| répétition du rythme (retards 1, 2, 4, 8) | vecteur | d 0,05 | d 0,41 | 1,04 |
| répétition rythme + contour (retards 1, 2, 4, 8) | vecteur | d 0,04 | d 0,44 | 1,14 |
| degrés au premier temps | distribution | d 0,31 | d 0,31 | 1,49 |
| degrés aux autres temps | distribution | d 0,32 | d 0,57 | 1,56 |
| degrés hors temps | distribution | d 0,32 | d 0,45 | 1,87 |
| intervalle à la fondamentale | distribution | d 0,31 | d 0,45 | 1,79 |
| approche de l'accord suivant | distribution | d 0,28 | d 0,56 | 2,12 |
| arrivée sur un changement d'accord | distribution | d 0,35 | d 0,74 | 2,04 |
| intervalles mélodiques | distribution | d 0,38 | d 0,57 | 1,47 |
| registre, médiane (MIDI) | 38,0 | 36,0 | 32,0 | 1,06 |
| registre, étendue p5–p95 (demi-tons) | 20,0 | 16,0 | 12,0 | 1,53 |
| durée médiane (temps) | 0,50 | 0,26 | 0,25 | 0,96 |
| durée / temps jusqu'à l'attaque suivante, médiane | 0,99 | 0,75 | 1,00 | 1,25 |
| part de notes détachées (< 0,5) | 0,09 | 0,30 | 0,18 | 2,41 |
| vélocité moyenne (MIDI) | 85,3 | 84,1 | 96,3 | 0,60 |
| vélocité, écart type (MIDI) | 11,2 | 14,8 | 14,3 | 0,85 |

**comping**

| métrique | généré | `groove2groove` | `guitarset` | `lmd` | `rwc` | écart |
|---|---|---|---|---|---|---|
| attaques par mesure (moyenne) (attaques) | 6,25 | 6,91 | 7,81 | 11,0 | 7,55 | 0,57 |
| probabilité d'attaque par pas | vecteur | d 0,12 | d 0,12 | d 0,30 | d 0,19 | 0,90 |
| mesures couvertes par les motifs x/. de la banque | 0,13 | 0,21 | 0,15 | 0,02 | — | 0,39 |
| part d'attaques hors temps | 0,65 | 0,67 | 0,68 | 0,72 | 0,69 | 0,48 |
| part d'anticipations (dernière croche) | 0,15 | 0,08 | 0,12 | 0,12 | 0,09 | 2,56 |
| répétition du rythme (retards 1, 2, 4, 8) | vecteur | d 0,05 | d 0,14 | d 0,51 | d 0,34 | 0,94 |
| répétition rythme + classes de hauteur (retards 1, 2, 4, 8) | vecteur | d 0,04 | d 0,05 | d 0,32 | d 0,46 | 2,12 |
| notes par attaque | distribution | d 0,46 | d 0,50 | d 0,61 | d 0,39 | 2,00 |
| étendue d'un voicing, médiane (demi-tons) | 6,00 | 5,00 | 7,00 | 9,00 | 9,00 | 0,69 |
| attaques multi-notes dans les empilements les plus vus de la banque | 0,69 | 0,56 | 0,59 | 0,60 | 1,00 | 1,18 |
| tierce présente | 0,87 | 0,56 | 0,47 | 0,52 | 0,77 | 3,26 |
| septième présente | 0,90 | 0,48 | 0,05 | 0,10 | 0,56 | 3,90 |
| fondamentale présente | 0,17 | 0,47 | 0,58 | 0,56 | 0,63 | 3,71 |
| tierce et septième ensemble | 0,80 | 0,36 | 0,04 | 0,01 | 0,52 | 3,97 |
| tension diatonique présente | 0,32 | 0,09 | 0,30 | 0,21 | 0,45 | 1,63 |
| intervalles à la fondamentale présents | distribution | d 0,93 | d 1,07 | d 1,36 | d 0,95 | 2,49 |
| registre moyen d'un voicing, médiane (MIDI) | 67,0 | 59,5 | 61,0 | 61,5 | 62,5 | 0,97 |
| note la plus grave, médiane (MIDI) | 64,0 | 56,0 | 56,0 | 53,0 | 57,0 | 1,51 |
| note la plus aiguë, médiane (MIDI) | 71,0 | 63,0 | 65,0 | 71,0 | 71,0 | 0,53 |
| durée médiane (temps) | 0,25 | 0,20 | 0,32 | 0,17 | 0,25 | 0,36 |
| durée / écart à l'attaque suivante, médiane | 0,97 | 0,64 | 0,94 | 0,67 | 0,50 | 1,45 |
| part d'attaques détachées (< 0,5) | 0,30 | 0,43 | 0,22 | 0,35 | 0,43 | 0,61 |
| vélocité moyenne (MIDI) | 69,2 | 58,4 | — | 83,1 | 84,7 | 1,13 |
| vélocité, écart type (MIDI) | 17,6 | 15,8 | — | 21,2 | 18,9 | 0,94 |
| notes fantômes (< 60 % de la médiane) | 0,09 | 0,04 | — | 0,06 | 0,06 | 2,89 |

**batterie**

| métrique | généré | `gmd` | `groove2groove` | `rwc` | écart |
|---|---|---|---|---|---|
| coups par mesure : kick (coups) | 2,79 | 4,12 | 1,27 | 2,16 | 1,23 |
| coups par mesure : snare (coups) | 7,03 | 6,72 | 2,89 | 2,04 | 2,48 |
| coups par mesure : sidestick (coups) | 0,00 | 0,22 | 0,08 | 0,01 | 0,12 |
| coups par mesure : hat_closed (coups) | 6,54 | 6,15 | 5,81 | 7,08 | 0,31 |
| coups par mesure : hat_pedal (coups) | 0,96 | 2,03 | 1,23 | 0,43 | 0,95 |
| coups par mesure : hat_open (coups) | 0,20 | 0,96 | 0,85 | 0,83 | 2,44 |
| coups par mesure : ride (coups) | 0,68 | 1,19 | 0,96 | 0,00 | 0,53 |
| coups par mesure : ride_bell (coups) | 0,00 | 0,13 | 0,59 | 0,00 | 1,71 |
| coups par mesure : crash (coups) | 0,00 | 0,16 | 0,17 | 0,22 | 0,62 |
| coups par mesure : tom (coups) | 0,15 | 0,34 | 0,59 | 0,07 | 0,68 |
| probabilité par pas : kick | vecteur | d 0,10 | d 0,16 | d 0,15 | 1,02 |
| probabilité par pas : snare | vecteur | d 0,10 | d 0,28 | d 0,31 | 1,43 |
| probabilité par pas : hat_closed | vecteur | d 0,10 | d 0,12 | d 0,12 | 0,58 |
| probabilité par pas : hat_pedal | vecteur | d 0,07 | d 0,08 | d 0,04 | 0,59 |
| probabilité par pas : hat_open | vecteur | d 0,05 | d 0,03 | d 0,05 | 1,34 |
| probabilité par pas : ride | vecteur | d 0,03 | d 0,01 | d 0,04 | 0,32 |
| rôle qui porte la pulsation | distribution | d 0,09 | d 0,10 | d 0,10 | 0,28 |
| figure de la pulsation | distribution | d 0,24 | d 0,13 | d 0,28 | 0,53 |
| mesures couvertes par les motifs de grosse caisse de la banque | 0,24 | 0,37 | 0,83 | 0,35 | 1,48 |
| mesures couvertes par les motifs de caisse claire de la banque | 0,22 | 0,37 | 0,62 | 0,37 | 1,47 |
| mesures couvertes par les couples grosse caisse / caisse claire de la banque | 0,11 | 0,24 | 0,48 | — | 1,22 |
| répétition du couple grosse caisse / caisse claire (retards 1, 2, 4, 8) | vecteur | d 0,03 | d 0,22 | d 0,49 | 1,24 |
| vélocité moyenne : kick (MIDI) | 84,5 | 58,9 | 80,0 | 97,4 | 0,80 |
| vélocité moyenne : snare (MIDI) | 64,9 | 66,7 | 73,6 | 97,6 | 1,01 |
| vélocité moyenne : hat_closed (MIDI) | 70,3 | 62,7 | 75,5 | 87,2 | 1,07 |
| vélocité moyenne : hat_pedal (MIDI) | 67,6 | 54,1 | 60,7 | 89,8 | 0,94 |
| vélocité moyenne : hat_open (MIDI) | 34,4 | 97,7 | 73,8 | 98,6 | 3,88 |
| vélocité moyenne : ride (MIDI) | 75,2 | 73,9 | 71,7 | — | 0,25 |
| vélocité moyenne : crash (MIDI) | — | 67,5 | 68,0 | 99,6 | — |
| vélocité moyenne : tom (MIDI) | 37,2 | 104 | 63,0 | — | 3,20 |

**mise en place, tempo, swing**

| métrique | généré | `gmd` | `groove2groove` | `guitarset` | `rwc` | écart |
|---|---|---|---|---|---|---|
| tempo, médiane (BPM) | 101 | 100 | 120 | 110 | 120 | 0,45 |
| graines dans la plage p10–p90 de la référence | 0,88 | 0,80 | 0,80 | 0,80 | 0,80 | 1,29 |
| position de la croche retardée, médiane | 0,49 | 0,51 | 0,50 | 0,54 | 0,50 | 0,29 |
| pièces en grille ternaire | 0,00 | 0,02 | 0,27 | 0,00 | 0,00 | 0,20 |
| comping : écart à la grille, écart type (ms) | 2,32 | — | 48,7 | 24,9 | — | 3,23 |
| comping : écart à la grille, médiane (ms) | -5,43 | — | 0,00 | 10,3 | — | 2,84 |
| batterie : écart à la grille, écart type (ms) | 4,84 | 28,8 | — | — | — | 4,00 |
| batterie : écart à la grille, médiane (ms) | -5,90 | -7,89 | — | — | — | 0,38 |
| kick : écart médian à la grille (ms) | -7,50 | -7,80 | — | — | — | 0,07 |
| snare : écart médian à la grille (ms) | -2,80 | -4,60 | — | — | — | 0,28 |
| hat_closed : écart médian à la grille (ms) | -5,80 | -6,30 | — | — | — | 0,07 |
| basse − grosse caisse, médiane (ms) | 0,00 | — | 0,00 | — | — | 0,00 |
| basse − grosse caisse, écart type (ms) | 1,81 | — | 6,50 | — | — | 2,92 |
| comping − caisse claire, médiane (ms) | 0,00 | — | 0,00 | — | — | 0,00 |
| comping − caisse claire, écart type (ms) | 3,11 | — | 15,8 | — | — | 4,00 |

## `blues_shuffle` — profil `gmd_blues_shuffle`

Distance moyenne **1,22** (grille par défaut), 1,17 (grille utilisateur). Tempos générés 78–133 BPM, 16 graines sur 16 détectées ternaires. Percussion hors rôles GMD : 0 % des coups. Accords du moteur non analysés : 0.

### Distance par couche et par source

| couche | `gmd` | `groove2groove` | `lmd` | couche | grille utilisateur |
|---|---|---|---|---|---|
| basse | — | 1,19 (19) | 1,44 (19) | **1,31** | 1,26 |
| comping | — | 1,11 (25) | 1,34 (25) | **1,23** | 1,18 |
| batterie | 1,07 (28) | 1,46 (28) | 1,82 (28) | **1,45** | 1,33 |
| mise en place, tempo, swing | 0,74 (9) | 0,74 (8) | 1,19 (6) | **0,89** | 0,91 |

Entre parenthèses : nombre de métriques comparées à cette source.

### Les plus grands écarts

1. **comping — tierce et septième ensemble** (écart : 9,63 × l'écart typique entre deux styles) : généré 0,92, cible 0,34 (groove2groove) ; valeur par source : groove2groove 0,34, lmd 0,08.
   Réglé par : `harmonium/profiles/gmd_blues_shuffle/profile.toml` → `accompaniment.chords.voicing` ('guide_tones') ; `harmonium/profiles/gmd_blues_shuffle/profile.toml` → `accompaniment.chords.color` (table de 4 champs) ; `harmonium/profiles/gmd_blues_shuffle/profile.toml` → `accompaniment.chords.spread.up_note_count` (3) ; `harmonium/profiles/gmd_blues_shuffle/profile.toml` → `accompaniment.chords.spread.max_spread_ratio` (0.4).
2. **mise en place, tempo, swing — batterie : écart à la grille, écart type** (écart : 7,69 × l'écart typique entre deux styles) : généré 6,86 ms, cible 41,7 ms (gmd) ; valeur par source : gmd 41,7.
   Réglé par : `harmonium/profiles/gmd_blues_shuffle/profile.toml` → `performance.tracks.PercussionHigh.voices` (6 entrées) ; `harmonium/profiles/gmd_blues_shuffle/profile.toml` → `performance.tracks.PercussionLow.voices` (1 entrées).
3. **comping — septième présente** (écart : 7,05 × l'écart typique entre deux styles) : généré 0,96, cible 0,45 (groove2groove) ; valeur par source : groove2groove 0,45, lmd 0,15.
   Réglé par : `harmonium/profiles/gmd_blues_shuffle/profile.toml` → `accompaniment.chords.voicing` ('guide_tones') ; `harmonium/profiles/gmd_blues_shuffle/profile.toml` → `accompaniment.chords.color` (table de 4 champs) ; `harmonium/profiles/gmd_blues_shuffle/profile.toml` → `accompaniment.chords.spread.up_note_count` (3) ; `harmonium/profiles/gmd_blues_shuffle/profile.toml` → `accompaniment.chords.spread.max_spread_ratio` (0.4).
4. **mise en place, tempo, swing — comping : écart à la grille, écart type** (écart : 4,05 × l'écart typique entre deux styles) : généré 4,17 ms, cible 41,4 ms (lmd) ; valeur par source : lmd 41,4.
   Réglé par : `harmonium/profiles/gmd_blues_shuffle/profile.toml` → `performance.tracks.Chords.offsets` (12 valeurs) ; `harmonium/profiles/gmd_blues_shuffle/profile.toml` → `performance.tracks.Chords.jitter` (0.02).
5. **mise en place, tempo, swing — comping − caisse claire, écart type** (écart : 3,56 × l'écart typique entre deux styles) : généré 3,10 ms, cible 14,2 ms (groove2groove) ; valeur par source : groove2groove 14,2.
   Réglé par : `harmonium/profiles/gmd_blues_shuffle/profile.toml` → `performance.tracks.Chords.offsets` (12 valeurs) ; `harmonium/profiles/gmd_blues_shuffle/profile.toml` → `performance.tracks.Chords.jitter` (0.02) ; `harmonium/profiles/gmd_blues_shuffle/profile.toml` → `performance.tracks.PercussionHigh.voices` (6 entrées).

Grille utilisateur, plus grands écarts : mise en place, tempo, swing — batterie : écart à la grille, écart type (7,73) ; comping — tierce et septième ensemble (6,20) ; comping — tierce présente (5,52) ; mise en place, tempo, swing — comping : écart à la grille, écart type (4,06) ; mise en place, tempo, swing — comping − caisse claire, écart type (3,55).

### Métriques : généré et références (grille par défaut)

Cellules : valeur de la source ; `d x` = distance de la distribution ou du vecteur au généré ; « écart » = moyenne des écarts normalisés sur les sources.


**basse**

| métrique | généré | `groove2groove` | `lmd` | écart |
|---|---|---|---|---|
| notes par mesure (moyenne) (notes) | 7,13 | 4,78 | 5,87 | 1,20 |
| probabilité d'attaque par pas | vecteur | d 0,20 | d 0,23 | 1,24 |
| mesures couvertes par les motifs x/. de la banque | 0,96 | 0,69 | 0,62 | 1,42 |
| répétition du rythme (retards 1, 2, 4, 8) | vecteur | d 0,23 | d 0,20 | 0,95 |
| répétition rythme + contour (retards 1, 2, 4, 8) | vecteur | d 0,05 | d 0,02 | 0,17 |
| degrés au premier temps | distribution | d 0,34 | d 0,29 | 1,52 |
| degrés aux autres temps | distribution | d 0,33 | d 0,39 | 1,26 |
| degrés hors temps | distribution | d 0,37 | d 0,32 | 1,67 |
| intervalle à la fondamentale | distribution | d 0,34 | d 0,29 | 1,49 |
| approche de l'accord suivant | distribution | d 0,28 | d 0,28 | 1,43 |
| arrivée sur un changement d'accord | distribution | d 0,36 | d 0,35 | 1,33 |
| intervalles mélodiques | distribution | d 0,45 | d 0,43 | 1,35 |
| registre, médiane (MIDI) | 41,0 | 36,0 | 40,0 | 0,80 |
| registre, étendue p5–p95 (demi-tons) | 18,0 | 15,0 | 33,0 | 2,29 |
| durée médiane (temps) | 0,64 | 0,49 | 0,40 | 0,76 |
| durée / temps jusqu'à l'attaque suivante, médiane | 1,00 | 0,78 | 0,83 | 1,96 |
| part de notes détachées (< 0,5) | 0,01 | 0,12 | 0,28 | 2,95 |
| vélocité moyenne (MIDI) | 88,3 | 77,2 | 95,4 | 0,89 |
| vélocité, écart type (MIDI) | 10,2 | 15,3 | 16,6 | 1,45 |

**comping**

| métrique | généré | `groove2groove` | `lmd` | écart |
|---|---|---|---|---|
| attaques par mesure (moyenne) (attaques) | 5,49 | 5,26 | 6,88 | 0,22 |
| probabilité d'attaque par pas | vecteur | d 0,07 | d 0,12 | 0,47 |
| mesures couvertes par les motifs x/. de la banque | 0,75 | 0,53 | 0,68 | 0,55 |
| part d'attaques hors temps | 0,44 | 0,50 | 0,50 | 0,64 |
| part d'anticipations (dernière croche) | 0,12 | 0,10 | 0,09 | 1,02 |
| répétition du rythme (retards 1, 2, 4, 8) | vecteur | d 0,04 | d 0,09 | 0,23 |
| répétition rythme + classes de hauteur (retards 1, 2, 4, 8) | vecteur | d 0,01 | d 0,03 | 0,23 |
| notes par attaque | distribution | d 0,32 | d 0,52 | 1,71 |
| étendue d'un voicing, médiane (demi-tons) | 9,00 | 7,00 | 7,00 | 0,69 |
| attaques multi-notes dans les empilements les plus vus de la banque | 0,38 | 0,46 | 0,59 | 1,11 |
| tierce présente | 0,95 | 0,53 | 0,43 | 4,00 |
| septième présente | 0,96 | 0,45 | 0,15 | 4,00 |
| fondamentale présente | 0,27 | 0,61 | 0,63 | 3,47 |
| tierce et septième ensemble | 0,92 | 0,34 | 0,08 | 4,00 |
| tension diatonique présente | 0,38 | 0,11 | 0,05 | 3,81 |
| intervalles à la fondamentale présents | distribution | d 1,26 | d 1,21 | 2,86 |
| registre moyen d'un voicing, médiane (MIDI) | 61,2 | 58,0 | 60,7 | 0,31 |
| note la plus grave, médiane (MIDI) | 56,0 | 53,0 | 55,0 | 0,36 |
| note la plus aiguë, médiane (MIDI) | 66,0 | 62,0 | 68,0 | 0,46 |
| durée médiane (temps) | 0,65 | 0,31 | 0,21 | 2,82 |
| durée / écart à l'attaque suivante, médiane | 0,98 | 0,70 | 0,62 | 1,65 |
| part d'attaques détachées (< 0,5) | 0,08 | 0,36 | 0,42 | 1,95 |
| vélocité moyenne (MIDI) | 73,1 | 59,1 | 83,1 | 1,01 |
| vélocité, écart type (MIDI) | 17,9 | 16,0 | 23,6 | 1,58 |
| notes fantômes (< 60 % de la médiane) | 0,04 | 0,03 | 0,02 | 0,97 |

**batterie**

| métrique | généré | `gmd` | `groove2groove` | `lmd` | écart |
|---|---|---|---|---|---|
| coups par mesure : kick (coups) | 3,43 | 4,98 | 1,26 | 0,51 | 2,34 |
| coups par mesure : snare (coups) | 6,17 | 8,02 | 2,58 | 1,98 | 2,53 |
| coups par mesure : sidestick (coups) | 0,09 | 0,16 | 0,13 | 0,25 | 0,10 |
| coups par mesure : hat_closed (coups) | 2,83 | 1,76 | 3,14 | 4,62 | 0,60 |
| coups par mesure : hat_pedal (coups) | 1,33 | 3,06 | 0,44 | 0,72 | 1,63 |
| coups par mesure : hat_open (coups) | 0,00 | 1,02 | 0,56 | 0,54 | 2,53 |
| coups par mesure : ride (coups) | 3,44 | 2,38 | 3,11 | 2,50 | 0,85 |
| coups par mesure : ride_bell (coups) | 0,00 | 0,11 | 0,01 | 0,00 | 0,35 |
| coups par mesure : crash (coups) | 0,00 | 0,24 | 0,06 | 0,18 | 0,54 |
| coups par mesure : tom (coups) | 1,37 | 0,84 | 0,11 | 0,10 | 2,95 |
| probabilité par pas : kick | vecteur | d 0,14 | d 0,18 | d 0,25 | 1,39 |
| probabilité par pas : snare | vecteur | d 0,10 | d 0,30 | d 0,35 | 1,54 |
| probabilité par pas : hat_closed | vecteur | d 0,10 | d 0,08 | d 0,21 | 0,67 |
| probabilité par pas : hat_pedal | vecteur | d 0,14 | d 0,08 | d 0,09 | 0,97 |
| probabilité par pas : hat_open | vecteur | d 0,10 | d 0,05 | d 0,04 | 1,92 |
| probabilité par pas : ride | vecteur | d 0,12 | d 0,10 | d 0,21 | 1,59 |
| rôle qui porte la pulsation | distribution | d 0,23 | d 0,20 | d 0,37 | 0,76 |
| figure de la pulsation | distribution | d 0,32 | d 0,17 | d 0,33 | 0,66 |
| mesures couvertes par les motifs de grosse caisse de la banque | 0,35 | 0,50 | 0,95 | 0,85 | 1,48 |
| mesures couvertes par les motifs de caisse claire de la banque | 0,24 | 0,38 | 0,74 | 0,77 | 1,87 |
| mesures couvertes par les couples grosse caisse / caisse claire de la banque | 0,00 | 0,19 | 0,59 | 0,71 | 1,89 |
| répétition du couple grosse caisse / caisse claire (retards 1, 2, 4, 8) | vecteur | d 0,05 | d 0,44 | d 0,52 | 1,70 |
| vélocité moyenne : kick (MIDI) | 82,3 | 49,7 | 77,7 | 108 | 1,17 |
| vélocité moyenne : snare (MIDI) | 84,0 | 55,2 | 71,7 | 94,6 | 1,21 |
| vélocité moyenne : hat_closed (MIDI) | 52,9 | 77,8 | 70,7 | 78,1 | 2,44 |
| vélocité moyenne : hat_pedal (MIDI) | 70,4 | 61,2 | 63,7 | 69,9 | 0,36 |
| vélocité moyenne : hat_open (MIDI) | — | 61,9 | 72,6 | 84,9 | — |
| vélocité moyenne : ride (MIDI) | 88,4 | 78,4 | 72,7 | 67,4 | 1,60 |
| vélocité moyenne : crash (MIDI) | — | 90,2 | 83,4 | 73,8 | — |
| vélocité moyenne : tom (MIDI) | 86,8 | 101 | 71,9 | 82,7 | 1,04 |

**mise en place, tempo, swing**

| métrique | généré | `gmd` | `groove2groove` | `lmd` | écart |
|---|---|---|---|---|---|
| tempo, médiane (BPM) | 113 | 112 | 110 | 126 | 0,21 |
| graines dans la plage p10–p90 de la référence | 0,88 | 0,80 | 0,80 | 0,80 | 0,47 |
| position de la croche retardée, médiane | 0,67 | 0,66 | 0,67 | 0,67 | 0,04 |
| pièces en grille ternaire | 1,00 | 0,60 | 1,00 | 1,00 | 0,37 |
| comping : écart à la grille, écart type (ms) | 4,17 | — | — | 41,4 | 4,00 |
| comping : écart à la grille, médiane (ms) | -7,48 | — | — | 0,00 | 2,33 |
| batterie : écart à la grille, écart type (ms) | 6,86 | 41,7 | — | — | 4,00 |
| batterie : écart à la grille, médiane (ms) | -10,0 | -8,65 | — | — | 0,27 |
| kick : écart médian à la grille (ms) | -14,9 | -6,70 | — | — | 2,04 |
| snare : écart médian à la grille (ms) | -10,1 | -5,80 | — | — | 0,67 |
| hat_closed : écart médian à la grille (ms) | -9,60 | -8,70 | — | — | 0,13 |
| basse − grosse caisse, médiane (ms) | 0,00 | — | 0,00 | — | 0,00 |
| basse − grosse caisse, écart type (ms) | 2,23 | — | 6,58 | — | 2,71 |
| comping − caisse claire, médiane (ms) | 2,19 | — | 0,00 | — | 0,76 |
| comping − caisse claire, écart type (ms) | 3,10 | — | 14,2 | — | 3,56 |

## `pop` — profil `gmd_pop`

Distance moyenne **1,12** (grille par défaut), 1,16 (grille utilisateur). Tempos générés 83–142 BPM, 0 graines sur 16 détectées ternaires. Percussion hors rôles GMD : 0 % des coups. Accords du moteur non analysés : 0.

### Distance par couche et par source

| couche | `gmd` | `groove2groove` | `lmd` | `pop909` | `rwc` | couche | grille utilisateur |
|---|---|---|---|---|---|---|---|
| basse | — | 0,81 (19) | 1,58 (19) | — | 0,90 (19) | **1,10** | 1,25 |
| comping | — | 1,26 (25) | 1,44 (25) | 1,21 (25) | 1,29 (25) | **1,30** | 1,41 |
| batterie | 0,67 (28) | 1,19 (28) | 1,35 (28) | — | 1,35 (28) | **1,14** | 1,04 |
| mise en place, tempo, swing | 0,46 (9) | 1,78 (10) | 0,63 (4) | 1,19 (4) | 0,65 (4) | **0,94** | 0,94 |

Entre parenthèses : nombre de métriques comparées à cette source.

### Les plus grands écarts

1. **comping — notes fantômes (< 60 % de la médiane)** (écart : 8,44 × l'écart typique entre deux styles) : généré 0,16, cible 0,08 (lmd) ; valeur par source : groove2groove 0,03, lmd 0,08, pop909 0,03, rwc 0,01.
   Réglé par : `harmonium/profiles/gmd_pop/profile.toml` → `accompaniment.chords.comping` (8 entrées).
2. **comping — tierce présente** (écart : 5,99 × l'écart typique entre deux styles) : généré 0,97, cible 0,54 (rwc) ; valeur par source : groove2groove 0,53, lmd 0,51, pop909 0,32, rwc 0,54.
   Réglé par : `harmonium/profiles/gmd_pop/profile.toml` → `accompaniment.chords.voicing` ('close_triad') ; `harmonium/profiles/gmd_pop/profile.toml` → `accompaniment.chords.color` (table de 3 champs).
3. **mise en place, tempo, swing — comping − caisse claire, écart type** (écart : 4,23 × l'écart typique entre deux styles) : généré 5,90 ms, cible 19,1 ms (groove2groove) ; valeur par source : groove2groove 19,1.
   Réglé par : `harmonium/profiles/gmd_pop/profile.toml` → `performance.tracks.Chords.offsets` (16 valeurs) ; `harmonium/profiles/gmd_pop/profile.toml` → `performance.tracks.Chords.jitter` (0.02) ; `harmonium/profiles/gmd_pop/profile.toml` → `performance.tracks.PercussionHigh.voices` (6 entrées).
4. **mise en place, tempo, swing — comping : écart à la grille, médiane** (écart : 4,14 × l'écart typique entre deux styles) : généré -13,3 ms, cible 0,00 ms (groove2groove) ; valeur par source : groove2groove 0,00.
   Réglé par : `harmonium/profiles/gmd_pop/profile.toml` → `performance.tracks.Chords.offsets` (16 valeurs) ; `harmonium/profiles/gmd_pop/profile.toml` → `performance.tracks.Chords.jitter` (0.02).
5. **batterie — coups par mesure : ride_bell** (écart : 4,00 × l'écart typique entre deux styles) : généré 0,72 coups, cible 0,46 coups (gmd) ; valeur par source : gmd 0,46, groove2groove 0,26, lmd 0,16, rwc 0,15.
   Réglé par : `harmonium/profiles/gmd_pop/percussion.toml` → `patterns` (20 entrées) ; `harmonium/profiles/gmd_pop/percussion.toml` → `phrases` (36 entrées) ; `harmonium/profiles/gmd_pop/percussion.toml` → `voices` (10 entrées (kick, bell, hat, pedal, ride, sidestick…)) ; `harmonium/profiles/gmd_pop/dynamics.toml` → `percussion_intensity` ([[0.0, -1.0], [0.5, 0.0], [1.0, 1.0]]) ; `harmonium/profiles/gmd_pop/dynamics.toml` → `density_percussion` ([[0.0, -1.0], [0.5, 0.0], [1.0, 1.0]]) ; `harmonium/profiles/gmd_pop/session.toml` → `variants[group=kit]` (4 entrées (standard, room, electronique, 808)).

Grille utilisateur, plus grands écarts : comping — tierce et septième ensemble (8,41) ; comping — notes fantômes (< 60 % de la médiane) (6,62) ; comping — tierce présente (6,14) ; batterie — coups par mesure : ride_bell (4,43) ; mise en place, tempo, swing — comping − caisse claire, écart type (4,25).

### Métriques : généré et références (grille par défaut)

Cellules : valeur de la source ; `d x` = distance de la distribution ou du vecteur au généré ; « écart » = moyenne des écarts normalisés sur les sources.


**basse**

| métrique | généré | `groove2groove` | `lmd` | `rwc` | écart |
|---|---|---|---|---|---|
| notes par mesure (moyenne) (notes) | 5,24 | 4,23 | 6,58 | 6,74 | 0,86 |
| probabilité d'attaque par pas | vecteur | d 0,16 | d 0,17 | d 0,19 | 1,01 |
| mesures couvertes par les motifs x/. de la banque | 0,35 | 0,35 | 0,40 | 0,34 | 0,33 |
| répétition du rythme (retards 1, 2, 4, 8) | vecteur | d 0,08 | d 0,26 | d 0,21 | 0,84 |
| répétition rythme + contour (retards 1, 2, 4, 8) | vecteur | d 0,06 | d 0,12 | d 0,11 | 0,46 |
| degrés au premier temps | distribution | d 0,29 | d 0,38 | d 0,38 | 1,72 |
| degrés aux autres temps | distribution | d 0,38 | d 0,44 | d 0,44 | 1,48 |
| degrés hors temps | distribution | d 0,40 | d 0,41 | d 0,44 | 2,00 |
| intervalle à la fondamentale | distribution | d 0,37 | d 0,42 | d 0,44 | 1,92 |
| approche de l'accord suivant | distribution | d 0,16 | d 0,11 | d 0,15 | 0,71 |
| arrivée sur un changement d'accord | distribution | d 0,34 | d 0,42 | d 0,45 | 1,52 |
| intervalles mélodiques | distribution | d 0,32 | d 0,39 | d 0,29 | 1,02 |
| registre, médiane (MIDI) | 36,0 | 36,0 | 39,0 | 36,0 | 0,27 |
| registre, étendue p5–p95 (demi-tons) | 19,0 | 17,0 | 42,0 | 20,0 | 1,59 |
| durée médiane (temps) | 0,50 | 0,46 | 0,39 | 0,42 | 0,30 |
| durée / temps jusqu'à l'attaque suivante, médiane | 0,99 | 0,80 | 0,85 | 0,88 | 1,47 |
| part de notes détachées (< 0,5) | 0,01 | 0,21 | 0,25 | 0,10 | 2,91 |
| vélocité moyenne (MIDI) | 86,9 | 78,4 | 94,7 | 110 | 1,27 |
| vélocité, écart type (MIDI) | 13,2 | 14,3 | 24,6 | 12,0 | 1,17 |

**comping**

| métrique | généré | `groove2groove` | `lmd` | `pop909` | `rwc` | écart |
|---|---|---|---|---|---|---|
| attaques par mesure (moyenne) (attaques) | 4,24 | 7,40 | 8,25 | 8,24 | 7,34 | 0,98 |
| probabilité d'attaque par pas | vecteur | d 0,20 | d 0,26 | d 0,26 | d 0,21 | 1,15 |
| mesures couvertes par les motifs x/. de la banque | 0,67 | 0,30 | 0,36 | 0,43 | 0,39 | 0,81 |
| part d'attaques hors temps | 0,36 | 0,58 | 0,60 | 0,58 | 0,59 | 2,38 |
| part d'anticipations (dernière croche) | 0,12 | 0,11 | 0,13 | 0,11 | 0,13 | 0,42 |
| répétition du rythme (retards 1, 2, 4, 8) | vecteur | d 0,13 | d 0,10 | d 0,15 | d 0,15 | 0,48 |
| répétition rythme + classes de hauteur (retards 1, 2, 4, 8) | vecteur | d 0,03 | d 0,10 | d 0,03 | d 0,14 | 0,84 |
| notes par attaque | distribution | d 0,64 | d 0,66 | d 0,81 | d 0,48 | 2,63 |
| étendue d'un voicing, médiane (demi-tons) | 14,0 | 5,00 | 9,00 | 0,00 | 8,00 | 2,73 |
| attaques multi-notes dans les empilements les plus vus de la banque | 0,46 | 0,45 | 0,38 | 0,62 | 0,61 | 0,37 |
| tierce présente | 0,97 | 0,53 | 0,51 | 0,32 | 0,54 | 4,00 |
| septième présente | 0,00 | 0,42 | 0,13 | 0,03 | 0,22 | 2,02 |
| fondamentale présente | 0,97 | 0,48 | 0,68 | 0,55 | 0,68 | 3,45 |
| tierce et septième ensemble | 0,00 | 0,29 | 0,08 | 0,01 | 0,16 | 1,85 |
| tension diatonique présente | 0,11 | 0,09 | 0,10 | 0,03 | 0,10 | 0,46 |
| intervalles à la fondamentale présents | distribution | d 1,00 | d 0,70 | d 0,82 | d 0,73 | 1,87 |
| registre moyen d'un voicing, médiane (MIDI) | 63,7 | 60,0 | 58,0 | 57,0 | 59,3 | 0,84 |
| note la plus grave, médiane (MIDI) | 57,0 | 56,0 | 51,0 | 55,0 | 55,0 | 0,49 |
| note la plus aiguë, médiane (MIDI) | 71,0 | 63,0 | 65,0 | 59,0 | 64,0 | 1,26 |
| durée médiane (temps) | 0,50 | 0,38 | 0,35 | 0,59 | 0,33 | 0,96 |
| durée / écart à l'attaque suivante, médiane | 1,00 | 0,96 | 0,96 | 1,28 | 0,92 | 0,57 |
| part d'attaques détachées (< 0,5) | 0,03 | 0,21 | 0,23 | 0,10 | 0,28 | 1,11 |
| vélocité moyenne (MIDI) | 71,6 | 56,9 | 84,7 | 81,5 | 95,0 | 1,29 |
| vélocité, écart type (MIDI) | 16,1 | 16,4 | 25,3 | 16,2 | 16,1 | 0,99 |
| notes fantômes (< 60 % de la médiane) | 0,16 | 0,03 | 0,08 | 0,03 | 0,01 | 4,00 |

**batterie**

| métrique | généré | `gmd` | `groove2groove` | `lmd` | `rwc` | écart |
|---|---|---|---|---|---|---|
| coups par mesure : kick (coups) | 2,35 | 2,76 | 1,48 | 2,09 | 2,43 | 0,43 |
| coups par mesure : snare (coups) | 2,53 | 2,68 | 2,33 | 2,36 | 3,09 | 0,21 |
| coups par mesure : sidestick (coups) | 0,00 | 0,13 | 0,51 | 0,28 | 0,13 | 0,30 |
| coups par mesure : hat_closed (coups) | 2,83 | 4,47 | 4,76 | 4,92 | 5,14 | 1,13 |
| coups par mesure : hat_pedal (coups) | 1,67 | 1,05 | 0,84 | 0,91 | 0,23 | 1,38 |
| coups par mesure : hat_open (coups) | 0,00 | 0,31 | 0,42 | 0,65 | 1,20 | 2,24 |
| coups par mesure : ride (coups) | 2,79 | 1,04 | 0,97 | 0,83 | 0,41 | 2,16 |
| coups par mesure : ride_bell (coups) | 0,72 | 0,46 | 0,26 | 0,16 | 0,15 | 3,56 |
| coups par mesure : crash (coups) | 0,00 | 0,23 | 0,07 | 0,52 | 0,40 | 1,02 |
| coups par mesure : tom (coups) | 0,15 | 0,60 | 0,19 | 0,54 | 0,27 | 0,72 |
| probabilité par pas : kick | vecteur | d 0,05 | d 0,10 | d 0,10 | d 0,08 | 0,61 |
| probabilité par pas : snare | vecteur | d 0,09 | d 0,06 | d 0,06 | d 0,08 | 0,46 |
| probabilité par pas : hat_closed | vecteur | d 0,13 | d 0,14 | d 0,13 | d 0,15 | 0,70 |
| probabilité par pas : hat_pedal | vecteur | d 0,06 | d 0,10 | d 0,12 | d 0,10 | 0,86 |
| probabilité par pas : hat_open | vecteur | d 0,02 | d 0,03 | d 0,04 | d 0,08 | 1,31 |
| probabilité par pas : ride | vecteur | d 0,12 | d 0,14 | d 0,14 | d 0,15 | 1,51 |
| rôle qui porte la pulsation | distribution | d 0,34 | d 0,41 | d 0,47 | d 0,53 | 1,26 |
| figure de la pulsation | distribution | d 0,24 | d 0,33 | d 0,30 | d 0,24 | 0,68 |
| mesures couvertes par les motifs de grosse caisse de la banque | 0,68 | 0,58 | 0,73 | 0,68 | 0,65 | 0,54 |
| mesures couvertes par les motifs de caisse claire de la banque | 0,75 | 0,63 | 0,72 | 0,75 | 0,74 | 0,75 |
| mesures couvertes par les couples grosse caisse / caisse claire de la banque | 0,51 | 0,33 | 0,47 | 0,45 | 0,36 | 0,95 |
| répétition du couple grosse caisse / caisse claire (retards 1, 2, 4, 8) | vecteur | d 0,05 | d 0,36 | d 0,42 | d 0,32 | 1,45 |
| vélocité moyenne : kick (MIDI) | 86,5 | 52,1 | 74,8 | 104 | 104 | 1,13 |
| vélocité moyenne : snare (MIDI) | 87,3 | 86,2 | 70,5 | 94,2 | 93,8 | 0,55 |
| vélocité moyenne : hat_closed (MIDI) | 68,4 | 72,3 | 65,9 | 84,0 | 84,9 | 1,04 |
| vélocité moyenne : hat_pedal (MIDI) | 63,3 | 61,4 | 67,7 | 80,2 | 94,3 | 0,90 |
| vélocité moyenne : hat_open (MIDI) | — | 76,3 | 73,4 | 89,0 | 90,1 | — |
| vélocité moyenne : ride (MIDI) | 77,6 | 59,5 | 72,7 | 81,5 | 89,8 | 1,00 |
| vélocité moyenne : crash (MIDI) | — | 86,8 | 51,9 | 73,0 | 90,9 | — |
| vélocité moyenne : tom (MIDI) | 87,5 | 90,3 | 62,7 | 95,6 | 93,4 | 0,97 |

**mise en place, tempo, swing**

| métrique | généré | `gmd` | `groove2groove` | `lmd` | `pop909` | `rwc` | écart |
|---|---|---|---|---|---|---|---|
| tempo, médiane (BPM) | 135 | 138 | 100 | 109 | 73,0 | 119 | 1,08 |
| graines dans la plage p10–p90 de la référence | 0,88 | 0,80 | 0,80 | 0,80 | 0,80 | 0,80 | 1,32 |
| position de la croche retardée, médiane | 0,47 | 0,49 | 0,50 | 0,50 | 0,50 | 0,50 | 0,36 |
| pièces en grille ternaire | 0,00 | 0,13 | 0,29 | 0,07 | 0,03 | 0,06 | 0,32 |
| comping : écart à la grille, écart type (ms) | 3,96 | — | 29,0 | — | — | — | 2,72 |
| comping : écart à la grille, médiane (ms) | -13,3 | — | 0,00 | — | — | — | 4,00 |
| batterie : écart à la grille, écart type (ms) | 9,06 | 24,9 | — | — | — | — | 3,50 |
| batterie : écart à la grille, médiane (ms) | -16,0 | -15,2 | — | — | — | — | 0,16 |
| kick : écart médian à la grille (ms) | -18,5 | -17,6 | — | — | — | — | 0,22 |
| snare : écart médian à la grille (ms) | -15,9 | -14,1 | — | — | — | — | 0,28 |
| hat_closed : écart médian à la grille (ms) | -15,1 | -14,2 | — | — | — | — | 0,13 |
| basse − grosse caisse, médiane (ms) | 0,00 | — | 0,00 | — | — | — | 0,00 |
| basse − grosse caisse, écart type (ms) | 5,05 | — | 7,57 | — | — | — | 1,57 |
| comping − caisse claire, médiane (ms) | 1,42 | — | 0,00 | — | — | — | 0,50 |
| comping − caisse claire, écart type (ms) | 5,90 | — | 19,1 | — | — | — | 4,00 |

## `rock` — profil `gmd_rock`

Distance moyenne **1,05** (grille par défaut), 1,08 (grille utilisateur). Tempos générés 90–129 BPM, 0 graines sur 16 détectées ternaires. Percussion hors rôles GMD : 0 % des coups. Accords du moteur non analysés : 0.

### Distance par couche et par source

| couche | `gmd` | `groove2groove` | `guitarset` | `lmd` | `rwc` | couche | grille utilisateur |
|---|---|---|---|---|---|---|---|
| basse | — | 1,07 (19) | — | 1,50 (19) | 1,16 (19) | **1,24** | 1,26 |
| comping | — | 0,94 (25) | 0,84 (22) | 0,96 (25) | 1,10 (25) | **0,96** | 1,16 |
| batterie | 0,69 (28) | 1,16 (28) | — | 1,47 (28) | 1,31 (26) | **1,16** | 1,03 |
| mise en place, tempo, swing | 0,56 (9) | 0,94 (10) | 1,47 (6) | 0,42 (4) | 0,87 (4) | **0,85** | 0,86 |

Entre parenthèses : nombre de métriques comparées à cette source.

### Les plus grands écarts

1. **mise en place, tempo, swing — batterie : écart à la grille, écart type** (écart : 4,56 × l'écart typique entre deux styles) : généré 9,69 ms, cible 30,4 ms (gmd) ; valeur par source : gmd 30,4.
   Réglé par : `harmonium/profiles/gmd_rock/profile.toml` → `performance.tracks.PercussionHigh.voices` (8 entrées) ; `harmonium/profiles/gmd_rock/profile.toml` → `performance.tracks.PercussionLow.voices` (1 entrées).
2. **comping — fondamentale présente** (écart : 3,85 × l'écart typique entre deux styles) : généré 0,98, cible 0,75 (guitarset) ; valeur par source : groove2groove 0,55, guitarset 0,75, lmd 0,64, rwc 0,44.
   Réglé par : `harmonium/profiles/gmd_rock/profile.toml` → `accompaniment.chords.voicing` ('close_triad') ; `harmonium/profiles/gmd_rock/profile.toml` → `accompaniment.chords.note_count` (4) ; `harmonium/profiles/gmd_rock/profile.toml` → `accompaniment.chords.color` (table de 3 champs) ; `harmonium/profiles/gmd_rock/profile.toml` → `accompaniment.chords.spread.up_note_count` (3) ; `harmonium/profiles/gmd_rock/profile.toml` → `accompaniment.chords.spread.max_spread_ratio` (0.4).
3. **mise en place, tempo, swing — comping − caisse claire, écart type** (écart : 3,75 × l'écart typique entre deux styles) : généré 6,18 ms, cible 17,9 ms (groove2groove) ; valeur par source : groove2groove 17,9.
   Réglé par : `harmonium/profiles/gmd_rock/profile.toml` → `performance.tracks.Chords.offsets` (16 valeurs) ; `harmonium/profiles/gmd_rock/profile.toml` → `performance.tracks.Chords.jitter` (0.02) ; `harmonium/profiles/gmd_rock/profile.toml` → `performance.tracks.PercussionHigh.voices` (8 entrées).
4. **basse — registre, étendue p5–p95** (écart : 3,65 × l'écart typique entre deux styles) : généré 10,0 demi-tons, cible 14,0 demi-tons (groove2groove) ; valeur par source : groove2groove 14,0, lmd 39,0, rwc 20,0.
   Réglé par : `harmonium/profiles/gmd_rock/profile.toml` → `accompaniment.bass.low` (28) ; `harmonium/profiles/gmd_rock/profile.toml` → `accompaniment.bass.high` (39).
5. **batterie — coups par mesure : hat_open** (écart : 3,31 × l'écart typique entre deux styles) : généré 0,00 coups, cible 0,77 coups (gmd) ; valeur par source : gmd 0,77, groove2groove 0,85, lmd 0,83, rwc 1,25.
   Réglé par : `harmonium/profiles/gmd_rock/percussion.toml` → `patterns` (22 entrées) ; `harmonium/profiles/gmd_rock/percussion.toml` → `phrases` (42 entrées) ; `harmonium/profiles/gmd_rock/percussion.toml` → `voices` (9 entrées (kick, hat, open, pedal, ride, snare…)) ; `harmonium/profiles/gmd_rock/dynamics.toml` → `percussion_intensity` ([[0.0, -1.0], [0.5, 0.0], [1.0, 1.0]]) ; `harmonium/profiles/gmd_rock/dynamics.toml` → `density_percussion` ([[0.0, -1.0], [0.5, 0.0], [1.0, 1.0]]) ; `harmonium/profiles/gmd_rock/session.toml` → `variants[group=kit]` (3 entrées (room, standard, power)).

Grille utilisateur, plus grands écarts : comping — tierce et septième ensemble (7,68) ; comping — tierce présente (6,17) ; mise en place, tempo, swing — batterie : écart à la grille, écart type (4,69) ; mise en place, tempo, swing — comping − caisse claire, écart type (3,79) ; batterie — coups par mesure : hat_open (3,31).

### Métriques : généré et références (grille par défaut)

Cellules : valeur de la source ; `d x` = distance de la distribution ou du vecteur au généré ; « écart » = moyenne des écarts normalisés sur les sources.


**basse**

| métrique | généré | `groove2groove` | `lmd` | `rwc` | écart |
|---|---|---|---|---|---|
| notes par mesure (moyenne) (notes) | 6,36 | 5,04 | 6,27 | 8,66 | 0,82 |
| probabilité d'attaque par pas | vecteur | d 0,14 | d 0,12 | d 0,21 | 0,90 |
| mesures couvertes par les motifs x/. de la banque | 0,92 | 0,39 | 0,45 | 0,50 | 1,59 |
| répétition du rythme (retards 1, 2, 4, 8) | vecteur | d 0,15 | d 0,04 | d 0,08 | 0,40 |
| répétition rythme + contour (retards 1, 2, 4, 8) | vecteur | d 0,11 | d 0,11 | d 0,07 | 0,45 |
| degrés au premier temps | distribution | d 0,32 | d 0,40 | d 0,72 | 2,33 |
| degrés aux autres temps | distribution | d 0,40 | d 0,50 | d 0,82 | 2,02 |
| degrés hors temps | distribution | d 0,42 | d 0,50 | d 0,65 | 2,53 |
| intervalle à la fondamentale | distribution | d 0,39 | d 0,48 | d 0,70 | 2,47 |
| approche de l'accord suivant | distribution | d 0,27 | d 0,24 | d 0,37 | 1,51 |
| arrivée sur un changement d'accord | distribution | d 0,37 | d 0,46 | d 0,72 | 1,94 |
| intervalles mélodiques | distribution | d 0,32 | d 0,40 | d 0,19 | 0,93 |
| registre, médiane (MIDI) | 33,0 | 36,0 | 38,0 | 36,0 | 0,97 |
| registre, étendue p5–p95 (demi-tons) | 10,0 | 14,0 | 39,0 | 20,0 | 2,52 |
| durée médiane (temps) | 0,50 | 0,44 | 0,43 | 0,42 | 0,27 |
| durée / temps jusqu'à l'attaque suivante, médiane | 1,00 | 0,82 | 0,90 | 1,00 | 0,94 |
| part de notes détachées (< 0,5) | 0,00 | 0,15 | 0,20 | 0,03 | 1,99 |
| vélocité moyenne (MIDI) | 90,1 | 84,5 | 97,4 | 103 | 0,83 |
| vélocité, écart type (MIDI) | 11,3 | 14,3 | 22,8 | 14,2 | 1,48 |

**comping**

| métrique | généré | `groove2groove` | `guitarset` | `lmd` | `rwc` | écart |
|---|---|---|---|---|---|---|
| attaques par mesure (moyenne) (attaques) | 4,37 | 6,36 | 9,66 | 7,81 | 5,56 | 0,82 |
| probabilité d'attaque par pas | vecteur | d 0,14 | d 0,33 | d 0,21 | d 0,13 | 1,02 |
| mesures couvertes par les motifs x/. de la banque | 0,73 | 0,29 | 0,34 | 0,41 | 0,43 | 0,87 |
| part d'attaques hors temps | 0,34 | 0,53 | 0,59 | 0,56 | 0,53 | 2,26 |
| part d'anticipations (dernière croche) | 0,10 | 0,11 | 0,14 | 0,12 | 0,14 | 1,52 |
| répétition du rythme (retards 1, 2, 4, 8) | vecteur | d 0,15 | d 0,24 | d 0,07 | d 0,05 | 0,45 |
| répétition rythme + classes de hauteur (retards 1, 2, 4, 8) | vecteur | d 0,04 | d 0,05 | d 0,09 | d 0,10 | 0,77 |
| notes par attaque | distribution | d 0,59 | d 0,65 | d 0,64 | d 0,79 | 2,71 |
| étendue d'un voicing, médiane (demi-tons) | 12,0 | 7,00 | 7,00 | 8,00 | 7,00 | 1,65 |
| attaques multi-notes dans les empilements les plus vus de la banque | 0,51 | 0,43 | 0,70 | 0,44 | 1,00 | 0,89 |
| tierce présente | 0,50 | 0,51 | 0,39 | 0,50 | 0,43 | 0,58 |
| septième présente | 0,00 | 0,42 | 0,04 | 0,15 | 0,29 | 2,29 |
| fondamentale présente | 0,98 | 0,55 | 0,75 | 0,64 | 0,44 | 3,43 |
| tierce et septième ensemble | 0,00 | 0,30 | 0,02 | 0,09 | 0,25 | 2,23 |
| tension diatonique présente | 0,04 | 0,10 | 0,12 | 0,09 | 0,09 | 0,77 |
| intervalles à la fondamentale présents | distribution | d 0,93 | d 0,49 | d 0,65 | d 1,24 | 1,91 |
| registre moyen d'un voicing, médiane (MIDI) | 58,3 | 59,0 | 55,3 | 56,8 | 48,3 | 0,63 |
| note la plus grave, médiane (MIDI) | 52,0 | 55,0 | 50,0 | 50,0 | 45,0 | 0,62 |
| note la plus aiguë, médiane (MIDI) | 64,0 | 64,0 | 60,0 | 64,0 | 53,0 | 0,57 |
| durée médiane (temps) | 0,50 | 0,45 | 0,48 | 0,42 | 0,50 | 0,27 |
| durée / écart à l'attaque suivante, médiane | 1,00 | 0,96 | 1,02 | 0,98 | 0,99 | 0,12 |
| part d'attaques détachées (< 0,5) | 0,00 | 0,20 | 0,04 | 0,20 | 0,08 | 0,83 |
| vélocité moyenne (MIDI) | 82,3 | 65,3 | — | 88,4 | 103 | 1,24 |
| vélocité, écart type (MIDI) | 16,2 | 18,6 | — | 23,5 | 17,9 | 1,57 |
| notes fantômes (< 60 % de la médiane) | 0,04 | 0,03 | — | 0,05 | 0,04 | 0,49 |

**batterie**

| métrique | généré | `gmd` | `groove2groove` | `lmd` | `rwc` | écart |
|---|---|---|---|---|---|---|
| coups par mesure : kick (coups) | 2,25 | 3,60 | 1,63 | 1,93 | 2,97 | 0,80 |
| coups par mesure : snare (coups) | 4,64 | 3,72 | 2,92 | 2,45 | 3,61 | 1,16 |
| coups par mesure : sidestick (coups) | 0,00 | 0,09 | 0,29 | 0,23 | 0,01 | 0,18 |
| coups par mesure : hat_closed (coups) | 2,44 | 2,88 | 4,91 | 4,32 | 3,51 | 0,83 |
| coups par mesure : hat_pedal (coups) | 0,80 | 1,75 | 0,73 | 0,64 | 0,08 | 0,72 |
| coups par mesure : hat_open (coups) | 0,00 | 0,77 | 0,85 | 0,83 | 1,25 | 3,19 |
| coups par mesure : ride (coups) | 2,98 | 2,51 | 1,34 | 0,99 | 0,96 | 1,67 |
| coups par mesure : ride_bell (coups) | 0,00 | 0,18 | 0,23 | 0,15 | 0,00 | 1,21 |
| coups par mesure : crash (coups) | 0,00 | 0,55 | 0,15 | 0,54 | 0,74 | 1,66 |
| coups par mesure : tom (coups) | 1,40 | 1,45 | 0,34 | 0,54 | 0,36 | 2,17 |
| probabilité par pas : kick | vecteur | d 0,09 | d 0,06 | d 0,05 | d 0,10 | 0,54 |
| probabilité par pas : snare | vecteur | d 0,08 | d 0,11 | d 0,14 | d 0,18 | 0,80 |
| probabilité par pas : hat_closed | vecteur | d 0,06 | d 0,18 | d 0,13 | d 0,16 | 0,67 |
| probabilité par pas : hat_pedal | vecteur | d 0,07 | d 0,06 | d 0,07 | d 0,05 | 0,57 |
| probabilité par pas : hat_open | vecteur | d 0,04 | d 0,05 | d 0,05 | d 0,08 | 1,75 |
| probabilité par pas : ride | vecteur | d 0,08 | d 0,13 | d 0,14 | d 0,13 | 1,31 |
| rôle qui porte la pulsation | distribution | d 0,13 | d 0,37 | d 0,39 | d 0,38 | 0,91 |
| figure de la pulsation | distribution | d 0,33 | d 0,13 | d 0,07 | d 0,26 | 0,48 |
| mesures couvertes par les motifs de grosse caisse de la banque | 0,42 | 0,31 | 0,77 | 0,72 | 0,40 | 1,06 |
| mesures couvertes par les motifs de caisse claire de la banque | 0,56 | 0,46 | 0,61 | 0,74 | 0,68 | 0,50 |
| mesures couvertes par les couples grosse caisse / caisse claire de la banque | 0,17 | 0,11 | 0,39 | 0,47 | — | 0,84 |
| répétition du couple grosse caisse / caisse claire (retards 1, 2, 4, 8) | vecteur | d 0,07 | d 0,31 | d 0,47 | d 0,41 | 1,58 |
| vélocité moyenne : kick (MIDI) | 101 | 70,5 | 84,9 | 105 | 93,2 | 0,82 |
| vélocité moyenne : snare (MIDI) | 85,7 | 81,2 | 81,4 | 100 | 102 | 0,70 |
| vélocité moyenne : hat_closed (MIDI) | 63,1 | 74,8 | 74,0 | 83,6 | 67,3 | 1,28 |
| vélocité moyenne : hat_pedal (MIDI) | 78,3 | 74,5 | 77,9 | 86,8 | — | 0,28 |
| vélocité moyenne : hat_open (MIDI) | — | 66,8 | 78,8 | 91,2 | 86,7 | — |
| vélocité moyenne : ride (MIDI) | 77,9 | 71,2 | 83,4 | 91,9 | 81,8 | 0,77 |
| vélocité moyenne : crash (MIDI) | — | 85,0 | 90,0 | 92,8 | 98,5 | — |
| vélocité moyenne : tom (MIDI) | 80,8 | 81,9 | 66,0 | 97,0 | 90,7 | 0,98 |

**mise en place, tempo, swing**

| métrique | généré | `gmd` | `groove2groove` | `guitarset` | `lmd` | `rwc` | écart |
|---|---|---|---|---|---|---|---|
| tempo, médiane (BPM) | 106 | 100 | 117 | 124 | 116 | 120 | 0,44 |
| graines dans la plage p10–p90 de la référence | 1,00 | 0,80 | 0,80 | 0,80 | 0,80 | 0,80 | 1,18 |
| position de la croche retardée, médiane | 0,52 | 0,52 | 0,50 | 0,55 | 0,50 | 0,50 | 0,23 |
| pièces en grille ternaire | 0,00 | 0,13 | 0,05 | 0,08 | 0,08 | 0,00 | 0,19 |
| comping : écart à la grille, écart type (ms) | 1,85 | — | 21,3 | 27,4 | — | — | 2,45 |
| comping : écart à la grille, médiane (ms) | -5,21 | — | 0,00 | 8,14 | — | — | 2,81 |
| batterie : écart à la grille, écart type (ms) | 9,69 | 30,4 | — | — | — | — | 4,00 |
| batterie : écart à la grille, médiane (ms) | -2,27 | -3,41 | — | — | — | — | 0,22 |
| kick : écart médian à la grille (ms) | -4,10 | -6,10 | — | — | — | — | 0,50 |
| snare : écart médian à la grille (ms) | -3,00 | -3,70 | — | — | — | — | 0,11 |
| hat_closed : écart médian à la grille (ms) | -7,40 | -7,40 | — | — | — | — | 0,00 |
| basse − grosse caisse, médiane (ms) | 0,00 | — | 0,00 | — | — | — | 0,00 |
| basse − grosse caisse, écart type (ms) | 6,04 | — | 6,32 | — | — | — | 0,17 |
| comping − caisse claire, médiane (ms) | -1,36 | — | 0,00 | — | — | — | 0,47 |
| comping − caisse claire, écart type (ms) | 6,18 | — | 17,9 | — | — | — | 3,75 |

## `soul` — profil `gmd_soul`

Distance moyenne **1,03** (grille par défaut), 1,02 (grille utilisateur). Tempos générés 80–105 BPM, 0 graines sur 16 détectées ternaires. Percussion hors rôles GMD : 0 % des coups. Accords du moteur non analysés : 0.

### Distance par couche et par source

| couche | `gmd` | `groove2groove` | `lmd` | couche | grille utilisateur |
|---|---|---|---|---|---|
| basse | — | 1,01 (19) | 1,55 (19) | **1,28** | 1,37 |
| comping | — | 1,13 (25) | 1,17 (25) | **1,15** | 1,14 |
| batterie | 1,15 (28) | 1,08 (28) | 1,24 (28) | **1,16** | 1,06 |
| mise en place, tempo, swing | 0,55 (9) | 0,54 (4) | 0,52 (4) | **0,54** | 0,50 |

Entre parenthèses : nombre de métriques comparées à cette source.

### Les plus grands écarts

1. **comping — tierce et septième ensemble** (écart : 8,46 × l'écart typique entre deux styles) : généré 0,91, cible 0,38 (groove2groove) ; valeur par source : groove2groove 0,38, lmd 0,19.
   Réglé par : `harmonium/profiles/gmd_soul/profile.toml` → `accompaniment.chords.voicing` ('drop2') ; `harmonium/profiles/gmd_soul/profile.toml` → `accompaniment.chords.color` (table de 5 champs).
2. **comping — septième présente** (écart : 6,22 × l'écart typique entre deux styles) : généré 0,94, cible 0,49 (groove2groove) ; valeur par source : groove2groove 0,49, lmd 0,23.
   Réglé par : `harmonium/profiles/gmd_soul/profile.toml` → `accompaniment.chords.voicing` ('drop2') ; `harmonium/profiles/gmd_soul/profile.toml` → `accompaniment.chords.color` (table de 5 champs).
3. **mise en place, tempo, swing — batterie : écart à la grille, écart type** (écart : 4,49 × l'écart typique entre deux styles) : généré 7,77 ms, cible 28,1 ms (gmd) ; valeur par source : gmd 28,1.
   Réglé par : `harmonium/profiles/gmd_soul/profile.toml` → `performance.tracks.PercussionHigh.voices` (9 entrées) ; `harmonium/profiles/gmd_soul/profile.toml` → `performance.tracks.PercussionLow.voices` (1 entrées).
4. **basse — part de notes détachées (< 0,5)** (écart : 3,48 × l'écart typique entre deux styles) : généré 0,01, cible 0,20 (lmd) ; valeur par source : groove2groove 0,24, lmd 0,20.
   Réglé par : `harmonium/profiles/gmd_soul/profile.toml` → `accompaniment.bass.motifs` (5 entrées) ; `harmonium/profiles/gmd_soul/profile.toml` → `accompaniment.bass.templates` (1 entrées).
5. **basse — registre, étendue p5–p95** (écart : 3,44 × l'écart typique entre deux styles) : généré 19,0 demi-tons, cible 14,0 demi-tons (groove2groove) ; valeur par source : groove2groove 14,0, lmd 41,0.
   Réglé par : `harmonium/profiles/gmd_soul/profile.toml` → `accompaniment.bass.low` (28) ; `harmonium/profiles/gmd_soul/profile.toml` → `accompaniment.bass.high` (39).

Grille utilisateur, plus grands écarts : comping — tierce et septième ensemble (6,20) ; comping — tension diatonique présente (5,32) ; mise en place, tempo, swing — batterie : écart à la grille, écart type (4,52) ; basse — registre, étendue p5–p95 (3,44) ; basse — part de notes détachées (< 0,5) (3,34).

### Métriques : généré et références (grille par défaut)

Cellules : valeur de la source ; `d x` = distance de la distribution ou du vecteur au généré ; « écart » = moyenne des écarts normalisés sur les sources.


**basse**

| métrique | généré | `groove2groove` | `lmd` | écart |
|---|---|---|---|---|
| notes par mesure (moyenne) (notes) | 5,00 | 4,61 | 6,08 | 0,49 |
| probabilité d'attaque par pas | vecteur | d 0,21 | d 0,16 | 1,07 |
| mesures couvertes par les motifs x/. de la banque | 0,20 | 0,37 | 0,52 | 1,33 |
| répétition du rythme (retards 1, 2, 4, 8) | vecteur | d 0,08 | d 0,19 | 0,61 |
| répétition rythme + contour (retards 1, 2, 4, 8) | vecteur | d 0,05 | d 0,07 | 0,28 |
| degrés au premier temps | distribution | d 0,28 | d 0,39 | 1,63 |
| degrés aux autres temps | distribution | d 0,35 | d 0,46 | 1,42 |
| degrés hors temps | distribution | d 0,38 | d 0,57 | 2,29 |
| intervalle à la fondamentale | distribution | d 0,32 | d 0,43 | 1,75 |
| approche de l'accord suivant | distribution | d 0,24 | d 0,29 | 1,35 |
| arrivée sur un changement d'accord | distribution | d 0,30 | d 0,46 | 1,43 |
| intervalles mélodiques | distribution | d 0,41 | d 0,44 | 1,31 |
| registre, médiane (MIDI) | 36,0 | 36,0 | 39,0 | 0,40 |
| registre, étendue p5–p95 (demi-tons) | 19,0 | 14,0 | 41,0 | 2,64 |
| durée médiane (temps) | 0,75 | 0,34 | 0,38 | 1,53 |
| durée / temps jusqu'à l'attaque suivante, médiane | 0,99 | 0,73 | 0,83 | 2,11 |
| part de notes détachées (< 0,5) | 0,01 | 0,24 | 0,20 | 3,48 |
| vélocité moyenne (MIDI) | 89,4 | 87,1 | 93,2 | 0,30 |
| vélocité, écart type (MIDI) | 11,1 | 12,8 | 19,3 | 1,27 |

**comping**

| métrique | généré | `groove2groove` | `lmd` | écart |
|---|---|---|---|---|
| attaques par mesure (moyenne) (attaques) | 4,45 | 5,34 | 6,80 | 0,44 |
| probabilité d'attaque par pas | vecteur | d 0,15 | d 0,17 | 0,79 |
| mesures couvertes par les motifs x/. de la banque | 0,25 | 0,35 | 0,41 | 0,34 |
| part d'attaques hors temps | 0,55 | 0,65 | 0,58 | 0,67 |
| part d'anticipations (dernière croche) | 0,17 | 0,11 | 0,13 | 2,40 |
| répétition du rythme (retards 1, 2, 4, 8) | vecteur | d 0,13 | d 0,08 | 0,37 |
| répétition rythme + classes de hauteur (retards 1, 2, 4, 8) | vecteur | d 0,00 | d 0,10 | 0,58 |
| notes par attaque | distribution | d 0,47 | d 0,55 | 2,09 |
| étendue d'un voicing, médiane (demi-tons) | 15,0 | 7,00 | 9,00 | 2,43 |
| attaques multi-notes dans les empilements les plus vus de la banque | 0,11 | 0,49 | 0,41 | 1,44 |
| tierce présente | 0,95 | 0,60 | 0,65 | 3,82 |
| septième présente | 0,94 | 0,49 | 0,23 | 4,00 |
| fondamentale présente | 0,67 | 0,49 | 0,62 | 1,15 |
| tierce et septième ensemble | 0,91 | 0,38 | 0,19 | 4,00 |
| tension diatonique présente | 0,56 | 0,09 | 0,12 | 4,00 |
| intervalles à la fondamentale présents | distribution | d 0,86 | d 0,91 | 2,04 |
| registre moyen d'un voicing, médiane (MIDI) | 63,5 | 61,2 | 58,2 | 0,62 |
| note la plus grave, médiane (MIDI) | 56,0 | 58,0 | 52,0 | 0,53 |
| note la plus aiguë, médiane (MIDI) | 72,0 | 65,0 | 64,0 | 1,14 |
| durée médiane (temps) | 0,50 | 0,34 | 0,49 | 0,61 |
| durée / écart à l'attaque suivante, médiane | 1,00 | 0,93 | 0,98 | 0,23 |
| part d'attaques détachées (< 0,5) | 0,07 | 0,22 | 0,13 | 0,68 |
| vélocité moyenne (MIDI) | 69,6 | 58,0 | 85,2 | 1,15 |
| vélocité, écart type (MIDI) | 13,3 | 14,5 | 16,3 | 0,86 |
| notes fantômes (< 60 % de la médiane) | 0,00 | 0,03 | 0,04 | 2,34 |

**batterie**

| métrique | généré | `gmd` | `groove2groove` | `lmd` | écart |
|---|---|---|---|---|---|
| coups par mesure : kick (coups) | 2,51 | 3,72 | 0,57 | 2,34 | 1,17 |
| coups par mesure : snare (coups) | 3,66 | 4,41 | 2,08 | 1,53 | 1,17 |
| coups par mesure : sidestick (coups) | 0,00 | 0,13 | 0,33 | 1,02 | 0,57 |
| coups par mesure : hat_closed (coups) | 3,78 | 6,00 | 7,24 | 6,23 | 1,54 |
| coups par mesure : hat_pedal (coups) | 0,97 | 1,27 | 0,58 | 0,05 | 0,81 |
| coups par mesure : hat_open (coups) | 0,01 | 0,56 | 0,63 | 0,27 | 1,71 |
| coups par mesure : ride (coups) | 3,38 | 0,94 | 2,07 | 1,57 | 2,02 |
| coups par mesure : ride_bell (coups) | 0,00 | 0,31 | 0,15 | 0,18 | 1,85 |
| coups par mesure : crash (coups) | 0,00 | 0,18 | 0,02 | 0,25 | 0,50 |
| coups par mesure : tom (coups) | 0,73 | 0,32 | 0,05 | 0,41 | 1,36 |
| probabilité par pas : kick | vecteur | d 0,12 | d 0,14 | d 0,07 | 0,80 |
| probabilité par pas : snare | vecteur | d 0,09 | d 0,16 | d 0,17 | 0,89 |
| probabilité par pas : hat_closed | vecteur | d 0,16 | d 0,23 | d 0,24 | 1,08 |
| probabilité par pas : hat_pedal | vecteur | d 0,06 | d 0,10 | d 0,06 | 0,66 |
| probabilité par pas : hat_open | vecteur | d 0,03 | d 0,02 | d 0,02 | 0,73 |
| probabilité par pas : ride | vecteur | d 0,17 | d 0,20 | d 0,13 | 1,83 |
| rôle qui porte la pulsation | distribution | d 0,45 | d 0,39 | d 0,37 | 1,16 |
| figure de la pulsation | distribution | d 0,25 | d 0,47 | d 0,25 | 0,78 |
| mesures couvertes par les motifs de grosse caisse de la banque | 0,96 | 0,58 | 0,99 | 0,77 | 1,46 |
| mesures couvertes par les motifs de caisse claire de la banque | 0,81 | 0,50 | 0,89 | 0,88 | 0,95 |
| mesures couvertes par les couples grosse caisse / caisse claire de la banque | 0,62 | 0,30 | 0,84 | 0,67 | 2,16 |
| répétition du couple grosse caisse / caisse claire (retards 1, 2, 4, 8) | vecteur | d 0,26 | d 0,18 | d 0,14 | 0,97 |
| vélocité moyenne : kick (MIDI) | 74,7 | 45,1 | 81,2 | 103 | 1,18 |
| vélocité moyenne : snare (MIDI) | 85,5 | 70,7 | 89,7 | 97,3 | 0,72 |
| vélocité moyenne : hat_closed (MIDI) | 61,7 | 68,9 | 78,4 | 76,9 | 1,41 |
| vélocité moyenne : hat_pedal (MIDI) | 60,0 | 65,0 | 59,3 | 111 | 1,25 |
| vélocité moyenne : hat_open (MIDI) | — | 92,6 | 79,0 | 81,5 | — |
| vélocité moyenne : ride (MIDI) | 71,3 | 53,9 | 74,8 | 100 | 1,71 |
| vélocité moyenne : crash (MIDI) | — | 83,1 | 87,6 | 106 | — |
| vélocité moyenne : tom (MIDI) | 81,1 | 79,3 | 92,9 | 106 | 1,18 |

**mise en place, tempo, swing**

| métrique | généré | `gmd` | `groove2groove` | `lmd` | écart |
|---|---|---|---|---|---|
| tempo, médiane (BPM) | 102 | 102 | 120 | 118 | 0,45 |
| graines dans la plage p10–p90 de la référence | 0,88 | 0,80 | 0,80 | 0,80 | 0,63 |
| position de la croche retardée, médiane | 0,47 | 0,50 | 0,50 | 0,50 | 0,39 |
| pièces en grille ternaire | 0,00 | 0,07 | 0,10 | 0,09 | 0,25 |
| batterie : écart à la grille, écart type (ms) | 7,77 | 28,1 | — | — | 4,00 |
| batterie : écart à la grille, médiane (ms) | -16,8 | -13,1 | — | — | 0,71 |
| kick : écart médian à la grille (ms) | -18,4 | -15,5 | — | — | 0,72 |
| snare : écart médian à la grille (ms) | -13,6 | -11,7 | — | — | 0,30 |
| hat_closed : écart médian à la grille (ms) | -10,5 | -8,90 | — | — | 0,23 |
