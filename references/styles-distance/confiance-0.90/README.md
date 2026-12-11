# Distance du généré à la banque de référence (021, L3)

Moteur `0d52986` (`TUNING_VERSION` 41), 16 graines × 48 mesures par profil, hors ligne et sans audio ; banque : références restreintes, voir ci-dessous (L2-021-1) ; remesurée avec le correctif GM 35 / 41 (`c59d2c4`). Lecture, constats et recommandations : [`LECTURE.md`](../LECTURE.md).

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

Distance moyenne des couches mesurées (basse, comping, batterie, mise en place, harmonie), grille par défaut ; du plus éloigné au plus proche. « 1,0 » = l'écart typique entre deux styles de la banque.

| rang | style | profil | basse | comping | batterie | mise en place, tempo, swing | harmonie | **moyenne** (couches mesurées) | grille utilisateur | perc. hors rôles | plus grand écart (grille par défaut) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | `jazz_waltz` | `gmd_jazz_waltz` | 0,87 | 1,75 | 2,21 | 0,84 | 2,73 | **1,68** | 1,37 | 0 % | comping : tierce présente |
| 2 | `afrocuban` | `gmd_afrocuban` | 1,44 | 1,35 | 1,84 | 1,39 | — | **1,51** (4/5) | 1,49 | 66 % | batterie : coups par mesure : ride_bell |
| 3 | `baiao` | `gmd_latin_brazilian_baiao` | 1,65 | 1,80 | 1,45 | 1,04 | — | **1,49** (4/5) | 1,51 | 24 % | comping : notes fantômes (< 60 % de la médiane) |
| 4 | `samba` | `gmd_latin_brazilian_samba` | 1,20 | 1,49 | 1,06 | 1,66 | 2,01 | **1,48** | 1,37 | 62 % | harmonie : répétition de l'accord à 16 mesures |
| 5 | `funk` | `gmd_funk` | 1,25 | 1,24 | 1,06 | 1,06 | 2,42 | **1,40** | 1,16 | 0 % | harmonie : durée des accords (mesures par accord) |
| 6 | `reggae` | `gmd_reggae` | 1,51 | 1,56 | 1,21 | 1,03 | 1,54 | **1,37** | 1,33 | 0 % | mise en place, tempo, swing : comping : écart à la grille, médiane |
| 7 | `bossa` | `gmd_latin_brazilian_bossa` | 0,87 | 0,91 | 1,77 | 1,17 | 1,96 | **1,34** | 1,16 | 0 % | harmonie : répétition de l'accord à 16 mesures |
| 8 | `blues_shuffle` | `gmd_blues_shuffle` | 1,33 | 1,17 | 1,34 | 0,73 | 2,12 | **1,33** | 1,10 | 0 % | mise en place, tempo, swing : batterie : écart à la grille, écart type |
| 9 | `ballad` | `wjazzd_ballad` | 1,01 | 1,34 | 1,84 | 1,11 | 1,14 | **1,29** | 1,35 | 0 % | basse : durée médiane |
| 10 | `swing` | `wjazzd_swing` | 0,88 | 1,72 | 1,30 | 1,16 | 1,21 | **1,25** | 1,14 | 0 % | comping : notes fantômes (< 60 % de la médiane) |
| 11 | `pop` | `gmd_pop` | 1,12 | 1,32 | 1,14 | 0,97 | 1,49 | **1,21** | 1,19 | 0 % | comping : notes fantômes (< 60 % de la médiane) |
| 12 | `country_bluegrass` | `gmd_country` | 1,19 | 1,24 | 0,95 | 0,95 | 1,48 | **1,16** | 1,11 | 0 % | comping : tierce présente |
| 13 | `rock` | `gmd_rock` | 1,13 | 0,98 | 1,09 | 0,86 | 1,49 | **1,11** | 1,06 | 0 % | harmonie : durée des accords (mesures par accord) |
| 14 | `soul` | `gmd_soul` | 1,31 | 0,95 | 1,10 | 0,54 | 1,62 | **1,10** | 0,98 | 0 % | comping : tierce et septième ensemble |

`*` : couche sans source directe admise, mesurée contre un proxy.

Distance moyenne par couche sur les styles : basse 1,20 ; comping 1,34 ; batterie 1,38 ; mise en place, tempo, swing 1,04 ; harmonie 1,77.


## `jazz_waltz` — profil `gmd_jazz_waltz`

Distance moyenne **1,68** (grille par défaut), 1,37 (grille utilisateur). Tempos générés 118–194 BPM, 13 graines sur 16 détectées ternaires. Percussion hors rôles GMD : 0 % des coups. Accords du moteur non analysés : 0.

### Distance par couche et par source

| couche | `lmd` | `wjazzd` | couche | grille utilisateur |
|---|---|---|---|---|
| basse | 0,89 (18) | 0,84 (9) | **0,87** | 0,87 |
| comping | 1,75 (24) | — | **1,75** | 1,57 |
| batterie | 2,21 (20) | — | **2,21** | 2,18 |
| mise en place, tempo, swing | 1,08 (4) | 0,61 (3) | **0,84** | 0,84 |
| harmonie | — | 2,73 (13) | **2,73** | — |

Entre parenthèses : nombre de métriques comparées à cette source.

### Les plus grands écarts

1. **comping — tierce présente** (écart : 6,67 × l'écart typique entre deux styles) : généré 0,88, cible 0,35 (lmd) ; valeur par source : lmd 0,35.
   Réglé par : `harmonium/profiles/gmd_jazz_waltz/profile.toml` → `accompaniment.chords.voicing` ('rootless') ; `harmonium/profiles/gmd_jazz_waltz/profile.toml` → `accompaniment.chords.color` (table de 5 champs).
2. **comping — tierce et septième ensemble** (écart : 5,73 × l'écart typique entre deux styles) : généré 0,55, cible 0,14 (lmd) ; valeur par source : lmd 0,14.
   Réglé par : `harmonium/profiles/gmd_jazz_waltz/profile.toml` → `accompaniment.chords.voicing` ('rootless') ; `harmonium/profiles/gmd_jazz_waltz/profile.toml` → `accompaniment.chords.color` (table de 5 champs).
3. **batterie — vélocité moyenne : ride** (écart : 5,63 × l'écart typique entre deux styles) : généré 48,8 MIDI, cible 103 MIDI (lmd) ; valeur par source : lmd 103.
   Réglé par : `harmonium/profiles/gmd_jazz_waltz/percussion.toml` → `voices` (7 entrées (kick, pedal, ride, snare, swirl, tap…)) ; `harmonium/profiles/gmd_jazz_waltz/dynamics.toml` → `percussion_velocity` ([[0.0, 0.8], [0.5, 1.0], [1.0, 1.2]]).
4. **batterie — vélocité moyenne : kick** (écart : 5,41 × l'écart typique entre deux styles) : généré 29,5 MIDI, cible 104 MIDI (lmd) ; valeur par source : lmd 104.
   Réglé par : `harmonium/profiles/gmd_jazz_waltz/percussion.toml` → `voices` (7 entrées (kick, pedal, ride, snare, swirl, tap…)) ; `harmonium/profiles/gmd_jazz_waltz/dynamics.toml` → `percussion_velocity` ([[0.0, 0.8], [0.5, 1.0], [1.0, 1.2]]).
5. **harmonie — part de pièces en mode mineur** (écart : 4,87 × l'écart typique entre deux styles) : généré 0,00, cible 0,71 (wjazzd) ; valeur par source : wjazzd 0,71.
   Réglé par : `harmonium/profiles/gmd_jazz_waltz/profile.toml` → `harmony` (table de 3 champs).

Grille utilisateur, plus grands écarts : comping — tierce présente (6,28) ; batterie — vélocité moyenne : ride (5,61) ; batterie — vélocité moyenne : kick (5,00) ; comping — vélocité moyenne (3,90) ; comping — tierce et septième ensemble (3,49).

### Métriques : généré et références (grille par défaut)

Cellules : valeur de la source ; `d x` = distance de la distribution ou du vecteur au généré ; « écart » = moyenne des écarts normalisés sur les sources.


**basse**

| métrique | généré | `lmd` | `wjazzd` | écart |
|---|---|---|---|---|
| notes par mesure (moyenne) (notes) | 1,96 | 2,02 | — | 0,04 |
| probabilité d'attaque par pas | vecteur | grille ≠ | — | — |
| mesures couvertes par les motifs x/. de la banque | 0,63 | 0,86 | — | 0,95 |
| répétition du rythme (retards 1, 2, 4, 8) | vecteur | d 0,03 | — | 0,16 |
| répétition rythme + contour (retards 1, 2, 4, 8) | vecteur | d 0,21 | d 0,07 | 0,68 |
| degrés au premier temps | distribution | d 0,41 | d 0,20 | 1,64 |
| degrés aux autres temps | distribution | d 0,23 | d 0,27 | 0,94 |
| degrés hors temps | distribution | d 0,29 | — | 1,42 |
| intervalle à la fondamentale | distribution | d 0,36 | d 0,15 | 1,24 |
| approche de l'accord suivant | distribution | d 0,32 | d 0,34 | 1,79 |
| arrivée sur un changement d'accord | distribution | d 0,42 | d 0,21 | 1,19 |
| intervalles mélodiques | distribution | d 0,19 | d 0,40 | 0,91 |
| registre, médiane (MIDI) | 40,0 | 41,0 | 40,0 | 0,13 |
| registre, étendue p5–p95 (demi-tons) | 11,0 | 19,0 | 20,0 | 1,99 |
| durée médiane (temps) | 1,00 | 1,00 | — | 0,00 |
| durée / temps jusqu'à l'attaque suivante, médiane | 1,00 | 0,97 | — | 0,31 |
| part de notes détachées (< 0,5) | 0,01 | 0,05 | — | 0,67 |
| vélocité moyenne (MIDI) | 76,6 | 102 | — | 2,59 |
| vélocité, écart type (MIDI) | 14,8 | 13,7 | — | 0,27 |

**comping**

| métrique | généré | `lmd` | écart |
|---|---|---|---|
| attaques par mesure (moyenne) (attaques) | 1,82 | 3,92 | 0,59 |
| probabilité d'attaque par pas | vecteur | grille ≠ | — |
| mesures couvertes par les motifs x/. de la banque | 0,01 | 0,54 | 2,12 |
| part d'attaques hors temps | 0,24 | 0,46 | 2,34 |
| part d'anticipations (dernière croche) | 0,20 | 0,11 | 4,00 |
| répétition du rythme (retards 1, 2, 4, 8) | vecteur | d 0,12 | 0,47 |
| répétition rythme + classes de hauteur (retards 1, 2, 4, 8) | vecteur | d 0,06 | 0,70 |
| notes par attaque | distribution | d 0,71 | 3,00 |
| étendue d'un voicing, médiane (demi-tons) | 9,00 | 3,00 | 2,16 |
| attaques multi-notes dans les empilements les plus vus de la banque | 0,14 | 0,73 | 2,38 |
| tierce présente | 0,88 | 0,35 | 4,00 |
| septième présente | 0,62 | 0,33 | 3,22 |
| fondamentale présente | 0,29 | 0,40 | 1,07 |
| tierce et septième ensemble | 0,55 | 0,14 | 4,00 |
| tension diatonique présente | 0,46 | 0,25 | 2,82 |
| intervalles à la fondamentale présents | distribution | d 0,90 | 2,09 |
| registre moyen d'un voicing, médiane (MIDI) | 61,3 | 69,0 | 1,26 |
| note la plus grave, médiane (MIDI) | 57,0 | 67,0 | 1,78 |
| note la plus aiguë, médiane (MIDI) | 66,0 | 70,0 | 0,61 |
| durée médiane (temps) | 0,87 | 0,67 | 1,48 |
| durée / écart à l'attaque suivante, médiane | 0,50 | 1,00 | 2,62 |
| part d'attaques détachées (< 0,5) | 0,34 | 0,11 | 1,49 |
| vélocité moyenne (MIDI) | 55,9 | 102 | 4,00 |
| vélocité, écart type (MIDI) | 16,4 | 13,2 | 1,23 |
| notes fantômes (< 60 % de la médiane) | 0,00 | 0,00 | 0,15 |

**batterie**

| métrique | généré | `lmd` | écart |
|---|---|---|---|
| coups par mesure : kick (coups) | 0,38 | 1,75 | 1,08 |
| coups par mesure : snare (coups) | 3,18 | 0,90 | 1,86 |
| coups par mesure : sidestick (coups) | 0,00 | 0,79 | 0,94 |
| coups par mesure : hat_closed (coups) | 0,00 | 1,21 | 0,70 |
| coups par mesure : hat_pedal (coups) | 1,57 | 0,72 | 1,31 |
| coups par mesure : hat_open (coups) | 0,00 | 0,01 | 0,04 |
| coups par mesure : ride (coups) | 1,14 | 2,43 | 1,41 |
| coups par mesure : ride_bell (coups) | 0,00 | 0,08 | 0,72 |
| coups par mesure : crash (coups) | 0,00 | 0,21 | 0,73 |
| coups par mesure : tom (coups) | 0,01 | 0,02 | 0,03 |
| probabilité par pas : kick | vecteur | grille ≠ | — |
| probabilité par pas : snare | vecteur | grille ≠ | — |
| probabilité par pas : hat_closed | vecteur | grille ≠ | — |
| probabilité par pas : hat_pedal | vecteur | grille ≠ | — |
| probabilité par pas : hat_open | vecteur | grille ≠ | — |
| probabilité par pas : ride | vecteur | grille ≠ | — |
| rôle qui porte la pulsation | distribution | d 0,29 | 0,83 |
| figure de la pulsation | distribution | d 0,65 | 1,64 |
| mesures couvertes par les motifs de grosse caisse de la banque | 0,68 | 0,84 | 0,66 |
| mesures couvertes par les motifs de caisse claire de la banque | 0,05 | 0,82 | 3,10 |
| mesures couvertes par les couples grosse caisse / caisse claire de la banque | 0,00 | 0,69 | 2,77 |
| répétition du couple grosse caisse / caisse claire (retards 1, 2, 4, 8) | vecteur | d 0,47 | 2,58 |
| vélocité moyenne : kick (MIDI) | 29,5 | 104 | 4,00 |
| vélocité moyenne : snare (MIDI) | 41,9 | 96,5 | 3,91 |
| vélocité moyenne : hat_closed (MIDI) | — | 85,2 | — |
| vélocité moyenne : hat_pedal (MIDI) | 77,6 | 114 | 2,47 |
| vélocité moyenne : ride (MIDI) | 48,8 | 103 | 4,00 |
| vélocité moyenne : crash (MIDI) | — | 104 | — |

**mise en place, tempo, swing**

| métrique | généré | `lmd` | `wjazzd` | écart |
|---|---|---|---|---|
| tempo, médiane (BPM) | 157 | 105 | 178 | 1,43 |
| graines dans la plage p10–p90 de la référence | 0,62 | 0,80 | 0,80 | 0,45 |
| position de la croche retardée, médiane | 0,69 | 0,67 | — | 0,26 |
| pièces en grille ternaire | 0,81 | 0,36 | 0,57 | 1,00 |

**harmonie**

| métrique | généré | `wjazzd` | écart |
|---|---|---|---|
| changements d'accord par mesure (médiane) (changements) | 1,32 | 0,26 | 3,28 |
| durée des accords (mesures par accord) | distribution | d 0,51 | 3,59 |
| accords distincts sur 16 mesures (médiane) (accords) | 7,00 | 3,17 | 2,64 |
| accords distincts sur 32 mesures (médiane) (accords) | 9,00 | 5,00 | 2,23 |
| fenêtres de 8 mesures sur ≤ 2 accords | 0,00 | 0,68 | 3,84 |
| répétition de l'accord à 8 mesures | 0,64 | 0,53 | 1,19 |
| répétition de l'accord à 16 mesures | 0,55 | 0,59 | 0,45 |
| qualités d'accord (part du temps) | distribution | d 0,39 | 1,00 |
| part d'accords de dominante | 0,36 | 0,04 | 2,21 |
| part de dominantes secondaires | 0,16 | 0,00 | 3,06 |
| degrés des accords (part du temps) | distribution | d 0,52 | 2,86 |
| part du temps sur des racines hors gamme | 0,02 | 0,16 | 3,12 |
| part de pièces en mode mineur | 0,00 | 0,71 | 4,00 |

## `afrocuban` — profil `gmd_afrocuban`

Distance moyenne **1,51** (grille par défaut), 1,49 (grille utilisateur). Tempos générés 89–170 BPM, 6 graines sur 16 détectées ternaires. Percussion hors rôles GMD : 66 % des coups (hauteurs 56, 73, 62, 74, 63, 60, 75, 70, 61, 82, 64, 65). Accords du moteur non analysés : 0.

### Distance par couche et par source

| couche | `gmd` | `groove2groove` | `lmd` | couche | grille utilisateur |
|---|---|---|---|---|---|
| basse | — | 0,73 (19) | 2,15 (16) | **1,44** | 1,41 |
| comping | — | 0,83 (25) | 1,86 (21) | **1,35** | 1,35 |
| batterie | 1,33 (28) | 1,96 (28) | 2,23 (20) | **1,84** | 1,84 |
| mise en place, tempo, swing | 1,35 (9) | 1,11 (9) | 1,72 (7) | **1,39** | 1,34 |
| harmonie | — | — | — | **—** | — |

Entre parenthèses : nombre de métriques comparées à cette source.

### Les plus grands écarts

1. **batterie — coups par mesure : ride_bell** (écart : 5,51 × l'écart typique entre deux styles) : généré 0,12 coups, cible 0,00 coups (lmd) ; valeur par source : gmd 1,55, groove2groove 0,42, lmd 0,00.
   Réglé par : `harmonium/profiles/gmd_afrocuban/percussion.toml` → `patterns` (108 entrées) ; `harmonium/profiles/gmd_afrocuban/percussion.toml` → `phrases` (216 entrées) ; `harmonium/profiles/gmd_afrocuban/percussion.toml` → `voices` (24 entrées (kick, hat_pedal, hat_closed, ride, ride_bell, snare…)) ; `harmonium/profiles/gmd_afrocuban/dynamics.toml` → `percussion_intensity` ([[0.0, -1.0], [0.5, 0.0], [1.0, 1.0]]) ; `harmonium/profiles/gmd_afrocuban/dynamics.toml` → `density_percussion` ([[0.0, 0.0], [1.0, 0.0]]) ; `harmonium/profiles/gmd_afrocuban/session.toml` → `variants[group=kit]` (5 entrées (standard, room, power, jazz, balais)).
2. **mise en place, tempo, swing — comping : écart à la grille, médiane** (écart : 5,23 × l'écart typique entre deux styles) : généré -16,1 ms, cible 0,00 ms (groove2groove) ; valeur par source : groove2groove 0,00.
   Réglé par : `harmonium/profiles/gmd_afrocuban/profile.toml` → `performance.tracks.Chords.offsets` (16 valeurs) ; `harmonium/profiles/gmd_afrocuban/profile.toml` → `performance.tracks.Chords.jitter` (0.02).
3. **comping — répétition rythme + classes de hauteur (retards 1, 2, 4, 8)** (écart : 4,38 × l'écart typique entre deux styles) : écart moyen 0,07 vs groove2groove ; plus grands écarts : retard 4 : généré 0,13 pour cible 0,00; retard 8 : généré 0,09 pour cible 0,00; retard 2 : généré 0,07 pour cible 0,01.
   Réglé par : `harmonium/profiles/gmd_afrocuban/profile.toml` → `accompaniment.chords.comping` (48 entrées) ; `harmonium/profiles/gmd_afrocuban/profile.toml` → `accompaniment.chords.patterns` (1 entrées) ; `harmonium/profiles/gmd_afrocuban/profile.toml` → `accompaniment.chords.phrases` (114 entrées) ; `harmonium/profiles/gmd_afrocuban/profile.toml` → `accompaniment.chords.default_pattern` (0) ; `harmonium/profiles/gmd_afrocuban/profile.toml` → `accompaniment.chords.voicing` ('drop2') ; `harmonium/profiles/gmd_afrocuban/profile.toml` → `accompaniment.chords.color` (table de 2 champs) ; `harmonium/profiles/gmd_afrocuban/profile.toml` → `accompaniment.chords.spread.up_note_count` (3) ; `harmonium/profiles/gmd_afrocuban/profile.toml` → `accompaniment.chords.spread.max_spread_ratio` (0.4).
4. **batterie — vélocité moyenne : ride** (écart : 4,17 × l'écart typique entre deux styles) : généré 29,5 MIDI, cible 60,3 MIDI (gmd) ; valeur par source : gmd 60,3, groove2groove 79,0.
   Réglé par : `harmonium/profiles/gmd_afrocuban/percussion.toml` → `voices` (24 entrées (kick, hat_pedal, hat_closed, ride, ride_bell, snare…)) ; `harmonium/profiles/gmd_afrocuban/dynamics.toml` → `percussion_velocity` ([[0.0, 0.6], [0.5, 1.0], [1.0, 1.3]]).
5. **comping — tierce présente** (écart : 3,82 × l'écart typique entre deux styles) : généré 0,86, cible 0,61 (lmd) ; valeur par source : groove2groove 0,49, lmd 0,61.
   Réglé par : `harmonium/profiles/gmd_afrocuban/profile.toml` → `accompaniment.chords.voicing` ('drop2') ; `harmonium/profiles/gmd_afrocuban/profile.toml` → `accompaniment.chords.color` (table de 2 champs) ; `harmonium/profiles/gmd_afrocuban/profile.toml` → `accompaniment.chords.spread.up_note_count` (3) ; `harmonium/profiles/gmd_afrocuban/profile.toml` → `accompaniment.chords.spread.max_spread_ratio` (0.4).

Grille utilisateur, plus grands écarts : batterie — coups par mesure : ride_bell (5,63) ; mise en place, tempo, swing — comping : écart à la grille, médiane (5,50) ; comping — tierce présente (4,42) ; comping — répétition rythme + classes de hauteur (retards 1, 2, 4, 8) (4,40) ; batterie — vélocité moyenne : ride (4,06).

### Métriques : généré et références (grille par défaut)

Cellules : valeur de la source ; `d x` = distance de la distribution ou du vecteur au généré ; « écart » = moyenne des écarts normalisés sur les sources.


**basse**

| métrique | généré | `groove2groove` | `lmd` | écart |
|---|---|---|---|---|
| notes par mesure (moyenne) (notes) | 4,40 | 3,93 | 2,96 | 0,65 |
| probabilité d'attaque par pas | vecteur | d 0,10 | grille ≠ | 0,61 |
| mesures couvertes par les motifs x/. de la banque | 0,20 | 0,36 | 0,66 | 1,64 |
| répétition du rythme (retards 1, 2, 4, 8) | vecteur | d 0,09 | d 0,76 | 1,99 |
| répétition rythme + contour (retards 1, 2, 4, 8) | vecteur | d 0,01 | d 0,61 | 1,53 |
| degrés au premier temps | distribution | d 0,33 | d 1,00 | 2,87 |
| degrés aux autres temps | distribution | d 0,38 | d 0,29 | 1,24 |
| degrés hors temps | distribution | d 0,33 | d 0,67 | 2,46 |
| intervalle à la fondamentale | distribution | d 0,20 | d 0,49 | 1,69 |
| approche de l'accord suivant | distribution | d 0,47 | d 0,95 | 3,25 |
| arrivée sur un changement d'accord | distribution | d 0,47 | d 0,89 | 2,59 |
| intervalles mélodiques | distribution | d 0,23 | d 0,34 | 0,88 |
| registre, médiane (MIDI) | 41,0 | 37,0 | 39,0 | 0,80 |
| registre, étendue p5–p95 (demi-tons) | 10,0 | 18,0 | 7,00 | 1,29 |
| durée médiane (temps) | 0,50 | 0,67 | 0,91 | 1,18 |
| durée / temps jusqu'à l'attaque suivante, médiane | 0,91 | 0,85 | 0,63 | 1,76 |
| part de notes détachées (< 0,5) | 0,09 | 0,07 | 0,23 | 1,35 |
| vélocité moyenne (MIDI) | 85,0 | 84,0 | — | 0,10 |
| vélocité, écart type (MIDI) | 12,6 | 12,8 | — | 0,07 |

**comping**

| métrique | généré | `groove2groove` | `lmd` | écart |
|---|---|---|---|---|
| attaques par mesure (moyenne) (attaques) | 4,44 | 6,65 | 3,98 | 0,38 |
| probabilité d'attaque par pas | vecteur | d 0,14 | grille ≠ | 0,73 |
| mesures couvertes par les motifs x/. de la banque | 0,23 | 0,28 | 0,67 | 1,43 |
| part d'attaques hors temps | 0,49 | 0,65 | 0,50 | 0,96 |
| part d'anticipations (dernière croche) | 0,08 | 0,12 | 0,08 | 1,03 |
| répétition du rythme (retards 1, 2, 4, 8) | vecteur | d 0,14 | d 0,71 | 1,69 |
| répétition rythme + classes de hauteur (retards 1, 2, 4, 8) | vecteur | d 0,07 | d 0,64 | 2,45 |
| notes par attaque | distribution | d 0,62 | d 1,00 | 3,30 |
| étendue d'un voicing, médiane (demi-tons) | 15,0 | 12,0 | 5,00 | 2,34 |
| attaques multi-notes dans les empilements les plus vus de la banque | 0,02 | 0,42 | 1,00 | 2,80 |
| tierce présente | 0,86 | 0,49 | 0,61 | 3,52 |
| septième présente | 0,32 | 0,40 | 0,47 | 1,30 |
| fondamentale présente | 0,46 | 0,43 | 0,39 | 0,56 |
| tierce et septième ensemble | 0,30 | 0,23 | 0,47 | 1,66 |
| tension diatonique présente | 0,10 | 0,11 | 0,00 | 0,74 |
| intervalles à la fondamentale présents | distribution | d 0,50 | d 0,68 | 1,36 |
| registre moyen d'un voicing, médiane (MIDI) | 64,5 | 63,5 | 60,5 | 0,41 |
| note la plus grave, médiane (MIDI) | 57,0 | 57,0 | 58,0 | 0,09 |
| note la plus aiguë, médiane (MIDI) | 71,0 | 69,0 | 63,0 | 0,76 |
| durée médiane (temps) | 0,50 | 0,41 | 0,30 | 1,07 |
| durée / écart à l'attaque suivante, médiane | 0,50 | 0,90 | 0,41 | 1,29 |
| part d'attaques détachées (< 0,5) | 0,32 | 0,16 | 1,00 | 2,53 |
| vélocité moyenne (MIDI) | 64,9 | 64,8 | — | 0,01 |
| vélocité, écart type (MIDI) | 12,8 | 15,0 | — | 0,85 |
| notes fantômes (< 60 % de la médiane) | 0,02 | 0,02 | — | 0,13 |

**batterie**

| métrique | généré | `gmd` | `groove2groove` | `lmd` | écart |
|---|---|---|---|---|---|
| coups par mesure : kick (coups) | 1,78 | 3,92 | 1,84 | 3,24 | 0,96 |
| coups par mesure : snare (coups) | 1,80 | 4,32 | 0,85 | 2,00 | 1,00 |
| coups par mesure : sidestick (coups) | 1,16 | 1,11 | 0,69 | 0,00 | 0,67 |
| coups par mesure : hat_closed (coups) | 0,65 | 1,20 | 2,39 | 1,88 | 0,68 |
| coups par mesure : hat_pedal (coups) | 2,65 | 3,99 | 1,29 | 2,84 | 1,49 |
| coups par mesure : hat_open (coups) | 0,02 | 0,23 | 0,19 | 0,00 | 0,50 |
| coups par mesure : ride (coups) | 0,85 | 3,46 | 0,81 | 0,00 | 1,27 |
| coups par mesure : ride_bell (coups) | 0,12 | 1,55 | 0,42 | 0,00 | 2,59 |
| coups par mesure : crash (coups) | 0,00 | 0,12 | 0,01 | 0,09 | 0,25 |
| coups par mesure : tom (coups) | 0,11 | 1,77 | 0,83 | 0,00 | 2,12 |
| probabilité par pas : kick | vecteur | d 0,20 | d 0,10 | grille ≠ | 1,03 |
| probabilité par pas : snare | vecteur | d 0,15 | d 0,10 | grille ≠ | 0,84 |
| probabilité par pas : hat_closed | vecteur | d 0,06 | d 0,08 | grille ≠ | 0,38 |
| probabilité par pas : hat_pedal | vecteur | d 0,14 | d 0,10 | grille ≠ | 1,14 |
| probabilité par pas : hat_open | vecteur | d 0,02 | d 0,01 | grille ≠ | 0,47 |
| probabilité par pas : ride | vecteur | d 0,16 | d 0,03 | grille ≠ | 1,10 |
| rôle qui porte la pulsation | distribution | d 0,27 | d 0,41 | d 0,64 | 1,27 |
| figure de la pulsation | distribution | d 0,36 | d 0,39 | d 0,81 | 1,31 |
| mesures couvertes par les motifs de grosse caisse de la banque | 0,29 | 0,52 | 0,76 | 0,85 | 2,11 |
| mesures couvertes par les motifs de caisse claire de la banque | 0,15 | 0,16 | 0,82 | 0,93 | 2,10 |
| mesures couvertes par les couples grosse caisse / caisse claire de la banque | 0,05 | 0,03 | 0,49 | 0,64 | 1,43 |
| répétition du couple grosse caisse / caisse claire (retards 1, 2, 4, 8) | vecteur | d 0,08 | d 0,48 | d 0,46 | 1,86 |
| vélocité moyenne : kick (MIDI) | 41,5 | 42,9 | 70,8 | 87,9 | 1,86 |
| vélocité moyenne : snare (MIDI) | 30,1 | 58,6 | 75,8 | 54,2 | 2,35 |
| vélocité moyenne : hat_closed (MIDI) | 40,1 | 56,0 | 73,4 | 91,0 | 3,17 |
| vélocité moyenne : hat_pedal (MIDI) | 23,1 | 65,7 | 84,7 | 71,0 | 3,39 |
| vélocité moyenne : hat_open (MIDI) | — | 67,1 | 79,4 | — | — |
| vélocité moyenne : ride (MIDI) | 29,5 | 60,3 | 79,0 | — | 3,60 |
| vélocité moyenne : crash (MIDI) | — | 94,9 | 82,7 | 84,0 | — |
| vélocité moyenne : tom (MIDI) | 49,7 | 90,7 | 69,8 | — | 2,46 |

**mise en place, tempo, swing**

| métrique | généré | `gmd` | `groove2groove` | `lmd` | écart |
|---|---|---|---|---|---|
| tempo, médiane (BPM) | 135 | 110 | 125 | 173 | 0,95 |
| graines dans la plage p10–p90 de la référence | 0,31 | 0,80 | 0,80 | 0,80 | 1,82 |
| position de la croche retardée, médiane | 0,50 | 0,64 | 0,50 | 0,67 | 1,35 |
| pièces en grille ternaire | 0,38 | 0,29 | 0,00 | 1,00 | 1,05 |
| comping : écart à la grille, écart type (ms) | 27,3 | — | 15,0 | — | 1,41 |
| comping : écart à la grille, médiane (ms) | -16,1 | — | 0,00 | — | 4,00 |
| batterie : écart à la grille, écart type (ms) | 24,6 | 25,4 | — | — | 0,18 |
| batterie : écart à la grille, médiane (ms) | -16,1 | -19,3 | — | — | 0,62 |
| kick : écart médian à la grille (ms) | 0,00 | -15,0 | — | — | 3,73 |
| snare : écart médian à la grille (ms) | -20,7 | -18,1 | — | — | 0,41 |
| hat_closed : écart médian à la grille (ms) | 0,00 | -19,2 | — | — | 2,80 |
| basse − grosse caisse, médiane (ms) | 0,00 | — | 0,00 | 0,00 | — |
| basse − grosse caisse, écart type (ms) | 1,43 | — | 6,43 | 1,30 | 0,73 |
| comping − caisse claire, médiane (ms) | -1,53 | — | 0,00 | -7,23 | 0,92 |
| comping − caisse claire, écart type (ms) | 12,1 | — | 14,9 | 8,21 | 0,80 |

## `baiao` — profil `gmd_latin_brazilian_baiao`

Distance moyenne **1,49** (grille par défaut), 1,51 (grille utilisateur). Tempos générés 95–110 BPM, 0 graines sur 16 détectées ternaires. Percussion hors rôles GMD : 24 % des coups (hauteurs 80, 81, 68). Accords du moteur non analysés : 0.

### Distance par couche et par source

| couche | `gmd` | `groove2groove` | couche | grille utilisateur |
|---|---|---|---|---|
| basse | — | 1,65 (19) | **1,65** | 1,65 |
| comping | — | 1,80 (25) | **1,80** | 1,89 |
| batterie | 1,19 (28) | 1,71 (26) | **1,45** | 1,47 |
| mise en place, tempo, swing | 0,48 (9) | 1,61 (9) | **1,04** | 1,04 |
| harmonie | — | — | **—** | — |

Entre parenthèses : nombre de métriques comparées à cette source.

### Les plus grands écarts

1. **comping — notes fantômes (< 60 % de la médiane)** (écart : 6,08 × l'écart typique entre deux styles) : généré 0,12, cible 0,03 (groove2groove) ; valeur par source : groove2groove 0,03.
   Réglé par : `harmonium/profiles/gmd_latin_brazilian_baiao/profile.toml` → `accompaniment.chords.comping` (9 entrées).
2. **comping — part d'anticipations (dernière croche)** (écart : 5,86 × l'écart typique entre deux styles) : généré 0,17, cible 0,05 (groove2groove) ; valeur par source : groove2groove 0,05.
   Réglé par : `harmonium/profiles/gmd_latin_brazilian_baiao/profile.toml` → `accompaniment.chords.comping` (9 entrées) ; `harmonium/profiles/gmd_latin_brazilian_baiao/profile.toml` → `accompaniment.chords.patterns` (1 entrées) ; `harmonium/profiles/gmd_latin_brazilian_baiao/profile.toml` → `accompaniment.chords.phrases` (9 entrées) ; `harmonium/profiles/gmd_latin_brazilian_baiao/profile.toml` → `accompaniment.chords.default_pattern` (0).
3. **comping — tierce présente** (écart : 4,97 × l'écart typique entre deux styles) : généré 0,96, cible 0,56 (groove2groove) ; valeur par source : groove2groove 0,56.
   Réglé par : `harmonium/profiles/gmd_latin_brazilian_baiao/profile.toml` → `accompaniment.chords.voicing` ('drop2').
4. **comping — probabilité d'attaque par pas** (écart : 4,77 × l'écart typique entre deux styles) : écart moyen 0,94 vs groove2groove ; plus grands écarts : pas 9 : généré 0,00 pour cible 1,84; pas 1 : généré 0,00 pour cible 1,83; pas 5 : généré 0,00 pour cible 1,83.
   Réglé par : `harmonium/profiles/gmd_latin_brazilian_baiao/profile.toml` → `accompaniment.chords.comping` (9 entrées) ; `harmonium/profiles/gmd_latin_brazilian_baiao/profile.toml` → `accompaniment.chords.patterns` (1 entrées) ; `harmonium/profiles/gmd_latin_brazilian_baiao/profile.toml` → `accompaniment.chords.phrases` (9 entrées) ; `harmonium/profiles/gmd_latin_brazilian_baiao/profile.toml` → `accompaniment.chords.default_pattern` (0).
5. **mise en place, tempo, swing — batterie : écart à la grille, écart type** (écart : 4,70 × l'écart typique entre deux styles) : généré 5,06 ms, cible 26,4 ms (gmd) ; valeur par source : gmd 26,4.
   Réglé par : `harmonium/profiles/gmd_latin_brazilian_baiao/profile.toml` → `performance.tracks.PercussionHigh.voices` (7 entrées) ; `harmonium/profiles/gmd_latin_brazilian_baiao/profile.toml` → `performance.tracks.PercussionLow.voices` (1 entrées).

Grille utilisateur, plus grands écarts : comping — tierce et septième ensemble (4,96) ; comping — part d'anticipations (dernière croche) (4,88) ; comping — probabilité d'attaque par pas (4,79) ; mise en place, tempo, swing — batterie : écart à la grille, écart type (4,70) ; comping — tierce présente (4,33).

### Métriques : généré et références (grille par défaut)

Cellules : valeur de la source ; `d x` = distance de la distribution ou du vecteur au généré ; « écart » = moyenne des écarts normalisés sur les sources.


**basse**

| métrique | généré | `groove2groove` | écart |
|---|---|---|---|
| notes par mesure (moyenne) (notes) | 5,06 | 7,53 | 1,70 |
| probabilité d'attaque par pas | vecteur | d 0,22 | 1,28 |
| mesures couvertes par les motifs x/. de la banque | 0,02 | 0,96 | 3,76 |
| répétition du rythme (retards 1, 2, 4, 8) | vecteur | d 0,51 | 2,38 |
| répétition rythme + contour (retards 1, 2, 4, 8) | vecteur | d 0,10 | 0,51 |
| degrés au premier temps | distribution | d 0,26 | 1,35 |
| degrés aux autres temps | distribution | d 0,28 | 1,04 |
| degrés hors temps | distribution | d 0,31 | 1,51 |
| intervalle à la fondamentale | distribution | d 0,22 | 1,06 |
| approche de l'accord suivant | distribution | d 0,49 | 2,65 |
| arrivée sur un changement d'accord | distribution | d 0,27 | 1,03 |
| intervalles mélodiques | distribution | d 0,46 | 1,43 |
| registre, médiane (MIDI) | 41,0 | 40,0 | 0,27 |
| registre, étendue p5–p95 (demi-tons) | 16,0 | 21,0 | 1,17 |
| durée médiane (temps) | 0,50 | 0,30 | 0,81 |
| durée / temps jusqu'à l'attaque suivante, médiane | 0,97 | 0,60 | 3,84 |
| part de notes détachées (< 0,5) | 0,15 | 0,17 | 0,33 |
| vélocité moyenne (MIDI) | 83,2 | 59,1 | 2,42 |
| vélocité, écart type (MIDI) | 15,0 | 5,58 | 2,39 |

**comping**

| métrique | généré | `groove2groove` | écart |
|---|---|---|---|
| attaques par mesure (moyenne) (attaques) | 3,84 | 18,9 | 4,00 |
| probabilité d'attaque par pas | vecteur | d 0,94 | 4,00 |
| mesures couvertes par les motifs x/. de la banque | 0,30 | 0,95 | 2,59 |
| part d'attaques hors temps | 0,53 | 0,79 | 2,80 |
| part d'anticipations (dernière croche) | 0,17 | 0,05 | 4,00 |
| répétition du rythme (retards 1, 2, 4, 8) | vecteur | d 0,48 | 1,93 |
| répétition rythme + classes de hauteur (retards 1, 2, 4, 8) | vecteur | d 0,12 | 1,50 |
| notes par attaque | distribution | d 0,47 | 1,97 |
| étendue d'un voicing, médiane (demi-tons) | 6,00 | 3,00 | 1,08 |
| attaques multi-notes dans les empilements les plus vus de la banque | 0,51 | 0,69 | 0,71 |
| tierce présente | 0,96 | 0,56 | 4,00 |
| septième présente | 0,54 | 0,45 | 1,00 |
| fondamentale présente | 0,26 | 0,45 | 1,93 |
| tierce et septième ensemble | 0,54 | 0,29 | 3,46 |
| tension diatonique présente | 0,04 | 0,06 | 0,29 |
| intervalles à la fondamentale présents | distribution | d 0,79 | 1,82 |
| registre moyen d'un voicing, médiane (MIDI) | 55,0 | 58,5 | 0,58 |
| note la plus grave, médiane (MIDI) | 51,0 | 56,0 | 0,89 |
| note la plus aiguë, médiane (MIDI) | 58,0 | 63,0 | 0,76 |
| durée médiane (temps) | 0,50 | 0,24 | 1,92 |
| durée / écart à l'attaque suivante, médiane | 0,75 | 1,10 | 1,84 |
| part d'attaques détachées (< 0,5) | 0,19 | 0,20 | 0,05 |
| vélocité moyenne (MIDI) | 68,8 | 56,1 | 1,11 |
| vélocité, écart type (MIDI) | 15,2 | 14,3 | 0,34 |
| notes fantômes (< 60 % de la médiane) | 0,12 | 0,03 | 4,00 |

**batterie**

| métrique | généré | `gmd` | `groove2groove` | écart |
|---|---|---|---|---|
| coups par mesure : kick (coups) | 4,34 | 5,44 | 5,53 | 0,90 |
| coups par mesure : snare (coups) | 4,22 | 10,1 | 2,46 | 2,72 |
| coups par mesure : sidestick (coups) | 0,91 | 1,39 | 0,00 | 0,83 |
| coups par mesure : hat_closed (coups) | 4,27 | 1,43 | 7,56 | 1,78 |
| coups par mesure : hat_pedal (coups) | 1,68 | 3,58 | 0,00 | 2,76 |
| coups par mesure : hat_open (coups) | 0,00 | 0,13 | 0,00 | 0,24 |
| coups par mesure : ride (coups) | 3,53 | 4,51 | 0,00 | 2,46 |
| coups par mesure : ride_bell (coups) | 0,00 | 0,48 | 0,00 | 2,00 |
| coups par mesure : crash (coups) | 0,00 | 0,05 | 0,00 | 0,09 |
| coups par mesure : tom (coups) | 0,81 | 0,77 | 2,00 | 1,74 |
| probabilité par pas : kick | vecteur | d 0,07 | d 0,10 | 0,56 |
| probabilité par pas : snare | vecteur | d 0,36 | d 0,31 | 2,22 |
| probabilité par pas : hat_closed | vecteur | d 0,18 | d 0,38 | 1,49 |
| probabilité par pas : hat_pedal | vecteur | d 0,12 | d 0,11 | 1,06 |
| probabilité par pas : hat_open | vecteur | d 0,01 | d 0,00 | 0,13 |
| probabilité par pas : ride | vecteur | d 0,06 | d 0,22 | 1,63 |
| rôle qui porte la pulsation | distribution | d 0,32 | d 0,45 | 1,12 |
| figure de la pulsation | distribution | d 0,33 | d 1,00 | 1,67 |
| mesures couvertes par les motifs de grosse caisse de la banque | 0,98 | 0,77 | 1,00 | 2,01 |
| mesures couvertes par les motifs de caisse claire de la banque | 0,41 | 0,34 | 0,99 | 1,28 |
| mesures couvertes par les couples grosse caisse / caisse claire de la banque | 0,01 | 0,12 | 0,99 | 2,22 |
| répétition du couple grosse caisse / caisse claire (retards 1, 2, 4, 8) | vecteur | d 0,22 | d 0,38 | 1,64 |
| vélocité moyenne : kick (MIDI) | 62,0 | 37,4 | 56,2 | 1,10 |
| vélocité moyenne : snare (MIDI) | 56,6 | 43,3 | 67,8 | 0,88 |
| vélocité moyenne : hat_closed (MIDI) | 72,4 | 51,0 | 68,8 | 1,40 |
| vélocité moyenne : hat_pedal (MIDI) | 83,4 | 66,3 | — | 1,17 |
| vélocité moyenne : ride (MIDI) | 68,8 | 65,4 | — | 0,35 |
| vélocité moyenne : tom (MIDI) | 86,4 | 86,2 | 43,4 | 1,74 |

**mise en place, tempo, swing**

| métrique | généré | `gmd` | `groove2groove` | écart |
|---|---|---|---|---|
| tempo, médiane (BPM) | 103 | 95,0 | 95,0 | 0,31 |
| graines dans la plage p10–p90 de la référence | 0,75 | 0,80 | 0,80 | 1,70 |
| position de la croche retardée, médiane | 0,47 | 0,48 | 0,50 | 0,26 |
| pièces en grille ternaire | 0,00 | 0,00 | 0,00 | 0,00 |
| comping : écart à la grille, écart type (ms) | 2,43 | — | 22,5 | 2,29 |
| comping : écart à la grille, médiane (ms) | -14,8 | — | -5,26 | 3,09 |
| batterie : écart à la grille, écart type (ms) | 5,06 | 26,4 | — | 4,00 |
| batterie : écart à la grille, médiane (ms) | -16,1 | -15,9 | — | 0,03 |
| kick : écart médian à la grille (ms) | -17,2 | -11,8 | — | 1,34 |
| snare : écart médian à la grille (ms) | -16,8 | -15,8 | — | 0,16 |
| hat_closed : écart médian à la grille (ms) | -14,4 | -14,5 | — | 0,01 |
| basse − grosse caisse, médiane (ms) | 0,00 | — | 0,00 | — |
| basse − grosse caisse, écart type (ms) | 1,69 | — | 6,37 | 1,33 |
| comping − caisse claire, médiane (ms) | 2,34 | — | -5,26 | 1,94 |
| comping − caisse claire, écart type (ms) | 2,01 | — | 10,9 | 2,11 |

## `samba` — profil `gmd_latin_brazilian_samba`

Distance moyenne **1,48** (grille par défaut), 1,37 (grille utilisateur). Tempos générés 89–116 BPM, 0 graines sur 16 détectées ternaires. Percussion hors rôles GMD : 62 % des coups (hauteurs 82, 76, 67, 68, 54). Accords du moteur non analysés : 0.

### Distance par couche et par source

| couche | `gmd` | `groove2groove` | `rwc` | couche | grille utilisateur |
|---|---|---|---|---|---|
| basse | — | 0,91 (19) | 1,49 (19) | **1,20** | 1,28 |
| comping | — | 0,70 (25) | 2,28 (25) | **1,49** | 1,41 |
| batterie | 1,34 (24) | 0,95 (24) | 0,89 (24) | **1,06** | 1,12 |
| mise en place, tempo, swing | 1,21 (8) | 1,91 (6) | 1,87 (7) | **1,66** | 1,67 |
| harmonie | — | — | 2,01 (13) | **2,01** | — |

Entre parenthèses : nombre de métriques comparées à cette source.

### Les plus grands écarts

1. **harmonie — répétition de l'accord à 16 mesures** (écart : 8,30 × l'écart typique entre deux styles) : généré 1,00, cible 0,32 (rwc) ; valeur par source : rwc 0,32.
   Réglé par : `harmonium/profiles/gmd_latin_brazilian_samba/profile.toml` → `harmony` (table de 3 champs) ; `harmonium/profiles/gmd_latin_brazilian_samba/profile.toml` → `harmony.parts.Grille` (table de 2 champs).
2. **mise en place, tempo, swing — batterie : écart à la grille, écart type** (écart : 6,38 × l'écart typique entre deux styles) : généré 2,60 ms, cible 31,5 ms (gmd) ; valeur par source : gmd 31,5.
   Réglé par : `harmonium/profiles/gmd_latin_brazilian_samba/profile.toml` → `performance.tracks.PercussionHigh.voices` (2 entrées) ; `harmonium/profiles/gmd_latin_brazilian_samba/profile.toml` → `performance.tracks.PercussionLow.voices` (2 entrées).
3. **mise en place, tempo, swing — comping − caisse claire, écart type** (écart : 5,03 × l'écart typique entre deux styles) : généré 2,02 ms, cible 23,1 ms (rwc) ; valeur par source : rwc 23,1.
   Réglé par : `harmonium/profiles/gmd_latin_brazilian_samba/profile.toml` → `performance.tracks.Chords.offsets` (16 valeurs) ; `harmonium/profiles/gmd_latin_brazilian_samba/profile.toml` → `performance.tracks.Chords.jitter` (0.02) ; `harmonium/profiles/gmd_latin_brazilian_samba/profile.toml` → `performance.tracks.PercussionHigh.voices` (2 entrées).
4. **comping — tierce et septième ensemble** (écart : 4,45 × l'écart typique entre deux styles) : généré 0,51, cible 0,33 (groove2groove) ; valeur par source : groove2groove 0,33, rwc 0,06.
   Réglé par : `harmonium/profiles/gmd_latin_brazilian_samba/profile.toml` → `accompaniment.chords.voicing` ('guide_tones') ; `harmonium/profiles/gmd_latin_brazilian_samba/profile.toml` → `accompaniment.chords.spread.up_note_count` (2) ; `harmonium/profiles/gmd_latin_brazilian_samba/profile.toml` → `accompaniment.chords.spread.max_spread_ratio` (0.4).
5. **harmonie — répétition de l'accord à 8 mesures** (écart : 4,44 × l'écart typique entre deux styles) : généré 0,84, cible 0,43 (rwc) ; valeur par source : rwc 0,43.
   Réglé par : `harmonium/profiles/gmd_latin_brazilian_samba/profile.toml` → `harmony` (table de 3 champs) ; `harmonium/profiles/gmd_latin_brazilian_samba/profile.toml` → `harmony.parts.Grille` (table de 2 champs).

Grille utilisateur, plus grands écarts : mise en place, tempo, swing — batterie : écart à la grille, écart type (6,37) ; mise en place, tempo, swing — comping − caisse claire, écart type (5,00) ; mise en place, tempo, swing — kick : écart médian à la grille (3,86) ; comping — tierce et septième ensemble (3,38) ; batterie — coups par mesure : snare (2,94).

### Métriques : généré et références (grille par défaut)

Cellules : valeur de la source ; `d x` = distance de la distribution ou du vecteur au généré ; « écart » = moyenne des écarts normalisés sur les sources.


**basse**

| métrique | généré | `groove2groove` | `rwc` | écart |
|---|---|---|---|---|
| notes par mesure (moyenne) (notes) | 4,52 | 4,09 | 4,34 | 0,20 |
| probabilité d'attaque par pas | vecteur | d 0,15 | d 0,12 | 0,78 |
| mesures couvertes par les motifs x/. de la banque | 0,42 | 0,62 | 0,55 | 0,89 |
| répétition du rythme (retards 1, 2, 4, 8) | vecteur | d 0,11 | d 0,56 | 1,57 |
| répétition rythme + contour (retards 1, 2, 4, 8) | vecteur | d 0,05 | d 0,37 | 1,03 |
| degrés au premier temps | distribution | d 0,34 | d 0,44 | 2,09 |
| degrés aux autres temps | distribution | d 0,28 | d 0,37 | 1,22 |
| degrés hors temps | distribution | d 0,30 | d 0,34 | 1,55 |
| intervalle à la fondamentale | distribution | d 0,23 | d 0,32 | 1,34 |
| approche de l'accord suivant | distribution | d 0,40 | d 0,42 | 2,20 |
| arrivée sur un changement d'accord | distribution | d 0,42 | d 0,42 | 1,61 |
| intervalles mélodiques | distribution | d 0,29 | d 0,26 | 0,85 |
| registre, médiane (MIDI) | 38,0 | 36,0 | 37,0 | 0,40 |
| registre, étendue p5–p95 (demi-tons) | 12,0 | 16,0 | 14,0 | 0,70 |
| durée médiane (temps) | 0,75 | 0,64 | 0,74 | 0,24 |
| durée / temps jusqu'à l'attaque suivante, médiane | 0,99 | 0,85 | 0,98 | 0,78 |
| part de notes détachées (< 0,5) | 0,03 | 0,10 | 0,23 | 2,26 |
| vélocité moyenne (MIDI) | 86,3 | 80,1 | 108 | 1,39 |
| vélocité, écart type (MIDI) | 18,5 | 11,3 | 3,62 | 2,79 |

**comping**

| métrique | généré | `groove2groove` | `rwc` | écart |
|---|---|---|---|---|
| attaques par mesure (moyenne) (attaques) | 5,37 | 8,25 | 15,6 | 1,85 |
| probabilité d'attaque par pas | vecteur | d 0,25 | d 0,64 | 2,25 |
| mesures couvertes par les motifs x/. de la banque | 0,31 | 0,38 | 0,79 | 1,66 |
| part d'attaques hors temps | 0,57 | 0,73 | 0,75 | 1,81 |
| part d'anticipations (dernière croche) | 0,16 | 0,14 | 0,13 | 1,46 |
| répétition du rythme (retards 1, 2, 4, 8) | vecteur | d 0,04 | d 0,64 | 1,35 |
| répétition rythme + classes de hauteur (retards 1, 2, 4, 8) | vecteur | d 0,03 | d 0,04 | 0,43 |
| notes par attaque | distribution | d 0,58 | d 0,48 | 2,24 |
| étendue d'un voicing, médiane (demi-tons) | 7,00 | 6,00 | 20,0 | 2,18 |
| attaques multi-notes dans les empilements les plus vus de la banque | 0,51 | 0,48 | 0,77 | 1,35 |
| tierce présente | 0,69 | 0,54 | 0,36 | 2,96 |
| septième présente | 0,65 | 0,45 | 0,24 | 3,10 |
| fondamentale présente | 0,39 | 0,47 | 0,20 | 1,40 |
| tierce et septième ensemble | 0,51 | 0,33 | 0,06 | 3,28 |
| tension diatonique présente | 0,20 | 0,10 | 0,38 | 1,90 |
| intervalles à la fondamentale présents | distribution | d 0,34 | d 0,74 | 1,25 |
| registre moyen d'un voicing, médiane (MIDI) | 62,2 | 60,5 | 72,0 | 0,95 |
| note la plus grave, médiane (MIDI) | 57,0 | 56,0 | 61,0 | 0,45 |
| note la plus aiguë, médiane (MIDI) | 67,0 | 64,0 | 82,0 | 1,37 |
| durée médiane (temps) | 0,50 | 0,40 | 0,02 | 2,14 |
| durée / écart à l'attaque suivante, médiane | 0,99 | 1,00 | 0,27 | 1,92 |
| part d'attaques détachées (< 0,5) | 0,13 | 0,14 | 0,66 | 1,81 |
| vélocité moyenne (MIDI) | 67,5 | 54,8 | 71,6 | 0,73 |
| vélocité, écart type (MIDI) | 16,7 | 13,7 | 21,9 | 1,59 |
| notes fantômes (< 60 % de la médiane) | 0,04 | 0,04 | 0,08 | 1,23 |

**batterie**

| métrique | généré | `gmd` | `groove2groove` | `rwc` | écart |
|---|---|---|---|---|---|
| coups par mesure : kick (coups) | 4,81 | 7,37 | 3,33 | 6,27 | 1,44 |
| coups par mesure : snare (coups) | 2,57 | 12,4 | 1,56 | 3,57 | 1,88 |
| coups par mesure : sidestick (coups) | 0,00 | 1,77 | 0,58 | 0,26 | 1,04 |
| coups par mesure : hat_closed (coups) | 0,00 | 0,35 | 3,12 | 6,44 | 1,91 |
| coups par mesure : hat_pedal (coups) | 2,00 | 3,80 | 1,69 | 1,46 | 1,36 |
| coups par mesure : hat_open (coups) | 0,00 | 0,19 | 0,29 | 0,21 | 0,86 |
| coups par mesure : ride (coups) | 0,00 | 2,11 | 0,71 | 0,77 | 1,30 |
| coups par mesure : ride_bell (coups) | 0,00 | 0,27 | 0,22 | 0,00 | 1,46 |
| coups par mesure : crash (coups) | 0,00 | 0,08 | 0,01 | 0,16 | 0,29 |
| coups par mesure : tom (coups) | 1,85 | 2,10 | 1,06 | 0,63 | 2,13 |
| probabilité par pas : kick | vecteur | d 0,16 | d 0,17 | d 0,09 | 0,95 |
| probabilité par pas : snare | vecteur | d 0,61 | d 0,11 | d 0,13 | 1,86 |
| probabilité par pas : hat_closed | vecteur | d 0,02 | d 0,20 | d 0,40 | 1,09 |
| probabilité par pas : hat_pedal | vecteur | d 0,11 | d 0,14 | d 0,03 | 0,91 |
| probabilité par pas : hat_open | vecteur | d 0,01 | d 0,02 | d 0,01 | 0,46 |
| probabilité par pas : ride | vecteur | d 0,13 | d 0,04 | d 0,05 | 0,86 |
| rôle qui porte la pulsation | distribution | grille ≠ | grille ≠ | grille ≠ | — |
| figure de la pulsation | distribution | grille ≠ | grille ≠ | grille ≠ | — |
| mesures couvertes par les motifs de grosse caisse de la banque | 0,38 | 0,84 | 0,92 | 0,65 | 1,17 |
| mesures couvertes par les motifs de caisse claire de la banque | 0,75 | 0,48 | 0,85 | 0,52 | 0,80 |
| mesures couvertes par les couples grosse caisse / caisse claire de la banque | 0,02 | 0,39 | 0,69 | 0,02 | 1,00 |
| répétition du couple grosse caisse / caisse claire (retards 1, 2, 4, 8) | vecteur | d 0,19 | d 0,23 | d 0,08 | 0,91 |
| vélocité moyenne : kick (MIDI) | 58,7 | 30,5 | 73,4 | 74,9 | 1,43 |
| vélocité moyenne : snare (MIDI) | 66,9 | 50,2 | 70,2 | 57,0 | 0,71 |
| vélocité moyenne : hat_closed (MIDI) | — | 48,2 | 64,2 | 77,9 | — |
| vélocité moyenne : hat_pedal (MIDI) | 59,7 | 64,3 | 63,3 | 94,2 | 0,97 |
| vélocité moyenne : hat_open (MIDI) | — | 49,9 | 69,8 | 99,5 | — |
| vélocité moyenne : ride (MIDI) | — | 69,4 | 74,7 | 79,0 | — |
| vélocité moyenne : crash (MIDI) | — | 84,0 | 84,1 | 89,7 | — |
| vélocité moyenne : tom (MIDI) | 72,3 | 86,1 | 65,3 | 77,6 | 0,70 |

**mise en place, tempo, swing**

| métrique | généré | `gmd` | `groove2groove` | `rwc` | écart |
|---|---|---|---|---|---|
| tempo, médiane (BPM) | 92,0 | 93,0 | 210 | 120 | 1,71 |
| graines dans la plage p10–p90 de la référence | 0,88 | 0,80 | 0,80 | 0,80 | 1,90 |
| position de la croche retardée, médiane | 0,49 | 0,49 | 0,50 | 0,71 | 1,00 |
| pièces en grille ternaire | 0,00 | 0,00 | 0,00 | 0,00 | 0,00 |
| comping : écart à la grille, écart type (ms) | 1,96 | — | 16,3 | — | 1,63 |
| comping : écart à la grille, médiane (ms) | -5,39 | — | 2,38 | — | 2,52 |
| batterie : écart à la grille, écart type (ms) | 2,60 | 31,5 | — | — | 4,00 |
| batterie : écart à la grille, médiane (ms) | -4,17 | -21,1 | — | — | 3,23 |
| kick : écart médian à la grille (ms) | -1,40 | -16,9 | — | — | 3,86 |
| snare : écart médian à la grille (ms) | -7,30 | -25,0 | — | — | 2,76 |
| hat_closed : écart médian à la grille (ms) | — | -22,6 | — | — | — |
| basse − grosse caisse, médiane (ms) | 0,00 | — | — | 0,00 | — |
| basse − grosse caisse, écart type (ms) | 1,81 | — | — | 5,05 | 0,92 |
| comping − caisse claire, médiane (ms) | 1,37 | — | — | -8,93 | 2,63 |
| comping − caisse claire, écart type (ms) | 2,02 | — | — | 23,1 | 4,00 |

**harmonie**

| métrique | généré | `rwc` | écart |
|---|---|---|---|
| changements d'accord par mesure (médiane) (changements) | 0,90 | 1,34 | 1,36 |
| durée des accords (mesures par accord) | distribution | d 0,60 | 4,00 |
| accords distincts sur 16 mesures (médiane) (accords) | 7,00 | 6,00 | 0,69 |
| accords distincts sur 32 mesures (médiane) (accords) | 7,00 | 7,33 | 0,18 |
| fenêtres de 8 mesures sur ≤ 2 accords | 0,00 | 0,02 | 0,14 |
| répétition de l'accord à 8 mesures | 0,84 | 0,43 | 4,00 |
| répétition de l'accord à 16 mesures | 1,00 | 0,32 | 4,00 |
| qualités d'accord (part du temps) | distribution | d 0,43 | 1,09 |
| part d'accords de dominante | 0,28 | 0,21 | 0,48 |
| part de dominantes secondaires | 0,09 | 0,02 | 1,33 |
| degrés des accords (part du temps) | distribution | d 0,36 | 1,99 |
| part du temps sur des racines hors gamme | 0,00 | 0,16 | 3,47 |
| part de pièces en mode mineur | 0,00 | 0,33 | 2,27 |

## `funk` — profil `gmd_funk`

Distance moyenne **1,40** (grille par défaut), 1,16 (grille utilisateur). Tempos générés 80–126 BPM, 0 graines sur 16 détectées ternaires. Percussion hors rôles GMD : 0 % des coups. Accords du moteur non analysés : 0.

### Distance par couche et par source

| couche | `gmd` | `groove2groove` | `guitarset` | `lmd` | `pdmx` | `rwc` | couche | grille utilisateur |
|---|---|---|---|---|---|---|---|---|
| basse | — | 0,96 (19) | — | — | — | 1,55 (18) | **1,25** | 1,29 |
| comping | — | 1,08 (25) | 0,96 (22) | 1,53 (25) | — | 1,38 (24) | **1,24** | 1,19 |
| batterie | 0,61 (29) | 1,07 (29) | — | — | — | 1,48 (27) | **1,06** | 1,11 |
| mise en place, tempo, swing | 0,43 (9) | 1,35 (6) | 1,42 (6) | — | — | 1,02 (4) | **1,06** | 1,06 |
| harmonie | — | — | — | 2,38 (13) | 2,75 (13) | 2,11 (13) | **2,42** | — |

Entre parenthèses : nombre de métriques comparées à cette source.

### Les plus grands écarts

1. **harmonie — durée des accords (mesures par accord)** (écart : 5,76 × l'écart typique entre deux styles) : écart moyen 0,80 vs lmd ; plus grands écarts : classe demi_mesure : généré 0,08 pour cible 0,82; classe 2 : généré 0,59 pour cible 0,08; classe 4 : généré 0,26 pour cible 0,01.
   Réglé par : `harmonium/profiles/gmd_funk/profile.toml` → `harmony` (table de 4 champs) ; `harmonium/profiles/gmd_funk/profile.toml` → `harmony.parts.Grille` (table de 2 champs).
2. **mise en place, tempo, swing — batterie : écart à la grille, écart type** (écart : 5,28 × l'écart typique entre deux styles) : généré 4,84 ms, cible 28,8 ms (gmd) ; valeur par source : gmd 28,8.
   Réglé par : `harmonium/profiles/gmd_funk/profile.toml` → `performance.tracks.PercussionHigh.voices` (11 entrées) ; `harmonium/profiles/gmd_funk/profile.toml` → `performance.tracks.PercussionLow.voices` (1 entrées).
3. **comping — septième présente** (écart : 4,54 × l'écart typique entre deux styles) : généré 0,71, cible 0,56 (rwc) ; valeur par source : groove2groove 0,48, guitarset 0,05, lmd 0,10, rwc 0,56.
   Réglé par : `harmonium/profiles/gmd_funk/profile.toml` → `accompaniment.chords.voicing` ('guide_tones') ; `harmonium/profiles/gmd_funk/profile.toml` → `accompaniment.chords.color` (table de 5 champs) ; `harmonium/profiles/gmd_funk/profile.toml` → `accompaniment.chords.spread.up_note_count` (2) ; `harmonium/profiles/gmd_funk/profile.toml` → `accompaniment.chords.spread.max_spread_ratio` (0.4).
4. **mise en place, tempo, swing — comping : écart à la grille, écart type** (écart : 3,94 × l'écart typique entre deux styles) : généré 2,32 ms, cible 24,9 ms (guitarset) ; valeur par source : groove2groove 48,7, guitarset 24,9.
   Réglé par : `harmonium/profiles/gmd_funk/profile.toml` → `performance.tracks.Chords.offsets` (16 valeurs) ; `harmonium/profiles/gmd_funk/profile.toml` → `performance.tracks.Chords.jitter` (0.02).
5. **comping — tierce et septième ensemble** (écart : 3,76 × l'écart typique entre deux styles) : généré 0,48, cible 0,52 (rwc) ; valeur par source : groove2groove 0,36, guitarset 0,04, lmd 0,01, rwc 0,52.
   Réglé par : `harmonium/profiles/gmd_funk/profile.toml` → `accompaniment.chords.voicing` ('guide_tones') ; `harmonium/profiles/gmd_funk/profile.toml` → `accompaniment.chords.color` (table de 5 champs) ; `harmonium/profiles/gmd_funk/profile.toml` → `accompaniment.chords.spread.up_note_count` (2) ; `harmonium/profiles/gmd_funk/profile.toml` → `accompaniment.chords.spread.max_spread_ratio` (0.4).

Grille utilisateur, plus grands écarts : mise en place, tempo, swing — batterie : écart à la grille, écart type (5,29) ; mise en place, tempo, swing — comping : écart à la grille, écart type (3,94) ; comping — tierce et septième ensemble (3,12) ; comping — septième présente (3,07) ; batterie — coups par mesure : snare (2,89).

### Métriques : généré et références (grille par défaut)

Cellules : valeur de la source ; `d x` = distance de la distribution ou du vecteur au généré ; « écart » = moyenne des écarts normalisés sur les sources.


**basse**

| métrique | généré | `groove2groove` | `rwc` | écart |
|---|---|---|---|---|
| notes par mesure (moyenne) (notes) | 5,74 | 5,62 | 7,70 | 0,72 |
| probabilité d'attaque par pas | vecteur | d 0,20 | d 0,25 | 1,34 |
| mesures couvertes par les motifs x/. de la banque | 0,09 | 0,20 | — | 0,43 |
| répétition du rythme (retards 1, 2, 4, 8) | vecteur | d 0,05 | d 0,41 | 1,08 |
| répétition rythme + contour (retards 1, 2, 4, 8) | vecteur | d 0,04 | d 0,44 | 1,18 |
| degrés au premier temps | distribution | d 0,31 | d 0,31 | 1,63 |
| degrés aux autres temps | distribution | d 0,32 | d 0,57 | 1,67 |
| degrés hors temps | distribution | d 0,32 | d 0,45 | 1,91 |
| intervalle à la fondamentale | distribution | d 0,31 | d 0,45 | 1,86 |
| approche de l'accord suivant | distribution | d 0,28 | d 0,56 | 2,23 |
| arrivée sur un changement d'accord | distribution | d 0,35 | d 0,74 | 2,06 |
| intervalles mélodiques | distribution | d 0,38 | d 0,57 | 1,48 |
| registre, médiane (MIDI) | 38,0 | 36,0 | 32,0 | 1,06 |
| registre, étendue p5–p95 (demi-tons) | 20,0 | 16,0 | 12,0 | 1,40 |
| durée médiane (temps) | 0,50 | 0,26 | 0,25 | 0,99 |
| durée / temps jusqu'à l'attaque suivante, médiane | 0,99 | 0,75 | 1,00 | 1,30 |
| part de notes détachées (< 0,5) | 0,09 | 0,30 | 0,18 | 2,50 |
| vélocité moyenne (MIDI) | 85,3 | 84,1 | 96,3 | 0,62 |
| vélocité, écart type (MIDI) | 11,2 | 14,8 | 14,3 | 0,85 |

**comping**

| métrique | généré | `groove2groove` | `guitarset` | `lmd` | `rwc` | écart |
|---|---|---|---|---|---|---|
| attaques par mesure (moyenne) (attaques) | 6,25 | 6,91 | 7,81 | 11,0 | 7,55 | 0,59 |
| probabilité d'attaque par pas | vecteur | d 0,12 | d 0,12 | d 0,30 | d 0,19 | 0,93 |
| mesures couvertes par les motifs x/. de la banque | 0,13 | 0,21 | 0,15 | 0,02 | — | 0,39 |
| part d'attaques hors temps | 0,65 | 0,67 | 0,68 | 0,72 | 0,69 | 0,49 |
| part d'anticipations (dernière croche) | 0,15 | 0,08 | 0,12 | 0,12 | 0,09 | 2,65 |
| répétition du rythme (retards 1, 2, 4, 8) | vecteur | d 0,05 | d 0,14 | d 0,51 | d 0,34 | 1,02 |
| répétition rythme + classes de hauteur (retards 1, 2, 4, 8) | vecteur | d 0,06 | d 0,07 | d 0,30 | d 0,44 | 2,31 |
| notes par attaque | distribution | d 0,36 | d 0,44 | d 0,55 | d 0,30 | 1,74 |
| étendue d'un voicing, médiane (demi-tons) | 7,00 | 5,00 | 7,00 | 9,00 | 9,00 | 0,54 |
| attaques multi-notes dans les empilements les plus vus de la banque | 0,67 | 0,56 | 0,59 | 0,60 | 1,00 | 1,13 |
| tierce présente | 0,68 | 0,56 | 0,47 | 0,52 | 0,77 | 1,81 |
| septième présente | 0,71 | 0,48 | 0,05 | 0,10 | 0,56 | 3,05 |
| fondamentale présente | 0,52 | 0,47 | 0,58 | 0,56 | 0,63 | 0,64 |
| tierce et septième ensemble | 0,48 | 0,36 | 0,04 | 0,01 | 0,52 | 2,56 |
| tension diatonique présente | 0,17 | 0,09 | 0,30 | 0,21 | 0,45 | 1,75 |
| intervalles à la fondamentale présents | distribution | d 0,53 | d 0,52 | d 0,89 | d 0,46 | 1,38 |
| registre moyen d'un voicing, médiane (MIDI) | 67,0 | 59,5 | 61,0 | 61,5 | 62,5 | 0,97 |
| note la plus grave, médiane (MIDI) | 65,0 | 56,0 | 56,0 | 53,0 | 57,0 | 1,69 |
| note la plus aiguë, médiane (MIDI) | 71,0 | 63,0 | 65,0 | 71,0 | 71,0 | 0,53 |
| durée médiane (temps) | 0,25 | 0,20 | 0,32 | 0,17 | 0,25 | 0,37 |
| durée / écart à l'attaque suivante, médiane | 0,97 | 0,64 | 0,94 | 0,67 | 0,50 | 1,48 |
| part d'attaques détachées (< 0,5) | 0,30 | 0,43 | 0,22 | 0,35 | 0,43 | 0,62 |
| vélocité moyenne (MIDI) | 71,0 | 58,4 | — | 83,1 | 84,7 | 1,11 |
| vélocité, écart type (MIDI) | 17,4 | 15,8 | — | 21,2 | 18,9 | 0,90 |
| notes fantômes (< 60 % de la médiane) | 0,08 | 0,04 | — | 0,06 | 0,06 | 1,82 |

**batterie**

| métrique | généré | `gmd` | `groove2groove` | `rwc` | écart |
|---|---|---|---|---|---|
| coups par mesure : kick (coups) | 2,79 | 4,12 | 3,85 | 2,22 | 0,78 |
| coups par mesure : snare (coups) | 7,03 | 6,72 | 2,84 | 2,04 | 2,56 |
| coups par mesure : sidestick (coups) | 0,00 | 0,22 | 0,08 | 0,01 | 0,12 |
| coups par mesure : hat_closed (coups) | 6,54 | 6,15 | 5,72 | 7,08 | 0,34 |
| coups par mesure : hat_pedal (coups) | 0,96 | 2,03 | 1,21 | 0,43 | 0,95 |
| coups par mesure : hat_open (coups) | 0,20 | 0,96 | 0,84 | 0,83 | 2,54 |
| coups par mesure : ride (coups) | 0,68 | 1,19 | 0,95 | 0,00 | 0,53 |
| coups par mesure : ride_bell (coups) | 0,00 | 0,13 | 0,58 | 0,00 | 1,72 |
| coups par mesure : crash (coups) | 0,00 | 0,16 | 0,17 | 0,22 | 0,64 |
| coups par mesure : tom (coups) | 0,15 | 0,34 | 0,81 | 0,08 | 0,87 |
| probabilité par pas : kick | vecteur | d 0,10 | d 0,16 | d 0,15 | 0,95 |
| probabilité par pas : snare | vecteur | d 0,10 | d 0,28 | d 0,31 | 1,53 |
| probabilité par pas : hat_closed | vecteur | d 0,10 | d 0,12 | d 0,12 | 0,60 |
| probabilité par pas : hat_pedal | vecteur | d 0,07 | d 0,08 | d 0,04 | 0,60 |
| probabilité par pas : hat_open | vecteur | d 0,05 | d 0,03 | d 0,05 | 1,40 |
| probabilité par pas : ride | vecteur | d 0,03 | d 0,01 | d 0,04 | 0,33 |
| rôle qui porte la pulsation | distribution | d 0,09 | d 0,10 | d 0,10 | 0,29 |
| figure de la pulsation | distribution | d 0,24 | d 0,13 | d 0,28 | 0,55 |
| mesures couvertes par les motifs de grosse caisse de la banque | 0,24 | 0,37 | 0,43 | 0,33 | 0,92 |
| mesures couvertes par les motifs de caisse claire de la banque | 0,22 | 0,37 | 0,63 | 0,37 | 1,47 |
| mesures couvertes par les couples grosse caisse / caisse claire de la banque | 0,11 | 0,24 | 0,26 | — | 0,77 |
| répétition du couple grosse caisse / caisse claire (retards 1, 2, 4, 8) | vecteur | d 0,03 | d 0,17 | d 0,49 | 1,25 |
| vélocité moyenne : kick (MIDI) | 84,5 | 58,9 | 80,5 | 97,5 | 1,03 |
| vélocité moyenne : snare (MIDI) | 64,9 | 66,7 | 73,6 | 97,6 | 1,03 |
| vélocité moyenne : hat_closed (MIDI) | 70,3 | 62,7 | 75,5 | 87,2 | 1,11 |
| vélocité moyenne : hat_pedal (MIDI) | 67,6 | 54,1 | 60,7 | 89,8 | 0,97 |
| vélocité moyenne : hat_open (MIDI) | 91,3 | 97,7 | 73,8 | 98,6 | 1,00 |
| vélocité moyenne : ride (MIDI) | 75,2 | 73,9 | 71,7 | — | 0,25 |
| vélocité moyenne : crash (MIDI) | — | 67,5 | 68,0 | 99,6 | — |
| vélocité moyenne : tom (MIDI) | 94,0 | 104 | 63,6 | 102 | 1,30 |

**mise en place, tempo, swing**

| métrique | généré | `gmd` | `groove2groove` | `guitarset` | `rwc` | écart |
|---|---|---|---|---|---|---|
| tempo, médiane (BPM) | 101 | 100 | 120 | 110 | 120 | 0,47 |
| graines dans la plage p10–p90 de la référence | 0,88 | 0,80 | 0,80 | 0,80 | 0,80 | 1,29 |
| position de la croche retardée, médiane | 0,49 | 0,51 | 0,50 | 0,54 | 0,50 | 0,29 |
| pièces en grille ternaire | 0,00 | 0,02 | 0,26 | 0,00 | 0,00 | 0,20 |
| comping : écart à la grille, écart type (ms) | 2,32 | — | 48,7 | 24,9 | — | 3,29 |
| comping : écart à la grille, médiane (ms) | -5,43 | — | 0,00 | 10,3 | — | 2,88 |
| batterie : écart à la grille, écart type (ms) | 4,84 | 28,8 | — | — | — | 4,00 |
| batterie : écart à la grille, médiane (ms) | -5,90 | -7,89 | — | — | — | 0,38 |
| kick : écart médian à la grille (ms) | -7,50 | -7,80 | — | — | — | 0,07 |
| snare : écart médian à la grille (ms) | -2,80 | -4,60 | — | — | — | 0,28 |
| hat_closed : écart médian à la grille (ms) | -5,80 | -6,30 | — | — | — | 0,07 |

**harmonie**

| métrique | généré | `lmd` | `pdmx` | `rwc` | écart |
|---|---|---|---|---|---|
| changements d'accord par mesure (médiane) (changements) | 0,31 | 1,45 | 1,51 | 1,58 | 3,72 |
| durée des accords (mesures par accord) | distribution | d 0,80 | d 0,82 | d 0,82 | 4,00 |
| accords distincts sur 16 mesures (médiane) (accords) | 2,50 | 4,11 | 6,50 | 3,12 | 1,43 |
| accords distincts sur 32 mesures (médiane) (accords) | 3,00 | 5,67 | 9,00 | 4,50 | 1,89 |
| fenêtres de 8 mesures sur ≤ 2 accords | 0,74 | 0,37 | 0,21 | 0,49 | 2,18 |
| répétition de l'accord à 8 mesures | 0,70 | 0,44 | 0,34 | 0,47 | 3,03 |
| répétition de l'accord à 16 mesures | 0,49 | 0,41 | 0,26 | 0,36 | 1,77 |
| qualités d'accord (part du temps) | distribution | d 0,66 | d 0,57 | d 0,44 | 1,43 |
| part d'accords de dominante | 0,66 | 0,17 | 0,18 | 0,30 | 2,99 |
| part de dominantes secondaires | 0,16 | 0,04 | 0,02 | 0,00 | 2,64 |
| degrés des accords (part du temps) | distribution | d 0,43 | d 0,39 | d 0,34 | 2,12 |
| part du temps sur des racines hors gamme | 0,03 | 0,04 | 0,08 | 0,07 | 0,81 |
| part de pièces en mode mineur | 0,69 | 0,35 | 0,50 | 0,67 | 1,24 |

## `reggae` — profil `gmd_reggae`

Distance moyenne **1,37** (grille par défaut), 1,33 (grille utilisateur). Tempos générés 83–121 BPM, 0 graines sur 16 détectées ternaires. Percussion hors rôles GMD : 0 % des coups. Accords du moteur non analysés : 0.

### Distance par couche et par source

| couche | `dubroom` | `gmd` | `groove2groove` | `lmd` | `midicaps` | `rwc` | couche | grille utilisateur |
|---|---|---|---|---|---|---|---|---|
| basse | 1,45 (19) | — | 1,29 (19) | 2,08 (19) | — | 1,22 (19) | **1,51** | 1,51 |
| comping | 1,43 (25) | — | 1,33 (25) | 1,83 (25) | — | 1,66 (24) | **1,56** | 1,65 |
| batterie | 1,08 (28) | 1,13 (28) | 1,07 (28) | 1,54 (28) | — | 1,22 (28) | **1,21** | 1,15 |
| mise en place, tempo, swing | 1,21 (4) | 1,11 (9) | 1,84 (9) | 0,34 (4) | — | 0,66 (4) | **1,03** | 1,02 |
| harmonie | 1,41 (13) | — | — | 1,53 (13) | 1,59 (13) | 1,62 (13) | **1,54** | — |

Entre parenthèses : nombre de métriques comparées à cette source.

### Les plus grands écarts

1. **mise en place, tempo, swing — comping : écart à la grille, médiane** (écart : 6,70 × l'écart typique entre deux styles) : généré -20,6 ms, cible 0,00 ms (groove2groove) ; valeur par source : groove2groove 0,00.
   Réglé par : `harmonium/profiles/gmd_reggae/profile.toml` → `performance.tracks.Chords.offsets` (16 valeurs) ; `harmonium/profiles/gmd_reggae/profile.toml` → `performance.tracks.Chords.jitter` (0.02).
2. **comping — part d'anticipations (dernière croche)** (écart : 5,84 × l'écart typique entre deux styles) : généré 0,27, cible 0,24 (rwc) ; valeur par source : dubroom 0,13, groove2groove 0,12, lmd 0,14, rwc 0,24.
   Réglé par : `harmonium/profiles/gmd_reggae/profile.toml` → `accompaniment.chords.comping` (11 entrées) ; `harmonium/profiles/gmd_reggae/profile.toml` → `accompaniment.chords.patterns` (1 entrées) ; `harmonium/profiles/gmd_reggae/profile.toml` → `accompaniment.chords.phrases` (16 entrées) ; `harmonium/profiles/gmd_reggae/profile.toml` → `accompaniment.chords.default_pattern` (0).
3. **comping — notes fantômes (< 60 % de la médiane)** (écart : 5,84 × l'écart typique entre deux styles) : généré 0,14, cible 0,16 (dubroom) ; valeur par source : dubroom 0,16, groove2groove 0,02, lmd 0,04, rwc 0,02.
   Réglé par : `harmonium/profiles/gmd_reggae/profile.toml` → `accompaniment.chords.comping` (11 entrées) ; `harmonium/profiles/gmd_reggae/profile.toml` → `accompaniment.chords.spread.velocity_jitter` (4).
4. **mise en place, tempo, swing — batterie : écart à la grille, écart type** (écart : 4,57 × l'écart typique entre deux styles) : généré 7,60 ms, cible 28,3 ms (gmd) ; valeur par source : gmd 28,3.
   Réglé par : `harmonium/profiles/gmd_reggae/profile.toml` → `performance.tracks.PercussionHigh.voices` (5 entrées) ; `harmonium/profiles/gmd_reggae/profile.toml` → `performance.tracks.PercussionLow.voices` (1 entrées).
5. **harmonie — durée des accords (mesures par accord)** (écart : 3,97 × l'écart typique entre deux styles) : écart moyen 0,36 vs rwc ; plus grands écarts : classe demi_mesure : généré 0,00 pour cible 0,36; classe 1 : généré 0,71 pour cible 0,49; classe 2 : généré 0,25 pour cible 0,15.
   Réglé par : `harmonium/profiles/gmd_reggae/profile.toml` → `harmony` (table de 4 champs).

Grille utilisateur, plus grands écarts : comping — part d'anticipations (dernière croche) (7,30) ; mise en place, tempo, swing — comping : écart à la grille, médiane (6,70) ; comping — notes fantômes (< 60 % de la médiane) (5,98) ; mise en place, tempo, swing — batterie : écart à la grille, écart type (4,62) ; comping — septième présente (4,14).

### Métriques : généré et références (grille par défaut)

Cellules : valeur de la source ; `d x` = distance de la distribution ou du vecteur au généré ; « écart » = moyenne des écarts normalisés sur les sources.


**basse**

| métrique | généré | `dubroom` | `groove2groove` | `lmd` | `rwc` | écart |
|---|---|---|---|---|---|---|
| notes par mesure (moyenne) (notes) | 3,76 | 4,86 | 5,13 | 7,92 | 4,41 | 1,25 |
| probabilité d'attaque par pas | vecteur | d 0,12 | d 0,21 | d 0,29 | d 0,25 | 1,27 |
| mesures couvertes par les motifs x/. de la banque | 0,21 | 0,41 | 0,26 | 0,51 | 0,05 | 0,78 |
| répétition du rythme (retards 1, 2, 4, 8) | vecteur | d 0,41 | d 0,06 | d 0,44 | d 0,35 | 1,46 |
| répétition rythme + contour (retards 1, 2, 4, 8) | vecteur | d 0,36 | d 0,11 | d 0,20 | d 0,19 | 1,04 |
| degrés au premier temps | distribution | d 0,52 | d 0,24 | d 0,24 | d 0,11 | 1,48 |
| degrés aux autres temps | distribution | d 0,29 | d 0,26 | d 0,28 | d 0,54 | 1,28 |
| degrés hors temps | distribution | d 0,54 | d 0,33 | d 0,32 | d 0,41 | 1,96 |
| intervalle à la fondamentale | distribution | d 0,37 | d 0,25 | d 0,28 | d 0,33 | 1,51 |
| approche de l'accord suivant | distribution | d 0,24 | d 0,24 | d 0,19 | d 0,20 | 1,16 |
| arrivée sur un changement d'accord | distribution | d 0,41 | d 0,24 | d 0,24 | d 0,33 | 1,17 |
| intervalles mélodiques | distribution | d 0,36 | d 0,30 | d 0,41 | d 0,55 | 1,25 |
| registre, médiane (MIDI) | 35,0 | 33,0 | 36,0 | 40,0 | 36,0 | 0,60 |
| registre, étendue p5–p95 (demi-tons) | 17,0 | 20,0 | 15,0 | 39,0 | 16,0 | 1,35 |
| durée médiane (temps) | 1,00 | 0,44 | 0,29 | 0,25 | 0,39 | 2,67 |
| durée / temps jusqu'à l'attaque suivante, médiane | 1,00 | 0,74 | 0,60 | 0,75 | 0,80 | 2,84 |
| part de notes détachées (< 0,5) | 0,02 | 0,10 | 0,38 | 0,24 | 0,16 | 2,85 |
| vélocité moyenne (MIDI) | 91,4 | 97,8 | 78,5 | 89,9 | 106 | 0,88 |
| vélocité, écart type (MIDI) | 11,2 | 22,1 | 14,8 | 26,9 | 6,58 | 2,20 |

**comping**

| métrique | généré | `dubroom` | `groove2groove` | `lmd` | `rwc` | écart |
|---|---|---|---|---|---|---|
| attaques par mesure (moyenne) (attaques) | 4,09 | 6,85 | 5,90 | 8,83 | 5,30 | 0,74 |
| probabilité d'attaque par pas | vecteur | d 0,23 | d 0,15 | d 0,33 | d 0,21 | 1,17 |
| mesures couvertes par les motifs x/. de la banque | 0,47 | 0,50 | 0,41 | 0,65 | — | 0,51 |
| part d'attaques hors temps | 0,88 | 0,66 | 0,70 | 0,67 | 0,58 | 2,45 |
| part d'anticipations (dernière croche) | 0,27 | 0,13 | 0,12 | 0,14 | 0,24 | 3,41 |
| répétition du rythme (retards 1, 2, 4, 8) | vecteur | d 0,26 | d 0,09 | d 0,35 | d 0,64 | 1,34 |
| répétition rythme + classes de hauteur (retards 1, 2, 4, 8) | vecteur | d 0,24 | d 0,04 | d 0,15 | d 0,32 | 2,35 |
| notes par attaque | distribution | d 0,12 | d 0,72 | d 0,73 | d 0,53 | 2,21 |
| étendue d'un voicing, médiane (demi-tons) | 8,00 | 7,00 | 8,00 | 9,00 | 5,00 | 0,45 |
| attaques multi-notes dans les empilements les plus vus de la banque | 0,82 | 0,95 | 0,49 | 0,37 | 1,00 | 0,82 |
| tierce présente | 0,95 | 0,91 | 0,65 | 0,56 | 0,71 | 2,82 |
| septième présente | 0,00 | 0,11 | 0,54 | 0,12 | 0,08 | 1,86 |
| fondamentale présente | 0,99 | 0,87 | 0,50 | 0,70 | 0,65 | 2,88 |
| tierce et septième ensemble | 0,00 | 0,09 | 0,46 | 0,08 | 0,01 | 1,63 |
| tension diatonique présente | 0,03 | 0,05 | 0,08 | 0,08 | 0,01 | 0,47 |
| intervalles à la fondamentale présents | distribution | d 0,46 | d 1,17 | d 0,78 | d 0,62 | 1,75 |
| registre moyen d'un voicing, médiane (MIDI) | 65,7 | 60,3 | 62,0 | 55,0 | 64,0 | 0,88 |
| note la plus grave, médiane (MIDI) | 61,0 | 56,0 | 58,0 | 45,0 | 61,0 | 1,07 |
| note la plus aiguë, médiane (MIDI) | 69,0 | 64,0 | 65,0 | 65,0 | 67,0 | 0,57 |
| durée médiane (temps) | 0,50 | 0,17 | 0,23 | 0,24 | 0,17 | 2,20 |
| durée / écart à l'attaque suivante, médiane | 0,50 | 0,38 | 0,50 | 0,71 | 0,20 | 0,83 |
| part d'attaques détachées (< 0,5) | 0,48 | 0,62 | 0,50 | 0,31 | 0,72 | 0,92 |
| vélocité moyenne (MIDI) | 76,7 | 85,6 | 56,8 | 87,3 | 84,4 | 1,03 |
| vélocité, écart type (MIDI) | 18,4 | 37,9 | 16,1 | 23,3 | 18,3 | 1,71 |
| notes fantômes (< 60 % de la médiane) | 0,14 | 0,16 | 0,02 | 0,04 | 0,02 | 3,25 |

**batterie**

| métrique | généré | `dubroom` | `gmd` | `groove2groove` | `lmd` | `rwc` | écart |
|---|---|---|---|---|---|---|---|
| coups par mesure : kick (coups) | 2,44 | 2,47 | 2,67 | 2,81 | 4,01 | 1,77 | 0,45 |
| coups par mesure : snare (coups) | 1,56 | 1,40 | 3,98 | 1,80 | 2,82 | 1,10 | 0,74 |
| coups par mesure : sidestick (coups) | 1,98 | 0,63 | 1,21 | 0,48 | 1,09 | 0,40 | 1,45 |
| coups par mesure : hat_closed (coups) | 5,51 | 6,70 | 5,71 | 7,48 | 6,16 | 3,25 | 0,73 |
| coups par mesure : hat_pedal (coups) | 0,60 | 0,01 | 0,86 | 0,47 | 1,38 | 0,87 | 0,63 |
| coups par mesure : hat_open (coups) | 0,60 | 0,63 | 1,48 | 0,50 | 0,90 | 0,11 | 1,35 |
| coups par mesure : ride (coups) | 0,00 | 0,00 | 0,00 | 0,44 | 0,56 | 0,48 | 0,32 |
| coups par mesure : ride_bell (coups) | 0,00 | 0,00 | 0,00 | 0,17 | 0,01 | 0,00 | 0,32 |
| coups par mesure : crash (coups) | 0,00 | 0,09 | 0,13 | 0,04 | 0,19 | 0,31 | 0,53 |
| coups par mesure : tom (coups) | 0,42 | 0,35 | 0,46 | 0,95 | 1,28 | 0,11 | 1,02 |
| probabilité par pas : kick | vecteur | d 0,15 | d 0,07 | d 0,13 | d 0,20 | d 0,16 | 0,97 |
| probabilité par pas : snare | vecteur | d 0,11 | d 0,18 | d 0,13 | d 0,13 | d 0,08 | 0,83 |
| probabilité par pas : hat_closed | vecteur | d 0,10 | d 0,20 | d 0,24 | d 0,18 | d 0,17 | 0,94 |
| probabilité par pas : hat_pedal | vecteur | d 0,04 | d 0,04 | d 0,05 | d 0,11 | d 0,06 | 0,57 |
| probabilité par pas : hat_open | vecteur | d 0,07 | d 0,10 | d 0,05 | d 0,07 | d 0,04 | 2,06 |
| probabilité par pas : ride | vecteur | d 0,00 | d 0,00 | d 0,06 | d 0,04 | d 0,03 | 0,28 |
| rôle qui porte la pulsation | distribution | d 0,00 | d 0,16 | d 0,10 | d 0,11 | d 0,13 | 0,29 |
| figure de la pulsation | distribution | d 0,38 | d 0,27 | d 0,39 | d 0,73 | d 0,57 | 1,18 |
| mesures couvertes par les motifs de grosse caisse de la banque | 0,28 | 0,81 | 0,50 | 0,65 | 0,81 | 0,60 | 0,73 |
| mesures couvertes par les motifs de caisse claire de la banque | 0,24 | 0,73 | 0,14 | 0,69 | 0,80 | 0,38 | 1,53 |
| mesures couvertes par les couples grosse caisse / caisse claire de la banque | 0,12 | 0,52 | 0,07 | 0,35 | 0,55 | 0,02 | 1,07 |
| répétition du couple grosse caisse / caisse claire (retards 1, 2, 4, 8) | vecteur | d 0,39 | d 0,10 | d 0,30 | d 0,51 | d 0,33 | 1,80 |
| vélocité moyenne : kick (MIDI) | 114 | 108 | 37,2 | 82,6 | 96,3 | 89,6 | 1,97 |
| vélocité moyenne : snare (MIDI) | 86,9 | 91,0 | 50,6 | 75,9 | 94,6 | 104 | 1,09 |
| vélocité moyenne : hat_closed (MIDI) | 81,0 | 83,2 | 56,2 | 74,8 | 89,1 | 94,6 | 1,23 |
| vélocité moyenne : hat_pedal (MIDI) | 79,8 | 108 | 44,7 | 78,5 | 44,7 | 83,6 | 1,42 |
| vélocité moyenne : hat_open (MIDI) | 76,8 | 67,3 | 64,0 | 79,9 | 94,7 | 113 | 1,53 |
| vélocité moyenne : ride (MIDI) | — | — | — | 78,3 | 48,9 | 102 | — |
| vélocité moyenne : crash (MIDI) | — | 104 | 97,1 | 90,4 | 92,8 | 94,4 | — |
| vélocité moyenne : tom (MIDI) | 75,5 | 81,3 | 92,9 | 60,6 | 77,4 | 80,7 | 0,73 |

**mise en place, tempo, swing**

| métrique | généré | `dubroom` | `gmd` | `groove2groove` | `lmd` | `rwc` | écart |
|---|---|---|---|---|---|---|---|
| tempo, médiane (BPM) | 101 | 134 | 102 | 115 | 105 | 130 | 0,64 |
| graines dans la plage p10–p90 de la référence | 0,06 | 0,80 | 0,80 | 0,80 | 0,80 | 0,80 | 1,08 |
| position de la croche retardée, médiane | 0,47 | 0,50 | 0,58 | 0,50 | 0,50 | 0,58 | 0,81 |
| pièces en grille ternaire | 0,00 | 0,08 | 0,25 | 0,39 | 0,00 | 0,00 | 0,42 |
| comping : écart à la grille, écart type (ms) | 3,07 | — | — | 40,9 | — | — | 4,00 |
| comping : écart à la grille, médiane (ms) | -20,6 | — | — | 0,00 | — | — | 4,00 |
| batterie : écart à la grille, écart type (ms) | 7,60 | — | 28,3 | — | — | — | 4,00 |
| batterie : écart à la grille, médiane (ms) | -18,9 | — | -11,2 | — | — | — | 1,48 |
| kick : écart médian à la grille (ms) | -15,2 | — | -11,7 | — | — | — | 0,87 |
| snare : écart médian à la grille (ms) | -20,2 | — | -12,9 | — | — | — | 1,14 |
| hat_closed : écart médian à la grille (ms) | -18,9 | — | -8,00 | — | — | — | 1,59 |
| basse − grosse caisse, médiane (ms) | 0,00 | — | — | 0,00 | — | — | — |
| basse − grosse caisse, écart type (ms) | 5,58 | — | — | 14,3 | — | — | 2,48 |
| comping − caisse claire, médiane (ms) | 2,58 | — | — | 0,00 | — | — | 0,66 |
| comping − caisse claire, écart type (ms) | 6,15 | — | — | 17,0 | — | — | 2,58 |

**harmonie**

| métrique | généré | `dubroom` | `lmd` | `midicaps` | `rwc` | écart |
|---|---|---|---|---|---|---|
| changements d'accord par mesure (médiane) (changements) | 0,78 | 1,03 | 1,30 | 1,01 | 1,02 | 0,96 |
| durée des accords (mesures par accord) | distribution | d 0,57 | d 0,70 | d 0,62 | d 0,36 | 3,63 |
| accords distincts sur 16 mesures (médiane) (accords) | 3,67 | 3,39 | 4,83 | 4,89 | 5,00 | 0,69 |
| accords distincts sur 32 mesures (médiane) (accords) | 4,00 | 4,37 | 6,00 | 6,50 | 7,00 | 1,10 |
| fenêtres de 8 mesures sur ≤ 2 accords | 0,19 | 0,45 | 0,23 | 0,33 | 0,00 | 0,91 |
| répétition de l'accord à 8 mesures | 0,24 | 0,53 | 0,44 | 0,57 | 0,55 | 3,07 |
| répétition de l'accord à 16 mesures | 0,50 | 0,48 | 0,42 | 0,45 | 0,36 | 0,85 |
| qualités d'accord (part du temps) | distribution | d 0,39 | d 0,44 | d 0,54 | d 0,37 | 1,11 |
| part d'accords de dominante | 0,00 | 0,03 | 0,07 | 0,02 | 0,01 | 0,23 |
| part de dominantes secondaires | 0,00 | 0,00 | 0,01 | 0,00 | 0,00 | 0,05 |
| degrés des accords (part du temps) | distribution | d 0,31 | d 0,26 | d 0,38 | d 0,45 | 1,91 |
| part du temps sur des racines hors gamme | 0,00 | 0,09 | 0,07 | 0,00 | 0,08 | 1,30 |
| part de pièces en mode mineur | 0,00 | 0,25 | 0,32 | 0,67 | 0,67 | 2,98 |

## `bossa` — profil `gmd_latin_brazilian_bossa`

Distance moyenne **1,34** (grille par défaut), 1,16 (grille utilisateur). Tempos générés 104–176 BPM, 0 graines sur 16 détectées ternaires. Percussion hors rôles GMD : 0 % des coups. Accords du moteur non analysés : 0.

### Distance par couche et par source

| couche | `groove2groove` | `guitarset` | `lmd` | `rwc` | couche | grille utilisateur |
|---|---|---|---|---|---|---|
| basse | 0,79 (19) | — | 1,01 (19) | 0,82 (19) | **0,87** | 0,80 |
| comping | 0,84 (25) | 0,97 (22) | 0,76 (25) | 1,08 (25) | **0,91** | 0,90 |
| batterie | 1,51 (28) | — | 2,03 (27) | — | **1,77** | 1,77 |
| mise en place, tempo, swing | 1,15 (9) | 1,40 (6) | 0,95 (4) | — | **1,17** | 1,18 |
| harmonie | — | — | 1,96 (13) | 1,96 (13) | **1,96** | — |

Entre parenthèses : nombre de métriques comparées à cette source.

### Les plus grands écarts

1. **harmonie — répétition de l'accord à 16 mesures** (écart : 8,47 × l'écart typique entre deux styles) : généré 1,00, cible 0,41 (rwc) ; valeur par source : lmd 0,21, rwc 0,41.
   Réglé par : `harmonium/profiles/gmd_latin_brazilian_bossa/profile.toml` → `harmony` (table de 3 champs) ; `harmonium/profiles/gmd_latin_brazilian_bossa/profile.toml` → `harmony.parts.Grille` (table de 2 champs).
2. **mise en place, tempo, swing — comping : écart à la grille, médiane** (écart : 5,36 × l'écart typique entre deux styles) : généré -10,7 ms, cible 3,85 ms (groove2groove) ; valeur par source : groove2groove 3,85, guitarset 7,87.
   Réglé par : `harmonium/profiles/gmd_latin_brazilian_bossa/profile.toml` → `performance.tracks.Chords.offsets` (16 valeurs) ; `harmonium/profiles/gmd_latin_brazilian_bossa/profile.toml` → `performance.tracks.Chords.jitter` (0.02).
3. **harmonie — répétition de l'accord à 8 mesures** (écart : 4,28 × l'écart typique entre deux styles) : généré 0,62, cible 0,27 (lmd) ; valeur par source : lmd 0,27, rwc 0,20.
   Réglé par : `harmonium/profiles/gmd_latin_brazilian_bossa/profile.toml` → `harmony` (table de 3 champs) ; `harmonium/profiles/gmd_latin_brazilian_bossa/profile.toml` → `harmony.parts.Grille` (table de 2 champs).
4. **harmonie — durée des accords (mesures par accord)** (écart : 3,32 × l'écart typique entre deux styles) : écart moyen 0,43 vs rwc ; plus grands écarts : classe 1 : généré 0,67 pour cible 0,24; classe demi_mesure : généré 0,26 pour cible 0,65; classe 2 : généré 0,07 pour cible 0,11.
   Réglé par : `harmonium/profiles/gmd_latin_brazilian_bossa/profile.toml` → `harmony` (table de 3 champs) ; `harmonium/profiles/gmd_latin_brazilian_bossa/profile.toml` → `harmony.parts.Grille` (table de 2 champs).
5. **comping — septième présente** (écart : 3,23 × l'écart typique entre deux styles) : généré 0,66, cible 0,61 (lmd) ; valeur par source : groove2groove 0,36, guitarset 0,05, lmd 0,61, rwc 0,45.
   Réglé par : `harmonium/profiles/gmd_latin_brazilian_bossa/profile.toml` → `accompaniment.chords.voicing` ('guide_tones') ; `harmonium/profiles/gmd_latin_brazilian_bossa/profile.toml` → `accompaniment.chords.color` (table de 5 champs) ; `harmonium/profiles/gmd_latin_brazilian_bossa/profile.toml` → `accompaniment.chords.spread.up_note_count` (2) ; `harmonium/profiles/gmd_latin_brazilian_bossa/profile.toml` → `accompaniment.chords.spread.max_spread_ratio` (0.4).

Grille utilisateur, plus grands écarts : mise en place, tempo, swing — comping : écart à la grille, médiane (5,48) ; batterie — vélocité moyenne : ride (3,45) ; batterie — répétition du couple grosse caisse / caisse claire (retards 1, 2, 4, 8) (3,20) ; batterie — coups par mesure : sidestick (2,66) ; batterie — coups par mesure : hat_pedal (2,48).

### Métriques : généré et références (grille par défaut)

Cellules : valeur de la source ; `d x` = distance de la distribution ou du vecteur au généré ; « écart » = moyenne des écarts normalisés sur les sources.


**basse**

| métrique | généré | `groove2groove` | `lmd` | `rwc` | écart |
|---|---|---|---|---|---|
| notes par mesure (moyenne) (notes) | 3,96 | 3,47 | 3,33 | 3,95 | 0,26 |
| probabilité d'attaque par pas | vecteur | d 0,05 | d 0,04 | d 0,06 | 0,31 |
| mesures couvertes par les motifs x/. de la banque | 0,72 | 0,81 | 0,78 | 0,77 | 1,08 |
| répétition du rythme (retards 1, 2, 4, 8) | vecteur | d 0,26 | d 0,25 | d 0,35 | 1,34 |
| répétition rythme + contour (retards 1, 2, 4, 8) | vecteur | d 0,06 | d 0,16 | d 0,17 | 0,64 |
| degrés au premier temps | distribution | d 0,31 | d 0,29 | d 0,22 | 1,47 |
| degrés aux autres temps | distribution | d 0,21 | d 0,46 | d 0,20 | 1,08 |
| degrés hors temps | distribution | d 0,41 | d 0,50 | d 0,36 | 2,08 |
| intervalle à la fondamentale | distribution | d 0,19 | d 0,31 | d 0,19 | 1,11 |
| approche de l'accord suivant | distribution | d 0,26 | d 0,25 | d 0,24 | 1,33 |
| arrivée sur un changement d'accord | distribution | d 0,40 | d 0,29 | d 0,27 | 1,21 |
| intervalles mélodiques | distribution | d 0,33 | d 0,41 | d 0,34 | 1,11 |
| registre, médiane (MIDI) | 36,0 | 36,0 | 42,0 | 36,0 | 0,53 |
| registre, étendue p5–p95 (demi-tons) | 17,0 | 15,0 | 18,0 | 18,0 | 0,31 |
| durée médiane (temps) | 0,50 | 0,96 | 1,09 | 0,50 | 1,42 |
| durée / temps jusqu'à l'attaque suivante, médiane | 1,00 | 0,85 | 0,98 | 0,83 | 1,18 |
| part de notes détachées (< 0,5) | 0,00 | 0,10 | 0,05 | 0,13 | 1,52 |
| vélocité moyenne (MIDI) | 83,6 | 77,4 | 79,7 | 93,0 | 0,66 |
| vélocité, écart type (MIDI) | 12,2 | 11,4 | 8,79 | 13,4 | 0,46 |

**comping**

| métrique | généré | `groove2groove` | `guitarset` | `lmd` | `rwc` | écart |
|---|---|---|---|---|---|---|
| attaques par mesure (moyenne) (attaques) | 3,75 | 5,67 | 6,02 | 8,27 | 6,12 | 0,79 |
| probabilité d'attaque par pas | vecteur | d 0,13 | d 0,15 | d 0,28 | d 0,16 | 0,93 |
| mesures couvertes par les motifs x/. de la banque | 0,26 | 0,54 | 0,37 | 0,39 | 0,67 | 1,38 |
| part d'attaques hors temps | 0,47 | 0,55 | 0,55 | 0,58 | 0,47 | 0,80 |
| part d'anticipations (dernière croche) | 0,15 | 0,14 | 0,12 | 0,12 | 0,13 | 1,28 |
| répétition du rythme (retards 1, 2, 4, 8) | vecteur | d 0,13 | d 0,12 | d 0,10 | d 0,18 | 0,54 |
| répétition rythme + classes de hauteur (retards 1, 2, 4, 8) | vecteur | d 0,04 | d 0,02 | d 0,03 | d 0,16 | 0,78 |
| notes par attaque | distribution | d 0,44 | d 0,39 | d 0,33 | d 0,29 | 1,53 |
| étendue d'un voicing, médiane (demi-tons) | 8,00 | 3,00 | 5,00 | 11,0 | 6,00 | 1,17 |
| attaques multi-notes dans les empilements les plus vus de la banque | 0,40 | 0,57 | 0,63 | 0,27 | 0,78 | 1,00 |
| tierce présente | 0,69 | 0,46 | 0,45 | 0,67 | 0,46 | 2,29 |
| septième présente | 0,66 | 0,36 | 0,05 | 0,61 | 0,45 | 2,55 |
| fondamentale présente | 0,51 | 0,41 | 0,59 | 0,53 | 0,49 | 0,56 |
| tierce et septième ensemble | 0,51 | 0,26 | 0,04 | 0,54 | 0,34 | 2,54 |
| tension diatonique présente | 0,29 | 0,12 | 0,31 | 0,15 | 0,16 | 1,51 |
| intervalles à la fondamentale présents | distribution | d 0,59 | d 0,58 | d 0,45 | d 0,56 | 1,26 |
| registre moyen d'un voicing, médiane (MIDI) | 60,0 | 59,0 | 56,3 | 58,0 | 59,0 | 0,32 |
| note la plus grave, médiane (MIDI) | 56,0 | 55,0 | 52,0 | 49,0 | 54,0 | 0,62 |
| note la plus aiguë, médiane (MIDI) | 64,0 | 62,0 | 60,0 | 66,0 | 65,0 | 0,34 |
| durée médiane (temps) | 0,75 | 0,80 | 0,61 | 0,33 | 0,44 | 1,70 |
| durée / écart à l'attaque suivante, médiane | 0,75 | 1,07 | 1,01 | 0,80 | 0,50 | 1,15 |
| part d'attaques détachées (< 0,5) | 0,19 | 0,15 | 0,13 | 0,23 | 0,39 | 0,57 |
| vélocité moyenne (MIDI) | 68,7 | 55,8 | — | 66,9 | 76,1 | 0,64 |
| vélocité, écart type (MIDI) | 15,1 | 13,4 | — | 15,6 | 16,8 | 0,51 |
| notes fantômes (< 60 % de la médiane) | 0,02 | 0,02 | — | 0,03 | 0,02 | 0,31 |

**batterie**

| métrique | généré | `groove2groove` | `lmd` | écart |
|---|---|---|---|---|
| coups par mesure : kick (coups) | 4,42 | 2,91 | 2,69 | 1,27 |
| coups par mesure : snare (coups) | 0,33 | 1,99 | 2,74 | 1,66 |
| coups par mesure : sidestick (coups) | 1,36 | 1,74 | 5,26 | 2,23 |
| coups par mesure : hat_closed (coups) | 2,58 | 3,01 | 2,25 | 0,22 |
| coups par mesure : hat_pedal (coups) | 2,07 | 0,91 | 0,00 | 2,49 |
| coups par mesure : hat_open (coups) | 0,00 | 0,04 | 0,04 | 0,15 |
| coups par mesure : ride (coups) | 4,52 | 1,84 | 2,23 | 2,71 |
| coups par mesure : ride_bell (coups) | 0,00 | 0,13 | 0,00 | 0,58 |
| coups par mesure : crash (coups) | 0,00 | 0,01 | 0,08 | 0,16 |
| coups par mesure : tom (coups) | 0,25 | 0,21 | 0,35 | 0,20 |
| probabilité par pas : kick | vecteur | d 0,12 | d 0,16 | 0,95 |
| probabilité par pas : snare | vecteur | d 0,12 | d 0,17 | 0,99 |
| probabilité par pas : hat_closed | vecteur | d 0,04 | d 0,14 | 0,47 |
| probabilité par pas : hat_pedal | vecteur | d 0,11 | d 0,13 | 1,16 |
| probabilité par pas : hat_open | vecteur | d 0,00 | d 0,00 | 0,08 |
| probabilité par pas : ride | vecteur | d 0,18 | d 0,14 | 1,83 |
| rôle qui porte la pulsation | distribution | d 0,31 | d 0,35 | 0,94 |
| figure de la pulsation | distribution | d 0,25 | d 0,60 | 1,08 |
| mesures couvertes par les motifs de grosse caisse de la banque | 0,38 | 0,91 | 0,47 | 1,88 |
| mesures couvertes par les motifs de caisse claire de la banque | 0,49 | 0,81 | 0,67 | 1,64 |
| mesures couvertes par les couples grosse caisse / caisse claire de la banque | 0,04 | 0,58 | 0,47 | 2,03 |
| répétition du couple grosse caisse / caisse claire (retards 1, 2, 4, 8) | vecteur | d 0,50 | d 0,65 | 3,17 |
| vélocité moyenne : kick (MIDI) | 46,3 | 59,2 | 71,7 | 1,39 |
| vélocité moyenne : snare (MIDI) | 40,9 | 61,2 | 65,6 | 1,61 |
| vélocité moyenne : hat_closed (MIDI) | 72,0 | 66,2 | 58,8 | 1,06 |
| vélocité moyenne : hat_pedal (MIDI) | 72,9 | 59,2 | — | 0,93 |
| vélocité moyenne : hat_open (MIDI) | — | 64,7 | — | — |
| vélocité moyenne : ride (MIDI) | 90,9 | 63,9 | 56,0 | 3,22 |
| vélocité moyenne : crash (MIDI) | — | 56,4 | 45,8 | — |
| vélocité moyenne : tom (MIDI) | 60,3 | 52,8 | 51,8 | 0,65 |

**mise en place, tempo, swing**

| métrique | généré | `groove2groove` | `guitarset` | `lmd` | écart |
|---|---|---|---|---|---|
| tempo, médiane (BPM) | 128 | 130 | 139 | 140 | 0,31 |
| graines dans la plage p10–p90 de la référence | 0,56 | 0,80 | 0,80 | 0,80 | 1,78 |
| position de la croche retardée, médiane | 0,49 | 0,50 | 0,54 | 0,50 | 0,30 |
| pièces en grille ternaire | 0,00 | 0,00 | 0,11 | 0,00 | 0,11 |
| comping : écart à la grille, écart type (ms) | 7,92 | 17,0 | 23,9 | — | 1,43 |
| comping : écart à la grille, médiane (ms) | -10,7 | 3,85 | 7,87 | — | 4,00 |
| basse − grosse caisse, médiane (ms) | 0,00 | 0,00 | — | — | — |
| basse − grosse caisse, écart type (ms) | 1,36 | 4,35 | — | — | 0,85 |
| comping − caisse claire, médiane (ms) | -3,50 | 3,23 | — | — | 1,72 |
| comping − caisse claire, écart type (ms) | 7,62 | 16,1 | — | — | 2,03 |

**harmonie**

| métrique | généré | `lmd` | `rwc` | écart |
|---|---|---|---|---|
| changements d'accord par mesure (médiane) (changements) | 1,00 | 1,33 | 1,22 | 0,85 |
| durée des accords (mesures par accord) | distribution | d 0,51 | d 0,43 | 3,32 |
| accords distincts sur 16 mesures (médiane) (accords) | 3,50 | 6,71 | 8,00 | 2,65 |
| accords distincts sur 32 mesures (médiane) (accords) | 3,50 | 8,33 | 12,7 | 3,35 |
| fenêtres de 8 mesures sur ≤ 2 accords | 0,00 | 0,07 | 0,02 | 0,27 |
| répétition de l'accord à 8 mesures | 0,62 | 0,27 | 0,20 | 3,93 |
| répétition de l'accord à 16 mesures | 1,00 | 0,21 | 0,41 | 4,00 |
| qualités d'accord (part du temps) | distribution | d 0,57 | d 0,25 | 1,05 |
| part d'accords de dominante | 0,26 | 0,17 | 0,18 | 0,58 |
| part de dominantes secondaires | 0,03 | 0,02 | 0,05 | 0,26 |
| degrés des accords (part du temps) | distribution | d 0,39 | d 0,48 | 2,36 |
| part du temps sur des racines hors gamme | 0,00 | 0,12 | 0,11 | 2,45 |
| part de pièces en mode mineur | 0,00 | 0,27 | 0,33 | 2,07 |

## `blues_shuffle` — profil `gmd_blues_shuffle`

Distance moyenne **1,33** (grille par défaut), 1,10 (grille utilisateur). Tempos générés 78–133 BPM, 16 graines sur 16 détectées ternaires. Percussion hors rôles GMD : 0 % des coups. Accords du moteur non analysés : 0.

### Distance par couche et par source

| couche | `gmd` | `groove2groove` | `lmd` | couche | grille utilisateur |
|---|---|---|---|---|---|
| basse | — | 1,22 (19) | 1,43 (19) | **1,33** | 1,27 |
| comping | — | 1,06 (25) | 1,27 (25) | **1,17** | 1,11 |
| batterie | 1,10 (28) | 1,40 (28) | 1,51 (28) | **1,34** | 1,24 |
| mise en place, tempo, swing | 0,75 (9) | 0,23 (4) | 1,21 (6) | **0,73** | 0,76 |
| harmonie | — | — | 2,12 (13) | **2,12** | — |

Entre parenthèses : nombre de métriques comparées à cette source.

### Les plus grands écarts

1. **mise en place, tempo, swing — batterie : écart à la grille, écart type** (écart : 7,69 × l'écart typique entre deux styles) : généré 6,86 ms, cible 41,7 ms (gmd) ; valeur par source : gmd 41,7.
   Réglé par : `harmonium/profiles/gmd_blues_shuffle/profile.toml` → `performance.tracks.PercussionHigh.voices` (6 entrées) ; `harmonium/profiles/gmd_blues_shuffle/profile.toml` → `performance.tracks.PercussionLow.voices` (1 entrées).
2. **comping — tierce et septième ensemble** (écart : 7,10 × l'écart typique entre deux styles) : généré 0,72, cible 0,34 (groove2groove) ; valeur par source : groove2groove 0,34, lmd 0,08.
   Réglé par : `harmonium/profiles/gmd_blues_shuffle/profile.toml` → `accompaniment.chords.voicing` ('guide_tones') ; `harmonium/profiles/gmd_blues_shuffle/profile.toml` → `accompaniment.chords.color` (table de 4 champs) ; `harmonium/profiles/gmd_blues_shuffle/profile.toml` → `accompaniment.chords.spread.up_note_count` (3) ; `harmonium/profiles/gmd_blues_shuffle/profile.toml` → `accompaniment.chords.spread.max_spread_ratio` (0.4).
3. **comping — septième présente** (écart : 6,20 × l'écart typique entre deux styles) : généré 0,86, cible 0,45 (groove2groove) ; valeur par source : groove2groove 0,45, lmd 0,15.
   Réglé par : `harmonium/profiles/gmd_blues_shuffle/profile.toml` → `accompaniment.chords.voicing` ('guide_tones') ; `harmonium/profiles/gmd_blues_shuffle/profile.toml` → `accompaniment.chords.color` (table de 4 champs) ; `harmonium/profiles/gmd_blues_shuffle/profile.toml` → `accompaniment.chords.spread.up_note_count` (3) ; `harmonium/profiles/gmd_blues_shuffle/profile.toml` → `accompaniment.chords.spread.max_spread_ratio` (0.4).
4. **harmonie — part d'accords de dominante** (écart : 5,08 × l'écart typique entre deux styles) : généré 0,93, cible 0,18 (lmd) ; valeur par source : lmd 0,18.
   Réglé par : `harmonium/profiles/gmd_blues_shuffle/profile.toml` → `harmony` (table de 3 champs).
5. **harmonie — durée des accords (mesures par accord)** (écart : 5,03 × l'écart typique entre deux styles) : écart moyen 0,71 vs lmd ; plus grands écarts : classe demi_mesure : généré 0,00 pour cible 0,71; classe 1 : généré 0,68 pour cible 0,19; classe 2 : généré 0,28 pour cible 0,09.
   Réglé par : `harmonium/profiles/gmd_blues_shuffle/profile.toml` → `harmony` (table de 3 champs).

Grille utilisateur, plus grands écarts : mise en place, tempo, swing — batterie : écart à la grille, écart type (7,73) ; comping — tierce et septième ensemble (5,16) ; comping — tierce présente (5,13) ; mise en place, tempo, swing — comping : écart à la grille, écart type (4,26) ; basse — part de notes détachées (< 0,5) (3,17).

### Métriques : généré et références (grille par défaut)

Cellules : valeur de la source ; `d x` = distance de la distribution ou du vecteur au généré ; « écart » = moyenne des écarts normalisés sur les sources.


**basse**

| métrique | généré | `groove2groove` | `lmd` | écart |
|---|---|---|---|---|
| notes par mesure (moyenne) (notes) | 7,13 | 4,78 | 5,87 | 1,24 |
| probabilité d'attaque par pas | vecteur | d 0,20 | d 0,23 | 1,27 |
| mesures couvertes par les motifs x/. de la banque | 0,96 | 0,69 | 0,62 | 1,42 |
| répétition du rythme (retards 1, 2, 4, 8) | vecteur | d 0,23 | d 0,20 | 0,99 |
| répétition rythme + contour (retards 1, 2, 4, 8) | vecteur | d 0,05 | d 0,02 | 0,18 |
| degrés au premier temps | distribution | d 0,34 | d 0,29 | 1,66 |
| degrés aux autres temps | distribution | d 0,33 | d 0,39 | 1,35 |
| degrés hors temps | distribution | d 0,37 | d 0,32 | 1,70 |
| intervalle à la fondamentale | distribution | d 0,34 | d 0,29 | 1,54 |
| approche de l'accord suivant | distribution | d 0,28 | d 0,28 | 1,51 |
| arrivée sur un changement d'accord | distribution | d 0,36 | d 0,35 | 1,35 |
| intervalles mélodiques | distribution | d 0,45 | d 0,43 | 1,36 |
| registre, médiane (MIDI) | 41,0 | 36,0 | 40,0 | 0,80 |
| registre, étendue p5–p95 (demi-tons) | 18,0 | 15,0 | 33,0 | 2,11 |
| durée médiane (temps) | 0,64 | 0,49 | 0,40 | 0,79 |
| durée / temps jusqu'à l'attaque suivante, médiane | 1,00 | 0,78 | 0,83 | 2,02 |
| part de notes détachées (< 0,5) | 0,01 | 0,12 | 0,28 | 2,98 |
| vélocité moyenne (MIDI) | 88,3 | 77,2 | 95,4 | 0,92 |
| vélocité, écart type (MIDI) | 10,2 | 15,3 | 16,6 | 1,45 |

**comping**

| métrique | généré | `groove2groove` | `lmd` | écart |
|---|---|---|---|---|
| attaques par mesure (moyenne) (attaques) | 5,49 | 5,26 | 6,88 | 0,23 |
| probabilité d'attaque par pas | vecteur | d 0,07 | d 0,12 | 0,48 |
| mesures couvertes par les motifs x/. de la banque | 0,75 | 0,53 | 0,68 | 0,55 |
| part d'attaques hors temps | 0,44 | 0,50 | 0,50 | 0,65 |
| part d'anticipations (dernière croche) | 0,12 | 0,10 | 0,09 | 1,05 |
| répétition du rythme (retards 1, 2, 4, 8) | vecteur | d 0,04 | d 0,09 | 0,25 |
| répétition rythme + classes de hauteur (retards 1, 2, 4, 8) | vecteur | d 0,04 | d 0,06 | 0,61 |
| notes par attaque | distribution | d 0,57 | d 0,77 | 2,83 |
| étendue d'un voicing, médiane (demi-tons) | 8,00 | 7,00 | 7,00 | 0,36 |
| attaques multi-notes dans les empilements les plus vus de la banque | 0,17 | 0,46 | 0,59 | 1,45 |
| tierce présente | 0,84 | 0,53 | 0,43 | 3,93 |
| septième présente | 0,86 | 0,45 | 0,15 | 4,00 |
| fondamentale présente | 0,62 | 0,61 | 0,63 | 0,09 |
| tierce et septième ensemble | 0,72 | 0,34 | 0,08 | 4,00 |
| tension diatonique présente | 0,18 | 0,11 | 0,05 | 1,32 |
| intervalles à la fondamentale présents | distribution | d 0,91 | d 0,85 | 2,03 |
| registre moyen d'un voicing, médiane (MIDI) | 61,7 | 58,0 | 60,7 | 0,38 |
| note la plus grave, médiane (MIDI) | 57,0 | 53,0 | 55,0 | 0,54 |
| note la plus aiguë, médiane (MIDI) | 66,0 | 62,0 | 68,0 | 0,46 |
| durée médiane (temps) | 0,65 | 0,31 | 0,21 | 2,88 |
| durée / écart à l'attaque suivante, médiane | 0,98 | 0,70 | 0,62 | 1,68 |
| part d'attaques détachées (< 0,5) | 0,08 | 0,36 | 0,42 | 2,00 |
| vélocité moyenne (MIDI) | 73,8 | 59,1 | 83,1 | 1,05 |
| vélocité, écart type (MIDI) | 17,9 | 16,0 | 23,6 | 1,47 |
| notes fantômes (< 60 % de la médiane) | 0,04 | 0,03 | 0,02 | 0,80 |

**batterie**

| métrique | généré | `gmd` | `groove2groove` | `lmd` | écart |
|---|---|---|---|---|---|
| coups par mesure : kick (coups) | 3,43 | 4,98 | 3,47 | 2,73 | 0,60 |
| coups par mesure : snare (coups) | 6,17 | 8,02 | 2,46 | 1,98 | 2,65 |
| coups par mesure : sidestick (coups) | 0,09 | 0,16 | 0,12 | 0,25 | 0,10 |
| coups par mesure : hat_closed (coups) | 2,83 | 1,76 | 3,00 | 4,62 | 0,58 |
| coups par mesure : hat_pedal (coups) | 1,33 | 3,06 | 0,42 | 0,72 | 1,67 |
| coups par mesure : hat_open (coups) | 0,00 | 1,02 | 0,53 | 0,54 | 2,62 |
| coups par mesure : ride (coups) | 3,44 | 2,38 | 2,98 | 2,50 | 0,89 |
| coups par mesure : ride_bell (coups) | 0,00 | 0,11 | 0,01 | 0,00 | 0,36 |
| coups par mesure : crash (coups) | 0,00 | 0,24 | 0,06 | 0,18 | 0,56 |
| coups par mesure : tom (coups) | 1,37 | 0,84 | 0,17 | 0,12 | 2,81 |
| probabilité par pas : kick | vecteur | d 0,14 | d 0,08 | d 0,10 | 0,74 |
| probabilité par pas : snare | vecteur | d 0,10 | d 0,31 | d 0,35 | 1,67 |
| probabilité par pas : hat_closed | vecteur | d 0,10 | d 0,08 | d 0,21 | 0,68 |
| probabilité par pas : hat_pedal | vecteur | d 0,14 | d 0,08 | d 0,09 | 1,01 |
| probabilité par pas : hat_open | vecteur | d 0,10 | d 0,04 | d 0,04 | 1,98 |
| probabilité par pas : ride | vecteur | d 0,12 | d 0,11 | d 0,21 | 1,67 |
| rôle qui porte la pulsation | distribution | d 0,23 | d 0,20 | d 0,37 | 0,77 |
| figure de la pulsation | distribution | d 0,32 | d 0,17 | d 0,33 | 0,69 |
| mesures couvertes par les motifs de grosse caisse de la banque | 0,35 | 0,50 | 0,83 | 0,76 | 0,85 |
| mesures couvertes par les motifs de caisse claire de la banque | 0,24 | 0,38 | 0,75 | 0,77 | 1,89 |
| mesures couvertes par les couples grosse caisse / caisse claire de la banque | 0,00 | 0,19 | 0,45 | 0,56 | 1,61 |
| répétition du couple grosse caisse / caisse claire (retards 1, 2, 4, 8) | vecteur | d 0,05 | d 0,36 | d 0,36 | 1,39 |
| vélocité moyenne : kick (MIDI) | 82,3 | 49,7 | 67,7 | 94,8 | 1,44 |
| vélocité moyenne : snare (MIDI) | 84,0 | 55,2 | 71,7 | 94,6 | 1,24 |
| vélocité moyenne : hat_closed (MIDI) | 52,9 | 77,8 | 70,7 | 78,1 | 2,53 |
| vélocité moyenne : hat_pedal (MIDI) | 70,4 | 61,2 | 63,7 | 69,9 | 0,37 |
| vélocité moyenne : hat_open (MIDI) | — | 61,9 | 72,6 | 84,9 | — |
| vélocité moyenne : ride (MIDI) | 88,4 | 78,4 | 72,7 | 67,4 | 1,62 |
| vélocité moyenne : crash (MIDI) | — | 90,2 | 83,4 | 73,8 | — |
| vélocité moyenne : tom (MIDI) | 86,8 | 101 | 52,2 | 82,8 | 1,43 |

**mise en place, tempo, swing**

| métrique | généré | `gmd` | `groove2groove` | `lmd` | écart |
|---|---|---|---|---|---|
| tempo, médiane (BPM) | 113 | 112 | 110 | 126 | 0,22 |
| graines dans la plage p10–p90 de la référence | 0,88 | 0,80 | 0,80 | 0,80 | 0,47 |
| position de la croche retardée, médiane | 0,67 | 0,66 | 0,67 | 0,67 | 0,04 |
| pièces en grille ternaire | 1,00 | 0,60 | 1,00 | 1,00 | 0,39 |
| comping : écart à la grille, écart type (ms) | 4,17 | — | — | 41,4 | 4,00 |
| comping : écart à la grille, médiane (ms) | -7,48 | — | — | 0,00 | 2,43 |
| batterie : écart à la grille, écart type (ms) | 6,86 | 41,7 | — | — | 4,00 |
| batterie : écart à la grille, médiane (ms) | -10,0 | -8,65 | — | — | 0,27 |
| kick : écart médian à la grille (ms) | -14,9 | -6,70 | — | — | 2,04 |
| snare : écart médian à la grille (ms) | -10,1 | -5,80 | — | — | 0,67 |
| hat_closed : écart médian à la grille (ms) | -9,60 | -8,70 | — | — | 0,13 |

**harmonie**

| métrique | généré | `lmd` | écart |
|---|---|---|---|
| changements d'accord par mesure (médiane) (changements) | 0,75 | 1,48 | 2,26 |
| durée des accords (mesures par accord) | distribution | d 0,71 | 4,00 |
| accords distincts sur 16 mesures (médiane) (accords) | 3,00 | 4,75 | 1,20 |
| accords distincts sur 32 mesures (médiane) (accords) | 3,00 | 6,00 | 1,67 |
| fenêtres de 8 mesures sur ≤ 2 accords | 0,21 | 0,25 | 0,24 |
| répétition de l'accord à 8 mesures | 0,45 | 0,35 | 1,19 |
| répétition de l'accord à 16 mesures | 0,47 | 0,39 | 1,05 |
| qualités d'accord (part du temps) | distribution | d 0,74 | 1,89 |
| part d'accords de dominante | 0,93 | 0,18 | 4,00 |
| part de dominantes secondaires | 0,23 | 0,03 | 3,75 |
| degrés des accords (part du temps) | distribution | d 0,27 | 1,45 |
| part du temps sur des racines hors gamme | 0,00 | 0,03 | 0,54 |
| part de pièces en mode mineur | 0,06 | 0,23 | 1,15 |

## `ballad` — profil `wjazzd_ballad`

Distance moyenne **1,29** (grille par défaut), 1,35 (grille utilisateur). Tempos générés 48–77 BPM, 5 graines sur 16 détectées ternaires. Percussion hors rôles GMD : 0 % des coups. Accords du moteur non analysés : 0.

### Distance par couche et par source

| couche | `lmd` | `wjazzd` | couche | grille utilisateur |
|---|---|---|---|---|
| basse | 1,32 (18) | 0,70 (9) | **1,01** | 1,00 |
| comping | 1,34 (25) | — | **1,34** | 1,21 |
| batterie | 1,84 (27) | — | **1,84** | 1,87 |
| mise en place, tempo, swing | 0,84 (4) | 1,38 (3) | **1,11** | 1,31 |
| harmonie | — | 1,14 (13) | **1,14** | — |

Entre parenthèses : nombre de métriques comparées à cette source.

### Les plus grands écarts

1. **basse — durée médiane** (écart : 5,89 × l'écart typique entre deux styles) : généré 2,00 temps, cible 0,55 temps (lmd) ; valeur par source : lmd 0,55.
   Réglé par : `harmonium/profiles/wjazzd_ballad/profile.toml` → `accompaniment.bass.walking` (table de 10 champs).
2. **comping — tierce et septième ensemble** (écart : 4,98 × l'écart typique entre deux styles) : généré 0,57, cible 0,22 (lmd) ; valeur par source : lmd 0,22.
   Réglé par : `harmonium/profiles/wjazzd_ballad/profile.toml` → `accompaniment.chords.voicing` ('drop2') ; `harmonium/profiles/wjazzd_ballad/profile.toml` → `accompaniment.chords.color` (table de 5 champs).
3. **batterie — vélocité moyenne : kick** (écart : 4,49 × l'écart typique entre deux styles) : généré 30,4 MIDI, cible 92,3 MIDI (lmd) ; valeur par source : lmd 92,3.
   Réglé par : `harmonium/profiles/wjazzd_ballad/percussion.toml` → `voices` (7 entrées (kick, pedal, ride, snare, swirl, tap…)) ; `harmonium/profiles/wjazzd_ballad/dynamics.toml` → `percussion_velocity` ([[0.0, 0.7], [0.5, 1.0], [1.0, 1.2]]).
4. **comping — tierce présente** (écart : 4,30 × l'écart typique entre deux styles) : généré 0,83, cible 0,48 (lmd) ; valeur par source : lmd 0,48.
   Réglé par : `harmonium/profiles/wjazzd_ballad/profile.toml` → `accompaniment.chords.voicing` ('drop2') ; `harmonium/profiles/wjazzd_ballad/profile.toml` → `accompaniment.chords.color` (table de 5 champs).
5. **harmonie — répétition de l'accord à 8 mesures** (écart : 4,29 × l'écart typique entre deux styles) : généré 0,66, cible 0,27 (wjazzd) ; valeur par source : wjazzd 0,27.
   Réglé par : `harmonium/profiles/wjazzd_ballad/profile.toml` → `harmony` (table de 3 champs).

Grille utilisateur, plus grands écarts : basse — durée médiane (5,89) ; comping — tierce présente (4,37) ; batterie — coups par mesure : crash (4,13) ; comping — durée médiane (3,69) ; comping — tension diatonique présente (3,62).

### Métriques : généré et références (grille par défaut)

Cellules : valeur de la source ; `d x` = distance de la distribution ou du vecteur au généré ; « écart » = moyenne des écarts normalisés sur les sources.


**basse**

| métrique | généré | `lmd` | `wjazzd` | écart |
|---|---|---|---|---|
| notes par mesure (moyenne) (notes) | 2,36 | 3,94 | — | 1,08 |
| probabilité d'attaque par pas | vecteur | d 0,19 | — | 1,12 |
| mesures couvertes par les motifs x/. de la banque | 0,32 | 0,44 | — | 0,50 |
| répétition du rythme (retards 1, 2, 4, 8) | vecteur | d 0,66 | — | 3,11 |
| répétition rythme + contour (retards 1, 2, 4, 8) | vecteur | d 0,03 | d 0,12 | 0,36 |
| degrés au premier temps | distribution | d 0,19 | d 0,18 | 0,97 |
| degrés aux autres temps | distribution | d 0,28 | d 0,31 | 1,11 |
| degrés hors temps | distribution | grille ≠ | — | — |
| intervalle à la fondamentale | distribution | d 0,20 | d 0,19 | 0,97 |
| approche de l'accord suivant | distribution | d 0,23 | d 0,33 | 1,50 |
| arrivée sur un changement d'accord | distribution | d 0,21 | d 0,15 | 0,68 |
| intervalles mélodiques | distribution | d 0,19 | d 0,28 | 0,73 |
| registre, médiane (MIDI) | 39,0 | 38,0 | 40,0 | 0,27 |
| registre, étendue p5–p95 (demi-tons) | 11,0 | 17,0 | 14,0 | 1,05 |
| durée médiane (temps) | 2,00 | 0,55 | — | 4,00 |
| durée / temps jusqu'à l'attaque suivante, médiane | 1,00 | 0,94 | — | 0,62 |
| part de notes détachées (< 0,5) | 0,00 | 0,06 | — | 0,99 |
| vélocité moyenne (MIDI) | 70,1 | 94,6 | — | 2,47 |
| vélocité, écart type (MIDI) | 14,8 | 18,7 | — | 1,00 |

**comping**

| métrique | généré | `lmd` | écart |
|---|---|---|---|
| attaques par mesure (moyenne) (attaques) | 2,70 | 6,88 | 1,19 |
| probabilité d'attaque par pas | vecteur | d 0,31 | 1,57 |
| mesures couvertes par les motifs x/. de la banque | 0,24 | 0,40 | 0,60 |
| part d'attaques hors temps | 0,34 | 0,59 | 2,65 |
| part d'anticipations (dernière croche) | 0,15 | 0,11 | 1,82 |
| répétition du rythme (retards 1, 2, 4, 8) | vecteur | d 0,08 | 0,31 |
| répétition rythme + classes de hauteur (retards 1, 2, 4, 8) | vecteur | d 0,02 | 0,21 |
| notes par attaque | distribution | d 0,76 | 3,18 |
| étendue d'un voicing, médiane (demi-tons) | 11,0 | 1,00 | 3,60 |
| attaques multi-notes dans les empilements les plus vus de la banque | 0,31 | 0,42 | 0,44 |
| tierce présente | 0,83 | 0,48 | 4,00 |
| septième présente | 0,67 | 0,33 | 3,74 |
| fondamentale présente | 0,39 | 0,43 | 0,39 |
| tierce et septième ensemble | 0,57 | 0,22 | 4,00 |
| tension diatonique présente | 0,49 | 0,23 | 3,47 |
| intervalles à la fondamentale présents | distribution | d 0,82 | 1,90 |
| registre moyen d'un voicing, médiane (MIDI) | 61,2 | 59,0 | 0,37 |
| note la plus grave, médiane (MIDI) | 55,0 | 55,0 | 0,00 |
| note la plus aiguë, médiane (MIDI) | 67,0 | 64,0 | 0,46 |
| durée médiane (temps) | 1,00 | 0,50 | 3,69 |
| durée / écart à l'attaque suivante, médiane | 0,98 | 1,00 | 0,10 |
| part d'attaques détachées (< 0,5) | 0,08 | 0,11 | 0,21 |
| vélocité moyenne (MIDI) | 54,7 | 79,5 | 2,16 |
| vélocité, écart type (MIDI) | 14,1 | 17,4 | 1,32 |
| notes fantômes (< 60 % de la médiane) | 0,00 | 0,04 | 2,18 |

**batterie**

| métrique | généré | `lmd` | écart |
|---|---|---|---|
| coups par mesure : kick (coups) | 0,13 | 2,29 | 1,70 |
| coups par mesure : snare (coups) | 4,25 | 1,33 | 2,38 |
| coups par mesure : sidestick (coups) | 0,00 | 0,22 | 0,26 |
| coups par mesure : hat_closed (coups) | 0,00 | 3,92 | 2,27 |
| coups par mesure : hat_pedal (coups) | 1,74 | 0,46 | 1,97 |
| coups par mesure : hat_open (coups) | 0,00 | 0,27 | 1,01 |
| coups par mesure : ride (coups) | 0,53 | 3,23 | 2,94 |
| coups par mesure : ride_bell (coups) | 0,00 | 0,02 | 0,18 |
| coups par mesure : crash (coups) | 0,00 | 1,19 | 4,00 |
| coups par mesure : tom (coups) | 0,06 | 0,46 | 1,13 |
| probabilité par pas : kick | vecteur | d 0,16 | 1,08 |
| probabilité par pas : snare | vecteur | d 0,28 | 1,83 |
| probabilité par pas : hat_closed | vecteur | d 0,31 | 1,63 |
| probabilité par pas : hat_pedal | vecteur | d 0,15 | 1,46 |
| probabilité par pas : hat_open | vecteur | d 0,01 | 0,32 |
| probabilité par pas : ride | vecteur | d 0,19 | 2,18 |
| rôle qui porte la pulsation | distribution | d 0,44 | 1,27 |
| figure de la pulsation | distribution | d 0,38 | 0,97 |
| mesures couvertes par les motifs de grosse caisse de la banque | 0,94 | 0,56 | 1,49 |
| mesures couvertes par les motifs de caisse claire de la banque | 0,05 | 0,80 | 3,02 |
| mesures couvertes par les couples grosse caisse / caisse claire de la banque | 0,05 | 0,44 | 1,59 |
| répétition du couple grosse caisse / caisse claire (retards 1, 2, 4, 8) | vecteur | d 0,38 | 2,09 |
| vélocité moyenne : kick (MIDI) | 30,4 | 92,3 | 4,00 |
| vélocité moyenne : snare (MIDI) | 46,0 | 86,9 | 2,93 |
| vélocité moyenne : hat_closed (MIDI) | — | 87,4 | — |
| vélocité moyenne : hat_pedal (MIDI) | 67,6 | 50,6 | 1,16 |
| vélocité moyenne : hat_open (MIDI) | — | 68,1 | — |
| vélocité moyenne : ride (MIDI) | 69,8 | 70,5 | 0,07 |
| vélocité moyenne : crash (MIDI) | — | 61,3 | — |
| vélocité moyenne : tom (MIDI) | 73,1 | 93,7 | 1,66 |

**mise en place, tempo, swing**

| métrique | généré | `lmd` | `wjazzd` | écart |
|---|---|---|---|---|
| tempo, médiane (BPM) | 58,5 | 68,0 | 60,2 | 0,22 |
| graines dans la plage p10–p90 de la référence | 0,25 | 0,80 | 0,80 | 1,82 |
| position de la croche retardée, médiane | 0,70 | 0,67 | — | 0,39 |
| pièces en grille ternaire | 0,31 | 0,44 | 1,00 | 1,19 |

**harmonie**

| métrique | généré | `wjazzd` | écart |
|---|---|---|---|
| changements d'accord par mesure (médiane) (changements) | 1,32 | 1,32 | 0,00 |
| durée des accords (mesures par accord) | distribution | d 0,03 | 0,24 |
| accords distincts sur 16 mesures (médiane) (accords) | 6,50 | 8,75 | 1,55 |
| accords distincts sur 32 mesures (médiane) (accords) | 9,00 | 11,0 | 1,12 |
| fenêtres de 8 mesures sur ≤ 2 accords | 0,00 | 0,11 | 0,63 |
| répétition de l'accord à 8 mesures | 0,66 | 0,27 | 4,00 |
| répétition de l'accord à 16 mesures | 0,57 | 0,46 | 1,44 |
| qualités d'accord (part du temps) | distribution | d 0,21 | 0,53 |
| part d'accords de dominante | 0,36 | 0,45 | 0,62 |
| part de dominantes secondaires | 0,16 | 0,12 | 0,73 |
| degrés des accords (part du temps) | distribution | d 0,25 | 1,37 |
| part du temps sur des racines hors gamme | 0,03 | 0,16 | 2,84 |
| part de pièces en mode mineur | 0,00 | 0,29 | 1,95 |

## `swing` — profil `wjazzd_swing`

Distance moyenne **1,25** (grille par défaut), 1,14 (grille utilisateur). Tempos générés 106–259 BPM, 10 graines sur 16 détectées ternaires. Percussion hors rôles GMD : 0 % des coups. Accords du moteur non analysés : 0.

### Distance par couche et par source

| couche | `filobass` | `gmd` | `jtd` | `lmd` | `rwc` | `wjazzd` | couche | grille utilisateur |
|---|---|---|---|---|---|---|---|---|
| basse | 0,88 (17) | — | — | 1,35 (19) | 0,73 (19) | 0,57 (9) | **0,88** | 0,89 |
| comping | — | — | 1,93 (19) | 1,73 (25) | 1,49 (25) | — | **1,72** | 1,62 |
| batterie | — | 1,63 (21) | — | 1,23 (27) | 1,03 (27) | — | **1,30** | 0,95 |
| mise en place, tempo, swing | 1,24 (4) | 1,40 (8) | 0,97 (6) | 1,59 (9) | 0,79 (4) | 0,96 (3) | **1,16** | 1,10 |
| harmonie | 1,19 (13) | — | — | — | — | 1,24 (13) | **1,21** | — |

Entre parenthèses : nombre de métriques comparées à cette source.

### Les plus grands écarts

1. **comping — notes fantômes (< 60 % de la médiane)** (écart : 7,43 × l'écart typique entre deux styles) : généré 0,16, cible 0,05 (lmd) ; valeur par source : jtd 0,03, lmd 0,05, rwc 0,04.
   Réglé par : `harmonium/profiles/wjazzd_swing/profile.toml` → `accompaniment.chords.comping` (15 entrées).
2. **comping — part d'anticipations (dernière croche)** (écart : 5,04 × l'écart typique entre deux styles) : généré 0,21, cible 0,12 (rwc) ; valeur par source : jtd 0,11, lmd 0,10, rwc 0,12.
   Réglé par : `harmonium/profiles/wjazzd_swing/profile.toml` → `accompaniment.chords.comping` (15 entrées) ; `harmonium/profiles/wjazzd_swing/profile.toml` → `accompaniment.chords.patterns` (1 entrées) ; `harmonium/profiles/wjazzd_swing/profile.toml` → `accompaniment.chords.phrases` (24 entrées) ; `harmonium/profiles/wjazzd_swing/profile.toml` → `accompaniment.chords.default_pattern` (0).
3. **comping — durée médiane** (écart : 4,11 × l'écart typique entre deux styles) : généré 1,00 temps, cible 0,50 temps (rwc) ; valeur par source : jtd 0,42, lmd 0,41, rwc 0,50.
   Réglé par : `harmonium/profiles/wjazzd_swing/profile.toml` → `accompaniment.chords.comping` (15 entrées) ; `harmonium/profiles/wjazzd_swing/profile.toml` → `accompaniment.chords.patterns` (1 entrées) ; `harmonium/profiles/wjazzd_swing/profile.toml` → `accompaniment.chords.phrases` (24 entrées) ; `harmonium/profiles/wjazzd_swing/profile.toml` → `accompaniment.chords.default_pattern` (0).
4. **mise en place, tempo, swing — batterie : écart à la grille, écart type** (écart : 3,96 × l'écart typique entre deux styles) : généré 11,3 ms, cible 29,3 ms (gmd) ; valeur par source : gmd 29,3.
5. **batterie — vélocité moyenne : kick** (écart : 3,73 × l'écart typique entre deux styles) : généré 29,0 MIDI, cible 59,8 MIDI (rwc) ; valeur par source : gmd 82,1, lmd 99,3, rwc 59,8.
   Réglé par : `harmonium/profiles/wjazzd_swing/percussion.toml` → `voices` (7 entrées (kick, pedal, ride, snare, tom, swirl…)) ; `harmonium/profiles/wjazzd_swing/dynamics.toml` → `percussion_velocity` ([[0.0, 0.7], [0.5, 1.0], [1.0, 1.3]]).

Grille utilisateur, plus grands écarts : comping — notes fantômes (< 60 % de la médiane) (7,91) ; comping — part d'anticipations (dernière croche) (6,30) ; comping — durée médiane (4,11) ; mise en place, tempo, swing — batterie : écart à la grille, écart type (3,81) ; mise en place, tempo, swing — comping − caisse claire, écart type (3,67).

### Métriques : généré et références (grille par défaut)

Cellules : valeur de la source ; `d x` = distance de la distribution ou du vecteur au généré ; « écart » = moyenne des écarts normalisés sur les sources.


**basse**

| métrique | généré | `filobass` | `lmd` | `rwc` | `wjazzd` | écart |
|---|---|---|---|---|---|---|
| notes par mesure (moyenne) (notes) | 3,78 | 4,30 | 6,09 | 3,69 | — | 0,67 |
| probabilité d'attaque par pas | vecteur | d 0,06 | d 0,19 | d 0,04 | — | 0,56 |
| mesures couvertes par les motifs x/. de la banque | 0,50 | 0,88 | 0,63 | 0,79 | — | 0,92 |
| répétition du rythme (retards 1, 2, 4, 8) | vecteur | d 0,01 | d 0,31 | d 0,04 | — | 0,56 |
| répétition rythme + contour (retards 1, 2, 4, 8) | vecteur | d 0,02 | d 0,01 | d 0,03 | d 0,02 | 0,10 |
| degrés au premier temps | distribution | d 0,19 | d 0,26 | d 0,25 | d 0,38 | 1,44 |
| degrés aux autres temps | distribution | d 0,13 | d 0,16 | d 0,14 | d 0,18 | 0,57 |
| degrés hors temps | distribution | d 0,16 | d 0,25 | d 0,17 | — | 0,96 |
| intervalle à la fondamentale | distribution | d 0,11 | d 0,16 | d 0,16 | d 0,22 | 0,79 |
| approche de l'accord suivant | distribution | d 0,24 | d 0,17 | d 0,12 | d 0,13 | 0,89 |
| arrivée sur un changement d'accord | distribution | d 0,24 | d 0,34 | d 0,31 | d 0,35 | 1,18 |
| intervalles mélodiques | distribution | d 0,18 | d 0,37 | d 0,15 | d 0,10 | 0,62 |
| registre, médiane (MIDI) | 41,0 | 53,0 | 41,0 | 41,0 | 42,0 | 0,86 |
| registre, étendue p5–p95 (demi-tons) | 11,0 | 21,0 | 45,0 | 17,0 | 15,0 | 2,17 |
| durée médiane (temps) | 1,00 | 1,00 | 0,61 | 0,92 | — | 0,64 |
| durée / temps jusqu'à l'attaque suivante, médiane | 1,00 | 1,00 | 0,94 | 0,92 | — | 0,48 |
| part de notes détachées (< 0,5) | 0,00 | 0,00 | 0,19 | 0,07 | — | 1,38 |
| vélocité moyenne (MIDI) | 73,7 | — | 81,3 | 96,2 | — | 1,52 |
| vélocité, écart type (MIDI) | 17,2 | — | 25,6 | 13,3 | — | 1,56 |

**comping**

| métrique | généré | `jtd` | `lmd` | `rwc` | écart |
|---|---|---|---|---|---|
| attaques par mesure (moyenne) (attaques) | 1,77 | 10,3 | 7,78 | 4,68 | 1,64 |
| probabilité d'attaque par pas | vecteur | d 0,71 | d 0,50 | d 0,23 | 2,45 |
| mesures couvertes par les motifs x/. de la banque | 0,00 | 0,13 | 0,43 | 0,37 | 0,79 |
| part d'attaques hors temps | 0,57 | 0,62 | 0,50 | 0,47 | 0,84 |
| part d'anticipations (dernière croche) | 0,21 | 0,11 | 0,10 | 0,12 | 4,00 |
| répétition du rythme (retards 1, 2, 4, 8) | vecteur | d 0,21 | d 0,13 | d 0,11 | 0,60 |
| répétition rythme + classes de hauteur (retards 1, 2, 4, 8) | vecteur | d 0,02 | d 0,02 | d 0,02 | 0,25 |
| notes par attaque | distribution | d 0,82 | d 0,67 | d 0,51 | 2,80 |
| étendue d'un voicing, médiane (demi-tons) | 8,00 | 0,00 | 8,00 | 7,00 | 1,08 |
| attaques multi-notes dans les empilements les plus vus de la banque | 0,06 | 0,47 | 0,28 | 0,36 | 0,99 |
| tierce présente | 0,73 | — | 0,64 | 0,50 | 1,98 |
| septième présente | 0,58 | — | 0,33 | 0,34 | 2,75 |
| fondamentale présente | 0,28 | — | 0,66 | 0,51 | 3,11 |
| tierce et septième ensemble | 0,47 | — | 0,26 | 0,24 | 3,13 |
| tension diatonique présente | 0,28 | — | 0,17 | 0,19 | 1,33 |
| intervalles à la fondamentale présents | distribution | — | d 0,72 | d 0,77 | 1,72 |
| registre moyen d'un voicing, médiane (MIDI) | 61,3 | 66,5 | 57,0 | 61,8 | 0,54 |
| note la plus grave, médiane (MIDI) | 57,0 | 64,0 | 51,0 | 57,0 | 0,77 |
| note la plus aiguë, médiane (MIDI) | 66,0 | 70,0 | 64,0 | 67,0 | 0,36 |
| durée médiane (temps) | 1,00 | 0,42 | 0,41 | 0,50 | 3,90 |
| durée / écart à l'attaque suivante, médiane | 0,50 | 1,40 | 0,97 | 0,88 | 2,82 |
| part d'attaques détachées (< 0,5) | 0,43 | 0,13 | 0,18 | 0,27 | 1,55 |
| vélocité moyenne (MIDI) | 55,8 | 69,5 | 76,5 | 86,5 | 1,89 |
| vélocité, écart type (MIDI) | 16,4 | 14,9 | 21,4 | 20,9 | 1,44 |
| notes fantômes (< 60 % de la médiane) | 0,16 | 0,03 | 0,05 | 0,04 | 4,00 |

**batterie**

| métrique | généré | `gmd` | `lmd` | `rwc` | écart |
|---|---|---|---|---|---|
| coups par mesure : kick (coups) | 0,20 | 2,25 | 1,30 | 0,73 | 0,97 |
| coups par mesure : snare (coups) | 2,89 | 3,17 | 0,80 | 2,14 | 0,85 |
| coups par mesure : sidestick (coups) | 0,00 | 0,03 | 0,67 | 0,01 | 0,28 |
| coups par mesure : hat_closed (coups) | 0,00 | 0,35 | 2,41 | 0,78 | 0,68 |
| coups par mesure : hat_pedal (coups) | 0,52 | 2,16 | 0,08 | 1,10 | 1,37 |
| coups par mesure : hat_open (coups) | 0,00 | 0,34 | 0,06 | 0,34 | 0,93 |
| coups par mesure : ride (coups) | 3,25 | 3,14 | 3,86 | 3,22 | 0,27 |
| coups par mesure : ride_bell (coups) | 0,00 | 0,09 | 0,00 | 0,04 | 0,39 |
| coups par mesure : crash (coups) | 0,00 | 0,18 | 1,43 | 0,22 | 1,80 |
| coups par mesure : tom (coups) | 0,47 | 2,08 | 0,35 | 0,11 | 1,79 |
| probabilité par pas : kick | vecteur | grille ≠ | d 0,09 | d 0,07 | 0,54 |
| probabilité par pas : snare | vecteur | grille ≠ | d 0,06 | d 0,08 | 0,47 |
| probabilité par pas : hat_closed | vecteur | grille ≠ | d 0,20 | d 0,07 | 0,72 |
| probabilité par pas : hat_pedal | vecteur | grille ≠ | d 0,04 | d 0,05 | 0,42 |
| probabilité par pas : hat_open | vecteur | grille ≠ | d 0,00 | d 0,03 | 0,56 |
| probabilité par pas : ride | vecteur | grille ≠ | d 0,08 | d 0,12 | 1,16 |
| rôle qui porte la pulsation | distribution | d 0,22 | d 0,18 | d 0,25 | 0,63 |
| figure de la pulsation | distribution | d 0,31 | d 0,17 | d 0,34 | 0,68 |
| mesures couvertes par les motifs de grosse caisse de la banque | 0,91 | 0,51 | 0,94 | 0,89 | 1,08 |
| mesures couvertes par les motifs de caisse claire de la banque | 0,47 | 0,35 | 0,83 | 0,62 | 0,86 |
| mesures couvertes par les couples grosse caisse / caisse claire de la banque | 0,47 | 0,13 | 0,70 | 0,45 | 0,92 |
| répétition du couple grosse caisse / caisse claire (retards 1, 2, 4, 8) | vecteur | d 0,55 | d 0,20 | d 0,37 | 2,06 |
| vélocité moyenne : kick (MIDI) | 29,0 | 82,1 | 99,3 | 59,8 | 3,36 |
| vélocité moyenne : snare (MIDI) | 44,1 | 72,9 | 71,8 | 52,0 | 1,54 |
| vélocité moyenne : hat_closed (MIDI) | — | 91,9 | 102 | 59,6 | — |
| vélocité moyenne : hat_pedal (MIDI) | 66,1 | 64,4 | 93,7 | 85,7 | 1,11 |
| vélocité moyenne : hat_open (MIDI) | — | 99,6 | 104 | 70,2 | — |
| vélocité moyenne : ride (MIDI) | 71,9 | 69,9 | 80,5 | 73,3 | 0,42 |
| vélocité moyenne : crash (MIDI) | — | 99,9 | 68,4 | 65,9 | — |
| vélocité moyenne : tom (MIDI) | 78,1 | 86,6 | 66,6 | 76,1 | 0,59 |

**mise en place, tempo, swing**

| métrique | généré | `filobass` | `gmd` | `jtd` | `lmd` | `rwc` | `wjazzd` | écart |
|---|---|---|---|---|---|---|---|---|
| tempo, médiane (BPM) | 154 | 172 | 200 | 195 | 87,0 | 194 | 176 | 1,52 |
| graines dans la plage p10–p90 de la référence | 0,62 | 0,80 | 0,80 | 0,80 | 0,80 | 0,80 | 0,80 | 0,93 |
| position de la croche retardée, médiane | 0,69 | 0,50 | 0,61 | 0,64 | 0,70 | 0,67 | — | 0,91 |
| pièces en grille ternaire | 0,62 | 1,00 | 0,44 | 0,89 | 1,00 | 0,85 | 1,00 | 0,87 |
| comping : écart à la grille, écart type (ms) | 12,6 | — | — | 28,9 | 33,8 | — | — | 2,14 |
| comping : écart à la grille, médiane (ms) | 0,00 | — | — | -0,83 | -2,84 | — | — | 0,60 |
| batterie : écart à la grille, écart type (ms) | 11,3 | — | 29,3 | — | — | — | — | 3,96 |
| batterie : écart à la grille, médiane (ms) | 0,00 | — | -8,78 | — | — | — | — | 1,68 |
| kick : écart médian à la grille (ms) | -6,20 | — | -9,90 | — | — | — | — | 0,92 |
| snare : écart médian à la grille (ms) | 0,00 | — | -7,10 | — | — | — | — | 1,11 |
| hat_closed : écart médian à la grille (ms) | — | — | 2,90 | — | — | — | — | — |
| basse − grosse caisse, médiane (ms) | -2,36 | — | — | — | 0,00 | — | — | — |
| basse − grosse caisse, écart type (ms) | 5,65 | — | — | — | 9,63 | — | — | 1,13 |
| comping − caisse claire, médiane (ms) | -1,10 | — | — | — | -6,12 | — | — | 1,28 |
| comping − caisse claire, écart type (ms) | 5,85 | — | — | — | 21,2 | — | — | 3,65 |

**harmonie**

| métrique | généré | `filobass` | `wjazzd` | écart |
|---|---|---|---|---|
| changements d'accord par mesure (médiane) (changements) | 1,52 | 1,03 | 1,00 | 1,56 |
| durée des accords (mesures par accord) | distribution | d 0,32 | d 0,35 | 2,35 |
| accords distincts sur 16 mesures (médiane) (accords) | 6,33 | 7,83 | 6,50 | 0,57 |
| accords distincts sur 32 mesures (médiane) (accords) | 9,00 | 10,0 | 8,50 | 0,42 |
| fenêtres de 8 mesures sur ≤ 2 accords | 0,03 | 0,06 | 0,12 | 0,35 |
| répétition de l'accord à 8 mesures | 0,33 | 0,27 | 0,30 | 0,50 |
| répétition de l'accord à 16 mesures | 0,35 | 0,45 | 0,46 | 1,26 |
| qualités d'accord (part du temps) | distribution | d 0,25 | d 0,19 | 0,57 |
| part d'accords de dominante | 0,54 | 0,48 | 0,49 | 0,38 |
| part de dominantes secondaires | 0,24 | 0,18 | 0,17 | 1,27 |
| degrés des accords (part du temps) | distribution | d 0,17 | d 0,23 | 1,09 |
| part du temps sur des racines hors gamme | 0,01 | 0,10 | 0,09 | 1,83 |
| part de pièces en mode mineur | 0,00 | 0,21 | 0,29 | 1,71 |

## `pop` — profil `gmd_pop`

Distance moyenne **1,21** (grille par défaut), 1,19 (grille utilisateur). Tempos générés 83–142 BPM, 0 graines sur 16 détectées ternaires. Percussion hors rôles GMD : 0 % des coups. Accords du moteur non analysés : 0.

### Distance par couche et par source

| couche | `gmd` | `groove2groove` | `lmd` | `pop909` | `rwc` | couche | grille utilisateur |
|---|---|---|---|---|---|---|---|
| basse | — | 0,83 (19) | 1,61 (19) | — | 0,92 (19) | **1,12** | 1,29 |
| comping | — | 1,27 (25) | 1,46 (25) | 1,22 (25) | 1,33 (25) | **1,32** | 1,43 |
| batterie | 0,71 (28) | 1,12 (28) | 1,34 (28) | — | 1,37 (28) | **1,14** | 1,05 |
| mise en place, tempo, swing | 0,46 (9) | 1,90 (6) | 0,64 (4) | 1,21 (4) | 0,66 (4) | **0,97** | 0,97 |
| harmonie | — | — | — | 1,49 (13) | — | **1,49** | — |

Entre parenthèses : nombre de métriques comparées à cette source.

### Les plus grands écarts

1. **comping — notes fantômes (< 60 % de la médiane)** (écart : 7,59 × l'écart typique entre deux styles) : généré 0,16, cible 0,08 (lmd) ; valeur par source : groove2groove 0,03, lmd 0,08, pop909 0,03, rwc 0,01.
   Réglé par : `harmonium/profiles/gmd_pop/profile.toml` → `accompaniment.chords.comping` (8 entrées).
2. **comping — tierce présente** (écart : 6,19 × l'écart typique entre deux styles) : généré 0,97, cible 0,54 (rwc) ; valeur par source : groove2groove 0,53, lmd 0,51, pop909 0,32, rwc 0,54.
   Réglé par : `harmonium/profiles/gmd_pop/profile.toml` → `accompaniment.chords.voicing` ('close_triad') ; `harmonium/profiles/gmd_pop/profile.toml` → `accompaniment.chords.color` (table de 3 champs).
3. **harmonie — durée des accords (mesures par accord)** (écart : 4,45 × l'écart typique entre deux styles) : écart moyen 0,63 vs pop909 ; plus grands écarts : classe demi_mesure : généré 0,00 pour cible 0,63; classe 1 : généré 0,94 pour cible 0,32; classe 4 : généré 0,01 pour cible 0,01.
   Réglé par : `harmonium/profiles/gmd_pop/profile.toml` → `harmony` (table de 4 champs).
4. **mise en place, tempo, swing — comping : écart à la grille, médiane** (écart : 4,32 × l'écart typique entre deux styles) : généré -13,3 ms, cible 0,00 ms (groove2groove) ; valeur par source : groove2groove 0,00.
   Réglé par : `harmonium/profiles/gmd_pop/profile.toml` → `performance.tracks.Chords.offsets` (16 valeurs) ; `harmonium/profiles/gmd_pop/profile.toml` → `performance.tracks.Chords.jitter` (0.02).
5. **batterie — coups par mesure : ride_bell** (écart : 4,14 × l'écart typique entre deux styles) : généré 0,72 coups, cible 0,46 coups (gmd) ; valeur par source : gmd 0,46, groove2groove 0,26, lmd 0,16, rwc 0,15.
   Réglé par : `harmonium/profiles/gmd_pop/percussion.toml` → `patterns` (20 entrées) ; `harmonium/profiles/gmd_pop/percussion.toml` → `phrases` (36 entrées) ; `harmonium/profiles/gmd_pop/percussion.toml` → `voices` (10 entrées (kick, bell, hat, pedal, ride, sidestick…)) ; `harmonium/profiles/gmd_pop/dynamics.toml` → `percussion_intensity` ([[0.0, -1.0], [0.5, 0.0], [1.0, 1.0]]) ; `harmonium/profiles/gmd_pop/dynamics.toml` → `density_percussion` ([[0.0, -1.0], [0.5, 0.0], [1.0, 1.0]]) ; `harmonium/profiles/gmd_pop/session.toml` → `variants[group=kit]` (4 entrées (standard, room, electronique, 808)).

Grille utilisateur, plus grands écarts : comping — tierce et septième ensemble (8,65) ; comping — tierce présente (6,35) ; comping — notes fantômes (< 60 % de la médiane) (5,96) ; batterie — coups par mesure : ride_bell (4,58) ; mise en place, tempo, swing — comping : écart à la grille, médiane (4,32).

### Métriques : généré et références (grille par défaut)

Cellules : valeur de la source ; `d x` = distance de la distribution ou du vecteur au généré ; « écart » = moyenne des écarts normalisés sur les sources.


**basse**

| métrique | généré | `groove2groove` | `lmd` | `rwc` | écart |
|---|---|---|---|---|---|
| notes par mesure (moyenne) (notes) | 5,24 | 4,23 | 6,58 | 6,74 | 0,88 |
| probabilité d'attaque par pas | vecteur | d 0,16 | d 0,17 | d 0,19 | 1,04 |
| mesures couvertes par les motifs x/. de la banque | 0,35 | 0,35 | 0,40 | 0,34 | 0,33 |
| répétition du rythme (retards 1, 2, 4, 8) | vecteur | d 0,08 | d 0,26 | d 0,21 | 0,87 |
| répétition rythme + contour (retards 1, 2, 4, 8) | vecteur | d 0,06 | d 0,12 | d 0,11 | 0,48 |
| degrés au premier temps | distribution | d 0,29 | d 0,38 | d 0,38 | 1,87 |
| degrés aux autres temps | distribution | d 0,38 | d 0,44 | d 0,44 | 1,58 |
| degrés hors temps | distribution | d 0,40 | d 0,41 | d 0,44 | 2,04 |
| intervalle à la fondamentale | distribution | d 0,37 | d 0,42 | d 0,44 | 1,99 |
| approche de l'accord suivant | distribution | d 0,16 | d 0,11 | d 0,15 | 0,75 |
| arrivée sur un changement d'accord | distribution | d 0,34 | d 0,42 | d 0,45 | 1,53 |
| intervalles mélodiques | distribution | d 0,32 | d 0,39 | d 0,29 | 1,02 |
| registre, médiane (MIDI) | 36,0 | 36,0 | 39,0 | 36,0 | 0,27 |
| registre, étendue p5–p95 (demi-tons) | 19,0 | 17,0 | 42,0 | 20,0 | 1,57 |
| durée médiane (temps) | 0,50 | 0,46 | 0,39 | 0,42 | 0,31 |
| durée / temps jusqu'à l'attaque suivante, médiane | 0,99 | 0,80 | 0,85 | 0,88 | 1,52 |
| part de notes détachées (< 0,5) | 0,01 | 0,21 | 0,25 | 0,10 | 2,98 |
| vélocité moyenne (MIDI) | 86,9 | 78,4 | 94,7 | 110 | 1,31 |
| vélocité, écart type (MIDI) | 13,2 | 14,3 | 24,6 | 12,0 | 1,17 |

**comping**

| métrique | généré | `groove2groove` | `lmd` | `pop909` | `rwc` | écart |
|---|---|---|---|---|---|---|
| attaques par mesure (moyenne) (attaques) | 4,24 | 7,40 | 8,25 | 8,24 | 7,34 | 1,01 |
| probabilité d'attaque par pas | vecteur | d 0,20 | d 0,26 | d 0,26 | d 0,21 | 1,18 |
| mesures couvertes par les motifs x/. de la banque | 0,67 | 0,30 | 0,36 | 0,43 | 0,39 | 0,81 |
| part d'attaques hors temps | 0,36 | 0,58 | 0,60 | 0,58 | 0,59 | 2,41 |
| part d'anticipations (dernière croche) | 0,12 | 0,11 | 0,13 | 0,11 | 0,13 | 0,43 |
| répétition du rythme (retards 1, 2, 4, 8) | vecteur | d 0,13 | d 0,10 | d 0,15 | d 0,15 | 0,53 |
| répétition rythme + classes de hauteur (retards 1, 2, 4, 8) | vecteur | d 0,03 | d 0,10 | d 0,03 | d 0,14 | 0,93 |
| notes par attaque | distribution | d 0,64 | d 0,66 | d 0,81 | d 0,48 | 2,72 |
| étendue d'un voicing, médiane (demi-tons) | 14,0 | 5,00 | 9,00 | 0,00 | 8,00 | 2,80 |
| attaques multi-notes dans les empilements les plus vus de la banque | 0,46 | 0,45 | 0,38 | 0,62 | 0,61 | 0,37 |
| tierce présente | 0,97 | 0,53 | 0,51 | 0,32 | 0,54 | 4,00 |
| septième présente | 0,00 | 0,42 | 0,13 | 0,03 | 0,22 | 2,05 |
| fondamentale présente | 0,97 | 0,48 | 0,68 | 0,55 | 0,68 | 3,48 |
| tierce et septième ensemble | 0,00 | 0,29 | 0,08 | 0,01 | 0,16 | 1,88 |
| tension diatonique présente | 0,11 | 0,09 | 0,10 | 0,03 | 0,10 | 0,47 |
| intervalles à la fondamentale présents | distribution | d 1,00 | d 0,70 | d 0,82 | d 0,73 | 1,87 |
| registre moyen d'un voicing, médiane (MIDI) | 63,7 | 60,0 | 58,0 | 57,0 | 59,3 | 0,84 |
| note la plus grave, médiane (MIDI) | 57,0 | 56,0 | 51,0 | 55,0 | 55,0 | 0,49 |
| note la plus aiguë, médiane (MIDI) | 71,0 | 63,0 | 65,0 | 59,0 | 64,0 | 1,26 |
| durée médiane (temps) | 0,50 | 0,38 | 0,35 | 0,59 | 0,33 | 0,98 |
| durée / écart à l'attaque suivante, médiane | 1,00 | 0,96 | 0,96 | 1,28 | 0,92 | 0,58 |
| part d'attaques détachées (< 0,5) | 0,03 | 0,21 | 0,23 | 0,10 | 0,28 | 1,14 |
| vélocité moyenne (MIDI) | 71,6 | 56,9 | 84,7 | 81,5 | 95,0 | 1,33 |
| vélocité, écart type (MIDI) | 16,1 | 16,4 | 25,3 | 16,2 | 16,1 | 0,92 |
| notes fantômes (< 60 % de la médiane) | 0,16 | 0,03 | 0,08 | 0,03 | 0,01 | 4,00 |

**batterie**

| métrique | généré | `gmd` | `groove2groove` | `lmd` | `rwc` | écart |
|---|---|---|---|---|---|---|
| coups par mesure : kick (coups) | 2,35 | 2,76 | 3,24 | 3,36 | 3,60 | 0,70 |
| coups par mesure : snare (coups) | 2,53 | 2,68 | 2,31 | 2,35 | 3,09 | 0,23 |
| coups par mesure : sidestick (coups) | 0,00 | 0,13 | 0,51 | 0,28 | 0,13 | 0,31 |
| coups par mesure : hat_closed (coups) | 2,83 | 4,47 | 4,72 | 4,90 | 5,13 | 1,14 |
| coups par mesure : hat_pedal (coups) | 1,67 | 1,05 | 0,83 | 0,91 | 0,23 | 1,41 |
| coups par mesure : hat_open (coups) | 0,00 | 0,31 | 0,42 | 0,65 | 1,20 | 2,30 |
| coups par mesure : ride (coups) | 2,79 | 1,04 | 0,96 | 0,83 | 0,41 | 2,16 |
| coups par mesure : ride_bell (coups) | 0,72 | 0,46 | 0,26 | 0,16 | 0,15 | 3,58 |
| coups par mesure : crash (coups) | 0,00 | 0,23 | 0,07 | 0,51 | 0,40 | 1,05 |
| coups par mesure : tom (coups) | 0,15 | 0,60 | 0,37 | 0,64 | 0,38 | 0,98 |
| probabilité par pas : kick | vecteur | d 0,05 | d 0,10 | d 0,10 | d 0,10 | 0,60 |
| probabilité par pas : snare | vecteur | d 0,09 | d 0,06 | d 0,07 | d 0,08 | 0,49 |
| probabilité par pas : hat_closed | vecteur | d 0,13 | d 0,14 | d 0,13 | d 0,15 | 0,71 |
| probabilité par pas : hat_pedal | vecteur | d 0,06 | d 0,10 | d 0,12 | d 0,10 | 0,89 |
| probabilité par pas : hat_open | vecteur | d 0,02 | d 0,03 | d 0,04 | d 0,08 | 1,36 |
| probabilité par pas : ride | vecteur | d 0,12 | d 0,14 | d 0,14 | d 0,15 | 1,57 |
| rôle qui porte la pulsation | distribution | d 0,34 | d 0,41 | d 0,47 | d 0,53 | 1,27 |
| figure de la pulsation | distribution | d 0,24 | d 0,33 | d 0,30 | d 0,24 | 0,70 |
| mesures couvertes par les motifs de grosse caisse de la banque | 0,68 | 0,58 | 0,48 | 0,53 | 0,50 | 0,21 |
| mesures couvertes par les motifs de caisse claire de la banque | 0,75 | 0,63 | 0,72 | 0,75 | 0,74 | 0,75 |
| mesures couvertes par les couples grosse caisse / caisse claire de la banque | 0,51 | 0,33 | 0,30 | 0,35 | 0,30 | 0,70 |
| répétition du couple grosse caisse / caisse claire (retards 1, 2, 4, 8) | vecteur | d 0,05 | d 0,29 | d 0,37 | d 0,27 | 1,35 |
| vélocité moyenne : kick (MIDI) | 86,5 | 52,1 | 72,3 | 103 | 104 | 1,51 |
| vélocité moyenne : snare (MIDI) | 87,3 | 86,2 | 70,5 | 94,2 | 93,8 | 0,56 |
| vélocité moyenne : hat_closed (MIDI) | 68,4 | 72,3 | 65,9 | 84,0 | 84,9 | 1,08 |
| vélocité moyenne : hat_pedal (MIDI) | 63,3 | 61,4 | 67,7 | 80,2 | 94,3 | 0,92 |
| vélocité moyenne : hat_open (MIDI) | — | 76,3 | 73,4 | 89,0 | 90,1 | — |
| vélocité moyenne : ride (MIDI) | 77,6 | 59,5 | 72,7 | 81,5 | 89,8 | 1,02 |
| vélocité moyenne : crash (MIDI) | — | 86,8 | 51,9 | 73,0 | 90,9 | — |
| vélocité moyenne : tom (MIDI) | 87,5 | 90,3 | 69,1 | 94,9 | 92,2 | 0,67 |

**mise en place, tempo, swing**

| métrique | généré | `gmd` | `groove2groove` | `lmd` | `pop909` | `rwc` | écart |
|---|---|---|---|---|---|---|---|
| tempo, médiane (BPM) | 135 | 138 | 100 | 109 | 73,0 | 119 | 1,11 |
| graines dans la plage p10–p90 de la référence | 0,88 | 0,80 | 0,80 | 0,80 | 0,80 | 0,80 | 1,32 |
| position de la croche retardée, médiane | 0,47 | 0,49 | 0,50 | 0,50 | 0,50 | 0,50 | 0,37 |
| pièces en grille ternaire | 0,00 | 0,13 | 0,29 | 0,07 | 0,03 | 0,06 | 0,33 |
| comping : écart à la grille, écart type (ms) | 3,96 | — | 29,0 | — | — | — | 2,85 |
| comping : écart à la grille, médiane (ms) | -13,3 | — | 0,00 | — | — | — | 4,00 |
| batterie : écart à la grille, écart type (ms) | 9,06 | 24,9 | — | — | — | — | 3,50 |
| batterie : écart à la grille, médiane (ms) | -16,0 | -15,2 | — | — | — | — | 0,16 |
| kick : écart médian à la grille (ms) | -18,5 | -17,6 | — | — | — | — | 0,22 |
| snare : écart médian à la grille (ms) | -15,9 | -14,1 | — | — | — | — | 0,28 |
| hat_closed : écart médian à la grille (ms) | -15,1 | -14,2 | — | — | — | — | 0,13 |

**harmonie**

| métrique | généré | `pop909` | écart |
|---|---|---|---|
| changements d'accord par mesure (médiane) (changements) | 0,96 | 1,45 | 1,51 |
| durée des accords (mesures par accord) | distribution | d 0,63 | 4,00 |
| accords distincts sur 16 mesures (médiane) (accords) | 4,33 | 6,00 | 1,15 |
| accords distincts sur 32 mesures (médiane) (accords) | 4,50 | 7,50 | 1,67 |
| fenêtres de 8 mesures sur ≤ 2 accords | 0,00 | 0,04 | 0,25 |
| répétition de l'accord à 8 mesures | 0,18 | 0,37 | 2,06 |
| répétition de l'accord à 16 mesures | 0,54 | 0,29 | 3,03 |
| qualités d'accord (part du temps) | distribution | d 0,25 | 0,64 |
| part d'accords de dominante | 0,00 | 0,01 | 0,10 |
| part de dominantes secondaires | 0,00 | 0,00 | 0,08 |
| degrés des accords (part du temps) | distribution | d 0,23 | 1,26 |
| part du temps sur des racines hors gamme | 0,00 | 0,04 | 0,81 |
| part de pièces en mode mineur | 0,12 | 0,38 | 1,76 |

## `country_bluegrass` — profil `gmd_country`

Distance moyenne **1,16** (grille par défaut), 1,11 (grille utilisateur). Tempos générés 91–163 BPM, 0 graines sur 16 détectées ternaires. Percussion hors rôles GMD : 0 % des coups. Accords du moteur non analysés : 0.

### Distance par couche et par source

| couche | `groove2groove` | `lmd` | `xmidi` | couche | grille utilisateur |
|---|---|---|---|---|---|
| basse | 0,67 (19) | 1,71 (19) | — | **1,19** | 1,21 |
| comping | 1,26 (25) | 1,21 (25) | — | **1,24** | 1,30 |
| batterie | 0,82 (27) | 1,08 (27) | — | **0,95** | 0,98 |
| mise en place, tempo, swing | 1,45 (9) | 0,44 (4) | — | **0,95** | 0,95 |
| harmonie | — | 1,29 (13) | 1,68 (13) | **1,48** | — |

Entre parenthèses : nombre de métriques comparées à cette source.

### Les plus grands écarts

1. **comping — tierce présente** (écart : 5,70 × l'écart typique entre deux styles) : généré 1,00, cible 0,59 (lmd) ; valeur par source : groove2groove 0,50, lmd 0,59.
   Réglé par : `harmonium/profiles/gmd_country/profile.toml` → `accompaniment.chords.voicing` ('close_triad') ; `harmonium/profiles/gmd_country/profile.toml` → `accompaniment.chords.color` (table de 2 champs) ; `harmonium/profiles/gmd_country/profile.toml` → `accompaniment.chords.spread.up_note_count` (3) ; `harmonium/profiles/gmd_country/profile.toml` → `accompaniment.chords.spread.max_spread_ratio` (0.4).
2. **mise en place, tempo, swing — comping : écart à la grille, médiane** (écart : 4,98 × l'écart typique entre deux styles) : généré -15,3 ms, cible 0,00 ms (groove2groove) ; valeur par source : groove2groove 0,00.
   Réglé par : `harmonium/profiles/gmd_country/profile.toml` → `performance.tracks.Chords.offsets` (16 valeurs) ; `harmonium/profiles/gmd_country/profile.toml` → `performance.tracks.Chords.jitter` (0.02).
3. **comping — vélocité, écart type** (écart : 4,54 × l'écart typique entre deux styles) : généré 9,96 MIDI, cible 18,0 MIDI (groove2groove) ; valeur par source : groove2groove 18,0, lmd 25,3.
   Réglé par : `harmonium/profiles/gmd_country/profile.toml` → `accompaniment.chords.comping` (60 entrées) ; `harmonium/profiles/gmd_country/profile.toml` → `performance.tracks.Chords.velocity_min` (32) ; `harmonium/profiles/gmd_country/profile.toml` → `accompaniment.chords.spread.velocity_jitter` (4) ; `harmonium/profiles/gmd_country/dynamics.toml` → `chords_velocity` ([[0.0, 0.7], [0.5, 1.0], [1.0, 1.25]]).
4. **harmonie — durée des accords (mesures par accord)** (écart : 4,50 × l'écart typique entre deux styles) : écart moyen 0,59 vs lmd ; plus grands écarts : classe demi_mesure : généré 0,00 pour cible 0,58; classe 1 : généré 0,81 pour cible 0,25; classe 2 : généré 0,18 pour cible 0,14.
   Réglé par : `harmonium/profiles/gmd_country/profile.toml` → `harmony` (table de 4 champs).
5. **comping — fondamentale présente** (écart : 4,14 × l'écart typique entre deux styles) : généré 1,00, cible 0,67 (lmd) ; valeur par source : groove2groove 0,51, lmd 0,67.
   Réglé par : `harmonium/profiles/gmd_country/profile.toml` → `accompaniment.chords.voicing` ('close_triad') ; `harmonium/profiles/gmd_country/profile.toml` → `accompaniment.chords.color` (table de 2 champs) ; `harmonium/profiles/gmd_country/profile.toml` → `accompaniment.chords.spread.up_note_count` (3) ; `harmonium/profiles/gmd_country/profile.toml` → `accompaniment.chords.spread.max_spread_ratio` (0.4).

Grille utilisateur, plus grands écarts : comping — tierce et septième ensemble (8,21) ; comping — tierce présente (5,63) ; mise en place, tempo, swing — comping : écart à la grille, médiane (5,03) ; comping — vélocité, écart type (4,44) ; basse — registre, étendue p5–p95 (4,09).

### Métriques : généré et références (grille par défaut)

Cellules : valeur de la source ; `d x` = distance de la distribution ou du vecteur au généré ; « écart » = moyenne des écarts normalisés sur les sources.


**basse**

| métrique | généré | `groove2groove` | `lmd` | écart |
|---|---|---|---|---|
| notes par mesure (moyenne) (notes) | 3,71 | 3,73 | 4,87 | 0,40 |
| probabilité d'attaque par pas | vecteur | d 0,03 | d 0,10 | 0,37 |
| mesures couvertes par les motifs x/. de la banque | 0,96 | 0,59 | 0,49 | 1,44 |
| répétition du rythme (retards 1, 2, 4, 8) | vecteur | d 0,21 | d 0,31 | 1,23 |
| répétition rythme + contour (retards 1, 2, 4, 8) | vecteur | d 0,03 | d 0,18 | 0,51 |
| degrés au premier temps | distribution | d 0,24 | d 0,25 | 1,32 |
| degrés aux autres temps | distribution | d 0,35 | d 0,46 | 1,53 |
| degrés hors temps | distribution | d 0,28 | d 0,33 | 1,52 |
| intervalle à la fondamentale | distribution | d 0,27 | d 0,33 | 1,47 |
| approche de l'accord suivant | distribution | d 0,23 | d 0,19 | 1,12 |
| arrivée sur un changement d'accord | distribution | d 0,27 | d 0,31 | 1,10 |
| intervalles mélodiques | distribution | d 0,26 | d 0,43 | 1,08 |
| registre, médiane (MIDI) | 34,0 | 35,0 | 40,0 | 0,93 |
| registre, étendue p5–p95 (demi-tons) | 11,0 | 14,0 | 39,0 | 2,35 |
| durée médiane (temps) | 0,75 | 0,66 | 0,49 | 0,71 |
| durée / temps jusqu'à l'attaque suivante, médiane | 0,84 | 0,83 | 0,91 | 0,42 |
| part de notes détachées (< 0,5) | 0,04 | 0,09 | 0,20 | 1,79 |
| vélocité moyenne (MIDI) | 81,1 | 78,6 | 93,7 | 0,76 |
| vélocité, écart type (MIDI) | 8,62 | 13,5 | 22,9 | 2,43 |

**comping**

| métrique | généré | `groove2groove` | `lmd` | écart |
|---|---|---|---|---|
| attaques par mesure (moyenne) (attaques) | 5,82 | 6,73 | 6,87 | 0,28 |
| probabilité d'attaque par pas | vecteur | d 0,06 | d 0,10 | 0,40 |
| mesures couvertes par les motifs x/. de la banque | 0,85 | 0,32 | 0,37 | 1,63 |
| part d'attaques hors temps | 0,45 | 0,51 | 0,53 | 0,69 |
| part d'anticipations (dernière croche) | 0,13 | 0,12 | 0,12 | 0,44 |
| répétition du rythme (retards 1, 2, 4, 8) | vecteur | d 0,13 | d 0,09 | 0,43 |
| répétition rythme + classes de hauteur (retards 1, 2, 4, 8) | vecteur | d 0,08 | d 0,02 | 0,59 |
| notes par attaque | distribution | d 0,68 | d 0,62 | 2,75 |
| étendue d'un voicing, médiane (demi-tons) | 8,00 | 5,00 | 8,00 | 0,54 |
| attaques multi-notes dans les empilements les plus vus de la banque | 0,55 | 0,47 | 0,46 | 0,87 |
| tierce présente | 1,00 | 0,50 | 0,59 | 4,00 |
| septième présente | 0,00 | 0,40 | 0,14 | 2,78 |
| fondamentale présente | 1,00 | 0,51 | 0,67 | 3,66 |
| tierce et septième ensemble | 0,00 | 0,27 | 0,09 | 2,51 |
| tension diatonique présente | 0,00 | 0,07 | 0,07 | 0,96 |
| intervalles à la fondamentale présents | distribution | d 1,22 | d 0,77 | 2,30 |
| registre moyen d'un voicing, médiane (MIDI) | 62,8 | 58,2 | 58,5 | 0,72 |
| note la plus grave, médiane (MIDI) | 59,0 | 55,0 | 53,0 | 0,89 |
| note la plus aiguë, médiane (MIDI) | 67,0 | 62,0 | 65,0 | 0,53 |
| durée médiane (temps) | 0,50 | 0,47 | 0,46 | 0,26 |
| durée / écart à l'attaque suivante, médiane | 1,00 | 0,98 | 0,97 | 0,13 |
| part d'attaques détachées (< 0,5) | 0,04 | 0,14 | 0,24 | 0,98 |
| vélocité moyenne (MIDI) | 59,3 | 58,4 | 85,4 | 1,18 |
| vélocité, écart type (MIDI) | 9,96 | 18,0 | 25,3 | 3,56 |
| notes fantômes (< 60 % de la médiane) | 0,00 | 0,07 | 0,06 | 3,66 |

**batterie**

| métrique | généré | `groove2groove` | `lmd` | écart |
|---|---|---|---|---|
| coups par mesure : kick (coups) | 1,59 | 2,80 | 2,57 | 0,86 |
| coups par mesure : snare (coups) | 2,76 | 2,58 | 1,56 | 0,56 |
| coups par mesure : sidestick (coups) | 0,00 | 0,38 | 0,64 | 0,61 |
| coups par mesure : hat_closed (coups) | 7,05 | 5,13 | 4,73 | 1,23 |
| coups par mesure : hat_pedal (coups) | 0,00 | 0,22 | 0,69 | 0,70 |
| coups par mesure : hat_open (coups) | 0,00 | 0,48 | 0,28 | 1,43 |
| coups par mesure : ride (coups) | 0,31 | 0,68 | 0,90 | 0,52 |
| coups par mesure : ride_bell (coups) | 0,00 | 0,04 | 0,12 | 0,72 |
| coups par mesure : crash (coups) | 0,01 | 0,03 | 0,30 | 0,54 |
| coups par mesure : tom (coups) | 0,27 | 0,10 | 0,39 | 0,41 |
| probabilité par pas : kick | vecteur | d 0,08 | d 0,08 | 0,53 |
| probabilité par pas : snare | vecteur | d 0,06 | d 0,08 | 0,45 |
| probabilité par pas : hat_closed | vecteur | d 0,16 | d 0,17 | 0,87 |
| probabilité par pas : hat_pedal | vecteur | d 0,01 | d 0,03 | 0,19 |
| probabilité par pas : hat_open | vecteur | d 0,03 | d 0,02 | 0,88 |
| probabilité par pas : ride | vecteur | d 0,02 | d 0,04 | 0,31 |
| rôle qui porte la pulsation | distribution | d 0,13 | d 0,17 | 0,43 |
| figure de la pulsation | distribution | d 0,22 | d 0,30 | 0,66 |
| mesures couvertes par les motifs de grosse caisse de la banque | 0,60 | 0,73 | 0,68 | 0,62 |
| mesures couvertes par les motifs de caisse claire de la banque | 0,80 | 0,78 | 0,74 | 0,17 |
| mesures couvertes par les couples grosse caisse / caisse claire de la banque | 0,41 | 0,49 | 0,46 | 0,16 |
| répétition du couple grosse caisse / caisse claire (retards 1, 2, 4, 8) | vecteur | d 0,26 | d 0,34 | 1,67 |
| vélocité moyenne : kick (MIDI) | 92,0 | 76,0 | 98,3 | 0,81 |
| vélocité moyenne : snare (MIDI) | 90,5 | 73,7 | 98,2 | 0,88 |
| vélocité moyenne : hat_closed (MIDI) | 67,5 | 69,7 | 81,0 | 0,88 |
| vélocité moyenne : hat_pedal (MIDI) | — | 75,0 | 81,0 | — |
| vélocité moyenne : hat_open (MIDI) | — | 79,1 | 85,6 | — |
| vélocité moyenne : ride (MIDI) | 72,3 | 78,3 | 87,7 | 1,11 |
| vélocité moyenne : crash (MIDI) | — | 88,2 | 90,6 | — |
| vélocité moyenne : tom (MIDI) | 84,3 | 77,2 | 96,7 | 0,79 |

**mise en place, tempo, swing**

| métrique | généré | `groove2groove` | `lmd` | écart |
|---|---|---|---|---|
| tempo, médiane (BPM) | 121 | 115 | 110 | 0,34 |
| graines dans la plage p10–p90 de la référence | 0,88 | 0,80 | 0,80 | 0,17 |
| position de la croche retardée, médiane | 0,46 | 0,50 | 0,50 | 0,52 |
| pièces en grille ternaire | 0,00 | 0,23 | 0,25 | 0,71 |
| comping : écart à la grille, écart type (ms) | 3,35 | 27,7 | — | 2,78 |
| comping : écart à la grille, médiane (ms) | -15,3 | 0,00 | — | 4,00 |
| basse − grosse caisse, médiane (ms) | 0,00 | 0,00 | — | — |
| basse − grosse caisse, écart type (ms) | 4,97 | 9,82 | — | 1,38 |
| comping − caisse claire, médiane (ms) | 0,98 | 0,00 | — | 0,25 |
| comping − caisse claire, écart type (ms) | 5,15 | 17,8 | — | 3,01 |

**harmonie**

| métrique | généré | `lmd` | `xmidi` | écart |
|---|---|---|---|---|
| changements d'accord par mesure (médiane) (changements) | 0,80 | 1,10 | 1,33 | 1,28 |
| durée des accords (mesures par accord) | distribution | d 0,59 | d 0,68 | 4,00 |
| accords distincts sur 16 mesures (médiane) (accords) | 3,67 | 5,25 | 6,00 | 1,35 |
| accords distincts sur 32 mesures (médiane) (accords) | 4,00 | 6,50 | 7,67 | 1,72 |
| fenêtres de 8 mesures sur ≤ 2 accords | 0,00 | 0,12 | 0,11 | 0,66 |
| répétition de l'accord à 8 mesures | 0,39 | 0,40 | 0,32 | 0,39 |
| répétition de l'accord à 16 mesures | 0,56 | 0,37 | 0,30 | 2,70 |
| qualités d'accord (part du temps) | distribution | d 0,36 | d 0,50 | 1,09 |
| part d'accords de dominante | 0,00 | 0,10 | 0,12 | 0,76 |
| part de dominantes secondaires | 0,00 | 0,02 | 0,02 | 0,41 |
| degrés des accords (part du temps) | distribution | d 0,21 | d 0,27 | 1,31 |
| part du temps sur des racines hors gamme | 0,00 | 0,05 | 0,06 | 1,15 |
| part de pièces en mode mineur | 0,00 | 0,09 | 0,23 | 1,07 |

## `rock` — profil `gmd_rock`

Distance moyenne **1,11** (grille par défaut), 1,06 (grille utilisateur). Tempos générés 90–129 BPM, 0 graines sur 16 détectées ternaires. Percussion hors rôles GMD : 0 % des coups. Accords du moteur non analysés : 0.

### Distance par couche et par source

| couche | `gmd` | `groove2groove` | `guitarset` | `lmd` | `pdmx` | `rwc` | `xmidi` | couche | grille utilisateur |
|---|---|---|---|---|---|---|---|---|---|
| basse | — | 1,03 (19) | — | 1,38 (19) | — | 1,00 (19) | — | **1,13** | 1,19 |
| comping | — | 0,95 (25) | 0,87 (22) | 0,97 (25) | — | 1,13 (25) | — | **0,98** | 1,18 |
| batterie | 0,68 (29) | 1,12 (29) | — | 1,39 (29) | — | 1,16 (27) | — | **1,09** | 1,00 |
| mise en place, tempo, swing | 0,56 (9) | 0,92 (6) | 1,50 (6) | 0,42 (4) | — | 0,87 (4) | — | **0,86** | 0,86 |
| harmonie | — | — | — | 1,43 (13) | 1,54 (13) | 1,53 (13) | 1,47 (13) | **1,49** | — |

Entre parenthèses : nombre de métriques comparées à cette source.

### Les plus grands écarts

1. **harmonie — durée des accords (mesures par accord)** (écart : 5,16 × l'écart typique entre deux styles) : écart moyen 0,69 vs lmd ; plus grands écarts : classe demi_mesure : généré 0,00 pour cible 0,67; classe 1 : généré 0,87 pour cible 0,22; classe 2 : généré 0,13 pour cible 0,10.
   Réglé par : `harmonium/profiles/gmd_rock/profile.toml` → `harmony` (table de 4 champs).
2. **mise en place, tempo, swing — batterie : écart à la grille, écart type** (écart : 4,58 × l'écart typique entre deux styles) : généré 9,61 ms, cible 30,4 ms (gmd) ; valeur par source : gmd 30,4.
   Réglé par : `harmonium/profiles/gmd_rock/profile.toml` → `performance.tracks.PercussionHigh.voices` (8 entrées) ; `harmonium/profiles/gmd_rock/profile.toml` → `performance.tracks.PercussionLow.voices` (1 entrées).
3. **comping — fondamentale présente** (écart : 3,92 × l'écart typique entre deux styles) : généré 0,98, cible 0,75 (guitarset) ; valeur par source : groove2groove 0,55, guitarset 0,75, lmd 0,64, rwc 0,44.
   Réglé par : `harmonium/profiles/gmd_rock/profile.toml` → `accompaniment.chords.voicing` ('close_triad') ; `harmonium/profiles/gmd_rock/profile.toml` → `accompaniment.chords.note_count` (4) ; `harmonium/profiles/gmd_rock/profile.toml` → `accompaniment.chords.color` (table de 3 champs) ; `harmonium/profiles/gmd_rock/profile.toml` → `accompaniment.chords.spread.up_note_count` (3) ; `harmonium/profiles/gmd_rock/profile.toml` → `accompaniment.chords.spread.max_spread_ratio` (0.4).
4. **batterie — coups par mesure : hat_open** (écart : 3,46 × l'écart typique entre deux styles) : généré 0,00 coups, cible 0,77 coups (gmd) ; valeur par source : gmd 0,77, groove2groove 0,85, lmd 0,82, rwc 1,25.
   Réglé par : `harmonium/profiles/gmd_rock/percussion.toml` → `patterns` (22 entrées) ; `harmonium/profiles/gmd_rock/percussion.toml` → `phrases` (42 entrées) ; `harmonium/profiles/gmd_rock/percussion.toml` → `voices` (10 entrées (kick, hat, open, pedal, ride, snare…)) ; `harmonium/profiles/gmd_rock/dynamics.toml` → `percussion_intensity` ([[0.0, -1.0], [0.5, 0.0], [1.0, 1.0]]) ; `harmonium/profiles/gmd_rock/dynamics.toml` → `density_percussion` ([[0.0, -1.0], [0.5, 0.0], [1.0, 1.0]]) ; `harmonium/profiles/gmd_rock/session.toml` → `variants[group=kit]` (3 entrées (room, standard, power)).
5. **mise en place, tempo, swing — comping : écart à la grille, médiane** (écart : 3,01 × l'écart typique entre deux styles) : généré -5,21 ms, cible 0,00 ms (groove2groove) ; valeur par source : groove2groove 0,00, guitarset 8,14.
   Réglé par : `harmonium/profiles/gmd_rock/profile.toml` → `performance.tracks.Chords.offsets` (16 valeurs) ; `harmonium/profiles/gmd_rock/profile.toml` → `performance.tracks.Chords.jitter` (0.02).

Grille utilisateur, plus grands écarts : comping — tierce et septième ensemble (7,90) ; comping — tierce présente (6,37) ; mise en place, tempo, swing — batterie : écart à la grille, écart type (4,69) ; batterie — coups par mesure : hat_open (3,46) ; mise en place, tempo, swing — comping : écart à la grille, médiane (3,01).

### Métriques : généré et références (grille par défaut)

Cellules : valeur de la source ; `d x` = distance de la distribution ou du vecteur au généré ; « écart » = moyenne des écarts normalisés sur les sources.


**basse**

| métrique | généré | `groove2groove` | `lmd` | `rwc` | écart |
|---|---|---|---|---|---|
| notes par mesure (moyenne) (notes) | 6,54 | 5,04 | 6,27 | 8,66 | 0,89 |
| probabilité d'attaque par pas | vecteur | d 0,15 | d 0,13 | d 0,20 | 0,94 |
| mesures couvertes par les motifs x/. de la banque | 0,81 | 0,39 | 0,45 | 0,50 | 1,24 |
| répétition du rythme (retards 1, 2, 4, 8) | vecteur | d 0,14 | d 0,03 | d 0,07 | 0,39 |
| répétition rythme + contour (retards 1, 2, 4, 8) | vecteur | d 0,16 | d 0,07 | d 0,05 | 0,45 |
| degrés au premier temps | distribution | d 0,32 | d 0,40 | d 0,72 | 2,54 |
| degrés aux autres temps | distribution | d 0,37 | d 0,47 | d 0,79 | 2,04 |
| degrés hors temps | distribution | d 0,44 | d 0,52 | d 0,65 | 2,64 |
| intervalle à la fondamentale | distribution | d 0,39 | d 0,48 | d 0,69 | 2,52 |
| approche de l'accord suivant | distribution | d 0,26 | d 0,22 | d 0,36 | 1,50 |
| arrivée sur un changement d'accord | distribution | d 0,37 | d 0,46 | d 0,72 | 1,96 |
| intervalles mélodiques | distribution | d 0,31 | d 0,40 | d 0,18 | 0,91 |
| registre, médiane (MIDI) | 38,0 | 36,0 | 38,0 | 36,0 | 0,35 |
| registre, étendue p5–p95 (demi-tons) | 16,0 | 14,0 | 39,0 | 20,0 | 1,80 |
| durée médiane (temps) | 0,50 | 0,44 | 0,43 | 0,42 | 0,28 |
| durée / temps jusqu'à l'attaque suivante, médiane | 1,00 | 0,82 | 0,90 | 1,00 | 0,97 |
| part de notes détachées (< 0,5) | 0,00 | 0,15 | 0,20 | 0,03 | 2,06 |
| vélocité moyenne (MIDI) | 90,1 | 84,5 | 97,4 | 103 | 0,86 |
| vélocité, écart type (MIDI) | 11,4 | 14,3 | 22,8 | 14,2 | 1,45 |

**comping**

| métrique | généré | `groove2groove` | `guitarset` | `lmd` | `rwc` | écart |
|---|---|---|---|---|---|---|
| attaques par mesure (moyenne) (attaques) | 4,37 | 6,36 | 9,66 | 7,81 | 5,56 | 0,84 |
| probabilité d'attaque par pas | vecteur | d 0,14 | d 0,33 | d 0,21 | d 0,13 | 1,04 |
| mesures couvertes par les motifs x/. de la banque | 0,73 | 0,29 | 0,34 | 0,41 | 0,43 | 0,87 |
| part d'attaques hors temps | 0,34 | 0,53 | 0,59 | 0,56 | 0,53 | 2,28 |
| part d'anticipations (dernière croche) | 0,10 | 0,11 | 0,14 | 0,12 | 0,14 | 1,57 |
| répétition du rythme (retards 1, 2, 4, 8) | vecteur | d 0,15 | d 0,24 | d 0,07 | d 0,05 | 0,49 |
| répétition rythme + classes de hauteur (retards 1, 2, 4, 8) | vecteur | d 0,04 | d 0,05 | d 0,09 | d 0,10 | 0,85 |
| notes par attaque | distribution | d 0,59 | d 0,65 | d 0,64 | d 0,79 | 2,80 |
| étendue d'un voicing, médiane (demi-tons) | 12,0 | 7,00 | 7,00 | 8,00 | 7,00 | 1,71 |
| attaques multi-notes dans les empilements les plus vus de la banque | 0,51 | 0,43 | 0,70 | 0,44 | 1,00 | 0,89 |
| tierce présente | 0,50 | 0,51 | 0,39 | 0,50 | 0,43 | 0,60 |
| septième présente | 0,00 | 0,42 | 0,04 | 0,15 | 0,29 | 2,33 |
| fondamentale présente | 0,98 | 0,55 | 0,75 | 0,64 | 0,44 | 3,46 |
| tierce et septième ensemble | 0,00 | 0,30 | 0,02 | 0,09 | 0,25 | 2,26 |
| tension diatonique présente | 0,04 | 0,10 | 0,12 | 0,09 | 0,09 | 0,77 |
| intervalles à la fondamentale présents | distribution | d 0,93 | d 0,49 | d 0,65 | d 1,24 | 1,91 |
| registre moyen d'un voicing, médiane (MIDI) | 58,3 | 59,0 | 55,3 | 56,8 | 48,3 | 0,63 |
| note la plus grave, médiane (MIDI) | 52,0 | 55,0 | 50,0 | 50,0 | 45,0 | 0,62 |
| note la plus aiguë, médiane (MIDI) | 64,0 | 64,0 | 60,0 | 64,0 | 53,0 | 0,57 |
| durée médiane (temps) | 0,50 | 0,45 | 0,48 | 0,42 | 0,50 | 0,28 |
| durée / écart à l'attaque suivante, médiane | 1,00 | 0,96 | 1,02 | 0,98 | 0,99 | 0,12 |
| part d'attaques détachées (< 0,5) | 0,00 | 0,20 | 0,04 | 0,20 | 0,08 | 0,85 |
| vélocité moyenne (MIDI) | 82,3 | 65,3 | — | 88,4 | 103 | 1,28 |
| vélocité, écart type (MIDI) | 16,2 | 18,6 | — | 23,5 | 17,9 | 1,46 |
| notes fantômes (< 60 % de la médiane) | 0,04 | 0,03 | — | 0,05 | 0,04 | 0,44 |

**batterie**

| métrique | généré | `gmd` | `groove2groove` | `lmd` | `rwc` | écart |
|---|---|---|---|---|---|---|
| coups par mesure : kick (coups) | 2,25 | 3,60 | 3,51 | 3,35 | 4,15 | 1,10 |
| coups par mesure : snare (coups) | 4,64 | 3,72 | 2,91 | 2,43 | 3,61 | 1,20 |
| coups par mesure : sidestick (coups) | 0,00 | 0,09 | 0,29 | 0,22 | 0,01 | 0,18 |
| coups par mesure : hat_closed (coups) | 2,44 | 2,88 | 4,90 | 4,28 | 3,51 | 0,84 |
| coups par mesure : hat_pedal (coups) | 0,80 | 1,75 | 0,73 | 0,64 | 0,08 | 0,73 |
| coups par mesure : hat_open (coups) | 0,00 | 0,77 | 0,85 | 0,82 | 1,25 | 3,29 |
| coups par mesure : ride (coups) | 2,98 | 2,51 | 1,34 | 0,98 | 0,96 | 1,67 |
| coups par mesure : ride_bell (coups) | 0,00 | 0,18 | 0,23 | 0,15 | 0,00 | 1,25 |
| coups par mesure : crash (coups) | 0,32 | 0,55 | 0,15 | 0,54 | 0,74 | 0,90 |
| coups par mesure : tom (coups) | 1,40 | 1,45 | 0,47 | 0,69 | 0,44 | 1,87 |
| probabilité par pas : kick | vecteur | d 0,09 | d 0,10 | d 0,10 | d 0,17 | 0,78 |
| probabilité par pas : snare | vecteur | d 0,08 | d 0,11 | d 0,14 | d 0,18 | 0,85 |
| probabilité par pas : hat_closed | vecteur | d 0,06 | d 0,17 | d 0,12 | d 0,16 | 0,69 |
| probabilité par pas : hat_pedal | vecteur | d 0,07 | d 0,06 | d 0,07 | d 0,05 | 0,58 |
| probabilité par pas : hat_open | vecteur | d 0,04 | d 0,05 | d 0,05 | d 0,08 | 1,82 |
| probabilité par pas : ride | vecteur | d 0,08 | d 0,13 | d 0,14 | d 0,13 | 1,36 |
| rôle qui porte la pulsation | distribution | d 0,13 | d 0,37 | d 0,39 | d 0,38 | 0,92 |
| figure de la pulsation | distribution | d 0,33 | d 0,13 | d 0,07 | d 0,26 | 0,50 |
| mesures couvertes par les motifs de grosse caisse de la banque | 0,42 | 0,31 | 0,52 | 0,54 | 0,01 | 0,60 |
| mesures couvertes par les motifs de caisse claire de la banque | 0,56 | 0,46 | 0,61 | 0,75 | 0,68 | 0,50 |
| mesures couvertes par les couples grosse caisse / caisse claire de la banque | 0,17 | 0,11 | 0,28 | 0,35 | — | 0,53 |
| répétition du couple grosse caisse / caisse claire (retards 1, 2, 4, 8) | vecteur | d 0,07 | d 0,26 | d 0,41 | d 0,26 | 1,39 |
| vélocité moyenne : kick (MIDI) | 101 | 70,5 | 82,4 | 103 | 100 | 0,95 |
| vélocité moyenne : snare (MIDI) | 85,7 | 81,2 | 81,4 | 100 | 102 | 0,72 |
| vélocité moyenne : hat_closed (MIDI) | 63,1 | 74,8 | 74,0 | 83,6 | 67,3 | 1,32 |
| vélocité moyenne : hat_pedal (MIDI) | 78,3 | 74,5 | 77,9 | 86,8 | — | 0,29 |
| vélocité moyenne : hat_open (MIDI) | — | 66,8 | 78,8 | 91,2 | 86,7 | — |
| vélocité moyenne : ride (MIDI) | 77,9 | 71,2 | 83,4 | 91,9 | 81,8 | 0,78 |
| vélocité moyenne : crash (MIDI) | 82,3 | 85,0 | 90,0 | 92,8 | 98,5 | 0,66 |
| vélocité moyenne : tom (MIDI) | 80,8 | 81,9 | 63,8 | 95,0 | 89,9 | 0,83 |

**mise en place, tempo, swing**

| métrique | généré | `gmd` | `groove2groove` | `guitarset` | `lmd` | `rwc` | écart |
|---|---|---|---|---|---|---|---|
| tempo, médiane (BPM) | 106 | 100 | 117 | 124 | 116 | 120 | 0,45 |
| graines dans la plage p10–p90 de la référence | 1,00 | 0,80 | 0,80 | 0,80 | 0,80 | 0,80 | 1,18 |
| position de la croche retardée, médiane | 0,52 | 0,52 | 0,50 | 0,55 | 0,50 | 0,50 | 0,24 |
| pièces en grille ternaire | 0,00 | 0,13 | 0,05 | 0,08 | 0,08 | 0,00 | 0,20 |
| comping : écart à la grille, écart type (ms) | 1,85 | — | 21,3 | 27,4 | — | — | 2,57 |
| comping : écart à la grille, médiane (ms) | -5,21 | — | 0,00 | 8,14 | — | — | 2,85 |
| batterie : écart à la grille, écart type (ms) | 9,61 | 30,4 | — | — | — | — | 4,00 |
| batterie : écart à la grille, médiane (ms) | -2,05 | -3,41 | — | — | — | — | 0,26 |
| kick : écart médian à la grille (ms) | -4,20 | -6,10 | — | — | — | — | 0,47 |
| snare : écart médian à la grille (ms) | -3,00 | -3,70 | — | — | — | — | 0,11 |
| hat_closed : écart médian à la grille (ms) | -7,40 | -7,40 | — | — | — | — | 0,00 |

**harmonie**

| métrique | généré | `lmd` | `pdmx` | `rwc` | `xmidi` | écart |
|---|---|---|---|---|---|---|
| changements d'accord par mesure (médiane) (changements) | 0,88 | 1,26 | 1,29 | 1,12 | 1,40 | 1,20 |
| durée des accords (mesures par accord) | distribution | d 0,69 | d 0,73 | d 0,76 | d 0,74 | 4,00 |
| accords distincts sur 16 mesures (médiane) (accords) | 5,33 | 5,00 | 5,00 | 5,17 | 5,50 | 0,17 |
| accords distincts sur 32 mesures (médiane) (accords) | 8,00 | 6,50 | 6,00 | 7,67 | 7,33 | 0,63 |
| fenêtres de 8 mesures sur ≤ 2 accords | 0,00 | 0,19 | 0,21 | 0,20 | 0,17 | 1,10 |
| répétition de l'accord à 8 mesures | 0,13 | 0,40 | 0,43 | 0,33 | 0,33 | 2,62 |
| répétition de l'accord à 16 mesures | 0,27 | 0,33 | 0,37 | 0,25 | 0,30 | 0,62 |
| qualités d'accord (part du temps) | distribution | d 0,52 | d 0,55 | d 0,83 | d 0,58 | 1,59 |
| part d'accords de dominante | 0,00 | 0,08 | 0,08 | 0,10 | 0,11 | 0,63 |
| part de dominantes secondaires | 0,00 | 0,01 | 0,01 | 0,02 | 0,02 | 0,28 |
| degrés des accords (part du temps) | distribution | d 0,29 | d 0,32 | d 0,37 | d 0,29 | 1,75 |
| part du temps sur des racines hors gamme | 0,05 | 0,07 | 0,06 | 0,12 | 0,07 | 0,64 |
| part de pièces en mode mineur | 0,00 | 0,27 | 0,34 | 0,33 | 0,32 | 2,14 |

## `soul` — profil `gmd_soul`

Distance moyenne **1,10** (grille par défaut), 0,98 (grille utilisateur). Tempos générés 80–105 BPM, 0 graines sur 16 détectées ternaires. Percussion hors rôles GMD : 0 % des coups. Accords du moteur non analysés : 0.

### Distance par couche et par source

| couche | `gmd` | `groove2groove` | `lmd` | couche | grille utilisateur |
|---|---|---|---|---|---|
| basse | — | 1,03 (19) | 1,59 (19) | **1,31** | 1,40 |
| comping | — | 0,98 (25) | 0,93 (25) | **0,95** | 0,95 |
| batterie | 1,20 (28) | 0,83 (28) | 1,26 (28) | **1,10** | 1,07 |
| mise en place, tempo, swing | 0,55 (9) | 0,55 (4) | 0,53 (4) | **0,54** | 0,51 |
| harmonie | — | — | 1,62 (13) | **1,62** | — |

Entre parenthèses : nombre de métriques comparées à cette source.

### Les plus grands écarts

1. **comping — tierce et septième ensemble** (écart : 6,22 × l'écart typique entre deux styles) : généré 0,73, cible 0,38 (groove2groove) ; valeur par source : groove2groove 0,38, lmd 0,19.
   Réglé par : `harmonium/profiles/gmd_soul/profile.toml` → `accompaniment.chords.voicing` ('drop2') ; `harmonium/profiles/gmd_soul/profile.toml` → `accompaniment.chords.color` (table de 5 champs).
2. **comping — septième présente** (écart : 5,17 × l'écart typique entre deux styles) : généré 0,83, cible 0,49 (groove2groove) ; valeur par source : groove2groove 0,49, lmd 0,23.
   Réglé par : `harmonium/profiles/gmd_soul/profile.toml` → `accompaniment.chords.voicing` ('drop2') ; `harmonium/profiles/gmd_soul/profile.toml` → `accompaniment.chords.color` (table de 5 champs).
3. **harmonie — durée des accords (mesures par accord)** (écart : 4,97 × l'écart typique entre deux styles) : écart moyen 0,70 vs lmd ; plus grands écarts : classe demi_mesure : généré 0,00 pour cible 0,70; classe 1 : généré 0,90 pour cible 0,21; classe 2 : généré 0,09 pour cible 0,07.
   Réglé par : `harmonium/profiles/gmd_soul/profile.toml` → `harmony` (table de 4 champs).
4. **mise en place, tempo, swing — batterie : écart à la grille, écart type** (écart : 4,49 × l'écart typique entre deux styles) : généré 7,77 ms, cible 28,1 ms (gmd) ; valeur par source : gmd 28,1.
   Réglé par : `harmonium/profiles/gmd_soul/profile.toml` → `performance.tracks.PercussionHigh.voices` (9 entrées) ; `harmonium/profiles/gmd_soul/profile.toml` → `performance.tracks.PercussionLow.voices` (1 entrées).
5. **basse — part de notes détachées (< 0,5)** (écart : 3,61 × l'écart typique entre deux styles) : généré 0,01, cible 0,20 (lmd) ; valeur par source : groove2groove 0,24, lmd 0,20.
   Réglé par : `harmonium/profiles/gmd_soul/profile.toml` → `accompaniment.bass.motifs` (5 entrées) ; `harmonium/profiles/gmd_soul/profile.toml` → `accompaniment.bass.templates` (1 entrées).

Grille utilisateur, plus grands écarts : mise en place, tempo, swing — batterie : écart à la grille, écart type (4,52) ; comping — tierce et septième ensemble (3,84) ; basse — part de notes détachées (< 0,5) (3,46) ; comping — tension diatonique présente (3,42) ; basse — registre, étendue p5–p95 (3,16).

### Métriques : généré et références (grille par défaut)

Cellules : valeur de la source ; `d x` = distance de la distribution ou du vecteur au généré ; « écart » = moyenne des écarts normalisés sur les sources.


**basse**

| métrique | généré | `groove2groove` | `lmd` | écart |
|---|---|---|---|---|
| notes par mesure (moyenne) (notes) | 5,00 | 4,61 | 6,08 | 0,50 |
| probabilité d'attaque par pas | vecteur | d 0,21 | d 0,16 | 1,10 |
| mesures couvertes par les motifs x/. de la banque | 0,20 | 0,37 | 0,52 | 1,33 |
| répétition du rythme (retards 1, 2, 4, 8) | vecteur | d 0,08 | d 0,19 | 0,64 |
| répétition rythme + contour (retards 1, 2, 4, 8) | vecteur | d 0,05 | d 0,07 | 0,29 |
| degrés au premier temps | distribution | d 0,28 | d 0,39 | 1,77 |
| degrés aux autres temps | distribution | d 0,35 | d 0,46 | 1,52 |
| degrés hors temps | distribution | d 0,38 | d 0,57 | 2,34 |
| intervalle à la fondamentale | distribution | d 0,32 | d 0,43 | 1,81 |
| approche de l'accord suivant | distribution | d 0,24 | d 0,29 | 1,42 |
| arrivée sur un changement d'accord | distribution | d 0,30 | d 0,46 | 1,45 |
| intervalles mélodiques | distribution | d 0,41 | d 0,44 | 1,32 |
| registre, médiane (MIDI) | 36,0 | 36,0 | 39,0 | 0,40 |
| registre, étendue p5–p95 (demi-tons) | 19,0 | 14,0 | 41,0 | 2,58 |
| durée médiane (temps) | 0,75 | 0,34 | 0,38 | 1,58 |
| durée / temps jusqu'à l'attaque suivante, médiane | 0,99 | 0,73 | 0,83 | 2,18 |
| part de notes détachées (< 0,5) | 0,01 | 0,24 | 0,20 | 3,61 |
| vélocité moyenne (MIDI) | 89,4 | 87,1 | 93,2 | 0,31 |
| vélocité, écart type (MIDI) | 11,1 | 12,8 | 19,3 | 1,27 |

**comping**

| métrique | généré | `groove2groove` | `lmd` | écart |
|---|---|---|---|---|
| attaques par mesure (moyenne) (attaques) | 4,45 | 5,34 | 6,80 | 0,46 |
| probabilité d'attaque par pas | vecteur | d 0,15 | d 0,17 | 0,81 |
| mesures couvertes par les motifs x/. de la banque | 0,25 | 0,35 | 0,41 | 0,34 |
| part d'attaques hors temps | 0,55 | 0,65 | 0,58 | 0,68 |
| part d'anticipations (dernière croche) | 0,17 | 0,11 | 0,13 | 2,48 |
| répétition du rythme (retards 1, 2, 4, 8) | vecteur | d 0,13 | d 0,08 | 0,41 |
| répétition rythme + classes de hauteur (retards 1, 2, 4, 8) | vecteur | d 0,01 | d 0,08 | 0,59 |
| notes par attaque | distribution | d 0,58 | d 0,62 | 2,51 |
| étendue d'un voicing, médiane (demi-tons) | 9,00 | 7,00 | 9,00 | 0,36 |
| attaques multi-notes dans les empilements les plus vus de la banque | 0,28 | 0,49 | 0,41 | 0,82 |
| tierce présente | 0,88 | 0,60 | 0,65 | 3,20 |
| septième présente | 0,83 | 0,49 | 0,23 | 3,85 |
| fondamentale présente | 0,67 | 0,49 | 0,62 | 1,16 |
| tierce et septième ensemble | 0,73 | 0,38 | 0,19 | 4,00 |
| tension diatonique présente | 0,36 | 0,09 | 0,12 | 3,46 |
| intervalles à la fondamentale présents | distribution | d 0,76 | d 0,68 | 1,66 |
| registre moyen d'un voicing, médiane (MIDI) | 63,0 | 61,2 | 58,2 | 0,54 |
| note la plus grave, médiane (MIDI) | 58,0 | 58,0 | 52,0 | 0,54 |
| note la plus aiguë, médiane (MIDI) | 69,0 | 65,0 | 64,0 | 0,69 |
| durée médiane (temps) | 0,50 | 0,34 | 0,49 | 0,63 |
| durée / écart à l'attaque suivante, médiane | 1,00 | 0,93 | 0,98 | 0,24 |
| part d'attaques détachées (< 0,5) | 0,07 | 0,22 | 0,13 | 0,70 |
| vélocité moyenne (MIDI) | 70,3 | 58,0 | 85,2 | 1,19 |
| vélocité, écart type (MIDI) | 17,9 | 14,5 | 16,3 | 0,96 |
| notes fantômes (< 60 % de la médiane) | 0,03 | 0,03 | 0,04 | 0,33 |

**batterie**

| métrique | généré | `gmd` | `groove2groove` | `lmd` | écart |
|---|---|---|---|---|---|
| coups par mesure : kick (coups) | 2,51 | 3,72 | 3,56 | 3,75 | 0,92 |
| coups par mesure : snare (coups) | 3,66 | 4,41 | 2,08 | 1,53 | 1,21 |
| coups par mesure : sidestick (coups) | 0,00 | 0,13 | 0,33 | 1,02 | 0,59 |
| coups par mesure : hat_closed (coups) | 3,78 | 6,00 | 7,24 | 6,22 | 1,57 |
| coups par mesure : hat_pedal (coups) | 0,97 | 1,27 | 0,58 | 0,05 | 0,83 |
| coups par mesure : hat_open (coups) | 0,01 | 0,56 | 0,63 | 0,27 | 1,79 |
| coups par mesure : ride (coups) | 3,38 | 0,94 | 2,07 | 1,57 | 2,02 |
| coups par mesure : ride_bell (coups) | 0,00 | 0,31 | 0,15 | 0,18 | 1,91 |
| coups par mesure : crash (coups) | 0,00 | 0,18 | 0,02 | 0,25 | 0,52 |
| coups par mesure : tom (coups) | 0,73 | 0,32 | 0,06 | 0,48 | 1,25 |
| probabilité par pas : kick | vecteur | d 0,12 | d 0,14 | d 0,14 | 0,92 |
| probabilité par pas : snare | vecteur | d 0,09 | d 0,16 | d 0,17 | 0,95 |
| probabilité par pas : hat_closed | vecteur | d 0,16 | d 0,23 | d 0,24 | 1,11 |
| probabilité par pas : hat_pedal | vecteur | d 0,06 | d 0,10 | d 0,06 | 0,68 |
| probabilité par pas : hat_open | vecteur | d 0,03 | d 0,02 | d 0,02 | 0,77 |
| probabilité par pas : ride | vecteur | d 0,17 | d 0,20 | d 0,13 | 1,91 |
| rôle qui porte la pulsation | distribution | d 0,45 | d 0,39 | d 0,37 | 1,17 |
| figure de la pulsation | distribution | d 0,25 | d 0,47 | d 0,25 | 0,81 |
| mesures couvertes par les motifs de grosse caisse de la banque | 0,96 | 0,58 | 0,65 | 0,77 | 0,85 |
| mesures couvertes par les motifs de caisse claire de la banque | 0,81 | 0,50 | 0,89 | 0,88 | 0,95 |
| mesures couvertes par les couples grosse caisse / caisse claire de la banque | 0,62 | 0,30 | 0,58 | 0,68 | 2,11 |
| répétition du couple grosse caisse / caisse claire (retards 1, 2, 4, 8) | vecteur | d 0,26 | d 0,04 | d 0,12 | 0,75 |
| vélocité moyenne : kick (MIDI) | 74,7 | 45,1 | 82,1 | 93,5 | 1,35 |
| vélocité moyenne : snare (MIDI) | 85,5 | 70,7 | 89,7 | 97,3 | 0,74 |
| vélocité moyenne : hat_closed (MIDI) | 61,7 | 68,9 | 78,4 | 76,9 | 1,46 |
| vélocité moyenne : hat_pedal (MIDI) | 60,0 | 65,0 | 59,3 | 111 | 1,28 |
| vélocité moyenne : hat_open (MIDI) | — | 92,6 | 79,0 | 81,5 | — |
| vélocité moyenne : ride (MIDI) | 71,3 | 53,9 | 74,8 | 100 | 1,73 |
| vélocité moyenne : crash (MIDI) | — | 83,1 | 87,6 | 106 | — |
| vélocité moyenne : tom (MIDI) | 81,1 | 79,3 | 92,7 | 107 | 1,05 |

**mise en place, tempo, swing**

| métrique | généré | `gmd` | `groove2groove` | `lmd` | écart |
|---|---|---|---|---|---|
| tempo, médiane (BPM) | 102 | 102 | 120 | 118 | 0,46 |
| graines dans la plage p10–p90 de la référence | 0,88 | 0,80 | 0,80 | 0,80 | 0,63 |
| position de la croche retardée, médiane | 0,47 | 0,50 | 0,50 | 0,50 | 0,39 |
| pièces en grille ternaire | 0,00 | 0,07 | 0,10 | 0,09 | 0,26 |
| batterie : écart à la grille, écart type (ms) | 7,77 | 28,1 | — | — | 4,00 |
| batterie : écart à la grille, médiane (ms) | -16,8 | -13,1 | — | — | 0,71 |
| kick : écart médian à la grille (ms) | -18,4 | -15,5 | — | — | 0,72 |
| snare : écart médian à la grille (ms) | -13,6 | -11,7 | — | — | 0,30 |
| hat_closed : écart médian à la grille (ms) | -10,5 | -8,90 | — | — | 0,23 |

**harmonie**

| métrique | généré | `lmd` | écart |
|---|---|---|---|
| changements d'accord par mesure (médiane) (changements) | 0,90 | 1,36 | 1,42 |
| durée des accords (mesures par accord) | distribution | d 0,70 | 4,00 |
| accords distincts sur 16 mesures (médiane) (accords) | 6,00 | 5,50 | 0,34 |
| accords distincts sur 32 mesures (médiane) (accords) | 7,00 | 7,00 | 0,00 |
| fenêtres de 8 mesures sur ≤ 2 accords | 0,00 | 0,16 | 0,93 |
| répétition de l'accord à 8 mesures | 0,06 | 0,37 | 3,39 |
| répétition de l'accord à 16 mesures | 0,50 | 0,38 | 1,48 |
| qualités d'accord (part du temps) | distribution | d 0,59 | 1,52 |
| part d'accords de dominante | 0,33 | 0,10 | 1,52 |
| part de dominantes secondaires | 0,05 | 0,02 | 0,57 |
| degrés des accords (part du temps) | distribution | d 0,23 | 1,23 |
| part du temps sur des racines hors gamme | 0,00 | 0,06 | 1,18 |
| part de pièces en mode mineur | 0,00 | 0,24 | 1,62 |
