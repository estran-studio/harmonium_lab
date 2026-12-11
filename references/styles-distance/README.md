# Distance du généré à la banque de référence (021, L3)

Moteur `0d52986` (`TUNING_VERSION` 41), 16 graines × 48 mesures par profil, hors ligne et sans audio ; banque : `references/styles` (L1-021-1, L2-021-1, N1-021-1). Lecture, constats et recommandations : [`LECTURE.md`](LECTURE.md).

**Correctif de mesure GM 35 / 41 (021/R1)** : la banque `references/styles` est remesurée avec `drum_role` corrigé (grosse caisse GM 35 et tom GM 41 comptés ; `c59d2c4`). Ce rapport est rejoué sur le moteur `main` ; seule la couche batterie (et la mise en place là où la basse est appariée à la grosse caisse) diffère de l'état d'avant. Avant / après et conséquences : [`LECTURE.md`](LECTURE.md) § « Correctif de mesure : grosse caisse GM 35 et tom GM 41 », [`../styles/correctif-batterie-gm.md`](../styles/correctif-batterie-gm.md).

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
| 1 | `jazz_waltz` | `gmd_jazz_waltz` | 1,04 | 1,62 | 1,89 | 0,93 | 2,73 | **1,64** | 1,31 | 0 % | comping : tension diatonique présente |
| 2 | `baiao` | `gmd_latin_brazilian_baiao` | 1,71 | 1,89 | 1,63 | 0,76 | — | **1,50** (4/5) | 1,52 | 24 % | comping : notes fantômes (< 60 % de la médiane) |
| 3 | `samba` | `gmd_latin_brazilian_samba` | 1,22 | 1,68 | 1,34 | 1,18 | 2,01 | **1,48** | 1,35 | 62 % | harmonie : répétition de l'accord à 16 mesures |
| 4 | `funk` | `gmd_funk` | 1,45 | 1,27 | 1,38 | 0,78 | 2,42 | **1,46** | 1,24 | 0 % | harmonie : durée des accords (mesures par accord) |
| 5 | `reggae` | `gmd_reggae` | 1,52 | 1,68 | 1,39 | 1,02 | 1,54 | **1,43** | 1,42 | 0 % | comping : part d'anticipations (dernière croche) |
| 6 | `ballad` | `wjazzd_ballad` | 1,48 | 1,53 | 1,62 | 1,18 | 1,14 | **1,39** | 1,46 | 0 % | basse : durée médiane |
| 7 | `afrocuban` | `gmd_afrocuban` | 1,42 | 1,19 | 2,10 | 0,85 | — | **1,39** (4/5) | 1,37 | 66 % | batterie : vélocité moyenne : hat_pedal |
| 8 | `bossa` | `gmd_latin_brazilian_bossa` | 0,92 | 1,05 | 2,01 | 0,79 | 1,96 | **1,34** | 1,18 | 0 % | harmonie : répétition de l'accord à 16 mesures |
| 9 | `blues_shuffle` | `gmd_blues_shuffle` | 1,31 | 1,24 | 1,49 | 0,45 | 2,12 | **1,32** | 1,10 | 0 % | comping : tierce et septième ensemble |
| 10 | `pop` | `gmd_pop` | 1,16 | 1,34 | 1,42 | 0,86 | 1,49 | **1,25** | 1,25 | 0 % | comping : notes fantômes (< 60 % de la médiane) |
| 11 | `swing` | `wjazzd_swing` | 0,88 | 1,72 | 1,36 | 0,99 | 1,21 | **1,23** | 1,13 | 0 % | comping : notes fantômes (< 60 % de la médiane) |
| 12 | `country_bluegrass` | `gmd_country` | 1,30 | 1,22 | 1,17 | 0,84 | 1,48 | **1,20** | 1,17 | 0 % | comping : tierce présente |
| 13 | `rock` | `gmd_rock` | 1,12 | 1,01 | 1,36 | 0,79 | 1,49 | **1,15** | 1,12 | 0 % | harmonie : durée des accords (mesures par accord) |
| 14 | `soul` | `gmd_soul` | 1,32 | 1,19 | 1,09 | 0,47 | 1,62 | **1,14** | 1,02 | 0 % | comping : tierce et septième ensemble |

`*` : couche sans source directe admise, mesurée contre un proxy.

Distance moyenne par couche sur les styles : basse 1,27 ; comping 1,40 ; batterie 1,52 ; mise en place, tempo, swing 0,85 ; harmonie 1,77.

## Sous-styles (variantes imposées au moteur)

Les références de sous-style (`engine_variants` ou `sub_style` associé à un groupe de session du moteur) ne sont comparées qu'à des graines rendues avec `--force-variant <groupe>=<nom>` ; elles n'entrent ni dans le classement ci-dessus ni dans les échelles (tirées des références de profil). Les distances sont celles de la grille par défaut, même échelle que le reste du rapport ; les sources de sous-style sont de fiabilité « juste » ou « peu » (voir `references/styles/afrocuban-sous-styles.md`).

### Matrice sous-style généré × référence — `gmd_afrocuban`

Lignes : graines rendues avec la variante imposée (et, en dernière ligne, le profil sans variante). Colonnes : références de sous-style. En gras : la référence la plus proche de la ligne.

**basse**

| généré \ référence | `bolero` | `cha_cha` | `mambo` | `son` | `songo` |
|---|---|---|---|---|---|
| `bolero` | 1,43 | 1,21 | 1,54 | **1,20** | 1,33 |
| `cha_cha` | 1,41 | 1,18 | 1,47 | **0,96** | 1,16 |
| `mambo` | 1,28 | 0,98 | 0,96 | **0,58** | 0,66 |
| `son` | 1,35 | 1,08 | 1,24 | **0,84** | 0,94 |
| `songo` | 1,56 | 1,38 | 1,48 | **0,77** | 0,78 |
| `défaut (sans variante)` | 1,35 | 1,06 | 1,24 | **0,79** | 0,85 |

**comping**

| généré \ référence | `bolero` | `cha_cha` | `mambo` | `son` | `songo` |
|---|---|---|---|---|---|
| `bolero` | 1,42 | 1,42 | 1,47 | **1,12** | 1,13 |
| `cha_cha` | 1,48 | 1,13 | 1,42 | **1,07** | 1,18 |
| `mambo` | 1,34 | 1,34 | 1,21 | **0,97** | 1,01 |
| `son` | 1,55 | **0,92** | 1,34 | 1,25 | 1,32 |
| `songo` | 1,64 | 1,27 | 1,50 | 1,09 | **1,05** |
| `défaut (sans variante)` | 1,43 | **0,91** | 1,28 | 1,06 | 1,20 |

**batterie**

| généré \ référence | `bolero` | `cha_cha` | `mambo` | `son` | `songo` |
|---|---|---|---|---|---|
| `bolero` | 2,06 | 2,13 | 2,25 | 2,37 | **1,94** |
| `cha_cha` | 2,17 | 2,09 | 2,34 | 2,36 | **1,94** |
| `mambo` | 1,87 | 1,88 | 1,92 | 1,96 | **1,74** |
| `son` | 2,59 | 2,58 | 2,76 | 2,56 | **1,95** |
| `songo` | 2,63 | 2,82 | 2,87 | 2,84 | **1,98** |
| `défaut (sans variante)` | 2,40 | 2,38 | 2,58 | 2,52 | **1,88** |

**mise en place, tempo, swing**

| généré \ référence | `bolero` | `cha_cha` | `mambo` | `son` | `songo` |
|---|---|---|---|---|---|
| `bolero` | **0,74** | 1,25 | 1,57 | 1,52 | 1,39 |
| `cha_cha` | 1,42 | **0,61** | 1,14 | 1,00 | 1,08 |
| `mambo` | 2,24 | 1,54 | 1,45 | 1,50 | **1,36** |
| `son` | 1,97 | 1,84 | **1,37** | 1,43 | 1,69 |
| `songo` | 1,35 | **0,79** | 1,43 | 1,19 | 1,13 |
| `défaut (sans variante)` | 1,35 | **1,03** | 1,18 | 1,05 | 1,19 |

**harmonie**

| généré \ référence | `bolero` | `cha_cha` | `mambo` | `son` | `songo` |
|---|---|---|---|---|---|
| `bolero` | 1,92 | 1,72 | **1,66** | 1,80 | — |
| `cha_cha` | 1,73 | 1,49 | **1,48** | 1,70 | — |
| `mambo` | 1,43 | 1,25 | **1,20** | 1,65 | — |
| `son` | 1,85 | 1,75 | **1,55** | 1,94 | — |
| `songo` | 1,85 | 1,75 | **1,55** | 1,94 | — |
| `défaut (sans variante)` | 1,73 | 1,60 | **1,42** | 1,80 | — |

**moyenne des couches mesurées**

| généré \ référence | `bolero` | `cha_cha` | `mambo` | `son` | `songo` |
|---|---|---|---|---|---|
| `bolero` | 1,52 | 1,55 | 1,70 | 1,60 | **1,45** |
| `cha_cha` | 1,64 | **1,30** | 1,57 | 1,42 | 1,34 |
| `mambo` | 1,63 | 1,40 | 1,35 | 1,33 | **1,19** |
| `son` | 1,86 | 1,64 | 1,65 | 1,60 | **1,48** |
| `songo` | 1,81 | 1,60 | 1,77 | 1,56 | **1,24** |
| `défaut (sans variante)` | 1,65 | 1,39 | 1,54 | 1,44 | **1,28** |

**Critère 021 : chaque sous-style généré est plus proche de sa référence que de celle du `son`** (distance à sa référence < distance à la référence du `son`)

| sous-style généré | basse | comping | batterie | mise en place, tempo, swing | harmonie | **moyenne** |
|---|---|---|---|---|---|---|
| `bolero` | ✗ 1,43 / 1,20 | ✗ 1,42 / 1,12 | ✓ 2,06 / 2,37 | ✓ 0,74 / 1,52 | ✗ 1,92 / 1,80 | ✓ 1,52 / 1,60 |
| `cha_cha` | ✗ 1,18 / 0,96 | ✗ 1,13 / 1,07 | ✓ 2,09 / 2,36 | ✓ 0,61 / 1,00 | ✓ 1,49 / 1,70 | ✓ 1,30 / 1,42 |
| `mambo` | ✗ 0,96 / 0,58 | ✗ 1,21 / 0,97 | ✓ 1,92 / 1,96 | ✓ 1,45 / 1,50 | ✓ 1,20 / 1,65 | ✗ 1,35 / 1,33 |
| `songo` | ✗ 0,78 / 0,77 | ✓ 1,05 / 1,09 | ✓ 1,98 / 2,84 | ✓ 1,13 / 1,19 | — | ✓ 1,24 / 1,56 |

Cellule : propre référence / référence du son. ✓ = plus proche de sa référence.

### Matrice sous-style généré × référence — `gmd_country`

Lignes : graines rendues avec la variante imposée (et, en dernière ligne, le profil sans variante). Colonnes : références de sous-style. En gras : la référence la plus proche de la ligne.

**basse**

| généré \ référence | `ballad` | `bluegrass` | `train_beat` | `two_step` | `contemporary` |
|---|---|---|---|---|---|
| `ballad` | **0,76** | 0,94 | 0,91 | 0,95 | 1,07 |
| `bluegrass` | 0,77 | 0,66 | **0,60** | 0,63 | 0,84 |
| `train_beat` | 0,66 | 0,79 | **0,50** | 0,70 | 0,71 |
| `two_step` | 0,74 | 0,71 | **0,64** | 0,71 | 0,92 |
| `contemporary` | 0,80 | 0,83 | 0,79 | 0,84 | **0,75** |
| `défaut (sans variante)` | 0,66 | 0,71 | **0,65** | 0,69 | 0,75 |

**comping**

| généré \ référence | `ballad` | `bluegrass` | `train_beat` | `two_step` | `contemporary` |
|---|---|---|---|---|---|
| `ballad` | 1,41 | 1,42 | 1,35 | **1,31** | 1,41 |
| `bluegrass` | 1,51 | **1,10** | 1,39 | 1,32 | 1,33 |
| `train_beat` | 1,20 | 1,35 | 1,51 | 1,11 | **1,09** |
| `two_step` | 1,46 | 1,50 | 1,45 | **1,35** | 1,38 |
| `contemporary` | 1,43 | 1,38 | 1,47 | **1,29** | 1,34 |
| `défaut (sans variante)` | 1,39 | 1,36 | 1,42 | **1,27** | 1,31 |

**batterie**

| généré \ référence | `ballad` | `bluegrass` | `train_beat` | `two_step` | `contemporary` |
|---|---|---|---|---|---|
| `ballad` | 0,99 | **0,92** | 1,13 | 1,12 | 0,94 |
| `bluegrass` | 1,15 | **1,07** | 1,16 | 1,20 | 1,17 |
| `train_beat` | 1,31 | 1,31 | **1,17** | 1,32 | 1,51 |
| `two_step` | 1,17 | **1,06** | 1,25 | 1,31 | 1,31 |
| `contemporary` | **0,82** | 0,91 | 1,11 | 1,04 | 0,82 |
| `défaut (sans variante)` | **0,87** | 0,88 | 1,10 | 1,05 | 0,88 |

**mise en place, tempo, swing**

| généré \ référence | `ballad` | `bluegrass` | `train_beat` | `two_step` | `contemporary` |
|---|---|---|---|---|---|
| `ballad` | 0,53 | 0,97 | 1,22 | 1,43 | **0,46** |
| `bluegrass` | 0,90 | 0,98 | 0,82 | 0,98 | **0,43** |
| `train_beat` | 0,85 | 0,97 | 0,48 | 1,14 | **0,43** |
| `two_step` | 0,98 | 1,01 | 0,89 | 1,06 | **0,42** |
| `contemporary` | 0,80 | 0,96 | 0,75 | 1,06 | **0,43** |
| `défaut (sans variante)` | 0,79 | 0,94 | 0,87 | 1,08 | **0,33** |

**harmonie**

| généré \ référence | `ballad` | `bluegrass` | `train_beat` | `two_step` | `contemporary` |
|---|---|---|---|---|---|
| `ballad` | — | — | — | — | — |
| `bluegrass` | — | — | — | — | — |
| `train_beat` | — | — | — | — | — |
| `two_step` | — | — | — | — | — |
| `contemporary` | — | — | — | — | — |
| `défaut (sans variante)` | — | — | — | — | — |

**moyenne des couches mesurées**

| généré \ référence | `ballad` | `bluegrass` | `train_beat` | `two_step` | `contemporary` |
|---|---|---|---|---|---|
| `ballad` | **0,92** | 1,06 | 1,15 | 1,20 | 0,97 |
| `bluegrass` | 1,08 | 0,95 | 0,99 | 1,03 | **0,94** |
| `train_beat` | 1,00 | 1,10 | **0,92** | 1,07 | 0,93 |
| `two_step` | 1,09 | 1,07 | 1,06 | 1,11 | **1,01** |
| `contemporary` | 0,96 | 1,02 | 1,03 | 1,06 | **0,83** |
| `défaut (sans variante)` | 0,93 | 0,97 | 1,01 | 1,02 | **0,82** |

**Critère 021 : chaque sous-style généré est plus proche de sa référence que de celle du `son`** (distance à sa référence < distance à la référence du `son`)

| sous-style généré | basse | comping | batterie | mise en place, tempo, swing | harmonie | **moyenne** |
|---|---|---|---|---|---|---|

Cellule : propre référence / référence du son. ✓ = plus proche de sa référence.

### Sous-styles sans variante moteur (ignorés par la distance)

Références de la banque dont le `sub_style` n'est pas un choix du groupe de session du moteur : leurs mesures restent dans `references/styles/`, aucune distance n'est calculée. `afrocuban_guajira`, `afrocuban_guaracha`, `afrocuban_mozambique`, `afrocuban_rumba`, `afrocuban_timba`.


## `jazz_waltz` — profil `gmd_jazz_waltz`

Distance moyenne **1,64** (grille par défaut), 1,31 (grille utilisateur). Tempos générés 118–194 BPM, 13 graines sur 16 détectées ternaires. Percussion hors rôles GMD : 0 % des coups. Accords du moteur non analysés : 0.

### Distance par couche et par source

| couche | `lmd` | `mckenzie` | `pdmx` | `wjazzd` | couche | grille utilisateur |
|---|---|---|---|---|---|---|
| basse | 0,92 (18) | 1,33 (19) | — | 0,86 (9) | **1,04** | 0,99 |
| comping | 1,77 (24) | 1,69 (25) | 1,40 (24) | — | **1,62** | 1,45 |
| batterie | 2,55 (20) | 1,10 (26) | 2,03 (19) | — | **1,89** | 1,87 |
| mise en place, tempo, swing | 1,29 (4) | 0,84 (12) | — | 0,65 (3) | **0,93** | 0,92 |
| harmonie | — | — | — | 2,73 (13) | **2,73** | — |

Entre parenthèses : nombre de métriques comparées à cette source.

### Les plus grands écarts

1. **comping — tension diatonique présente** (écart : 5,71 × l'écart typique entre deux styles) : généré 0,46, cible 0,28 (mckenzie) ; valeur par source : lmd 0,15, mckenzie 0,28, pdmx 0,07.
   Réglé par : `harmonium/profiles/gmd_jazz_waltz/profile.toml` → `accompaniment.chords.voicing` ('rootless') ; `harmonium/profiles/gmd_jazz_waltz/profile.toml` → `accompaniment.chords.color` (table de 5 champs).
2. **harmonie — part de pièces en mode mineur** (écart : 4,87 × l'écart typique entre deux styles) : généré 0,00, cible 0,71 (wjazzd) ; valeur par source : wjazzd 0,71.
   Réglé par : `harmonium/profiles/gmd_jazz_waltz/profile.toml` → `harmony` (table de 3 champs).
3. **comping — tierce présente** (écart : 4,73 × l'écart typique entre deux styles) : généré 0,88, cible 0,90 (pdmx) ; valeur par source : lmd 0,41, mckenzie 0,32, pdmx 0,90.
   Réglé par : `harmonium/profiles/gmd_jazz_waltz/profile.toml` → `accompaniment.chords.voicing` ('rootless') ; `harmonium/profiles/gmd_jazz_waltz/profile.toml` → `accompaniment.chords.color` (table de 5 champs).
4. **comping — part d'anticipations (dernière croche)** (écart : 4,72 × l'écart typique entre deux styles) : généré 0,20, cible 0,13 (mckenzie) ; valeur par source : lmd 0,12, mckenzie 0,13, pdmx 0,05.
   Réglé par : `harmonium/profiles/gmd_jazz_waltz/profile.toml` → `accompaniment.chords.comping` (10 entrées) ; `harmonium/profiles/gmd_jazz_waltz/profile.toml` → `accompaniment.chords.patterns` (1 entrées) ; `harmonium/profiles/gmd_jazz_waltz/profile.toml` → `accompaniment.chords.phrases` (12 entrées) ; `harmonium/profiles/gmd_jazz_waltz/profile.toml` → `accompaniment.chords.default_pattern` (0).
5. **harmonie — fenêtres de 8 mesures sur ≤ 2 accords** (écart : 3,85 × l'écart typique entre deux styles) : généré 0,00, cible 0,68 (wjazzd) ; valeur par source : wjazzd 0,68.
   Réglé par : `harmonium/profiles/gmd_jazz_waltz/profile.toml` → `harmony` (table de 3 champs).

Grille utilisateur, plus grands écarts : comping — tension diatonique présente (5,29) ; comping — tierce présente (4,59) ; batterie — vélocité moyenne : hat_pedal (3,77) ; comping — part d'anticipations (dernière croche) (3,29) ; batterie — vélocité moyenne : ride (3,00).

### Métriques : généré et références (grille par défaut)

Cellules : valeur de la source ; `d x` = distance de la distribution ou du vecteur au généré ; « écart » = moyenne des écarts normalisés sur les sources.


**basse**

| métrique | généré | `lmd` | `mckenzie` | `wjazzd` | écart |
|---|---|---|---|---|---|
| notes par mesure (moyenne) (notes) | 1,96 | 1,83 | 3,03 | — | 0,49 |
| probabilité d'attaque par pas | vecteur | grille ≠ | d 0,18 | — | 1,27 |
| mesures couvertes par les motifs x/. de la banque | 0,63 | 0,89 | 0,53 | — | 1,06 |
| répétition du rythme (retards 1, 2, 4, 8) | vecteur | d 0,06 | d 0,54 | — | 1,45 |
| répétition rythme + contour (retards 1, 2, 4, 8) | vecteur | d 0,19 | d 0,26 | d 0,07 | 0,90 |
| degrés au premier temps | distribution | d 0,27 | d 0,36 | d 0,20 | 1,44 |
| degrés aux autres temps | distribution | d 0,16 | d 0,15 | d 0,27 | 0,85 |
| degrés hors temps | distribution | d 0,32 | d 0,13 | — | 1,19 |
| intervalle à la fondamentale | distribution | d 0,24 | d 0,29 | d 0,15 | 1,22 |
| approche de l'accord suivant | distribution | d 0,27 | d 0,31 | d 0,34 | 1,91 |
| arrivée sur un changement d'accord | distribution | d 0,33 | d 0,43 | d 0,21 | 1,37 |
| intervalles mélodiques | distribution | d 0,21 | d 0,32 | d 0,40 | 1,01 |
| registre, médiane (MIDI) | 40,0 | 41,0 | 41,0 | 40,0 | 0,18 |
| registre, étendue p5–p95 (demi-tons) | 11,0 | 20,0 | 23,0 | 20,0 | 2,21 |
| durée médiane (temps) | 1,00 | 1,27 | 0,88 | — | 0,92 |
| durée / temps jusqu'à l'attaque suivante, médiane | 1,00 | 0,97 | 0,97 | — | 0,30 |
| part de notes détachées (< 0,5) | 0,01 | 0,03 | 0,12 | — | 1,12 |
| vélocité moyenne (MIDI) | 76,6 | 96,2 | 66,6 | — | 1,54 |
| vélocité, écart type (MIDI) | 14,8 | 16,9 | 20,2 | — | 0,93 |

**comping**

| métrique | généré | `lmd` | `mckenzie` | `pdmx` | écart |
|---|---|---|---|---|---|
| attaques par mesure (moyenne) (attaques) | 1,82 | 4,03 | 5,25 | 2,32 | 0,60 |
| probabilité d'attaque par pas | vecteur | grille ≠ | d 0,39 | grille ≠ | 1,89 |
| mesures couvertes par les motifs x/. de la banque | 0,01 | 0,58 | 0,24 | 0,77 | 2,00 |
| part d'attaques hors temps | 0,24 | 0,44 | 0,58 | 0,18 | 2,11 |
| part d'anticipations (dernière croche) | 0,20 | 0,12 | 0,13 | 0,05 | 3,64 |
| répétition du rythme (retards 1, 2, 4, 8) | vecteur | d 0,22 | d 0,21 | d 0,37 | 1,33 |
| répétition rythme + classes de hauteur (retards 1, 2, 4, 8) | vecteur | d 0,06 | d 0,05 | d 0,10 | 0,76 |
| notes par attaque | distribution | d 0,69 | d 0,75 | d 0,48 | 2,76 |
| étendue d'un voicing, médiane (demi-tons) | 9,00 | 3,00 | 0,00 | 6,00 | 1,54 |
| attaques multi-notes dans les empilements les plus vus de la banque | 0,18 | 0,60 | 0,27 | 0,77 | 1,16 |
| tierce présente | 0,88 | 0,41 | 0,32 | 0,90 | 2,73 |
| septième présente | 0,62 | 0,29 | 0,28 | 0,42 | 2,92 |
| fondamentale présente | 0,29 | 0,45 | 0,36 | 1,00 | 2,17 |
| tierce et septième ensemble | 0,55 | 0,15 | 0,14 | 0,42 | 3,26 |
| tension diatonique présente | 0,46 | 0,15 | 0,28 | 0,07 | 3,83 |
| intervalles à la fondamentale présents | distribution | d 0,89 | d 0,97 | d 1,21 | 2,45 |
| registre moyen d'un voicing, médiane (MIDI) | 61,3 | 62,6 | 65,0 | 62,0 | 0,31 |
| note la plus grave, médiane (MIDI) | 57,0 | 58,0 | 59,0 | 59,0 | 0,30 |
| note la plus aiguë, médiane (MIDI) | 66,0 | 67,0 | 69,0 | 65,0 | 0,25 |
| durée médiane (temps) | 0,87 | 0,72 | 0,35 | 0,95 | 1,83 |
| durée / écart à l'attaque suivante, médiane | 0,50 | 1,00 | 0,80 | 0,95 | 2,88 |
| part d'attaques détachées (< 0,5) | 0,34 | 0,08 | 0,25 | 0,14 | 1,90 |
| vélocité moyenne (MIDI) | 55,9 | 85,8 | 50,5 | 74,3 | 2,19 |
| vélocité, écart type (MIDI) | 16,4 | 22,9 | 18,5 | 16,8 | 1,17 |
| notes fantômes (< 60 % de la médiane) | 0,00 | 0,00 | 0,10 | 0,00 | 1,40 |

**batterie**

| métrique | généré | `lmd` | `mckenzie` | `pdmx` | écart |
|---|---|---|---|---|---|
| coups par mesure : kick (coups) | 0,38 | 1,75 | 0,71 | 0,56 | 0,55 |
| coups par mesure : snare (coups) | 3,18 | 0,71 | 2,17 | 2,77 | 1,01 |
| coups par mesure : sidestick (coups) | 0,00 | 0,89 | 0,11 | 0,00 | 0,85 |
| coups par mesure : hat_closed (coups) | 0,00 | 1,28 | 0,00 | 0,21 | 0,26 |
| coups par mesure : hat_pedal (coups) | 1,57 | 0,45 | 1,01 | 0,00 | 2,53 |
| coups par mesure : hat_open (coups) | 0,00 | 0,04 | 0,18 | 0,00 | 0,29 |
| coups par mesure : ride (coups) | 1,14 | 2,30 | 2,75 | 1,22 | 1,07 |
| coups par mesure : ride_bell (coups) | 0,00 | 0,04 | 0,48 | 0,00 | 1,45 |
| coups par mesure : crash (coups) | 0,00 | 0,14 | 0,04 | 0,06 | 0,62 |
| coups par mesure : tom (coups) | 0,01 | 0,03 | 0,09 | 0,01 | 0,08 |
| probabilité par pas : kick | vecteur | grille ≠ | d 0,05 | grille ≠ | 0,38 |
| probabilité par pas : snare | vecteur | grille ≠ | d 0,27 | grille ≠ | 2,10 |
| probabilité par pas : hat_closed | vecteur | grille ≠ | d 0,00 | grille ≠ | 0,00 |
| probabilité par pas : hat_pedal | vecteur | grille ≠ | d 0,10 | grille ≠ | 1,62 |
| probabilité par pas : hat_open | vecteur | grille ≠ | d 0,02 | grille ≠ | 0,62 |
| probabilité par pas : ride | vecteur | grille ≠ | d 0,14 | grille ≠ | 2,53 |
| rôle qui porte la pulsation | distribution | d 0,29 | d 0,05 | d 0,23 | 0,51 |
| figure de la pulsation | distribution | d 0,53 | d 0,25 | d 0,59 | 1,47 |
| mesures couvertes par les motifs de grosse caisse de la banque | 0,68 | 0,86 | 0,80 | 0,65 | 1,01 |
| mesures couvertes par les motifs de caisse claire de la banque | 0,03 | 0,91 | 0,71 | 0,41 | 2,62 |
| mesures couvertes par les couples grosse caisse / caisse claire de la banque | 0,00 | 0,70 | 0,49 | 0,39 | 2,08 |
| répétition du couple grosse caisse / caisse claire (retards 1, 2, 4, 8) | vecteur | d 0,55 | d 0,17 | d 0,57 | 2,48 |
| vélocité moyenne : kick (MIDI) | 29,5 | 90,7 | 30,0 | 81,2 | 2,63 |
| vélocité moyenne : snare (MIDI) | 41,9 | 94,7 | 37,8 | 66,2 | 2,12 |
| vélocité moyenne : hat_closed (MIDI) | — | 73,0 | — | 80,0 | — |
| vélocité moyenne : hat_pedal (MIDI) | 77,6 | 115 | 50,5 | — | 3,58 |
| vélocité moyenne : hat_open (MIDI) | — | 82,4 | 49,4 | — | — |
| vélocité moyenne : ride (MIDI) | 48,8 | 86,4 | 59,0 | 67,8 | 2,66 |
| vélocité moyenne : crash (MIDI) | — | 96,6 | 48,7 | — | — |
| vélocité moyenne : tom (MIDI) | — | 85,5 | 33,5 | — | — |

**mise en place, tempo, swing**

| métrique | généré | `lmd` | `mckenzie` | `wjazzd` | écart |
|---|---|---|---|---|---|
| tempo, médiane (BPM) | 157 | 97,0 | 130 | 178 | 1,64 |
| graines dans la plage p10–p90 de la référence | 0,62 | 0,80 | 0,80 | 0,80 | 0,70 |
| position de la croche retardée, médiane | 0,69 | 0,67 | 0,67 | — | 0,30 |
| pièces en grille ternaire | 0,81 | 0,33 | 0,91 | 0,57 | 0,81 |
| basse : écart à la grille, écart type (ms) | 3,41 | — | 26,7 | — | 1,22 |
| basse : écart à la grille, médiane (ms) | 0,00 | — | 0,00 | — | 0,00 |
| comping : écart à la grille, écart type (ms) | 8,98 | — | 42,9 | — | 2,90 |
| comping : écart à la grille, médiane (ms) | 0,00 | — | 6,25 | — | 1,76 |
| batterie : écart à la grille, écart type (ms) | 19,5 | — | 28,9 | — | 0,84 |
| batterie : écart à la grille, médiane (ms) | 0,00 | — | 0,00 | — | 0,00 |
| kick : écart médian à la grille (ms) | 5,20 | — | -9,10 | — | 1,49 |
| snare : écart médian à la grille (ms) | 0,00 | — | 0,00 | — | 0,00 |
| basse − grosse caisse, médiane (ms) | — | — | 11,7 | — | — |
| basse − grosse caisse, écart type (ms) | — | — | 32,5 | — | — |
| comping − caisse claire, médiane (ms) | — | — | 6,87 | — | — |
| comping − caisse claire, écart type (ms) | — | — | 37,0 | — | — |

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

## `baiao` — profil `gmd_latin_brazilian_baiao`

Distance moyenne **1,50** (grille par défaut), 1,52 (grille utilisateur). Tempos générés 95–110 BPM, 0 graines sur 16 détectées ternaires. Percussion hors rôles GMD : 24 % des coups (hauteurs 80, 81, 68). Accords du moteur non analysés : 0.

### Distance par couche et par source

| couche | `gmd` | `groove2groove` | couche | grille utilisateur |
|---|---|---|---|---|
| basse | — | 1,71 (19) | **1,71** | 1,71 |
| comping | — | 1,89 (25) | **1,89** | 1,98 |
| batterie | 1,36 (28) | 1,90 (26) | **1,63** | 1,64 |
| mise en place, tempo, swing | 0,29 (9) | 1,23 (10) | **0,76** | 0,76 |
| harmonie | — | — | **—** | — |

Entre parenthèses : nombre de métriques comparées à cette source.

### Les plus grands écarts

1. **comping — notes fantômes (< 60 % de la médiane)** (écart : 5,73 × l'écart typique entre deux styles) : généré 0,12, cible 0,03 (groove2groove) ; valeur par source : groove2groove 0,03.
   Réglé par : `harmonium/profiles/gmd_latin_brazilian_baiao/profile.toml` → `accompaniment.chords.comping` (9 entrées).
2. **comping — part d'anticipations (dernière croche)** (écart : 5,54 × l'écart typique entre deux styles) : généré 0,17, cible 0,05 (groove2groove) ; valeur par source : groove2groove 0,05.
   Réglé par : `harmonium/profiles/gmd_latin_brazilian_baiao/profile.toml` → `accompaniment.chords.comping` (9 entrées) ; `harmonium/profiles/gmd_latin_brazilian_baiao/profile.toml` → `accompaniment.chords.patterns` (1 entrées) ; `harmonium/profiles/gmd_latin_brazilian_baiao/profile.toml` → `accompaniment.chords.phrases` (9 entrées) ; `harmonium/profiles/gmd_latin_brazilian_baiao/profile.toml` → `accompaniment.chords.default_pattern` (0).
3. **comping — tierce présente** (écart : 5,40 × l'écart typique entre deux styles) : généré 0,96, cible 0,56 (groove2groove) ; valeur par source : groove2groove 0,56.
   Réglé par : `harmonium/profiles/gmd_latin_brazilian_baiao/profile.toml` → `accompaniment.chords.voicing` ('drop2').
4. **comping — probabilité d'attaque par pas** (écart : 4,58 × l'écart typique entre deux styles) : écart moyen 0,94 vs groove2groove ; plus grands écarts : pas 9 : généré 0,00 pour cible 1,84; pas 1 : généré 0,00 pour cible 1,83; pas 5 : généré 0,00 pour cible 1,83.
   Réglé par : `harmonium/profiles/gmd_latin_brazilian_baiao/profile.toml` → `accompaniment.chords.comping` (9 entrées) ; `harmonium/profiles/gmd_latin_brazilian_baiao/profile.toml` → `accompaniment.chords.patterns` (1 entrées) ; `harmonium/profiles/gmd_latin_brazilian_baiao/profile.toml` → `accompaniment.chords.phrases` (9 entrées) ; `harmonium/profiles/gmd_latin_brazilian_baiao/profile.toml` → `accompaniment.chords.default_pattern` (0).
5. **batterie — coups par mesure : hat_pedal** (écart : 4,18 × l'écart typique entre deux styles) : généré 1,68 coups, cible 0,00 coups (groove2groove) ; valeur par source : gmd 3,58, groove2groove 0,00.
   Réglé par : `harmonium/profiles/gmd_latin_brazilian_baiao/percussion.toml` → `patterns` (9 entrées) ; `harmonium/profiles/gmd_latin_brazilian_baiao/percussion.toml` → `phrases` (18 entrées) ; `harmonium/profiles/gmd_latin_brazilian_baiao/percussion.toml` → `voices` (12 entrées (kick, hat, pedal, ride, sidestick, snare…)) ; `harmonium/profiles/gmd_latin_brazilian_baiao/dynamics.toml` → `percussion_intensity` ([[0.0, -1.0], [0.5, 0.0], [1.0, 1.0]]) ; `harmonium/profiles/gmd_latin_brazilian_baiao/dynamics.toml` → `density_percussion` ([[0.0, -1.0], [0.5, 0.0], [1.0, 1.0]]) ; `harmonium/profiles/gmd_latin_brazilian_baiao/session.toml` → `variants[group=kit]` (4 entrées (standard, salle, jazz, balais)).

Grille utilisateur, plus grands écarts : comping — tierce et septième ensemble (4,84) ; comping — tierce présente (4,71) ; comping — part d'anticipations (dernière croche) (4,61) ; comping — probabilité d'attaque par pas (4,60) ; batterie — coups par mesure : hat_pedal (4,18).

### Métriques : généré et références (grille par défaut)

Cellules : valeur de la source ; `d x` = distance de la distribution ou du vecteur au généré ; « écart » = moyenne des écarts normalisés sur les sources.


**basse**

| métrique | généré | `groove2groove` | écart |
|---|---|---|---|
| notes par mesure (moyenne) (notes) | 5,06 | 7,53 | 2,04 |
| probabilité d'attaque par pas | vecteur | d 0,22 | 1,54 |
| mesures couvertes par les motifs x/. de la banque | 0,02 | 0,96 | 3,76 |
| répétition du rythme (retards 1, 2, 4, 8) | vecteur | d 0,51 | 2,45 |
| répétition rythme + contour (retards 1, 2, 4, 8) | vecteur | d 0,10 | 0,54 |
| degrés au premier temps | distribution | d 0,26 | 1,33 |
| degrés aux autres temps | distribution | d 0,28 | 1,20 |
| degrés hors temps | distribution | d 0,31 | 1,63 |
| intervalle à la fondamentale | distribution | d 0,22 | 1,18 |
| approche de l'accord suivant | distribution | d 0,49 | 3,07 |
| arrivée sur un changement d'accord | distribution | d 0,27 | 1,15 |
| intervalles mélodiques | distribution | d 0,46 | 1,50 |
| registre, médiane (MIDI) | 41,0 | 40,0 | 0,27 |
| registre, étendue p5–p95 (demi-tons) | 16,0 | 21,0 | 1,10 |
| durée médiane (temps) | 0,50 | 0,30 | 0,94 |
| durée / temps jusqu'à l'attaque suivante, médiane | 0,97 | 0,60 | 3,64 |
| part de notes détachées (< 0,5) | 0,15 | 0,17 | 0,33 |
| vélocité moyenne (MIDI) | 83,2 | 59,1 | 2,50 |
| vélocité, écart type (MIDI) | 15,0 | 5,58 | 2,31 |

**comping**

| métrique | généré | `groove2groove` | écart |
|---|---|---|---|
| attaques par mesure (moyenne) (attaques) | 3,84 | 18,9 | 4,00 |
| probabilité d'attaque par pas | vecteur | d 0,94 | 4,00 |
| mesures couvertes par les motifs x/. de la banque | 0,30 | 0,95 | 2,59 |
| part d'attaques hors temps | 0,53 | 0,79 | 2,72 |
| part d'anticipations (dernière croche) | 0,17 | 0,05 | 4,00 |
| répétition du rythme (retards 1, 2, 4, 8) | vecteur | d 0,48 | 2,41 |
| répétition rythme + classes de hauteur (retards 1, 2, 4, 8) | vecteur | d 0,12 | 1,32 |
| notes par attaque | distribution | d 0,47 | 2,01 |
| étendue d'un voicing, médiane (demi-tons) | 6,00 | 3,00 | 0,77 |
| attaques multi-notes dans les empilements les plus vus de la banque | 0,51 | 0,69 | 0,71 |
| tierce présente | 0,96 | 0,56 | 4,00 |
| septième présente | 0,54 | 0,45 | 0,89 |
| fondamentale présente | 0,26 | 0,45 | 2,22 |
| tierce et septième ensemble | 0,54 | 0,29 | 3,38 |
| tension diatonique présente | 0,04 | 0,06 | 0,43 |
| intervalles à la fondamentale présents | distribution | d 0,79 | 1,89 |
| registre moyen d'un voicing, médiane (MIDI) | 55,0 | 58,5 | 0,58 |
| note la plus grave, médiane (MIDI) | 51,0 | 56,0 | 0,90 |
| note la plus aiguë, médiane (MIDI) | 58,0 | 63,0 | 0,76 |
| durée médiane (temps) | 0,50 | 0,24 | 1,91 |
| durée / écart à l'attaque suivante, médiane | 0,75 | 1,10 | 2,42 |
| part d'attaques détachées (< 0,5) | 0,19 | 0,20 | 0,07 |
| vélocité moyenne (MIDI) | 68,8 | 56,1 | 1,55 |
| vélocité, écart type (MIDI) | 15,2 | 14,3 | 0,34 |
| notes fantômes (< 60 % de la médiane) | 0,12 | 0,03 | 4,00 |

**batterie**

| métrique | généré | `gmd` | `groove2groove` | écart |
|---|---|---|---|---|
| coups par mesure : kick (coups) | 4,34 | 5,44 | 5,53 | 1,01 |
| coups par mesure : snare (coups) | 4,22 | 10,1 | 2,46 | 2,68 |
| coups par mesure : sidestick (coups) | 0,91 | 1,39 | 0,00 | 1,78 |
| coups par mesure : hat_closed (coups) | 4,27 | 1,43 | 7,56 | 1,59 |
| coups par mesure : hat_pedal (coups) | 1,68 | 3,58 | 0,00 | 3,96 |
| coups par mesure : hat_open (coups) | 0,00 | 0,13 | 0,00 | 0,26 |
| coups par mesure : ride (coups) | 3,53 | 4,51 | 0,00 | 2,55 |
| coups par mesure : ride_bell (coups) | 0,00 | 0,48 | 0,00 | 2,00 |
| coups par mesure : crash (coups) | 0,00 | 0,05 | 0,00 | 0,19 |
| coups par mesure : tom (coups) | 0,81 | 0,77 | 2,00 | 1,46 |
| probabilité par pas : kick | vecteur | d 0,07 | d 0,10 | 0,65 |
| probabilité par pas : snare | vecteur | d 0,36 | d 0,31 | 2,61 |
| probabilité par pas : hat_closed | vecteur | d 0,18 | d 0,38 | 1,57 |
| probabilité par pas : hat_pedal | vecteur | d 0,12 | d 0,11 | 1,76 |
| probabilité par pas : hat_open | vecteur | d 0,01 | d 0,00 | 0,15 |
| probabilité par pas : ride | vecteur | d 0,06 | d 0,22 | 2,56 |
| rôle qui porte la pulsation | distribution | d 0,32 | d 0,45 | 1,03 |
| figure de la pulsation | distribution | d 0,33 | d 1,00 | 2,14 |
| mesures couvertes par les motifs de grosse caisse de la banque | 0,98 | 0,77 | 1,00 | 2,01 |
| mesures couvertes par les motifs de caisse claire de la banque | 0,41 | 0,34 | 0,99 | 1,28 |
| mesures couvertes par les couples grosse caisse / caisse claire de la banque | 0,01 | 0,12 | 0,99 | 2,22 |
| répétition du couple grosse caisse / caisse claire (retards 1, 2, 4, 8) | vecteur | d 0,22 | d 0,38 | 1,72 |
| vélocité moyenne : kick (MIDI) | 62,0 | 37,4 | 56,2 | 1,13 |
| vélocité moyenne : snare (MIDI) | 56,6 | 43,3 | 67,8 | 1,02 |
| vélocité moyenne : hat_closed (MIDI) | 72,4 | 51,0 | 68,8 | 1,68 |
| vélocité moyenne : hat_pedal (MIDI) | 83,4 | 66,3 | — | 2,00 |
| vélocité moyenne : ride (MIDI) | 68,8 | 65,4 | — | 0,46 |
| vélocité moyenne : tom (MIDI) | 86,4 | 86,2 | 43,4 | 2,01 |

**mise en place, tempo, swing**

| métrique | généré | `gmd` | `groove2groove` | écart |
|---|---|---|---|---|
| tempo, médiane (BPM) | 103 | 95,0 | 95,0 | 0,36 |
| graines dans la plage p10–p90 de la référence | 0,75 | 0,80 | 0,80 | 1,70 |
| position de la croche retardée, médiane | 0,47 | 0,48 | 0,50 | 0,30 |
| pièces en grille ternaire | 0,00 | 0,00 | 0,00 | 0,00 |
| comping : écart à la grille, écart type (ms) | 2,43 | — | 22,5 | 1,72 |
| comping : écart à la grille, médiane (ms) | -14,8 | — | -5,26 | 2,67 |
| batterie : écart à la grille, écart type (ms) | 5,06 | 26,4 | — | 1,91 |
| batterie : écart à la grille, médiane (ms) | -16,1 | -15,9 | — | 0,02 |
| kick : écart médian à la grille (ms) | -17,2 | -11,8 | — | 0,56 |
| snare : écart médian à la grille (ms) | -16,8 | -15,8 | — | 0,10 |
| hat_closed : écart médian à la grille (ms) | -14,4 | -14,5 | — | 0,02 |
| basse − grosse caisse, médiane (ms) | 0,00 | — | 0,00 | 0,00 |
| basse − grosse caisse, écart type (ms) | 1,69 | — | 6,37 | 0,44 |
| comping − caisse claire, médiane (ms) | 2,34 | — | -5,26 | 1,66 |
| comping − caisse claire, écart type (ms) | 2,01 | — | 10,9 | 0,84 |

## `samba` — profil `gmd_latin_brazilian_samba`

Distance moyenne **1,48** (grille par défaut), 1,35 (grille utilisateur). Tempos générés 89–116 BPM, 0 graines sur 16 détectées ternaires. Percussion hors rôles GMD : 62 % des coups (hauteurs 82, 76, 67, 68, 54). Accords du moteur non analysés : 0.

### Distance par couche et par source

| couche | `gmd` | `groove2groove` | `lmd` | `pdmx` | `rwc` | couche | grille utilisateur |
|---|---|---|---|---|---|---|---|
| basse | — | 0,90 (19) | — | — | 1,54 (19) | **1,22** | 1,30 |
| comping | — | 0,72 (25) | 1,93 (18) | — | 2,38 (25) | **1,68** | 1,53 |
| batterie | 1,54 (24) | 1,04 (24) | — | 1,72 (17) | 1,06 (24) | **1,34** | 1,40 |
| mise en place, tempo, swing | 0,74 (8) | 1,79 (6) | 0,67 (4) | — | 1,51 (8) | **1,18** | 1,18 |
| harmonie | — | — | — | — | 2,01 (13) | **2,01** | — |

Entre parenthèses : nombre de métriques comparées à cette source.

### Les plus grands écarts

1. **harmonie — répétition de l'accord à 16 mesures** (écart : 8,30 × l'écart typique entre deux styles) : généré 1,00, cible 0,32 (rwc) ; valeur par source : rwc 0,32.
   Réglé par : `harmonium/profiles/gmd_latin_brazilian_samba/profile.toml` → `harmony` (table de 3 champs) ; `harmonium/profiles/gmd_latin_brazilian_samba/profile.toml` → `harmony.parts.Grille` (table de 2 champs).
2. **harmonie — répétition de l'accord à 8 mesures** (écart : 4,44 × l'écart typique entre deux styles) : généré 0,84, cible 0,43 (rwc) ; valeur par source : rwc 0,43.
   Réglé par : `harmonium/profiles/gmd_latin_brazilian_samba/profile.toml` → `harmony` (table de 3 champs) ; `harmonium/profiles/gmd_latin_brazilian_samba/profile.toml` → `harmony.parts.Grille` (table de 2 champs).
3. **comping — tierce et septième ensemble** (écart : 4,36 × l'écart typique entre deux styles) : généré 0,51, cible 0,33 (groove2groove) ; valeur par source : groove2groove 0,33, rwc 0,06.
   Réglé par : `harmonium/profiles/gmd_latin_brazilian_samba/profile.toml` → `accompaniment.chords.voicing` ('guide_tones') ; `harmonium/profiles/gmd_latin_brazilian_samba/profile.toml` → `accompaniment.chords.spread.up_note_count` (2) ; `harmonium/profiles/gmd_latin_brazilian_samba/profile.toml` → `accompaniment.chords.spread.max_spread_ratio` (0.4).
4. **batterie — coups par mesure : tom** (écart : 4,32 × l'écart typique entre deux styles) : généré 1,85 coups, cible 2,10 coups (gmd) ; valeur par source : gmd 2,10, groove2groove 0,95, pdmx 6,78, rwc 0,63.
   Réglé par : `harmonium/profiles/gmd_latin_brazilian_samba/percussion.toml` → `patterns` (18 entrées) ; `harmonium/profiles/gmd_latin_brazilian_samba/percussion.toml` → `phrases` (90 entrées) ; `harmonium/profiles/gmd_latin_brazilian_samba/percussion.toml` → `voices` (12 entrées (kick, surdo, caixa, bois, pedale, tom_aigu…)) ; `harmonium/profiles/gmd_latin_brazilian_samba/dynamics.toml` → `percussion_intensity` ([[0.0, -1.0], [0.5, 0.0], [1.0, 1.0]]) ; `harmonium/profiles/gmd_latin_brazilian_samba/dynamics.toml` → `density_percussion` ([[0.0, -1.0], [0.5, 0.0], [1.0, 1.0]]) ; `harmonium/profiles/gmd_latin_brazilian_samba/session.toml` → `variants[group=kit]` (4 entrées (standard, room, jazz, balais)).
5. **harmonie — durée des accords (mesures par accord)** (écart : 4,28 × l'écart typique entre deux styles) : écart moyen 0,60 vs rwc ; plus grands écarts : classe demi_mesure : généré 0,15 pour cible 0,75; classe 1 : généré 0,68 pour cible 0,17; classe 2 : généré 0,13 pour cible 0,07.
   Réglé par : `harmonium/profiles/gmd_latin_brazilian_samba/profile.toml` → `harmony` (table de 3 champs) ; `harmonium/profiles/gmd_latin_brazilian_samba/profile.toml` → `harmony.parts.Grille` (table de 2 champs).

Grille utilisateur, plus grands écarts : batterie — coups par mesure : tom (4,32) ; comping — étendue d'un voicing, médiane (3,85) ; comping — tierce et septième ensemble (3,32) ; basse — approche de l'accord suivant (2,81) ; basse — vélocité, écart type (2,68).

### Métriques : généré et références (grille par défaut)

Cellules : valeur de la source ; `d x` = distance de la distribution ou du vecteur au généré ; « écart » = moyenne des écarts normalisés sur les sources.


**basse**

| métrique | généré | `groove2groove` | `rwc` | écart |
|---|---|---|---|---|
| notes par mesure (moyenne) (notes) | 4,52 | 4,00 | 4,34 | 0,28 |
| probabilité d'attaque par pas | vecteur | d 0,14 | d 0,12 | 0,93 |
| mesures couvertes par les motifs x/. de la banque | 0,42 | 0,63 | 0,55 | 0,91 |
| répétition du rythme (retards 1, 2, 4, 8) | vecteur | d 0,10 | d 0,56 | 1,58 |
| répétition rythme + contour (retards 1, 2, 4, 8) | vecteur | d 0,04 | d 0,37 | 1,09 |
| degrés au premier temps | distribution | d 0,35 | d 0,44 | 2,05 |
| degrés aux autres temps | distribution | d 0,28 | d 0,37 | 1,42 |
| degrés hors temps | distribution | d 0,29 | d 0,34 | 1,66 |
| intervalle à la fondamentale | distribution | d 0,24 | d 0,32 | 1,49 |
| approche de l'accord suivant | distribution | d 0,40 | d 0,42 | 2,56 |
| arrivée sur un changement d'accord | distribution | d 0,42 | d 0,42 | 1,80 |
| intervalles mélodiques | distribution | d 0,30 | d 0,26 | 0,90 |
| registre, médiane (MIDI) | 38,0 | 37,0 | 37,0 | 0,27 |
| registre, étendue p5–p95 (demi-tons) | 12,0 | 16,0 | 14,0 | 0,66 |
| durée médiane (temps) | 0,75 | 0,68 | 0,74 | 0,19 |
| durée / temps jusqu'à l'attaque suivante, médiane | 0,99 | 0,86 | 0,98 | 0,69 |
| part de notes détachées (< 0,5) | 0,03 | 0,10 | 0,23 | 2,26 |
| vélocité moyenne (MIDI) | 86,3 | 80,4 | 108 | 1,42 |
| vélocité, écart type (MIDI) | 18,5 | 11,1 | 3,62 | 2,72 |

**comping**

| métrique | généré | `groove2groove` | `lmd` | `rwc` | écart |
|---|---|---|---|---|---|
| attaques par mesure (moyenne) (attaques) | 5,37 | 7,86 | 9,37 | 15,6 | 1,64 |
| probabilité d'attaque par pas | vecteur | d 0,23 | grille ≠ | d 0,64 | 2,11 |
| mesures couvertes par les motifs x/. de la banque | 0,31 | 0,37 | 0,85 | 0,79 | 2,22 |
| part d'attaques hors temps | 0,57 | 0,71 | 0,75 | 0,75 | 1,73 |
| part d'anticipations (dernière croche) | 0,16 | 0,13 | 0,21 | 0,13 | 1,76 |
| répétition du rythme (retards 1, 2, 4, 8) | vecteur | d 0,03 | d 0,63 | d 0,64 | 2,18 |
| répétition rythme + classes de hauteur (retards 1, 2, 4, 8) | vecteur | d 0,03 | d 0,03 | d 0,04 | 0,37 |
| notes par attaque | distribution | d 0,58 | d 0,87 | d 0,48 | 2,78 |
| étendue d'un voicing, médiane (demi-tons) | 7,00 | 6,00 | 38,0 | 20,0 | 2,53 |
| attaques multi-notes dans les empilements les plus vus de la banque | 0,51 | 0,47 | 0,07 | 0,77 | 0,95 |
| tierce présente | 0,69 | 0,53 | — | 0,36 | 3,07 |
| septième présente | 0,65 | 0,45 | — | 0,24 | 3,01 |
| fondamentale présente | 0,39 | 0,47 | — | 0,20 | 1,60 |
| tierce et septième ensemble | 0,51 | 0,33 | — | 0,06 | 3,27 |
| tension diatonique présente | 0,20 | 0,10 | — | 0,38 | 2,78 |
| intervalles à la fondamentale présents | distribution | d 0,35 | — | d 0,74 | 1,30 |
| registre moyen d'un voicing, médiane (MIDI) | 62,2 | 60,3 | 57,1 | 72,0 | 0,93 |
| note la plus grave, médiane (MIDI) | 57,0 | 56,0 | 36,0 | 61,0 | 1,56 |
| note la plus aiguë, médiane (MIDI) | 67,0 | 64,0 | 74,0 | 82,0 | 1,26 |
| durée médiane (temps) | 0,50 | 0,42 | 0,25 | 0,02 | 1,98 |
| durée / écart à l'attaque suivante, médiane | 0,99 | 1,00 | 1,00 | 0,27 | 1,38 |
| part d'attaques détachées (< 0,5) | 0,13 | 0,15 | 0,15 | 0,66 | 1,48 |
| vélocité moyenne (MIDI) | 67,5 | 55,2 | 76,4 | 71,6 | 1,03 |
| vélocité, écart type (MIDI) | 16,7 | 13,7 | 24,2 | 21,9 | 2,05 |
| notes fantômes (< 60 % de la médiane) | 0,04 | 0,04 | 0,10 | 0,08 | 1,86 |

**batterie**

| métrique | généré | `gmd` | `groove2groove` | `pdmx` | `rwc` | écart |
|---|---|---|---|---|---|---|
| coups par mesure : kick (coups) | 4,81 | 7,37 | 3,32 | 2,21 | 6,27 | 1,79 |
| coups par mesure : snare (coups) | 2,57 | 12,4 | 1,59 | 5,91 | 3,57 | 2,03 |
| coups par mesure : sidestick (coups) | 0,00 | 1,77 | 0,52 | 0,00 | 0,26 | 1,50 |
| coups par mesure : hat_closed (coups) | 0,00 | 0,35 | 3,11 | 0,00 | 6,44 | 1,29 |
| coups par mesure : hat_pedal (coups) | 2,00 | 3,80 | 1,56 | 0,00 | 1,46 | 2,57 |
| coups par mesure : hat_open (coups) | 0,00 | 0,19 | 0,26 | 0,00 | 0,21 | 0,65 |
| coups par mesure : ride (coups) | 0,00 | 2,11 | 0,84 | 1,54 | 0,77 | 1,49 |
| coups par mesure : ride_bell (coups) | 0,00 | 0,27 | 0,23 | 0,01 | 0,00 | 1,08 |
| coups par mesure : crash (coups) | 0,00 | 0,08 | 0,01 | 0,00 | 0,16 | 0,49 |
| coups par mesure : tom (coups) | 1,85 | 2,10 | 0,95 | 6,78 | 0,63 | 2,40 |
| probabilité par pas : kick | vecteur | d 0,16 | d 0,18 | grille ≠ | d 0,09 | 1,13 |
| probabilité par pas : snare | vecteur | d 0,61 | d 0,10 | grille ≠ | d 0,13 | 1,95 |
| probabilité par pas : hat_closed | vecteur | d 0,02 | d 0,19 | grille ≠ | d 0,40 | 1,15 |
| probabilité par pas : hat_pedal | vecteur | d 0,11 | d 0,14 | grille ≠ | d 0,03 | 1,50 |
| probabilité par pas : hat_open | vecteur | d 0,01 | d 0,02 | grille ≠ | d 0,01 | 0,50 |
| probabilité par pas : ride | vecteur | d 0,13 | d 0,05 | grille ≠ | d 0,05 | 1,40 |
| rôle qui porte la pulsation | distribution | grille ≠ | grille ≠ | grille ≠ | grille ≠ | — |
| figure de la pulsation | distribution | grille ≠ | grille ≠ | grille ≠ | grille ≠ | — |
| mesures couvertes par les motifs de grosse caisse de la banque | 0,38 | 0,84 | 0,92 | 0,04 | 0,65 | 1,22 |
| mesures couvertes par les motifs de caisse claire de la banque | 0,75 | 0,48 | 0,82 | 0,12 | 0,52 | 1,15 |
| mesures couvertes par les couples grosse caisse / caisse claire de la banque | 0,02 | 0,39 | 0,65 | 0,01 | 0,02 | 0,71 |
| répétition du couple grosse caisse / caisse claire (retards 1, 2, 4, 8) | vecteur | d 0,19 | d 0,22 | d 0,54 | d 0,08 | 1,48 |
| vélocité moyenne : kick (MIDI) | 58,7 | 30,5 | 72,7 | 80,0 | 74,9 | 1,48 |
| vélocité moyenne : snare (MIDI) | 66,9 | 50,2 | 69,5 | 67,0 | 57,0 | 0,61 |
| vélocité moyenne : hat_closed (MIDI) | — | 48,2 | 63,5 | — | 77,9 | — |
| vélocité moyenne : hat_pedal (MIDI) | 59,7 | 64,3 | 62,6 | — | 94,2 | 1,63 |
| vélocité moyenne : hat_open (MIDI) | — | 49,9 | 69,9 | — | 99,5 | — |
| vélocité moyenne : ride (MIDI) | — | 69,4 | 76,1 | 80,0 | 79,0 | — |
| vélocité moyenne : crash (MIDI) | — | 84,0 | 83,5 | — | 89,7 | — |
| vélocité moyenne : tom (MIDI) | 72,3 | 86,1 | 65,3 | 87,5 | 77,6 | 1,08 |

**mise en place, tempo, swing**

| métrique | généré | `gmd` | `groove2groove` | `lmd` | `rwc` | écart |
|---|---|---|---|---|---|---|
| tempo, médiane (BPM) | 92,0 | 93,0 | 210 | 93,0 | 120 | 1,34 |
| graines dans la plage p10–p90 de la référence | 0,88 | 0,80 | 0,80 | 0,80 | 0,80 | 1,60 |
| position de la croche retardée, médiane | 0,49 | 0,49 | 0,50 | 0,62 | 0,71 | 1,35 |
| pièces en grille ternaire | 0,00 | 0,00 | 0,00 | 0,00 | 0,00 | 0,00 |
| comping : écart à la grille, écart type (ms) | 1,96 | — | 16,0 | — | — | 1,20 |
| comping : écart à la grille, médiane (ms) | -5,39 | — | 2,38 | — | — | 2,18 |
| batterie : écart à la grille, écart type (ms) | 2,60 | 31,5 | — | — | — | 2,59 |
| batterie : écart à la grille, médiane (ms) | -4,17 | -21,1 | — | — | — | 2,17 |
| kick : écart médian à la grille (ms) | -1,40 | -16,9 | — | — | — | 1,62 |
| snare : écart médian à la grille (ms) | -7,30 | -25,0 | — | — | — | 1,77 |
| hat_closed : écart médian à la grille (ms) | — | -22,6 | — | — | — | — |
| basse − grosse caisse, médiane (ms) | 0,00 | — | — | — | 0,00 | 0,00 |
| basse − grosse caisse, écart type (ms) | 1,81 | — | — | — | 5,05 | 0,30 |
| comping − caisse claire, médiane (ms) | 1,37 | — | — | — | -8,93 | 2,26 |
| comping − caisse claire, écart type (ms) | 2,02 | — | — | — | 23,1 | 2,00 |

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

Distance moyenne **1,46** (grille par défaut), 1,24 (grille utilisateur). Tempos générés 80–126 BPM, 0 graines sur 16 détectées ternaires. Percussion hors rôles GMD : 0 % des coups. Accords du moteur non analysés : 0.

### Distance par couche et par source

| couche | `gmd` | `groove2groove` | `guitarset` | `lmd` | `pdmx` | `rwc` | couche | grille utilisateur |
|---|---|---|---|---|---|---|---|---|
| basse | — | 1,02 (19) | — | 2,01 (19) | 1,13 (19) | 1,65 (18) | **1,45** | 1,49 |
| comping | — | 1,10 (25) | 1,01 (22) | 1,46 (25) | 1,29 (25) | 1,50 (24) | **1,27** | 1,23 |
| batterie | 0,74 (29) | 1,16 (29) | — | 1,75 (29) | 1,58 (28) | 1,68 (27) | **1,38** | 1,46 |
| mise en place, tempo, swing | 0,30 (9) | 1,26 (6) | 1,34 (6) | 0,42 (4) | 0,30 (4) | 1,05 (4) | **0,78** | 0,78 |
| harmonie | — | — | — | 2,38 (13) | 2,75 (13) | 2,11 (13) | **2,42** | — |

Entre parenthèses : nombre de métriques comparées à cette source.

### Les plus grands écarts

1. **harmonie — durée des accords (mesures par accord)** (écart : 5,76 × l'écart typique entre deux styles) : écart moyen 0,80 vs lmd ; plus grands écarts : classe demi_mesure : généré 0,08 pour cible 0,82; classe 2 : généré 0,59 pour cible 0,08; classe 4 : généré 0,26 pour cible 0,01.
   Réglé par : `harmonium/profiles/gmd_funk/profile.toml` → `harmony` (table de 4 champs) ; `harmonium/profiles/gmd_funk/profile.toml` → `harmony.parts.Grille` (table de 2 champs).
2. **harmonie — changements d'accord par mesure (médiane)** (écart : 3,72 × l'écart typique entre deux styles) : généré 0,31 changements, cible 1,45 changements (lmd) ; valeur par source : lmd 1,45, pdmx 1,51, rwc 1,58.
   Réglé par : `harmonium/profiles/gmd_funk/profile.toml` → `harmony` (table de 4 champs) ; `harmonium/profiles/gmd_funk/profile.toml` → `harmony.parts.Grille` (table de 2 champs).
3. **comping — septième présente** (écart : 3,38 × l'écart typique entre deux styles) : généré 0,71, cible 0,56 (rwc) ; valeur par source : groove2groove 0,46, guitarset 0,05, lmd 0,27, pdmx 0,49, rwc 0,56.
   Réglé par : `harmonium/profiles/gmd_funk/profile.toml` → `accompaniment.chords.voicing` ('guide_tones') ; `harmonium/profiles/gmd_funk/profile.toml` → `accompaniment.chords.color` (table de 5 champs) ; `harmonium/profiles/gmd_funk/profile.toml` → `accompaniment.chords.spread.up_note_count` (2) ; `harmonium/profiles/gmd_funk/profile.toml` → `accompaniment.chords.spread.max_spread_ratio` (0.4).
4. **harmonie — répétition de l'accord à 8 mesures** (écart : 3,03 × l'écart typique entre deux styles) : généré 0,70, cible 0,47 (rwc) ; valeur par source : lmd 0,44, pdmx 0,34, rwc 0,47.
   Réglé par : `harmonium/profiles/gmd_funk/profile.toml` → `harmony` (table de 4 champs) ; `harmonium/profiles/gmd_funk/profile.toml` → `harmony.parts.Grille` (table de 2 champs).
5. **harmonie — part d'accords de dominante** (écart : 2,99 × l'écart typique entre deux styles) : généré 0,66, cible 0,30 (rwc) ; valeur par source : lmd 0,17, pdmx 0,18, rwc 0,30.
   Réglé par : `harmonium/profiles/gmd_funk/profile.toml` → `harmony` (table de 4 champs) ; `harmonium/profiles/gmd_funk/profile.toml` → `harmony.parts.Grille` (table de 2 champs).

Grille utilisateur, plus grands écarts : comping — notes fantômes (< 60 % de la médiane) (3,46) ; batterie — coups par mesure : snare (3,28) ; mise en place, tempo, swing — comping : écart à la grille, médiane (2,98) ; basse — part de notes détachées (< 0,5) (2,92) ; mise en place, tempo, swing — comping : écart à la grille, écart type (2,79).

### Métriques : généré et références (grille par défaut)

Cellules : valeur de la source ; `d x` = distance de la distribution ou du vecteur au généré ; « écart » = moyenne des écarts normalisés sur les sources.


**basse**

| métrique | généré | `groove2groove` | `lmd` | `pdmx` | `rwc` | écart |
|---|---|---|---|---|---|---|
| notes par mesure (moyenne) (notes) | 5,74 | 5,37 | 7,38 | 5,91 | 7,70 | 0,86 |
| probabilité d'attaque par pas | vecteur | d 0,19 | d 0,20 | d 0,22 | d 0,25 | 1,54 |
| mesures couvertes par les motifs x/. de la banque | 0,19 | 0,22 | 0,44 | 0,16 | — | 0,60 |
| répétition du rythme (retards 1, 2, 4, 8) | vecteur | d 0,08 | d 0,39 | d 0,24 | d 0,41 | 1,34 |
| répétition rythme + contour (retards 1, 2, 4, 8) | vecteur | d 0,03 | d 0,24 | d 0,19 | d 0,44 | 1,18 |
| degrés au premier temps | distribution | d 0,33 | d 0,57 | d 0,62 | d 0,31 | 2,37 |
| degrés aux autres temps | distribution | d 0,34 | d 0,44 | d 0,65 | d 0,57 | 2,19 |
| degrés hors temps | distribution | d 0,34 | d 0,48 | d 0,60 | d 0,45 | 2,47 |
| intervalle à la fondamentale | distribution | d 0,33 | d 0,48 | d 0,62 | d 0,45 | 2,53 |
| approche de l'accord suivant | distribution | d 0,29 | d 0,28 | d 0,30 | d 0,56 | 2,22 |
| arrivée sur un changement d'accord | distribution | d 0,37 | d 0,61 | d 0,62 | d 0,74 | 2,48 |
| intervalles mélodiques | distribution | d 0,39 | d 0,53 | d 0,71 | d 0,57 | 1,78 |
| registre, médiane (MIDI) | 38,0 | 36,0 | 41,0 | 36,0 | 32,0 | 0,86 |
| registre, étendue p5–p95 (demi-tons) | 20,0 | 16,0 | 41,0 | 19,0 | 12,0 | 1,72 |
| durée médiane (temps) | 0,50 | 0,26 | 0,29 | 0,33 | 0,25 | 1,02 |
| durée / temps jusqu'à l'attaque suivante, médiane | 0,99 | 0,75 | 0,71 | 0,99 | 1,00 | 1,31 |
| part de notes détachées (< 0,5) | 0,09 | 0,30 | 0,31 | 0,21 | 0,18 | 2,74 |
| vélocité moyenne (MIDI) | 85,3 | 84,4 | 95,5 | 81,1 | 96,3 | 0,69 |
| vélocité, écart type (MIDI) | 11,2 | 15,3 | 22,5 | 5,29 | 14,3 | 1,49 |

**comping**

| métrique | généré | `groove2groove` | `guitarset` | `lmd` | `pdmx` | `rwc` | écart |
|---|---|---|---|---|---|---|---|
| attaques par mesure (moyenne) (attaques) | 6,25 | 6,48 | 7,81 | 6,77 | 3,65 | 7,55 | 0,37 |
| probabilité d'attaque par pas | vecteur | d 0,11 | d 0,12 | d 0,10 | d 0,20 | d 0,19 | 0,71 |
| mesures couvertes par les motifs x/. de la banque | 0,24 | 0,20 | 0,15 | 0,46 | 0,35 | — | 0,37 |
| part d'attaques hors temps | 0,65 | 0,65 | 0,68 | 0,63 | 0,61 | 0,69 | 0,29 |
| part d'anticipations (dernière croche) | 0,15 | 0,08 | 0,12 | 0,11 | 0,08 | 0,09 | 2,77 |
| répétition du rythme (retards 1, 2, 4, 8) | vecteur | d 0,04 | d 0,14 | d 0,33 | d 0,25 | d 0,34 | 1,09 |
| répétition rythme + classes de hauteur (retards 1, 2, 4, 8) | vecteur | d 0,06 | d 0,07 | d 0,21 | d 0,18 | d 0,44 | 1,91 |
| notes par attaque | distribution | d 0,40 | d 0,44 | d 0,48 | d 0,52 | d 0,30 | 1,84 |
| étendue d'un voicing, médiane (demi-tons) | 7,00 | 5,00 | 7,00 | 9,00 | 8,00 | 9,00 | 0,36 |
| attaques multi-notes dans les empilements les plus vus de la banque | 0,67 | 0,53 | 0,59 | 0,54 | 0,74 | 1,00 | 1,15 |
| tierce présente | 0,68 | 0,55 | 0,47 | 0,53 | 0,55 | 0,77 | 1,94 |
| septième présente | 0,71 | 0,46 | 0,05 | 0,27 | 0,49 | 0,56 | 2,81 |
| fondamentale présente | 0,52 | 0,47 | 0,58 | 0,59 | 0,66 | 0,63 | 0,97 |
| tierce et septième ensemble | 0,48 | 0,34 | 0,04 | 0,15 | 0,40 | 0,52 | 2,31 |
| tension diatonique présente | 0,17 | 0,10 | 0,30 | 0,16 | 0,11 | 0,45 | 1,87 |
| intervalles à la fondamentale présents | distribution | d 0,54 | d 0,52 | d 0,59 | d 0,55 | d 0,46 | 1,27 |
| registre moyen d'un voicing, médiane (MIDI) | 67,0 | 59,5 | 61,0 | 60,3 | 65,2 | 62,5 | 0,88 |
| note la plus grave, médiane (MIDI) | 65,0 | 56,0 | 56,0 | 56,0 | 63,0 | 57,0 | 1,33 |
| note la plus aiguë, médiane (MIDI) | 71,0 | 63,0 | 65,0 | 67,0 | 67,0 | 71,0 | 0,67 |
| durée médiane (temps) | 0,25 | 0,21 | 0,32 | 0,23 | 0,25 | 0,25 | 0,19 |
| durée / écart à l'attaque suivante, médiane | 0,97 | 0,69 | 0,94 | 0,62 | 0,94 | 0,50 | 1,60 |
| part d'attaques détachées (< 0,5) | 0,30 | 0,40 | 0,22 | 0,40 | 0,42 | 0,43 | 1,09 |
| vélocité moyenne (MIDI) | 71,0 | 58,8 | — | 89,4 | 81,5 | 84,7 | 1,68 |
| vélocité, écart type (MIDI) | 17,4 | 15,7 | — | 22,6 | 11,3 | 18,9 | 1,42 |
| notes fantômes (< 60 % de la médiane) | 0,08 | 0,04 | — | 0,05 | 0,00 | 0,06 | 2,43 |

**batterie**

| métrique | généré | `gmd` | `groove2groove` | `lmd` | `pdmx` | `rwc` | écart |
|---|---|---|---|---|---|---|---|
| coups par mesure : kick (coups) | 2,79 | 4,12 | 3,65 | 3,93 | 2,75 | 2,22 | 0,70 |
| coups par mesure : snare (coups) | 7,03 | 6,72 | 2,67 | 2,82 | 1,70 | 2,04 | 2,96 |
| coups par mesure : sidestick (coups) | 0,00 | 0,22 | 0,14 | 0,41 | 0,23 | 0,01 | 0,52 |
| coups par mesure : hat_closed (coups) | 6,54 | 6,15 | 6,06 | 6,51 | 6,81 | 7,08 | 0,18 |
| coups par mesure : hat_pedal (coups) | 0,96 | 2,03 | 0,97 | 1,55 | 0,05 | 0,43 | 1,45 |
| coups par mesure : hat_open (coups) | 0,20 | 0,96 | 0,76 | 0,65 | 1,00 | 0,83 | 2,53 |
| coups par mesure : ride (coups) | 0,68 | 1,19 | 0,96 | 0,69 | 0,11 | 0,00 | 0,46 |
| coups par mesure : ride_bell (coups) | 0,00 | 0,13 | 0,49 | 0,27 | 0,59 | 0,00 | 2,28 |
| coups par mesure : crash (coups) | 0,00 | 0,16 | 0,15 | 0,34 | 0,89 | 0,22 | 2,16 |
| coups par mesure : tom (coups) | 0,15 | 0,34 | 0,82 | 0,43 | 1,72 | 0,08 | 1,32 |
| probabilité par pas : kick | vecteur | d 0,10 | d 0,16 | d 0,19 | d 0,16 | d 0,15 | 1,21 |
| probabilité par pas : snare | vecteur | d 0,10 | d 0,30 | d 0,30 | d 0,34 | d 0,31 | 2,09 |
| probabilité par pas : hat_closed | vecteur | d 0,10 | d 0,10 | d 0,10 | d 0,18 | d 0,12 | 0,67 |
| probabilité par pas : hat_pedal | vecteur | d 0,07 | d 0,07 | d 0,13 | d 0,06 | d 0,04 | 1,15 |
| probabilité par pas : hat_open | vecteur | d 0,05 | d 0,03 | d 0,04 | d 0,05 | d 0,05 | 1,60 |
| probabilité par pas : ride | vecteur | d 0,03 | d 0,01 | d 0,02 | d 0,04 | d 0,04 | 0,50 |
| rôle qui porte la pulsation | distribution | d 0,09 | d 0,09 | d 0,03 | d 0,12 | d 0,10 | 0,23 |
| figure de la pulsation | distribution | d 0,24 | d 0,11 | d 0,23 | d 0,40 | d 0,28 | 0,81 |
| mesures couvertes par les motifs de grosse caisse de la banque | 0,24 | 0,37 | 0,44 | 0,72 | 0,69 | 0,33 | 1,36 |
| mesures couvertes par les motifs de caisse claire de la banque | 0,22 | 0,37 | 0,63 | 0,82 | 0,84 | 0,37 | 1,93 |
| mesures couvertes par les couples grosse caisse / caisse claire de la banque | 0,11 | 0,24 | 0,24 | 0,54 | 0,43 | — | 1,32 |
| répétition du couple grosse caisse / caisse claire (retards 1, 2, 4, 8) | vecteur | d 0,03 | d 0,17 | d 0,36 | d 0,32 | d 0,49 | 1,57 |
| vélocité moyenne : kick (MIDI) | 84,5 | 58,9 | 79,2 | 106 | 83,9 | 97,5 | 0,98 |
| vélocité moyenne : snare (MIDI) | 64,9 | 66,7 | 75,4 | 95,3 | 83,0 | 97,6 | 1,56 |
| vélocité moyenne : hat_closed (MIDI) | 70,3 | 62,7 | 76,3 | 91,0 | 61,5 | 87,2 | 1,62 |
| vélocité moyenne : hat_pedal (MIDI) | 67,6 | 54,1 | 61,7 | 100 | — | 89,8 | 2,17 |
| vélocité moyenne : hat_open (MIDI) | 91,3 | 97,7 | 75,5 | 82,0 | 85,3 | 98,6 | 1,18 |
| vélocité moyenne : ride (MIDI) | 75,2 | 73,9 | 72,6 | 86,9 | 75,3 | — | 0,53 |
| vélocité moyenne : crash (MIDI) | — | 67,5 | 71,4 | 89,7 | 77,5 | 99,6 | — |
| vélocité moyenne : tom (MIDI) | 94,0 | 104 | 61,5 | 87,8 | 83,1 | 102 | 1,41 |

**mise en place, tempo, swing**

| métrique | généré | `gmd` | `groove2groove` | `guitarset` | `lmd` | `pdmx` | `rwc` | écart |
|---|---|---|---|---|---|---|---|---|
| tempo, médiane (BPM) | 101 | 100 | 120 | 110 | 113 | 114 | 120 | 0,55 |
| graines dans la plage p10–p90 de la référence | 0,88 | 0,80 | 0,80 | 0,80 | 0,80 | 0,80 | 0,80 | 1,05 |
| position de la croche retardée, médiane | 0,49 | 0,51 | 0,50 | 0,54 | 0,50 | 0,50 | 0,50 | 0,28 |
| pièces en grille ternaire | 0,00 | 0,02 | 0,22 | 0,00 | 0,10 | 0,00 | 0,00 | 0,17 |
| comping : écart à la grille, écart type (ms) | 2,32 | — | 45,2 | 24,9 | — | — | — | 2,79 |
| comping : écart à la grille, médiane (ms) | -5,43 | — | 0,00 | 10,3 | — | — | — | 2,76 |
| batterie : écart à la grille, écart type (ms) | 4,84 | 28,8 | — | — | — | — | — | 2,15 |
| batterie : écart à la grille, médiane (ms) | -5,90 | -7,89 | — | — | — | — | — | 0,26 |
| kick : écart médian à la grille (ms) | -7,50 | -7,80 | — | — | — | — | — | 0,03 |
| snare : écart médian à la grille (ms) | -2,80 | -4,60 | — | — | — | — | — | 0,18 |
| hat_closed : écart médian à la grille (ms) | -5,80 | -6,30 | — | — | — | — | — | 0,08 |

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

Distance moyenne **1,43** (grille par défaut), 1,42 (grille utilisateur). Tempos générés 83–121 BPM, 0 graines sur 16 détectées ternaires. Percussion hors rôles GMD : 0 % des coups. Accords du moteur non analysés : 0.

### Distance par couche et par source

| couche | `dubroom` | `gmd` | `groove2groove` | `lmd` | `midicaps` | `rwc` | couche | grille utilisateur |
|---|---|---|---|---|---|---|---|---|
| basse | 1,51 (19) | — | 1,35 (19) | 2,06 (19) | 1,42 (19) | 1,29 (19) | **1,52** | 1,55 |
| comping | 1,47 (25) | — | 1,44 (25) | 1,93 (25) | 1,80 (25) | 1,77 (24) | **1,68** | 1,82 |
| batterie | 1,27 (28) | 1,35 (28) | 1,24 (28) | 1,56 (28) | 1,49 (27) | 1,42 (28) | **1,39** | 1,28 |
| mise en place, tempo, swing | 1,28 (4) | 0,91 (9) | 1,42 (10) | 0,45 (4) | 1,30 (10) | 0,75 (4) | **1,02** | 1,01 |
| harmonie | 1,41 (13) | — | — | 1,53 (13) | 1,59 (13) | 1,62 (13) | **1,54** | — |

Entre parenthèses : nombre de métriques comparées à cette source.

### Les plus grands écarts

1. **comping — part d'anticipations (dernière croche)** (écart : 5,88 × l'écart typique entre deux styles) : généré 0,27, cible 0,24 (rwc) ; valeur par source : dubroom 0,13, groove2groove 0,13, lmd 0,13, midicaps 0,13, rwc 0,24.
   Réglé par : `harmonium/profiles/gmd_reggae/profile.toml` → `accompaniment.chords.comping` (11 entrées) ; `harmonium/profiles/gmd_reggae/profile.toml` → `accompaniment.chords.patterns` (1 entrées) ; `harmonium/profiles/gmd_reggae/profile.toml` → `accompaniment.chords.phrases` (16 entrées) ; `harmonium/profiles/gmd_reggae/profile.toml` → `accompaniment.chords.default_pattern` (0).
2. **comping — notes fantômes (< 60 % de la médiane)** (écart : 4,71 × l'écart typique entre deux styles) : généré 0,14, cible 0,16 (dubroom) ; valeur par source : dubroom 0,16, groove2groove 0,03, lmd 0,05, midicaps 0,09, rwc 0,02.
   Réglé par : `harmonium/profiles/gmd_reggae/profile.toml` → `accompaniment.chords.comping` (11 entrées) ; `harmonium/profiles/gmd_reggae/profile.toml` → `accompaniment.chords.spread.velocity_jitter` (4).
3. **mise en place, tempo, swing — comping : écart à la grille, médiane** (écart : 4,58 × l'écart typique entre deux styles) : généré -20,6 ms, cible -8,68 ms (midicaps) ; valeur par source : groove2groove 0,00, midicaps -8,68.
   Réglé par : `harmonium/profiles/gmd_reggae/profile.toml` → `performance.tracks.Chords.offsets` (16 valeurs) ; `harmonium/profiles/gmd_reggae/profile.toml` → `performance.tracks.Chords.jitter` (0.02).
4. **harmonie — durée des accords (mesures par accord)** (écart : 3,97 × l'écart typique entre deux styles) : écart moyen 0,36 vs rwc ; plus grands écarts : classe demi_mesure : généré 0,00 pour cible 0,36; classe 1 : généré 0,71 pour cible 0,49; classe 2 : généré 0,25 pour cible 0,15.
   Réglé par : `harmonium/profiles/gmd_reggae/profile.toml` → `harmony` (table de 4 champs).
5. **basse — part de notes détachées (< 0,5)** (écart : 3,51 × l'écart typique entre deux styles) : généré 0,02, cible 0,10 (dubroom) ; valeur par source : dubroom 0,10, groove2groove 0,36, lmd 0,26, midicaps 0,25, rwc 0,16.
   Réglé par : `harmonium/profiles/gmd_reggae/profile.toml` → `accompaniment.bass.motifs` (5 entrées).

Grille utilisateur, plus grands écarts : comping — part d'anticipations (dernière croche) (7,26) ; comping — notes fantômes (< 60 % de la médiane) (4,87) ; mise en place, tempo, swing — comping : écart à la grille, médiane (4,58) ; comping — septième présente (3,98) ; comping — tierce et septième ensemble (3,75).

### Métriques : généré et références (grille par défaut)

Cellules : valeur de la source ; `d x` = distance de la distribution ou du vecteur au généré ; « écart » = moyenne des écarts normalisés sur les sources.


**basse**

| métrique | généré | `dubroom` | `groove2groove` | `lmd` | `midicaps` | `rwc` | écart |
|---|---|---|---|---|---|---|---|
| notes par mesure (moyenne) (notes) | 3,76 | 4,86 | 5,07 | 7,18 | 4,71 | 4,41 | 1,22 |
| probabilité d'attaque par pas | vecteur | d 0,12 | d 0,20 | d 0,28 | d 0,12 | d 0,25 | 1,38 |
| mesures couvertes par les motifs x/. de la banque | 0,21 | 0,41 | 0,24 | 0,45 | 0,76 | 0,05 | 1,00 |
| répétition du rythme (retards 1, 2, 4, 8) | vecteur | d 0,41 | d 0,05 | d 0,40 | d 0,09 | d 0,35 | 1,25 |
| répétition rythme + contour (retards 1, 2, 4, 8) | vecteur | d 0,36 | d 0,11 | d 0,16 | d 0,06 | d 0,19 | 0,92 |
| degrés au premier temps | distribution | d 0,52 | d 0,26 | d 0,28 | d 0,36 | d 0,11 | 1,59 |
| degrés aux autres temps | distribution | d 0,29 | d 0,26 | d 0,32 | d 0,41 | d 0,54 | 1,59 |
| degrés hors temps | distribution | d 0,54 | d 0,35 | d 0,42 | d 0,60 | d 0,41 | 2,46 |
| intervalle à la fondamentale | distribution | d 0,37 | d 0,27 | d 0,30 | d 0,43 | d 0,33 | 1,84 |
| approche de l'accord suivant | distribution | d 0,24 | d 0,24 | d 0,23 | d 0,27 | d 0,20 | 1,46 |
| arrivée sur un changement d'accord | distribution | d 0,41 | d 0,26 | d 0,36 | d 0,45 | d 0,33 | 1,54 |
| intervalles mélodiques | distribution | d 0,36 | d 0,31 | d 0,41 | d 0,43 | d 0,55 | 1,33 |
| registre, médiane (MIDI) | 35,0 | 33,0 | 36,0 | 38,0 | 33,0 | 36,0 | 0,48 |
| registre, étendue p5–p95 (demi-tons) | 17,0 | 20,0 | 15,0 | 38,0 | 10,0 | 16,0 | 1,37 |
| durée médiane (temps) | 1,00 | 0,44 | 0,29 | 0,29 | 0,50 | 0,39 | 2,90 |
| durée / temps jusqu'à l'attaque suivante, médiane | 1,00 | 0,74 | 0,61 | 0,79 | 0,50 | 0,80 | 2,89 |
| part de notes détachées (< 0,5) | 0,02 | 0,10 | 0,36 | 0,26 | 0,25 | 0,16 | 3,13 |
| vélocité moyenne (MIDI) | 91,4 | 97,8 | 79,2 | 94,9 | 97,0 | 106 | 0,88 |
| vélocité, écart type (MIDI) | 11,2 | 22,1 | 15,0 | 25,8 | 10,6 | 6,58 | 1,68 |

**comping**

| métrique | généré | `dubroom` | `groove2groove` | `lmd` | `midicaps` | `rwc` | écart |
|---|---|---|---|---|---|---|---|
| attaques par mesure (moyenne) (attaques) | 4,09 | 6,85 | 5,82 | 8,46 | 11,7 | 5,30 | 1,04 |
| probabilité d'attaque par pas | vecteur | d 0,23 | d 0,15 | d 0,32 | d 0,49 | d 0,21 | 1,36 |
| mesures couvertes par les motifs x/. de la banque | 0,47 | 0,50 | 0,41 | 0,52 | 0,78 | — | 0,99 |
| part d'attaques hors temps | 0,88 | 0,66 | 0,67 | 0,65 | 0,72 | 0,58 | 2,31 |
| part d'anticipations (dernière croche) | 0,27 | 0,13 | 0,13 | 0,13 | 0,13 | 0,24 | 3,51 |
| répétition du rythme (retards 1, 2, 4, 8) | vecteur | d 0,26 | d 0,11 | d 0,29 | d 0,54 | d 0,64 | 1,82 |
| répétition rythme + classes de hauteur (retards 1, 2, 4, 8) | vecteur | d 0,24 | d 0,04 | d 0,12 | d 0,11 | d 0,32 | 1,82 |
| notes par attaque | distribution | d 0,12 | d 0,73 | d 0,74 | d 0,64 | d 0,53 | 2,38 |
| étendue d'un voicing, médiane (demi-tons) | 8,00 | 7,00 | 7,00 | 9,00 | 17,0 | 5,00 | 0,77 |
| attaques multi-notes dans les empilements les plus vus de la banque | 0,82 | 0,95 | 0,50 | 0,40 | 0,41 | 1,00 | 0,98 |
| tierce présente | 0,95 | 0,91 | 0,64 | 0,52 | 0,97 | 0,71 | 2,40 |
| septième présente | 0,00 | 0,11 | 0,52 | 0,16 | 0,05 | 0,08 | 1,59 |
| fondamentale présente | 0,99 | 0,87 | 0,51 | 0,65 | 0,87 | 0,65 | 2,92 |
| tierce et septième ensemble | 0,00 | 0,09 | 0,44 | 0,11 | 0,04 | 0,01 | 1,48 |
| tension diatonique présente | 0,03 | 0,05 | 0,07 | 0,10 | 0,07 | 0,01 | 0,74 |
| intervalles à la fondamentale présents | distribution | d 0,46 | d 1,17 | d 0,85 | d 0,79 | d 0,62 | 1,86 |
| registre moyen d'un voicing, médiane (MIDI) | 65,7 | 60,3 | 61,5 | 55,6 | 52,8 | 64,0 | 1,13 |
| note la plus grave, médiane (MIDI) | 61,0 | 56,0 | 57,0 | 47,0 | 41,0 | 61,0 | 1,55 |
| note la plus aiguë, médiane (MIDI) | 69,0 | 64,0 | 65,0 | 64,0 | 62,0 | 67,0 | 0,70 |
| durée médiane (temps) | 0,50 | 0,17 | 0,24 | 0,24 | 0,15 | 0,17 | 2,24 |
| durée / écart à l'attaque suivante, médiane | 0,50 | 0,38 | 0,52 | 0,74 | 0,50 | 0,20 | 0,94 |
| part d'attaques détachées (< 0,5) | 0,48 | 0,62 | 0,48 | 0,31 | 0,48 | 0,72 | 1,14 |
| vélocité moyenne (MIDI) | 76,7 | 85,6 | 56,2 | 88,5 | 78,4 | 84,4 | 1,24 |
| vélocité, écart type (MIDI) | 18,4 | 37,9 | 15,9 | 25,1 | 25,4 | 18,3 | 2,07 |
| notes fantômes (< 60 % de la médiane) | 0,14 | 0,16 | 0,03 | 0,05 | 0,09 | 0,02 | 3,15 |

**batterie**

| métrique | généré | `dubroom` | `gmd` | `groove2groove` | `lmd` | `midicaps` | `rwc` | écart |
|---|---|---|---|---|---|---|---|---|
| coups par mesure : kick (coups) | 2,44 | 2,47 | 2,67 | 2,90 | 3,39 | 1,41 | 1,77 | 0,50 |
| coups par mesure : snare (coups) | 1,56 | 1,40 | 3,98 | 1,94 | 2,17 | 1,03 | 1,10 | 0,59 |
| coups par mesure : sidestick (coups) | 1,98 | 0,63 | 1,21 | 0,46 | 0,96 | 1,57 | 0,40 | 2,83 |
| coups par mesure : hat_closed (coups) | 5,51 | 6,70 | 5,71 | 7,10 | 6,88 | 8,48 | 3,25 | 0,83 |
| coups par mesure : hat_pedal (coups) | 0,60 | 0,01 | 0,86 | 0,42 | 1,28 | 0,08 | 0,87 | 0,97 |
| coups par mesure : hat_open (coups) | 0,60 | 0,63 | 1,48 | 0,47 | 0,68 | 0,00 | 0,11 | 1,46 |
| coups par mesure : ride (coups) | 0,00 | 0,00 | 0,00 | 0,59 | 0,58 | 0,00 | 0,48 | 0,31 |
| coups par mesure : ride_bell (coups) | 0,00 | 0,00 | 0,00 | 0,22 | 0,01 | 0,00 | 0,00 | 0,32 |
| coups par mesure : crash (coups) | 0,00 | 0,09 | 0,13 | 0,04 | 0,26 | 0,16 | 0,31 | 1,29 |
| coups par mesure : tom (coups) | 0,42 | 0,35 | 0,46 | 0,86 | 0,84 | 0,82 | 0,11 | 0,66 |
| probabilité par pas : kick | vecteur | d 0,15 | d 0,07 | d 0,16 | d 0,19 | d 0,15 | d 0,16 | 1,14 |
| probabilité par pas : snare | vecteur | d 0,11 | d 0,18 | d 0,14 | d 0,11 | d 0,09 | d 0,08 | 0,93 |
| probabilité par pas : hat_closed | vecteur | d 0,10 | d 0,20 | d 0,24 | d 0,18 | d 0,19 | d 0,17 | 0,99 |
| probabilité par pas : hat_pedal | vecteur | d 0,04 | d 0,04 | d 0,05 | d 0,11 | d 0,04 | d 0,06 | 0,89 |
| probabilité par pas : hat_open | vecteur | d 0,07 | d 0,10 | d 0,05 | d 0,06 | d 0,04 | d 0,04 | 2,14 |
| probabilité par pas : ride | vecteur | d 0,00 | d 0,00 | d 0,07 | d 0,03 | d 0,00 | d 0,03 | 0,40 |
| rôle qui porte la pulsation | distribution | d 0,00 | d 0,16 | d 0,12 | d 0,12 | d 0,00 | d 0,13 | 0,24 |
| figure de la pulsation | distribution | d 0,38 | d 0,27 | d 0,35 | d 0,65 | d 0,39 | d 0,57 | 1,41 |
| mesures couvertes par les motifs de grosse caisse de la banque | 0,28 | 0,81 | 0,50 | 0,60 | 0,75 | 0,94 | 0,60 | 1,13 |
| mesures couvertes par les motifs de caisse claire de la banque | 0,24 | 0,73 | 0,14 | 0,64 | 0,78 | 0,50 | 0,38 | 1,48 |
| mesures couvertes par les couples grosse caisse / caisse claire de la banque | 0,12 | 0,52 | 0,07 | 0,30 | 0,51 | 0,48 | 0,02 | 1,16 |
| répétition du couple grosse caisse / caisse claire (retards 1, 2, 4, 8) | vecteur | d 0,39 | d 0,10 | d 0,28 | d 0,51 | d 0,39 | d 0,33 | 1,92 |
| vélocité moyenne : kick (MIDI) | 114 | 108 | 37,2 | 79,0 | 102 | 109 | 89,6 | 1,70 |
| vélocité moyenne : snare (MIDI) | 86,9 | 91,0 | 50,6 | 71,9 | 96,6 | 88,8 | 104 | 1,16 |
| vélocité moyenne : hat_closed (MIDI) | 81,0 | 83,2 | 56,2 | 73,5 | 88,2 | 72,5 | 94,6 | 1,43 |
| vélocité moyenne : hat_pedal (MIDI) | 79,8 | 108 | 44,7 | 78,1 | 80,0 | 125 | 83,6 | 2,00 |
| vélocité moyenne : hat_open (MIDI) | 76,8 | 67,3 | 64,0 | 79,2 | 94,5 | — | 113 | 1,92 |
| vélocité moyenne : ride (MIDI) | — | — | — | 66,9 | 67,0 | — | 102 | — |
| vélocité moyenne : crash (MIDI) | — | 104 | 97,1 | 87,2 | 88,3 | 53,3 | 94,4 | — |
| vélocité moyenne : tom (MIDI) | 75,5 | 81,3 | 92,9 | 60,5 | 81,3 | 52,4 | 80,7 | 1,26 |

**mise en place, tempo, swing**

| métrique | généré | `dubroom` | `gmd` | `groove2groove` | `lmd` | `midicaps` | `rwc` | écart |
|---|---|---|---|---|---|---|---|---|
| tempo, médiane (BPM) | 101 | 134 | 102 | 115 | 104 | 136 | 130 | 0,88 |
| graines dans la plage p10–p90 de la référence | 0,06 | 0,80 | 0,80 | 0,80 | 0,80 | 0,80 | 0,80 | 1,10 |
| position de la croche retardée, médiane | 0,47 | 0,50 | 0,58 | 0,50 | 0,50 | 0,50 | 0,58 | 0,85 |
| pièces en grille ternaire | 0,00 | 0,08 | 0,25 | 0,40 | 0,12 | 0,00 | 0,00 | 0,42 |
| comping : écart à la grille, écart type (ms) | 3,07 | — | — | 39,2 | — | 25,2 | — | 2,49 |
| comping : écart à la grille, médiane (ms) | -20,6 | — | — | 0,00 | — | -8,68 | — | 3,68 |
| batterie : écart à la grille, écart type (ms) | 7,60 | — | 28,3 | — | — | — | — | 1,86 |
| batterie : écart à la grille, médiane (ms) | -18,9 | — | -11,2 | — | — | — | — | 0,99 |
| kick : écart médian à la grille (ms) | -15,2 | — | -11,7 | — | — | — | — | 0,37 |
| snare : écart médian à la grille (ms) | -20,2 | — | -12,9 | — | — | — | — | 0,73 |
| hat_closed : écart médian à la grille (ms) | -18,9 | — | -8,00 | — | — | — | — | 1,66 |
| basse − grosse caisse, médiane (ms) | 0,00 | — | — | 0,00 | — | 3,57 | — | 0,48 |
| basse − grosse caisse, écart type (ms) | 5,58 | — | — | 14,0 | — | 2,10 | — | 0,55 |
| comping − caisse claire, médiane (ms) | 2,58 | — | — | 0,00 | — | -3,57 | — | 0,96 |
| comping − caisse claire, écart type (ms) | 6,15 | — | — | 16,7 | — | 18,1 | — | 1,06 |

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

## `ballad` — profil `wjazzd_ballad`

Distance moyenne **1,39** (grille par défaut), 1,46 (grille utilisateur). Tempos générés 48–77 BPM, 5 graines sur 16 détectées ternaires. Percussion hors rôles GMD : 0 % des coups. Accords du moteur non analysés : 0.

### Distance par couche et par source

| couche | `groove2groove` | `lmd` | `mckenzie` | `wjazzd` | `xmidi` | couche | grille utilisateur |
|---|---|---|---|---|---|---|---|
| basse | 1,27 (17) | 2,00 (18) | 1,74 (18) | 0,74 (9) | 1,62 (18) | **1,48** | 1,44 |
| comping | 1,06 (24) | 1,81 (25) | 1,72 (25) | — | 1,54 (25) | **1,53** | 1,45 |
| batterie | 1,44 (21) | 2,03 (27) | 1,17 (27) | — | 1,83 (27) | **1,62** | 1,65 |
| mise en place, tempo, swing | 0,60 (8) | 1,36 (4) | 1,69 (14) | 1,40 (3) | 0,83 (4) | **1,18** | 1,29 |
| harmonie | — | — | — | 1,14 (13) | — | **1,14** | — |

Entre parenthèses : nombre de métriques comparées à cette source.

### Les plus grands écarts

1. **basse — durée médiane** (écart : 7,03 × l'écart typique entre deux styles) : généré 2,00 temps, cible 0,73 temps (groove2groove) ; valeur par source : groove2groove 0,73, lmd 0,31, mckenzie 0,47, xmidi 0,50.
   Réglé par : `harmonium/profiles/wjazzd_ballad/profile.toml` → `accompaniment.bass.walking` (table de 10 champs).
2. **mise en place, tempo, swing — kick : écart médian à la grille** (écart : 5,74 × l'écart typique entre deux styles) : généré -35,0 ms, cible 20,0 ms (mckenzie) ; valeur par source : mckenzie 20,0.
3. **comping — tension diatonique présente** (écart : 5,70 × l'écart typique entre deux styles) : généré 0,49, cible 0,34 (mckenzie) ; valeur par source : groove2groove 0,16, lmd 0,12, mckenzie 0,34, xmidi 0,20.
   Réglé par : `harmonium/profiles/wjazzd_ballad/profile.toml` → `accompaniment.chords.voicing` ('drop2') ; `harmonium/profiles/wjazzd_ballad/profile.toml` → `accompaniment.chords.color` (table de 5 champs).
4. **comping — tierce et septième ensemble** (écart : 4,89 × l'écart typique entre deux styles) : généré 0,57, cible 0,35 (groove2groove) ; valeur par source : groove2groove 0,35, lmd 0,12, mckenzie 0,19, xmidi 0,19.
   Réglé par : `harmonium/profiles/wjazzd_ballad/profile.toml` → `accompaniment.chords.voicing` ('drop2') ; `harmonium/profiles/wjazzd_ballad/profile.toml` → `accompaniment.chords.color` (table de 5 champs).
5. **comping — durée médiane** (écart : 4,31 × l'écart typique entre deux styles) : généré 1,00 temps, cible 0,84 temps (groove2groove) ; valeur par source : groove2groove 0,84, lmd 0,34, mckenzie 0,22, xmidi 0,25.
   Réglé par : `harmonium/profiles/wjazzd_ballad/profile.toml` → `accompaniment.chords.comping` (11 entrées) ; `harmonium/profiles/wjazzd_ballad/profile.toml` → `accompaniment.chords.patterns` (1 entrées) ; `harmonium/profiles/wjazzd_ballad/profile.toml` → `accompaniment.chords.phrases` (15 entrées) ; `harmonium/profiles/wjazzd_ballad/profile.toml` → `accompaniment.chords.default_pattern` (0).

Grille utilisateur, plus grands écarts : basse — durée médiane (7,03) ; comping — tension diatonique présente (5,92) ; mise en place, tempo, swing — kick : écart médian à la grille (5,74) ; comping — tierce présente (4,40) ; comping — durée médiane (4,31).

### Métriques : généré et références (grille par défaut)

Cellules : valeur de la source ; `d x` = distance de la distribution ou du vecteur au généré ; « écart » = moyenne des écarts normalisés sur les sources.


**basse**

| métrique | généré | `groove2groove` | `lmd` | `mckenzie` | `wjazzd` | `xmidi` | écart |
|---|---|---|---|---|---|---|---|
| notes par mesure (moyenne) (notes) | 2,36 | 4,11 | 6,08 | 5,50 | — | 5,00 | 2,32 |
| probabilité d'attaque par pas | vecteur | grille ≠ | d 0,22 | d 0,25 | — | d 0,20 | 1,62 |
| mesures couvertes par les motifs x/. de la banque | 0,31 | 0,52 | 0,42 | 0,17 | — | 0,35 | 2,13 |
| répétition du rythme (retards 1, 2, 4, 8) | vecteur | d 0,76 | d 0,58 | d 0,91 | — | d 0,61 | 3,33 |
| répétition rythme + contour (retards 1, 2, 4, 8) | vecteur | d 0,12 | d 0,03 | d 0,16 | d 0,12 | d 0,02 | 0,46 |
| degrés au premier temps | distribution | d 0,14 | d 0,20 | d 0,41 | d 0,18 | d 0,17 | 1,14 |
| degrés aux autres temps | distribution | d 0,20 | d 0,34 | d 0,20 | d 0,31 | d 0,20 | 1,09 |
| degrés hors temps | distribution | grille ≠ | grille ≠ | grille ≠ | — | grille ≠ | — |
| intervalle à la fondamentale | distribution | d 0,18 | d 0,25 | d 0,29 | d 0,19 | d 0,15 | 1,14 |
| approche de l'accord suivant | distribution | d 0,25 | d 0,16 | d 0,39 | d 0,33 | d 0,24 | 1,71 |
| arrivée sur un changement d'accord | distribution | d 0,15 | d 0,21 | d 0,46 | d 0,15 | d 0,23 | 1,02 |
| intervalles mélodiques | distribution | d 0,23 | d 0,40 | d 0,33 | d 0,28 | d 0,21 | 0,94 |
| registre, médiane (MIDI) | 39,0 | 37,0 | 41,0 | 39,0 | 40,0 | 38,0 | 0,32 |
| registre, étendue p5–p95 (demi-tons) | 11,0 | 17,0 | 46,0 | 21,0 | 14,0 | 22,0 | 2,12 |
| durée médiane (temps) | 2,00 | 0,73 | 0,31 | 0,47 | — | 0,50 | 4,00 |
| durée / temps jusqu'à l'attaque suivante, médiane | 1,00 | 0,92 | 0,88 | 0,98 | — | 1,00 | 0,54 |
| part de notes détachées (< 0,5) | 0,00 | 0,10 | 0,25 | 0,10 | — | 0,08 | 2,12 |
| vélocité moyenne (MIDI) | 70,1 | 67,0 | 87,7 | 68,2 | — | 92,9 | 1,18 |
| vélocité, écart type (MIDI) | 14,8 | 12,9 | 22,1 | 20,7 | — | 22,3 | 1,38 |

**comping**

| métrique | généré | `groove2groove` | `lmd` | `mckenzie` | `xmidi` | écart |
|---|---|---|---|---|---|---|
| attaques par mesure (moyenne) (attaques) | 2,70 | 4,79 | 9,75 | 10,2 | 7,48 | 1,58 |
| probabilité d'attaque par pas | vecteur | grille ≠ | d 0,43 | d 0,48 | d 0,37 | 2,08 |
| mesures couvertes par les motifs x/. de la banque | 0,11 | 0,51 | 0,52 | 0,11 | 0,31 | 0,95 |
| part d'attaques hors temps | 0,34 | 0,32 | 0,61 | 0,66 | 0,56 | 2,16 |
| part d'anticipations (dernière croche) | 0,15 | 0,05 | 0,11 | 0,11 | 0,10 | 2,40 |
| répétition du rythme (retards 1, 2, 4, 8) | vecteur | d 0,10 | d 0,22 | d 0,24 | d 0,08 | 0,79 |
| répétition rythme + classes de hauteur (retards 1, 2, 4, 8) | vecteur | d 0,03 | d 0,04 | d 0,03 | d 0,03 | 0,35 |
| notes par attaque | distribution | d 0,59 | d 0,71 | d 0,78 | d 0,60 | 2,89 |
| étendue d'un voicing, médiane (demi-tons) | 11,0 | 8,00 | 7,00 | 4,00 | 7,00 | 1,16 |
| attaques multi-notes dans les empilements les plus vus de la banque | 0,19 | 0,27 | 0,35 | 0,22 | 0,49 | 0,41 |
| tierce présente | 0,83 | 0,56 | 0,57 | 0,37 | 0,54 | 3,75 |
| septième présente | 0,67 | 0,46 | 0,20 | 0,34 | 0,31 | 3,23 |
| fondamentale présente | 0,39 | 0,53 | 0,58 | 0,38 | 0,50 | 1,31 |
| tierce et septième ensemble | 0,57 | 0,35 | 0,12 | 0,19 | 0,19 | 3,75 |
| tension diatonique présente | 0,49 | 0,16 | 0,12 | 0,34 | 0,20 | 3,77 |
| intervalles à la fondamentale présents | distribution | d 0,80 | d 0,88 | d 0,86 | d 0,82 | 2,01 |
| registre moyen d'un voicing, médiane (MIDI) | 61,2 | 59,0 | 59,0 | 65,0 | 63,0 | 0,42 |
| note la plus grave, médiane (MIDI) | 55,0 | 54,0 | 54,0 | 58,0 | 59,0 | 0,41 |
| note la plus aiguë, médiane (MIDI) | 67,0 | 64,0 | 65,0 | 71,0 | 67,0 | 0,34 |
| durée médiane (temps) | 1,00 | 0,84 | 0,34 | 0,22 | 0,25 | 3,29 |
| durée / écart à l'attaque suivante, médiane | 0,98 | 0,95 | 1,00 | 0,73 | 1,00 | 0,55 |
| part d'attaques détachées (< 0,5) | 0,08 | 0,21 | 0,19 | 0,27 | 0,20 | 1,47 |
| vélocité moyenne (MIDI) | 54,7 | 47,4 | 80,1 | 51,5 | 79,4 | 1,86 |
| vélocité, écart type (MIDI) | 14,1 | 13,0 | 23,4 | 17,1 | 24,5 | 2,31 |
| notes fantômes (< 60 % de la médiane) | 0,00 | 0,02 | 0,05 | 0,08 | 0,02 | 2,40 |

**batterie**

| métrique | généré | `groove2groove` | `lmd` | `mckenzie` | `xmidi` | écart |
|---|---|---|---|---|---|---|
| coups par mesure : kick (coups) | 0,13 | 2,18 | 2,79 | 1,59 | 2,65 | 1,92 |
| coups par mesure : snare (coups) | 4,25 | 6,29 | 1,56 | 3,22 | 2,49 | 1,46 |
| coups par mesure : sidestick (coups) | 0,00 | 0,83 | 0,46 | 0,10 | 0,59 | 1,27 |
| coups par mesure : hat_closed (coups) | 0,00 | 0,97 | 5,20 | 0,17 | 4,51 | 1,41 |
| coups par mesure : hat_pedal (coups) | 1,74 | 1,10 | 0,19 | 1,62 | 0,88 | 1,85 |
| coups par mesure : hat_open (coups) | 0,00 | 0,36 | 0,17 | 0,42 | 0,46 | 1,39 |
| coups par mesure : ride (coups) | 0,53 | 2,84 | 2,70 | 4,64 | 2,12 | 2,72 |
| coups par mesure : ride_bell (coups) | 0,00 | 0,00 | 0,00 | 0,60 | 0,04 | 1,08 |
| coups par mesure : crash (coups) | 0,00 | 0,01 | 0,51 | 0,23 | 0,26 | 1,97 |
| coups par mesure : tom (coups) | 0,06 | 0,02 | 0,29 | 0,19 | 0,51 | 0,50 |
| probabilité par pas : kick | vecteur | grille ≠ | d 0,19 | d 0,09 | d 0,18 | 1,20 |
| probabilité par pas : snare | vecteur | grille ≠ | d 0,29 | d 0,26 | d 0,27 | 2,13 |
| probabilité par pas : hat_closed | vecteur | grille ≠ | d 0,36 | d 0,01 | d 0,29 | 1,22 |
| probabilité par pas : hat_pedal | vecteur | grille ≠ | d 0,12 | d 0,11 | d 0,13 | 1,84 |
| probabilité par pas : hat_open | vecteur | grille ≠ | d 0,01 | d 0,02 | d 0,04 | 0,85 |
| probabilité par pas : ride | vecteur | grille ≠ | d 0,13 | d 0,28 | d 0,08 | 2,55 |
| rôle qui porte la pulsation | distribution | d 0,41 | d 0,62 | d 0,09 | d 0,64 | 1,16 |
| figure de la pulsation | distribution | d 0,15 | d 0,48 | d 0,43 | d 0,39 | 1,17 |
| mesures couvertes par les motifs de grosse caisse de la banque | 0,30 | 0,91 | 0,58 | 0,57 | 0,64 | 1,26 |
| mesures couvertes par les motifs de caisse claire de la banque | 0,01 | 0,79 | 0,85 | 0,59 | 0,69 | 2,84 |
| mesures couvertes par les couples grosse caisse / caisse claire de la banque | 0,01 | 0,52 | 0,46 | 0,28 | 0,39 | 1,62 |
| répétition du couple grosse caisse / caisse claire (retards 1, 2, 4, 8) | vecteur | d 0,30 | d 0,38 | d 0,10 | d 0,26 | 1,48 |
| vélocité moyenne : kick (MIDI) | 30,4 | 35,8 | 88,1 | 40,9 | 92,6 | 2,30 |
| vélocité moyenne : snare (MIDI) | 46,0 | 39,1 | 90,9 | 36,0 | 82,0 | 2,04 |
| vélocité moyenne : hat_closed (MIDI) | — | 71,4 | 79,2 | 55,0 | 81,8 | — |
| vélocité moyenne : hat_pedal (MIDI) | 67,6 | 62,7 | 60,6 | 51,9 | 86,4 | 1,35 |
| vélocité moyenne : hat_open (MIDI) | — | 56,6 | 75,8 | 49,5 | 84,1 | — |
| vélocité moyenne : ride (MIDI) | 69,8 | 57,7 | 77,1 | 57,9 | 79,1 | 1,38 |
| vélocité moyenne : crash (MIDI) | — | 53,7 | 68,5 | 45,6 | 86,1 | — |
| vélocité moyenne : tom (MIDI) | 73,1 | 53,5 | 91,5 | 60,7 | 94,5 | 1,88 |

**mise en place, tempo, swing**

| métrique | généré | `groove2groove` | `lmd` | `mckenzie` | `wjazzd` | `xmidi` | écart |
|---|---|---|---|---|---|---|---|
| tempo, médiane (BPM) | 58,5 | 65,0 | 72,0 | 60,0 | 60,2 | 71,0 | 0,32 |
| graines dans la plage p10–p90 de la référence | 0,88 | 0,80 | 0,80 | 0,80 | 0,80 | 0,80 | 1,17 |
| position de la croche retardée, médiane | 0,70 | 0,69 | 0,50 | 0,57 | — | 0,62 | 1,57 |
| pièces en grille ternaire | 0,31 | 0,87 | 0,35 | 0,29 | 1,00 | 0,35 | 0,79 |
| basse : écart à la grille, écart type (ms) | 3,03 | — | — | 68,0 | — | — | 3,40 |
| basse : écart à la grille, médiane (ms) | 0,00 | — | — | 10,0 | — | — | 2,12 |
| comping : écart à la grille, écart type (ms) | 35,1 | 40,5 | — | 77,4 | — | — | 2,03 |
| comping : écart à la grille, médiane (ms) | 0,00 | 0,00 | — | 0,00 | — | — | 0,00 |
| batterie : écart à la grille, écart type (ms) | 31,7 | — | — | 66,9 | — | — | 3,16 |
| batterie : écart à la grille, médiane (ms) | 0,00 | — | — | 6,41 | — | — | 0,82 |
| kick : écart médian à la grille (ms) | -35,0 | — | — | 20,0 | — | — | 4,00 |
| snare : écart médian à la grille (ms) | 0,00 | — | — | 15,6 | — | — | 1,56 |
| hat_closed : écart médian à la grille (ms) | — | — | — | 2,90 | — | — | — |
| basse − grosse caisse, médiane (ms) | — | 0,00 | — | -2,27 | — | — | — |
| basse − grosse caisse, écart type (ms) | — | 9,97 | — | 55,1 | — | — | — |
| comping − caisse claire, médiane (ms) | 0,00 | 0,00 | — | 8,33 | — | — | 0,91 |
| comping − caisse claire, écart type (ms) | 9,51 | 30,2 | — | 58,7 | — | — | 2,98 |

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

## `afrocuban` — profil `gmd_afrocuban`

Distance moyenne **1,39** (grille par défaut), 1,37 (grille utilisateur). Tempos générés 89–170 BPM, 6 graines sur 16 détectées ternaires. Percussion hors rôles GMD : 66 % des coups (hauteurs 56, 73, 62, 74, 63, 60, 75, 70, 61, 82, 64, 65). Accords du moteur non analysés : 0.

### Distance par couche et par source

| couche | `gmd` | `groove2groove` | `lmd` | couche | grille utilisateur |
|---|---|---|---|---|---|
| basse | — | 0,79 (19) | 2,04 (19) | **1,42** | 1,40 |
| comping | — | 0,87 (25) | 1,52 (25) | **1,19** | 1,23 |
| batterie | 1,57 (28) | 2,16 (28) | 2,55 (28) | **2,10** | 2,10 |
| mise en place, tempo, swing | 1,26 (9) | 0,97 (10) | 0,31 (4) | **0,85** | 0,77 |
| harmonie | — | — | — | **—** | — |

Entre parenthèses : nombre de métriques comparées à cette source.

### Les plus grands écarts

1. **batterie — vélocité moyenne : hat_pedal** (écart : 6,49 × l'écart typique entre deux styles) : généré 23,1 MIDI, cible 65,7 MIDI (gmd) ; valeur par source : gmd 65,7, groove2groove 87,2, lmd 83,0.
   Réglé par : `harmonium/profiles/gmd_afrocuban/percussion.toml` → `voices` (24 entrées (kick, hat_pedal, hat_closed, ride, ride_bell, snare…)) ; `harmonium/profiles/gmd_afrocuban/dynamics.toml` → `percussion_velocity` ([[0.0, 0.6], [0.5, 1.0], [1.0, 1.3]]).
2. **batterie — vélocité moyenne : ride** (écart : 5,74 × l'écart typique entre deux styles) : généré 29,5 MIDI, cible 60,3 MIDI (gmd) ; valeur par source : gmd 60,3, groove2groove 80,3, lmd 74,5.
   Réglé par : `harmonium/profiles/gmd_afrocuban/percussion.toml` → `voices` (24 entrées (kick, hat_pedal, hat_closed, ride, ride_bell, snare…)) ; `harmonium/profiles/gmd_afrocuban/dynamics.toml` → `percussion_velocity` ([[0.0, 0.6], [0.5, 1.0], [1.0, 1.3]]).
3. **batterie — coups par mesure : ride_bell** (écart : 5,05 × l'écart typique entre deux styles) : généré 0,12 coups, cible 0,10 coups (lmd) ; valeur par source : gmd 1,55, groove2groove 0,46, lmd 0,10.
   Réglé par : `harmonium/profiles/gmd_afrocuban/percussion.toml` → `patterns` (108 entrées) ; `harmonium/profiles/gmd_afrocuban/percussion.toml` → `phrases` (216 entrées) ; `harmonium/profiles/gmd_afrocuban/percussion.toml` → `voices` (24 entrées (kick, hat_pedal, hat_closed, ride, ride_bell, snare…)) ; `harmonium/profiles/gmd_afrocuban/dynamics.toml` → `percussion_intensity` ([[0.0, -1.0], [0.5, 0.0], [1.0, 1.0]]) ; `harmonium/profiles/gmd_afrocuban/dynamics.toml` → `density_percussion` ([[0.0, 0.0], [1.0, 0.0]]) ; `harmonium/profiles/gmd_afrocuban/session.toml` → `variants[group=kit]` (5 entrées (standard, room, power, jazz, balais)).
4. **basse — registre, étendue p5–p95** (écart : 4,85 × l'écart typique entre deux styles) : généré 10,0 demi-tons, cible 18,0 demi-tons (groove2groove) ; valeur par source : groove2groove 18,0, lmd 46,0.
   Réglé par : `harmonium/profiles/gmd_afrocuban/profile.toml` → `accompaniment.bass.low` (35) ; `harmonium/profiles/gmd_afrocuban/profile.toml` → `accompaniment.bass.high` (46) ; `harmonium/profiles/gmd_afrocuban/profile.toml` → `accompaniment.bass.walk_low` (28) ; `harmonium/profiles/gmd_afrocuban/profile.toml` → `accompaniment.bass.walk_high` (53).
5. **mise en place, tempo, swing — comping : écart à la grille, médiane** (écart : 4,52 × l'écart typique entre deux styles) : généré -16,1 ms, cible 0,00 ms (groove2groove) ; valeur par source : groove2groove 0,00.
   Réglé par : `harmonium/profiles/gmd_afrocuban/profile.toml` → `performance.tracks.Chords.offsets` (16 valeurs) ; `harmonium/profiles/gmd_afrocuban/profile.toml` → `performance.tracks.Chords.jitter` (0.02).

Grille utilisateur, plus grands écarts : batterie — vélocité moyenne : hat_pedal (6,45) ; comping — tierce et septième ensemble (6,32) ; batterie — vélocité moyenne : ride (5,58) ; batterie — coups par mesure : ride_bell (5,28) ; basse — registre, étendue p5–p95 (5,07).

### Métriques : généré et références (grille par défaut)

Cellules : valeur de la source ; `d x` = distance de la distribution ou du vecteur au généré ; « écart » = moyenne des écarts normalisés sur les sources.


**basse**

| métrique | généré | `groove2groove` | `lmd` | écart |
|---|---|---|---|---|
| notes par mesure (moyenne) (notes) | 4,40 | 3,86 | 5,82 | 0,81 |
| probabilité d'attaque par pas | vecteur | d 0,10 | d 0,22 | 1,14 |
| mesures couvertes par les motifs x/. de la banque | 0,16 | 0,40 | 0,64 | 1,63 |
| répétition du rythme (retards 1, 2, 4, 8) | vecteur | d 0,09 | d 0,50 | 1,44 |
| répétition rythme + contour (retards 1, 2, 4, 8) | vecteur | d 0,01 | d 0,42 | 1,13 |
| degrés au premier temps | distribution | d 0,33 | d 0,51 | 2,21 |
| degrés aux autres temps | distribution | d 0,38 | d 0,30 | 1,48 |
| degrés hors temps | distribution | d 0,33 | d 0,50 | 2,21 |
| intervalle à la fondamentale | distribution | d 0,20 | d 0,17 | 1,02 |
| approche de l'accord suivant | distribution | d 0,47 | d 0,64 | 3,44 |
| arrivée sur un changement d'accord | distribution | d 0,47 | d 0,59 | 2,25 |
| intervalles mélodiques | distribution | d 0,23 | d 0,33 | 0,92 |
| registre, médiane (MIDI) | 41,0 | 37,0 | 41,0 | 0,53 |
| registre, étendue p5–p95 (demi-tons) | 10,0 | 18,0 | 46,0 | 2,88 |
| durée médiane (temps) | 0,50 | 0,70 | 0,34 | 0,84 |
| durée / temps jusqu'à l'attaque suivante, médiane | 0,91 | 0,87 | 0,71 | 1,18 |
| part de notes détachées (< 0,5) | 0,09 | 0,06 | 0,27 | 1,75 |
| vélocité moyenne (MIDI) | 85,0 | 83,6 | 99,1 | 0,81 |
| vélocité, écart type (MIDI) | 12,6 | 12,3 | 24,0 | 1,43 |

**comping**

| métrique | généré | `groove2groove` | `lmd` | écart |
|---|---|---|---|---|
| attaques par mesure (moyenne) (attaques) | 4,44 | 6,45 | 8,36 | 0,88 |
| probabilité d'attaque par pas | vecteur | d 0,13 | d 0,32 | 1,08 |
| mesures couvertes par les motifs x/. de la banque | 0,24 | 0,27 | 0,56 | 1,03 |
| part d'attaques hors temps | 0,49 | 0,65 | 0,56 | 1,24 |
| part d'anticipations (dernière croche) | 0,08 | 0,12 | 0,13 | 2,11 |
| répétition du rythme (retards 1, 2, 4, 8) | vecteur | d 0,14 | d 0,30 | 1,08 |
| répétition rythme + classes de hauteur (retards 1, 2, 4, 8) | vecteur | d 0,07 | d 0,11 | 1,02 |
| notes par attaque | distribution | d 0,62 | d 0,63 | 2,68 |
| étendue d'un voicing, médiane (demi-tons) | 15,0 | 12,0 | 9,00 | 1,16 |
| attaques multi-notes dans les empilements les plus vus de la banque | 0,01 | 0,43 | 0,49 | 1,45 |
| tierce présente | 0,86 | 0,48 | 0,65 | 3,38 |
| septième présente | 0,32 | 0,39 | 0,21 | 0,92 |
| fondamentale présente | 0,46 | 0,43 | 0,62 | 1,13 |
| tierce et septième ensemble | 0,30 | 0,22 | 0,11 | 1,84 |
| tension diatonique présente | 0,10 | 0,11 | 0,13 | 0,42 |
| intervalles à la fondamentale présents | distribution | d 0,50 | d 0,46 | 1,15 |
| registre moyen d'un voicing, médiane (MIDI) | 64,5 | 64,0 | 60,7 | 0,36 |
| note la plus grave, médiane (MIDI) | 57,0 | 57,0 | 56,0 | 0,09 |
| note la plus aiguë, médiane (MIDI) | 71,0 | 69,0 | 67,0 | 0,45 |
| durée médiane (temps) | 0,50 | 0,42 | 0,29 | 1,06 |
| durée / écart à l'attaque suivante, médiane | 0,50 | 0,89 | 0,87 | 2,62 |
| part d'attaques détachées (< 0,5) | 0,32 | 0,16 | 0,28 | 1,00 |
| vélocité moyenne (MIDI) | 64,9 | 65,5 | 92,5 | 1,73 |
| vélocité, écart type (MIDI) | 12,8 | 15,0 | 22,9 | 2,39 |
| notes fantômes (< 60 % de la médiane) | 0,02 | 0,02 | 0,02 | 0,11 |

**batterie**

| métrique | généré | `gmd` | `groove2groove` | `lmd` | écart |
|---|---|---|---|---|---|
| coups par mesure : kick (coups) | 1,78 | 3,92 | 1,89 | 2,96 | 1,01 |
| coups par mesure : snare (coups) | 1,80 | 4,32 | 0,75 | 1,96 | 0,97 |
| coups par mesure : sidestick (coups) | 1,16 | 1,11 | 0,60 | 0,60 | 1,00 |
| coups par mesure : hat_closed (coups) | 0,65 | 1,20 | 2,25 | 5,15 | 1,15 |
| coups par mesure : hat_pedal (coups) | 2,65 | 3,99 | 1,52 | 1,15 | 3,09 |
| coups par mesure : hat_open (coups) | 0,02 | 0,23 | 0,25 | 0,53 | 1,25 |
| coups par mesure : ride (coups) | 0,85 | 3,46 | 0,87 | 0,17 | 1,25 |
| coups par mesure : ride_bell (coups) | 0,12 | 1,55 | 0,46 | 0,10 | 2,35 |
| coups par mesure : crash (coups) | 0,00 | 0,12 | 0,02 | 0,50 | 1,66 |
| coups par mesure : tom (coups) | 0,11 | 1,77 | 0,72 | 0,77 | 2,31 |
| probabilité par pas : kick | vecteur | d 0,20 | d 0,11 | d 0,20 | 1,36 |
| probabilité par pas : snare | vecteur | d 0,15 | d 0,10 | d 0,12 | 0,97 |
| probabilité par pas : hat_closed | vecteur | d 0,06 | d 0,08 | d 0,33 | 0,85 |
| probabilité par pas : hat_pedal | vecteur | d 0,14 | d 0,09 | d 0,08 | 1,62 |
| probabilité par pas : hat_open | vecteur | d 0,02 | d 0,01 | d 0,04 | 0,88 |
| probabilité par pas : ride | vecteur | d 0,16 | d 0,03 | d 0,04 | 1,42 |
| rôle qui porte la pulsation | distribution | d 0,27 | d 0,40 | d 0,59 | 1,11 |
| figure de la pulsation | distribution | d 0,36 | d 0,37 | d 0,30 | 1,11 |
| mesures couvertes par les motifs de grosse caisse de la banque | 0,29 | 0,52 | 0,78 | 0,68 | 1,69 |
| mesures couvertes par les motifs de caisse claire de la banque | 0,15 | 0,16 | 0,84 | 0,77 | 1,71 |
| mesures couvertes par les couples grosse caisse / caisse claire de la banque | 0,05 | 0,03 | 0,51 | 0,39 | 1,07 |
| répétition du couple grosse caisse / caisse claire (retards 1, 2, 4, 8) | vecteur | d 0,08 | d 0,51 | d 0,58 | 2,23 |
| vélocité moyenne : kick (MIDI) | 41,5 | 42,9 | 72,8 | 104 | 2,14 |
| vélocité moyenne : snare (MIDI) | 30,1 | 58,6 | 77,0 | 75,2 | 3,36 |
| vélocité moyenne : hat_closed (MIDI) | 40,1 | 56,0 | 74,3 | 93,7 | 3,38 |
| vélocité moyenne : hat_pedal (MIDI) | 23,1 | 65,7 | 87,2 | 83,0 | 4,00 |
| vélocité moyenne : hat_open (MIDI) | — | 67,1 | 82,5 | 78,8 | — |
| vélocité moyenne : ride (MIDI) | 29,5 | 60,3 | 80,3 | 74,5 | 4,00 |
| vélocité moyenne : crash (MIDI) | — | 94,9 | 83,2 | 74,2 | — |
| vélocité moyenne : tom (MIDI) | 49,7 | 90,7 | 70,5 | 72,9 | 2,87 |

**mise en place, tempo, swing**

| métrique | généré | `gmd` | `groove2groove` | `lmd` | écart |
|---|---|---|---|---|---|
| tempo, médiane (BPM) | 135 | 110 | 125 | 135 | 0,53 |
| graines dans la plage p10–p90 de la référence | 0,31 | 0,80 | 0,80 | 0,80 | 1,10 |
| position de la croche retardée, médiane | 0,50 | 0,64 | 0,50 | 0,50 | 0,70 |
| pièces en grille ternaire | 0,38 | 0,29 | 0,00 | 0,22 | 0,61 |
| comping : écart à la grille, écart type (ms) | 27,3 | — | 14,9 | — | 1,06 |
| comping : écart à la grille, médiane (ms) | -16,1 | — | 0,00 | — | 4,00 |
| batterie : écart à la grille, écart type (ms) | 24,6 | 25,4 | — | — | 0,07 |
| batterie : écart à la grille, médiane (ms) | -16,1 | -19,3 | — | — | 0,41 |
| kick : écart médian à la grille (ms) | 0,00 | -15,0 | — | — | 1,57 |
| snare : écart médian à la grille (ms) | -20,7 | -18,1 | — | — | 0,26 |
| hat_closed : écart médian à la grille (ms) | 0,00 | -19,2 | — | — | 2,93 |
| basse − grosse caisse, médiane (ms) | 0,00 | — | 0,00 | — | 0,00 |
| basse − grosse caisse, écart type (ms) | 1,43 | — | 7,32 | — | 0,55 |
| comping − caisse claire, médiane (ms) | -1,53 | — | 0,00 | — | 0,34 |
| comping − caisse claire, écart type (ms) | 12,1 | — | 14,8 | — | 0,25 |

## `bossa` — profil `gmd_latin_brazilian_bossa`

Distance moyenne **1,34** (grille par défaut), 1,18 (grille utilisateur). Tempos générés 104–176 BPM, 0 graines sur 16 détectées ternaires. Percussion hors rôles GMD : 0 % des coups. Accords du moteur non analysés : 0.

### Distance par couche et par source

| couche | `groove2groove` | `guitarset` | `lmd` | `pdmx` | `rwc` | couche | grille utilisateur |
|---|---|---|---|---|---|---|---|
| basse | 0,84 (19) | — | 1,00 (19) | 1,01 (19) | 0,85 (19) | **0,92** | 0,92 |
| comping | 0,91 (25) | 1,03 (22) | 1,19 (25) | 0,93 (25) | 1,16 (25) | **1,05** | 0,97 |
| batterie | 1,70 (28) | — | 2,33 (28) | 2,00 (27) | — | **2,01** | 2,02 |
| mise en place, tempo, swing | 0,91 (10) | 1,35 (6) | 0,18 (4) | 0,71 (4) | — | **0,79** | 0,79 |
| harmonie | — | — | 1,96 (13) | — | 1,96 (13) | **1,96** | — |

Entre parenthèses : nombre de métriques comparées à cette source.

### Les plus grands écarts

1. **harmonie — répétition de l'accord à 16 mesures** (écart : 8,47 × l'écart typique entre deux styles) : généré 1,00, cible 0,41 (rwc) ; valeur par source : lmd 0,21, rwc 0,41.
   Réglé par : `harmonium/profiles/gmd_latin_brazilian_bossa/profile.toml` → `harmony` (table de 3 champs) ; `harmonium/profiles/gmd_latin_brazilian_bossa/profile.toml` → `harmony.parts.Grille` (table de 2 champs).
2. **mise en place, tempo, swing — comping : écart à la grille, médiane** (écart : 4,64 × l'écart typique entre deux styles) : généré -10,7 ms, cible 3,85 ms (groove2groove) ; valeur par source : groove2groove 3,85, guitarset 7,87.
   Réglé par : `harmonium/profiles/gmd_latin_brazilian_bossa/profile.toml` → `performance.tracks.Chords.offsets` (16 valeurs) ; `harmonium/profiles/gmd_latin_brazilian_bossa/profile.toml` → `performance.tracks.Chords.jitter` (0.02).
3. **harmonie — répétition de l'accord à 8 mesures** (écart : 4,28 × l'écart typique entre deux styles) : généré 0,62, cible 0,27 (lmd) ; valeur par source : lmd 0,27, rwc 0,20.
   Réglé par : `harmonium/profiles/gmd_latin_brazilian_bossa/profile.toml` → `harmony` (table de 3 champs) ; `harmonium/profiles/gmd_latin_brazilian_bossa/profile.toml` → `harmony.parts.Grille` (table de 2 champs).
4. **batterie — probabilité par pas : ride** (écart : 3,94 × l'écart typique entre deux styles) : écart moyen 0,18 vs groove2groove ; plus grands écarts : pas 6 : généré 0,64 pour cible 0,20; pas 0 : généré 0,66 pour cible 0,24; pas 4 : généré 0,64 pour cible 0,24.
   Réglé par : `harmonium/profiles/gmd_latin_brazilian_bossa/percussion.toml` → `patterns` (9 entrées) ; `harmonium/profiles/gmd_latin_brazilian_bossa/percussion.toml` → `phrases` (30 entrées) ; `harmonium/profiles/gmd_latin_brazilian_bossa/percussion.toml` → `voices` (8 entrées (kick, sidestick, snare, hat, pedal, ride…)) ; `harmonium/profiles/gmd_latin_brazilian_bossa/dynamics.toml` → `percussion_intensity` ([[0.0, -1.0], [0.5, 0.0], [1.0, 1.0]]) ; `harmonium/profiles/gmd_latin_brazilian_bossa/dynamics.toml` → `density_percussion` ([[0.0, 0.0], [1.0, 0.0]]) ; `harmonium/profiles/gmd_latin_brazilian_bossa/session.toml` → `variants[group=kit]` (4 entrées (standard, room, jazz, balais)).
5. **batterie — coups par mesure : hat_pedal** (écart : 3,92 × l'écart typique entre deux styles) : généré 2,07 coups, cible 0,97 coups (groove2groove) ; valeur par source : groove2groove 0,97, lmd 0,21, pdmx 0,00.
   Réglé par : `harmonium/profiles/gmd_latin_brazilian_bossa/percussion.toml` → `patterns` (9 entrées) ; `harmonium/profiles/gmd_latin_brazilian_bossa/percussion.toml` → `phrases` (30 entrées) ; `harmonium/profiles/gmd_latin_brazilian_bossa/percussion.toml` → `voices` (8 entrées (kick, sidestick, snare, hat, pedal, ride…)) ; `harmonium/profiles/gmd_latin_brazilian_bossa/dynamics.toml` → `percussion_intensity` ([[0.0, -1.0], [0.5, 0.0], [1.0, 1.0]]) ; `harmonium/profiles/gmd_latin_brazilian_bossa/dynamics.toml` → `density_percussion` ([[0.0, 0.0], [1.0, 0.0]]) ; `harmonium/profiles/gmd_latin_brazilian_bossa/session.toml` → `variants[group=kit]` (4 entrées (standard, room, jazz, balais)).

Grille utilisateur, plus grands écarts : mise en place, tempo, swing — comping : écart à la grille, médiane (4,74) ; batterie — coups par mesure : hat_pedal (3,89) ; batterie — probabilité par pas : ride (3,60) ; batterie — coups par mesure : ride (3,56) ; batterie — répétition du couple grosse caisse / caisse claire (retards 1, 2, 4, 8) (3,41).

### Métriques : généré et références (grille par défaut)

Cellules : valeur de la source ; `d x` = distance de la distribution ou du vecteur au généré ; « écart » = moyenne des écarts normalisés sur les sources.


**basse**

| métrique | généré | `groove2groove` | `lmd` | `pdmx` | `rwc` | écart |
|---|---|---|---|---|---|---|
| notes par mesure (moyenne) (notes) | 3,96 | 3,48 | 4,20 | 3,53 | 3,95 | 0,24 |
| probabilité d'attaque par pas | vecteur | d 0,05 | d 0,06 | d 0,07 | d 0,06 | 0,44 |
| mesures couvertes par les motifs x/. de la banque | 0,72 | 0,82 | 0,66 | 0,57 | 0,77 | 0,58 |
| répétition du rythme (retards 1, 2, 4, 8) | vecteur | d 0,26 | d 0,41 | d 0,44 | d 0,35 | 1,75 |
| répétition rythme + contour (retards 1, 2, 4, 8) | vecteur | d 0,06 | d 0,25 | d 0,24 | d 0,17 | 0,94 |
| degrés au premier temps | distribution | d 0,31 | d 0,29 | d 0,52 | d 0,22 | 1,75 |
| degrés aux autres temps | distribution | d 0,20 | d 0,35 | d 0,37 | d 0,20 | 1,23 |
| degrés hors temps | distribution | d 0,41 | d 0,49 | d 0,41 | d 0,36 | 2,20 |
| intervalle à la fondamentale | distribution | d 0,19 | d 0,21 | d 0,26 | d 0,19 | 1,14 |
| approche de l'accord suivant | distribution | d 0,26 | d 0,23 | d 0,36 | d 0,24 | 1,69 |
| arrivée sur un changement d'accord | distribution | d 0,40 | d 0,30 | d 0,57 | d 0,27 | 1,64 |
| intervalles mélodiques | distribution | d 0,32 | d 0,38 | d 0,39 | d 0,34 | 1,16 |
| registre, médiane (MIDI) | 36,0 | 36,0 | 37,0 | 38,0 | 36,0 | 0,20 |
| registre, étendue p5–p95 (demi-tons) | 17,0 | 15,0 | 20,0 | 14,2 | 18,0 | 0,49 |
| durée médiane (temps) | 0,50 | 0,95 | 0,52 | 0,50 | 0,50 | 0,55 |
| durée / temps jusqu'à l'attaque suivante, médiane | 1,00 | 0,85 | 0,94 | 1,00 | 0,83 | 0,94 |
| part de notes détachées (< 0,5) | 0,00 | 0,10 | 0,17 | 0,11 | 0,13 | 2,15 |
| vélocité moyenne (MIDI) | 83,6 | 77,2 | 92,8 | 73,0 | 93,0 | 0,93 |
| vélocité, écart type (MIDI) | 12,2 | 11,3 | 15,4 | 13,8 | 13,4 | 0,42 |

**comping**

| métrique | généré | `groove2groove` | `guitarset` | `lmd` | `pdmx` | `rwc` | écart |
|---|---|---|---|---|---|---|---|
| attaques par mesure (moyenne) (attaques) | 3,75 | 5,73 | 6,02 | 6,96 | 3,87 | 6,12 | 0,59 |
| probabilité d'attaque par pas | vecteur | d 0,14 | d 0,15 | d 0,19 | d 0,08 | d 0,16 | 0,70 |
| mesures couvertes par les motifs x/. de la banque | 0,26 | 0,54 | 0,37 | 0,53 | 0,33 | 0,67 | 1,47 |
| part d'attaques hors temps | 0,47 | 0,55 | 0,55 | 0,60 | 0,48 | 0,47 | 0,69 |
| part d'anticipations (dernière croche) | 0,15 | 0,14 | 0,12 | 0,16 | 0,12 | 0,13 | 1,05 |
| répétition du rythme (retards 1, 2, 4, 8) | vecteur | d 0,14 | d 0,12 | d 0,12 | d 0,09 | d 0,18 | 0,65 |
| répétition rythme + classes de hauteur (retards 1, 2, 4, 8) | vecteur | d 0,04 | d 0,02 | d 0,03 | d 0,08 | d 0,16 | 0,71 |
| notes par attaque | distribution | d 0,44 | d 0,39 | d 0,38 | d 0,29 | d 0,29 | 1,54 |
| étendue d'un voicing, médiane (demi-tons) | 8,00 | 3,00 | 5,00 | 12,0 | 9,00 | 6,00 | 0,77 |
| attaques multi-notes dans les empilements les plus vus de la banque | 0,40 | 0,57 | 0,63 | 0,25 | 0,58 | 0,78 | 1,13 |
| tierce présente | 0,69 | 0,45 | 0,45 | 0,60 | 0,55 | 0,46 | 2,55 |
| septième présente | 0,66 | 0,36 | 0,05 | 0,33 | 0,46 | 0,45 | 2,85 |
| fondamentale présente | 0,51 | 0,41 | 0,59 | 0,58 | 0,58 | 0,49 | 0,79 |
| tierce et septième ensemble | 0,51 | 0,26 | 0,04 | 0,26 | 0,36 | 0,34 | 2,99 |
| tension diatonique présente | 0,29 | 0,12 | 0,31 | 0,14 | 0,28 | 0,16 | 1,87 |
| intervalles à la fondamentale présents | distribution | d 0,60 | d 0,58 | d 0,42 | d 0,36 | d 0,56 | 1,21 |
| registre moyen d'un voicing, médiane (MIDI) | 60,0 | 59,0 | 56,3 | 56,5 | 60,0 | 59,0 | 0,30 |
| note la plus grave, médiane (MIDI) | 56,0 | 55,0 | 52,0 | 46,0 | 55,0 | 54,0 | 0,65 |
| note la plus aiguë, médiane (MIDI) | 64,0 | 62,0 | 60,0 | 66,0 | 66,0 | 65,0 | 0,33 |
| durée médiane (temps) | 0,75 | 0,78 | 0,61 | 0,31 | 0,50 | 0,44 | 1,72 |
| durée / écart à l'attaque suivante, médiane | 0,75 | 1,07 | 1,01 | 0,84 | 0,95 | 0,50 | 1,55 |
| part d'attaques détachées (< 0,5) | 0,19 | 0,15 | 0,13 | 0,22 | 0,18 | 0,39 | 0,72 |
| vélocité moyenne (MIDI) | 68,7 | 55,5 | — | 71,4 | 87,1 | 76,1 | 1,27 |
| vélocité, écart type (MIDI) | 15,1 | 13,4 | — | 21,4 | 16,5 | 16,8 | 1,09 |
| notes fantômes (< 60 % de la médiane) | 0,02 | 0,02 | — | 0,06 | 0,07 | 0,02 | 1,34 |

**batterie**

| métrique | généré | `groove2groove` | `lmd` | `pdmx` | écart |
|---|---|---|---|---|---|
| coups par mesure : kick (coups) | 4,42 | 2,90 | 3,28 | 3,06 | 1,18 |
| coups par mesure : snare (coups) | 0,33 | 2,05 | 1,21 | 0,49 | 0,72 |
| coups par mesure : sidestick (coups) | 1,36 | 1,69 | 2,16 | 1,68 | 1,24 |
| coups par mesure : hat_closed (coups) | 2,58 | 2,94 | 5,29 | 3,84 | 0,75 |
| coups par mesure : hat_pedal (coups) | 2,07 | 0,97 | 0,21 | 0,00 | 3,52 |
| coups par mesure : hat_open (coups) | 0,00 | 0,04 | 0,20 | 0,03 | 0,36 |
| coups par mesure : ride (coups) | 4,52 | 1,79 | 1,15 | 0,27 | 3,63 |
| coups par mesure : ride_bell (coups) | 0,00 | 0,13 | 0,17 | 0,00 | 0,85 |
| coups par mesure : crash (coups) | 0,00 | 0,01 | 0,52 | 0,17 | 1,80 |
| coups par mesure : tom (coups) | 0,25 | 0,23 | 0,55 | 0,21 | 0,28 |
| probabilité par pas : kick | vecteur | d 0,12 | d 0,13 | d 0,12 | 1,00 |
| probabilité par pas : snare | vecteur | d 0,13 | d 0,09 | d 0,04 | 0,65 |
| probabilité par pas : hat_closed | vecteur | d 0,04 | d 0,19 | d 0,08 | 0,57 |
| probabilité par pas : hat_pedal | vecteur | d 0,11 | d 0,13 | d 0,13 | 1,93 |
| probabilité par pas : hat_open | vecteur | d 0,00 | d 0,01 | d 0,00 | 0,21 |
| probabilité par pas : ride | vecteur | d 0,18 | d 0,21 | d 0,27 | 3,65 |
| rôle qui porte la pulsation | distribution | d 0,31 | d 0,48 | d 0,56 | 1,20 |
| figure de la pulsation | distribution | d 0,25 | d 0,45 | d 0,18 | 0,94 |
| mesures couvertes par les motifs de grosse caisse de la banque | 0,38 | 0,88 | 0,87 | 0,77 | 1,86 |
| mesures couvertes par les motifs de caisse claire de la banque | 0,44 | 0,79 | 0,81 | 0,53 | 1,69 |
| mesures couvertes par les couples grosse caisse / caisse claire de la banque | 0,04 | 0,57 | 0,56 | 0,03 | 1,45 |
| répétition du couple grosse caisse / caisse claire (retards 1, 2, 4, 8) | vecteur | d 0,50 | d 0,61 | d 0,65 | 3,38 |
| vélocité moyenne : kick (MIDI) | 46,3 | 59,5 | 90,4 | 77,8 | 2,20 |
| vélocité moyenne : snare (MIDI) | 40,9 | 61,1 | 82,7 | 74,2 | 2,66 |
| vélocité moyenne : hat_closed (MIDI) | 72,0 | 66,2 | 78,7 | 75,2 | 0,70 |
| vélocité moyenne : hat_pedal (MIDI) | 72,9 | 59,3 | 67,6 | — | 1,10 |
| vélocité moyenne : hat_open (MIDI) | — | 64,7 | 66,5 | — | — |
| vélocité moyenne : ride (MIDI) | 90,9 | 63,9 | 64,1 | 78,0 | 3,02 |
| vélocité moyenne : crash (MIDI) | — | 56,5 | 60,1 | 78,8 | — |
| vélocité moyenne : tom (MIDI) | 60,3 | 56,7 | 70,3 | 79,0 | 1,12 |

**mise en place, tempo, swing**

| métrique | généré | `groove2groove` | `guitarset` | `lmd` | `pdmx` | écart |
|---|---|---|---|---|---|---|
| tempo, médiane (BPM) | 128 | 130 | 139 | 120 | 150 | 0,48 |
| graines dans la plage p10–p90 de la référence | 0,56 | 0,80 | 0,80 | 0,80 | 0,80 | 1,01 |
| position de la croche retardée, médiane | 0,49 | 0,50 | 0,54 | 0,50 | 0,50 | 0,30 |
| pièces en grille ternaire | 0,00 | 0,00 | 0,11 | 0,00 | 0,00 | 0,08 |
| comping : écart à la grille, écart type (ms) | 7,92 | 16,9 | 23,9 | — | — | 1,06 |
| comping : écart à la grille, médiane (ms) | -10,7 | 3,85 | 7,87 | — | — | 4,00 |
| basse − grosse caisse, médiane (ms) | 0,00 | 0,00 | — | — | — | 0,00 |
| basse − grosse caisse, écart type (ms) | 1,36 | 4,31 | — | — | — | 0,28 |
| comping − caisse claire, médiane (ms) | -3,50 | 3,57 | — | — | — | 1,55 |
| comping − caisse claire, écart type (ms) | 7,62 | 16,0 | — | — | — | 0,80 |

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

Distance moyenne **1,32** (grille par défaut), 1,10 (grille utilisateur). Tempos générés 78–133 BPM, 16 graines sur 16 détectées ternaires. Percussion hors rôles GMD : 0 % des coups. Accords du moteur non analysés : 0.

### Distance par couche et par source

| couche | `gmd` | `groove2groove` | `lmd` | `pdmx` | couche | grille utilisateur |
|---|---|---|---|---|---|---|
| basse | — | 1,26 (19) | 1,36 (19) | — | **1,31** | 1,28 |
| comping | — | 1,18 (25) | 1,22 (25) | 1,33 (19) | **1,24** | 1,25 |
| batterie | 1,31 (28) | 1,56 (28) | 1,60 (28) | — | **1,49** | 1,38 |
| mise en place, tempo, swing | 0,60 (9) | 0,28 (4) | 0,47 (4) | — | **0,45** | 0,50 |
| harmonie | — | — | 2,12 (13) | — | **2,12** | — |

Entre parenthèses : nombre de métriques comparées à cette source.

### Les plus grands écarts

1. **comping — tierce et septième ensemble** (écart : 6,19 × l'écart typique entre deux styles) : généré 0,72, cible 0,34 (groove2groove) ; valeur par source : groove2groove 0,34, lmd 0,19.
   Réglé par : `harmonium/profiles/gmd_blues_shuffle/profile.toml` → `accompaniment.chords.voicing` ('guide_tones') ; `harmonium/profiles/gmd_blues_shuffle/profile.toml` → `accompaniment.chords.color` (table de 4 champs) ; `harmonium/profiles/gmd_blues_shuffle/profile.toml` → `accompaniment.chords.spread.up_note_count` (3) ; `harmonium/profiles/gmd_blues_shuffle/profile.toml` → `accompaniment.chords.spread.max_spread_ratio` (0.4).
2. **harmonie — part d'accords de dominante** (écart : 5,08 × l'écart typique entre deux styles) : généré 0,93, cible 0,18 (lmd) ; valeur par source : lmd 0,18.
   Réglé par : `harmonium/profiles/gmd_blues_shuffle/profile.toml` → `harmony` (table de 3 champs).
3. **harmonie — durée des accords (mesures par accord)** (écart : 5,03 × l'écart typique entre deux styles) : écart moyen 0,71 vs lmd ; plus grands écarts : classe demi_mesure : généré 0,00 pour cible 0,71; classe 1 : généré 0,68 pour cible 0,19; classe 2 : généré 0,28 pour cible 0,09.
   Réglé par : `harmonium/profiles/gmd_blues_shuffle/profile.toml` → `harmony` (table de 3 champs).
4. **comping — septième présente** (écart : 4,94 × l'écart typique entre deux styles) : généré 0,86, cible 0,44 (groove2groove) ; valeur par source : groove2groove 0,44, lmd 0,28.
   Réglé par : `harmonium/profiles/gmd_blues_shuffle/profile.toml` → `accompaniment.chords.voicing` ('guide_tones') ; `harmonium/profiles/gmd_blues_shuffle/profile.toml` → `accompaniment.chords.color` (table de 4 champs) ; `harmonium/profiles/gmd_blues_shuffle/profile.toml` → `accompaniment.chords.spread.up_note_count` (3) ; `harmonium/profiles/gmd_blues_shuffle/profile.toml` → `accompaniment.chords.spread.max_spread_ratio` (0.4).
5. **harmonie — part de dominantes secondaires** (écart : 3,75 × l'écart typique entre deux styles) : généré 0,23, cible 0,03 (lmd) ; valeur par source : lmd 0,03.
   Réglé par : `harmonium/profiles/gmd_blues_shuffle/profile.toml` → `harmony` (table de 3 champs).

Grille utilisateur, plus grands écarts : comping — tierce et septième ensemble (4,29) ; comping — tierce présente (4,00) ; mise en place, tempo, swing — batterie : écart à la grille, écart type (3,15) ; batterie — vélocité moyenne : hat_closed (3,06) ; comping — part d'attaques détachées (< 0,5) (2,58).

### Métriques : généré et références (grille par défaut)

Cellules : valeur de la source ; `d x` = distance de la distribution ou du vecteur au généré ; « écart » = moyenne des écarts normalisés sur les sources.


**basse**

| métrique | généré | `groove2groove` | `lmd` | écart |
|---|---|---|---|---|
| notes par mesure (moyenne) (notes) | 7,13 | 4,80 | 5,50 | 1,63 |
| probabilité d'attaque par pas | vecteur | d 0,20 | d 0,21 | 1,44 |
| mesures couvertes par les motifs x/. de la banque | 0,96 | 0,70 | 0,64 | 1,22 |
| répétition du rythme (retards 1, 2, 4, 8) | vecteur | d 0,22 | d 0,20 | 1,02 |
| répétition rythme + contour (retards 1, 2, 4, 8) | vecteur | d 0,05 | d 0,02 | 0,19 |
| degrés au premier temps | distribution | d 0,34 | d 0,33 | 1,74 |
| degrés aux autres temps | distribution | d 0,33 | d 0,42 | 1,64 |
| degrés hors temps | distribution | d 0,39 | d 0,40 | 2,07 |
| intervalle à la fondamentale | distribution | d 0,35 | d 0,38 | 1,95 |
| approche de l'accord suivant | distribution | d 0,28 | d 0,26 | 1,69 |
| arrivée sur un changement d'accord | distribution | d 0,36 | d 0,34 | 1,49 |
| intervalles mélodiques | distribution | d 0,45 | d 0,40 | 1,37 |
| registre, médiane (MIDI) | 41,0 | 36,0 | 38,0 | 1,06 |
| registre, étendue p5–p95 (demi-tons) | 18,0 | 15,0 | 31,0 | 1,76 |
| durée médiane (temps) | 0,64 | 0,48 | 0,49 | 0,73 |
| durée / temps jusqu'à l'attaque suivante, médiane | 1,00 | 0,78 | 0,88 | 1,67 |
| part de notes détachées (< 0,5) | 0,01 | 0,12 | 0,16 | 2,24 |
| vélocité moyenne (MIDI) | 88,3 | 78,3 | 95,0 | 0,87 |
| vélocité, écart type (MIDI) | 10,2 | 15,0 | 17,2 | 1,43 |

**comping**

| métrique | généré | `groove2groove` | `lmd` | `pdmx` | écart |
|---|---|---|---|---|---|
| attaques par mesure (moyenne) (attaques) | 5,49 | 5,33 | 9,31 | 4,20 | 0,52 |
| probabilité d'attaque par pas | vecteur | d 0,07 | d 0,32 | d 0,20 | 0,96 |
| mesures couvertes par les motifs x/. de la banque | 0,75 | 0,55 | 0,62 | 0,19 | 0,66 |
| part d'attaques hors temps | 0,44 | 0,50 | 0,58 | 0,54 | 1,02 |
| part d'anticipations (dernière croche) | 0,12 | 0,10 | 0,09 | 0,10 | 0,94 |
| répétition du rythme (retards 1, 2, 4, 8) | vecteur | d 0,04 | d 0,13 | d 0,04 | 0,35 |
| répétition rythme + classes de hauteur (retards 1, 2, 4, 8) | vecteur | d 0,03 | d 0,05 | d 0,08 | 0,61 |
| notes par attaque | distribution | d 0,57 | d 0,65 | d 0,46 | 2,42 |
| étendue d'un voicing, médiane (demi-tons) | 8,00 | 7,00 | 8,00 | 8,00 | 0,09 |
| attaques multi-notes dans les empilements les plus vus de la banque | 0,26 | 0,50 | 0,42 | 0,95 | 1,03 |
| tierce présente | 0,84 | 0,53 | 0,66 | — | 3,23 |
| septième présente | 0,86 | 0,44 | 0,28 | — | 4,00 |
| fondamentale présente | 0,62 | 0,61 | 0,59 | — | 0,24 |
| tierce et septième ensemble | 0,72 | 0,34 | 0,19 | — | 4,00 |
| tension diatonique présente | 0,18 | 0,10 | 0,08 | — | 1,73 |
| intervalles à la fondamentale présents | distribution | d 0,90 | d 0,85 | — | 2,09 |
| registre moyen d'un voicing, médiane (MIDI) | 61,7 | 58,0 | 60,2 | 71,5 | 0,83 |
| note la plus grave, médiane (MIDI) | 57,0 | 53,0 | 55,0 | 70,0 | 1,14 |
| note la plus aiguë, médiane (MIDI) | 66,0 | 62,0 | 68,0 | 75,5 | 0,78 |
| durée médiane (temps) | 0,65 | 0,30 | 0,24 | 0,38 | 2,52 |
| durée / écart à l'attaque suivante, médiane | 0,98 | 0,65 | 0,79 | 0,94 | 1,29 |
| part d'attaques détachées (< 0,5) | 0,08 | 0,39 | 0,30 | 0,27 | 2,42 |
| vélocité moyenne (MIDI) | 73,8 | 61,1 | 78,7 | 84,3 | 1,15 |
| vélocité, écart type (MIDI) | 17,9 | 17,0 | 23,5 | 11,2 | 1,73 |
| notes fantômes (< 60 % de la médiane) | 0,04 | 0,03 | 0,05 | 0,00 | 1,20 |

**batterie**

| métrique | généré | `gmd` | `groove2groove` | `lmd` | écart |
|---|---|---|---|---|---|
| coups par mesure : kick (coups) | 3,43 | 4,98 | 3,45 | 3,25 | 0,51 |
| coups par mesure : snare (coups) | 6,17 | 8,02 | 2,48 | 1,99 | 2,52 |
| coups par mesure : sidestick (coups) | 0,09 | 0,16 | 0,13 | 0,67 | 0,59 |
| coups par mesure : hat_closed (coups) | 2,83 | 1,76 | 3,19 | 4,77 | 0,58 |
| coups par mesure : hat_pedal (coups) | 1,33 | 3,06 | 0,41 | 0,59 | 2,63 |
| coups par mesure : hat_open (coups) | 0,00 | 1,02 | 0,49 | 0,30 | 2,37 |
| coups par mesure : ride (coups) | 3,44 | 2,38 | 2,88 | 2,60 | 0,93 |
| coups par mesure : ride_bell (coups) | 0,00 | 0,11 | 0,05 | 0,01 | 0,48 |
| coups par mesure : crash (coups) | 0,00 | 0,24 | 0,05 | 0,41 | 1,82 |
| coups par mesure : tom (coups) | 1,37 | 0,84 | 0,15 | 0,22 | 2,29 |
| probabilité par pas : kick | vecteur | d 0,14 | d 0,08 | d 0,08 | 0,80 |
| probabilité par pas : snare | vecteur | d 0,10 | d 0,31 | d 0,35 | 1,95 |
| probabilité par pas : hat_closed | vecteur | d 0,10 | d 0,09 | d 0,16 | 0,65 |
| probabilité par pas : hat_pedal | vecteur | d 0,14 | d 0,08 | d 0,08 | 1,62 |
| probabilité par pas : hat_open | vecteur | d 0,10 | d 0,04 | d 0,02 | 1,96 |
| probabilité par pas : ride | vecteur | d 0,12 | d 0,11 | d 0,15 | 2,35 |
| rôle qui porte la pulsation | distribution | d 0,23 | d 0,22 | d 0,34 | 0,70 |
| figure de la pulsation | distribution | d 0,32 | d 0,16 | d 0,05 | 0,57 |
| mesures couvertes par les motifs de grosse caisse de la banque | 0,35 | 0,50 | 0,83 | 0,85 | 0,88 |
| mesures couvertes par les motifs de caisse claire de la banque | 0,24 | 0,38 | 0,75 | 0,78 | 1,87 |
| mesures couvertes par les couples grosse caisse / caisse claire de la banque | 0,00 | 0,19 | 0,46 | 0,53 | 1,52 |
| répétition du couple grosse caisse / caisse claire (retards 1, 2, 4, 8) | vecteur | d 0,05 | d 0,36 | d 0,37 | 1,50 |
| vélocité moyenne : kick (MIDI) | 82,3 | 49,7 | 68,5 | 88,5 | 1,30 |
| vélocité moyenne : snare (MIDI) | 84,0 | 55,2 | 73,6 | 92,3 | 1,32 |
| vélocité moyenne : hat_closed (MIDI) | 52,9 | 77,8 | 71,2 | 71,3 | 2,77 |
| vélocité moyenne : hat_pedal (MIDI) | 70,4 | 61,2 | 67,0 | 76,2 | 0,72 |
| vélocité moyenne : hat_open (MIDI) | — | 61,9 | 72,1 | 82,4 | — |
| vélocité moyenne : ride (MIDI) | 88,4 | 78,4 | 74,2 | 79,1 | 1,52 |
| vélocité moyenne : crash (MIDI) | — | 90,2 | 85,7 | 69,2 | — |
| vélocité moyenne : tom (MIDI) | 86,8 | 101 | 52,5 | 72,8 | 2,19 |

**mise en place, tempo, swing**

| métrique | généré | `gmd` | `groove2groove` | `lmd` | écart |
|---|---|---|---|---|---|
| tempo, médiane (BPM) | 113 | 112 | 120 | 78,5 | 0,64 |
| graines dans la plage p10–p90 de la référence | 0,88 | 0,80 | 0,80 | 0,80 | 0,47 |
| position de la croche retardée, médiane | 0,67 | 0,66 | 0,67 | 0,67 | 0,05 |
| pièces en grille ternaire | 1,00 | 0,60 | 1,00 | 1,00 | 0,40 |
| batterie : écart à la grille, écart type (ms) | 6,86 | 41,7 | — | — | 3,13 |
| batterie : écart à la grille, médiane (ms) | -10,0 | -8,65 | — | — | 0,18 |
| kick : écart médian à la grille (ms) | -14,9 | -6,70 | — | — | 0,86 |
| snare : écart médian à la grille (ms) | -10,1 | -5,80 | — | — | 0,43 |
| hat_closed : écart médian à la grille (ms) | -9,60 | -8,70 | — | — | 0,14 |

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

## `pop` — profil `gmd_pop`

Distance moyenne **1,25** (grille par défaut), 1,25 (grille utilisateur). Tempos générés 83–142 BPM, 0 graines sur 16 détectées ternaires. Percussion hors rôles GMD : 0 % des coups. Accords du moteur non analysés : 0.

### Distance par couche et par source

| couche | `gmd` | `groove2groove` | `lmd` | `pdmx` | `pop909` | `rwc` | `xmidi` | couche | grille utilisateur |
|---|---|---|---|---|---|---|---|---|---|
| basse | — | 0,82 (19) | 1,68 (19) | 1,09 (19) | — | 0,98 (19) | 1,22 (19) | **1,16** | 1,34 |
| comping | — | 1,31 (25) | 1,49 (25) | 1,17 (25) | 1,29 (25) | 1,42 (25) | 1,37 (25) | **1,34** | 1,48 |
| batterie | 0,82 (28) | 1,31 (28) | 1,62 (28) | 1,52 (28) | — | 1,62 (28) | 1,60 (28) | **1,42** | 1,31 |
| mise en place, tempo, swing | 0,32 (9) | 1,39 (6) | 0,56 (4) | 0,54 (4) | 1,33 (4) | 0,70 (4) | 1,16 (4) | **0,86** | 0,86 |
| harmonie | — | — | — | — | 1,49 (13) | — | — | **1,49** | — |

Entre parenthèses : nombre de métriques comparées à cette source.

### Les plus grands écarts

1. **comping — notes fantômes (< 60 % de la médiane)** (écart : 7,64 × l'écart typique entre deux styles) : généré 0,16, cible 0,07 (lmd) ; valeur par source : groove2groove 0,03, lmd 0,07, pdmx 0,01, pop909 0,03, rwc 0,01, xmidi 0,02.
   Réglé par : `harmonium/profiles/gmd_pop/profile.toml` → `accompaniment.chords.comping` (8 entrées).
2. **comping — tierce présente** (écart : 6,08 × l'écart typique entre deux styles) : généré 0,97, cible 0,61 (pdmx) ; valeur par source : groove2groove 0,55, lmd 0,54, pdmx 0,61, pop909 0,32, rwc 0,54, xmidi 0,58.
   Réglé par : `harmonium/profiles/gmd_pop/profile.toml` → `accompaniment.chords.voicing` ('close_triad') ; `harmonium/profiles/gmd_pop/profile.toml` → `accompaniment.chords.color` (table de 3 champs).
3. **batterie — coups par mesure : ride_bell** (écart : 4,60 × l'écart typique entre deux styles) : généré 0,72 coups, cible 0,46 coups (gmd) ; valeur par source : gmd 0,46, groove2groove 0,17, lmd 0,13, pdmx 0,05, rwc 0,15, xmidi 0,10.
   Réglé par : `harmonium/profiles/gmd_pop/percussion.toml` → `patterns` (20 entrées) ; `harmonium/profiles/gmd_pop/percussion.toml` → `phrases` (36 entrées) ; `harmonium/profiles/gmd_pop/percussion.toml` → `voices` (10 entrées (kick, bell, hat, pedal, ride, sidestick…)) ; `harmonium/profiles/gmd_pop/dynamics.toml` → `percussion_intensity` ([[0.0, -1.0], [0.5, 0.0], [1.0, 1.0]]) ; `harmonium/profiles/gmd_pop/dynamics.toml` → `density_percussion` ([[0.0, -1.0], [0.5, 0.0], [1.0, 1.0]]) ; `harmonium/profiles/gmd_pop/session.toml` → `variants[group=kit]` (4 entrées (standard, room, electronique, 808)).
4. **harmonie — durée des accords (mesures par accord)** (écart : 4,45 × l'écart typique entre deux styles) : écart moyen 0,63 vs pop909 ; plus grands écarts : classe demi_mesure : généré 0,00 pour cible 0,63; classe 1 : généré 0,94 pour cible 0,32; classe 4 : généré 0,01 pour cible 0,01.
   Réglé par : `harmonium/profiles/gmd_pop/profile.toml` → `harmony` (table de 4 champs).
5. **comping — fondamentale présente** (écart : 4,19 × l'écart typique entre deux styles) : généré 0,97, cible 0,68 (rwc) ; valeur par source : groove2groove 0,50, lmd 0,66, pdmx 0,65, pop909 0,55, rwc 0,68, xmidi 0,62.
   Réglé par : `harmonium/profiles/gmd_pop/profile.toml` → `accompaniment.chords.voicing` ('close_triad') ; `harmonium/profiles/gmd_pop/profile.toml` → `accompaniment.chords.color` (table de 3 champs).

Grille utilisateur, plus grands écarts : comping — tierce et septième ensemble (8,42) ; comping — tierce présente (6,25) ; comping — notes fantômes (< 60 % de la médiane) (6,10) ; batterie — coups par mesure : ride_bell (5,02) ; mise en place, tempo, swing — comping : écart à la grille, médiane (3,74).

### Métriques : généré et références (grille par défaut)

Cellules : valeur de la source ; `d x` = distance de la distribution ou du vecteur au généré ; « écart » = moyenne des écarts normalisés sur les sources.


**basse**

| métrique | généré | `groove2groove` | `lmd` | `pdmx` | `rwc` | `xmidi` | écart |
|---|---|---|---|---|---|---|---|
| notes par mesure (moyenne) (notes) | 5,24 | 4,71 | 6,58 | 4,98 | 6,74 | 5,67 | 0,67 |
| probabilité d'attaque par pas | vecteur | d 0,14 | d 0,17 | d 0,14 | d 0,19 | d 0,15 | 1,12 |
| mesures couvertes par les motifs x/. de la banque | 0,61 | 0,37 | 0,43 | 0,47 | 0,34 | 0,33 | 0,88 |
| répétition du rythme (retards 1, 2, 4, 8) | vecteur | d 0,11 | d 0,29 | d 0,26 | d 0,21 | d 0,27 | 1,11 |
| répétition rythme + contour (retards 1, 2, 4, 8) | vecteur | d 0,04 | d 0,14 | d 0,18 | d 0,11 | d 0,15 | 0,65 |
| degrés au premier temps | distribution | d 0,29 | d 0,37 | d 0,39 | d 0,38 | d 0,37 | 1,87 |
| degrés aux autres temps | distribution | d 0,36 | d 0,45 | d 0,50 | d 0,44 | d 0,47 | 1,94 |
| degrés hors temps | distribution | d 0,38 | d 0,42 | d 0,40 | d 0,44 | d 0,43 | 2,19 |
| intervalle à la fondamentale | distribution | d 0,36 | d 0,42 | d 0,44 | d 0,44 | d 0,44 | 2,26 |
| approche de l'accord suivant | distribution | d 0,15 | d 0,13 | d 0,14 | d 0,15 | d 0,12 | 0,86 |
| arrivée sur un changement d'accord | distribution | d 0,33 | d 0,41 | d 0,45 | d 0,45 | d 0,44 | 1,77 |
| intervalles mélodiques | distribution | d 0,26 | d 0,37 | d 0,26 | d 0,29 | d 0,30 | 0,95 |
| registre, médiane (MIDI) | 36,0 | 36,0 | 39,0 | 39,0 | 36,0 | 36,0 | 0,32 |
| registre, étendue p5–p95 (demi-tons) | 19,0 | 18,0 | 42,0 | 25,0 | 20,0 | 24,0 | 1,37 |
| durée médiane (temps) | 0,50 | 0,42 | 0,40 | 0,50 | 0,42 | 0,38 | 0,36 |
| durée / temps jusqu'à l'attaque suivante, médiane | 0,99 | 0,81 | 0,83 | 1,00 | 0,88 | 0,75 | 1,38 |
| part de notes détachées (< 0,5) | 0,01 | 0,17 | 0,25 | 0,23 | 0,10 | 0,11 | 2,76 |
| vélocité moyenne (MIDI) | 86,9 | 79,4 | 95,2 | 82,2 | 110 | 101 | 1,19 |
| vélocité, écart type (MIDI) | 13,2 | 14,2 | 24,7 | 17,3 | 12,0 | 17,8 | 1,10 |

**comping**

| métrique | généré | `groove2groove` | `lmd` | `pdmx` | `pop909` | `rwc` | `xmidi` | écart |
|---|---|---|---|---|---|---|---|---|
| attaques par mesure (moyenne) (attaques) | 4,24 | 6,77 | 7,84 | 4,60 | 8,24 | 7,34 | 7,43 | 0,83 |
| probabilité d'attaque par pas | vecteur | d 0,18 | d 0,23 | d 0,09 | d 0,26 | d 0,21 | d 0,24 | 0,98 |
| mesures couvertes par les motifs x/. de la banque | 0,67 | 0,30 | 0,36 | 0,45 | 0,43 | 0,39 | 0,30 | 0,93 |
| part d'attaques hors temps | 0,36 | 0,57 | 0,59 | 0,48 | 0,58 | 0,59 | 0,61 | 2,17 |
| part d'anticipations (dernière croche) | 0,12 | 0,11 | 0,12 | 0,11 | 0,11 | 0,13 | 0,12 | 0,30 |
| répétition du rythme (retards 1, 2, 4, 8) | vecteur | d 0,13 | d 0,10 | d 0,13 | d 0,15 | d 0,15 | d 0,10 | 0,63 |
| répétition rythme + classes de hauteur (retards 1, 2, 4, 8) | vecteur | d 0,03 | d 0,10 | d 0,17 | d 0,03 | d 0,14 | d 0,10 | 1,02 |
| notes par attaque | distribution | d 0,62 | d 0,65 | d 0,56 | d 0,81 | d 0,48 | d 0,56 | 2,63 |
| étendue d'un voicing, médiane (demi-tons) | 14,0 | 6,00 | 9,00 | 7,00 | 0,00 | 8,00 | 7,00 | 2,01 |
| attaques multi-notes dans les empilements les plus vus de la banque | 0,46 | 0,42 | 0,39 | 0,81 | 0,62 | 0,61 | 0,58 | 0,56 |
| tierce présente | 0,97 | 0,55 | 0,54 | 0,61 | 0,32 | 0,54 | 0,58 | 4,00 |
| septième présente | 0,00 | 0,44 | 0,15 | 0,18 | 0,03 | 0,22 | 0,20 | 1,94 |
| fondamentale présente | 0,97 | 0,50 | 0,66 | 0,65 | 0,55 | 0,68 | 0,62 | 3,78 |
| tierce et septième ensemble | 0,00 | 0,32 | 0,09 | 0,13 | 0,01 | 0,16 | 0,12 | 1,83 |
| tension diatonique présente | 0,11 | 0,09 | 0,09 | 0,06 | 0,03 | 0,10 | 0,10 | 0,70 |
| intervalles à la fondamentale présents | distribution | d 1,00 | d 0,69 | d 0,72 | d 0,82 | d 0,73 | d 0,72 | 1,86 |
| registre moyen d'un voicing, médiane (MIDI) | 63,7 | 60,0 | 58,4 | 66,0 | 57,0 | 59,3 | 61,5 | 0,68 |
| note la plus grave, médiane (MIDI) | 57,0 | 56,0 | 52,0 | 63,0 | 55,0 | 55,0 | 57,0 | 0,48 |
| note la plus aiguë, médiane (MIDI) | 71,0 | 64,0 | 65,0 | 69,0 | 59,0 | 64,0 | 66,0 | 0,98 |
| durée médiane (temps) | 0,50 | 0,39 | 0,36 | 0,50 | 0,59 | 0,33 | 0,25 | 0,93 |
| durée / écart à l'attaque suivante, médiane | 1,00 | 0,96 | 0,96 | 0,95 | 1,28 | 0,92 | 1,00 | 0,56 |
| part d'attaques détachées (< 0,5) | 0,03 | 0,23 | 0,23 | 0,19 | 0,10 | 0,28 | 0,18 | 1,78 |
| vélocité moyenne (MIDI) | 71,6 | 56,6 | 85,5 | 80,6 | 81,5 | 95,0 | 86,7 | 1,76 |
| vélocité, écart type (MIDI) | 16,1 | 16,4 | 24,9 | 16,1 | 16,2 | 16,1 | 21,8 | 0,96 |
| notes fantômes (< 60 % de la médiane) | 0,16 | 0,03 | 0,07 | 0,01 | 0,03 | 0,01 | 0,02 | 4,00 |

**batterie**

| métrique | généré | `gmd` | `groove2groove` | `lmd` | `pdmx` | `rwc` | `xmidi` | écart |
|---|---|---|---|---|---|---|---|---|
| coups par mesure : kick (coups) | 2,35 | 2,76 | 3,32 | 3,39 | 2,70 | 3,60 | 3,48 | 0,76 |
| coups par mesure : snare (coups) | 2,53 | 2,68 | 2,41 | 2,26 | 2,02 | 3,09 | 2,31 | 0,24 |
| coups par mesure : sidestick (coups) | 0,00 | 0,13 | 0,53 | 0,29 | 0,54 | 0,13 | 0,30 | 0,82 |
| coups par mesure : hat_closed (coups) | 2,83 | 4,47 | 5,38 | 5,07 | 2,72 | 5,13 | 5,51 | 1,00 |
| coups par mesure : hat_pedal (coups) | 1,67 | 1,05 | 0,67 | 0,97 | 0,42 | 0,23 | 1,00 | 2,21 |
| coups par mesure : hat_open (coups) | 0,00 | 0,31 | 0,49 | 0,77 | 0,34 | 1,20 | 1,03 | 2,59 |
| coups par mesure : ride (coups) | 2,79 | 1,04 | 0,87 | 0,84 | 0,36 | 0,41 | 0,63 | 2,37 |
| coups par mesure : ride_bell (coups) | 0,72 | 0,46 | 0,17 | 0,13 | 0,05 | 0,15 | 0,10 | 3,70 |
| coups par mesure : crash (coups) | 0,00 | 0,23 | 0,11 | 0,50 | 0,48 | 0,40 | 0,27 | 2,58 |
| coups par mesure : tom (coups) | 0,15 | 0,60 | 0,40 | 0,64 | 0,98 | 0,38 | 0,51 | 1,03 |
| probabilité par pas : kick | vecteur | d 0,05 | d 0,10 | d 0,10 | d 0,09 | d 0,10 | d 0,13 | 0,76 |
| probabilité par pas : snare | vecteur | d 0,09 | d 0,07 | d 0,07 | d 0,08 | d 0,08 | d 0,08 | 0,60 |
| probabilité par pas : hat_closed | vecteur | d 0,13 | d 0,17 | d 0,14 | d 0,07 | d 0,15 | d 0,17 | 0,77 |
| probabilité par pas : hat_pedal | vecteur | d 0,06 | d 0,10 | d 0,12 | d 0,11 | d 0,10 | d 0,12 | 1,59 |
| probabilité par pas : hat_open | vecteur | d 0,02 | d 0,04 | d 0,05 | d 0,02 | d 0,08 | d 0,07 | 1,65 |
| probabilité par pas : ride | vecteur | d 0,12 | d 0,14 | d 0,14 | d 0,16 | d 0,15 | d 0,15 | 2,58 |
| rôle qui porte la pulsation | distribution | d 0,34 | d 0,47 | d 0,48 | d 0,48 | d 0,53 | d 0,52 | 1,25 |
| figure de la pulsation | distribution | d 0,24 | d 0,37 | d 0,30 | d 0,32 | d 0,24 | d 0,40 | 1,01 |
| mesures couvertes par les motifs de grosse caisse de la banque | 0,68 | 0,58 | 0,51 | 0,58 | 0,69 | 0,50 | 0,56 | 0,20 |
| mesures couvertes par les motifs de caisse claire de la banque | 0,75 | 0,63 | 0,69 | 0,76 | 0,76 | 0,74 | 0,69 | 0,74 |
| mesures couvertes par les couples grosse caisse / caisse claire de la banque | 0,51 | 0,33 | 0,29 | 0,40 | 0,42 | 0,30 | 0,35 | 0,61 |
| répétition du couple grosse caisse / caisse claire (retards 1, 2, 4, 8) | vecteur | d 0,05 | d 0,30 | d 0,37 | d 0,43 | d 0,27 | d 0,39 | 1,73 |
| vélocité moyenne : kick (MIDI) | 86,5 | 52,1 | 74,6 | 104 | 85,8 | 104 | 104 | 1,25 |
| vélocité moyenne : snare (MIDI) | 87,3 | 86,2 | 72,5 | 94,6 | 84,9 | 93,8 | 91,8 | 0,51 |
| vélocité moyenne : hat_closed (MIDI) | 68,4 | 72,3 | 67,9 | 80,8 | 79,9 | 84,9 | 80,7 | 1,28 |
| vélocité moyenne : hat_pedal (MIDI) | 63,3 | 61,4 | 67,7 | 82,9 | 80,1 | 94,3 | 87,1 | 1,90 |
| vélocité moyenne : hat_open (MIDI) | — | 76,3 | 71,1 | 86,9 | 83,1 | 90,1 | 82,1 | — |
| vélocité moyenne : ride (MIDI) | 77,6 | 59,5 | 71,2 | 86,2 | 76,3 | 89,8 | 80,7 | 1,13 |
| vélocité moyenne : crash (MIDI) | — | 86,8 | 59,4 | 82,7 | 82,2 | 90,9 | 80,7 | — |
| vélocité moyenne : tom (MIDI) | 87,5 | 90,3 | 67,3 | 94,7 | 91,9 | 92,2 | 88,3 | 0,70 |

**mise en place, tempo, swing**

| métrique | généré | `gmd` | `groove2groove` | `lmd` | `pdmx` | `pop909` | `rwc` | `xmidi` | écart |
|---|---|---|---|---|---|---|---|---|---|
| tempo, médiane (BPM) | 135 | 138 | 110 | 116 | 120 | 73,0 | 119 | 119 | 1,01 |
| graines dans la plage p10–p90 de la référence | 0,88 | 0,80 | 0,80 | 0,80 | 0,80 | 0,80 | 0,80 | 0,80 | 1,26 |
| position de la croche retardée, médiane | 0,47 | 0,49 | 0,50 | 0,50 | 0,50 | 0,50 | 0,50 | 0,50 | 0,43 |
| pièces en grille ternaire | 0,00 | 0,13 | 0,23 | 0,08 | 0,08 | 0,03 | 0,06 | 0,09 | 0,29 |
| comping : écart à la grille, écart type (ms) | 3,96 | — | 26,3 | — | — | — | — | — | 1,91 |
| comping : écart à la grille, médiane (ms) | -13,3 | — | 0,00 | — | — | — | — | — | 3,74 |
| batterie : écart à la grille, écart type (ms) | 9,06 | 24,9 | — | — | — | — | — | — | 1,42 |
| batterie : écart à la grille, médiane (ms) | -16,0 | -15,2 | — | — | — | — | — | — | 0,11 |
| kick : écart médian à la grille (ms) | -18,5 | -17,6 | — | — | — | — | — | — | 0,09 |
| snare : écart médian à la grille (ms) | -15,9 | -14,1 | — | — | — | — | — | — | 0,18 |
| hat_closed : écart médian à la grille (ms) | -15,1 | -14,2 | — | — | — | — | — | — | 0,14 |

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

## `swing` — profil `wjazzd_swing`

Distance moyenne **1,23** (grille par défaut), 1,13 (grille utilisateur). Tempos générés 106–259 BPM, 10 graines sur 16 détectées ternaires. Percussion hors rôles GMD : 0 % des coups. Accords du moteur non analysés : 0.

### Distance par couche et par source

| couche | `filobass` | `gmd` | `groove2groove` | `jtd` | `lmd` | `mckenzie` | `pdmx` | `rwc` | `wjazzd` | `xmidi` | couche | grille utilisateur |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| basse | 0,89 (17) | — | 0,77 (19) | — | 1,32 (19) | 1,01 (19) | 0,86 (19) | 0,74 (19) | 0,59 (9) | 0,88 (19) | **0,88** | 0,87 |
| comping | — | — | 1,54 (25) | 1,99 (19) | 1,87 (25) | 1,57 (25) | 1,69 (25) | 1,64 (25) | — | 1,71 (25) | **1,72** | 1,62 |
| batterie | — | 1,77 (21) | 1,05 (27) | — | 1,40 (27) | 1,38 (27) | 1,35 (27) | 1,18 (27) | — | 1,39 (27) | **1,36** | 1,13 |
| mise en place, tempo, swing | 1,37 (4) | 1,16 (8) | 0,63 (10) | 0,95 (6) | 0,68 (10) | 1,06 (16) | 0,79 (4) | 0,87 (4) | 1,00 (3) | 1,40 (6) | **0,99** | 0,90 |
| harmonie | 1,19 (13) | — | — | — | — | — | — | — | 1,24 (13) | — | **1,21** | — |

Entre parenthèses : nombre de métriques comparées à cette source.

### Les plus grands écarts

1. **comping — notes fantômes (< 60 % de la médiane)** (écart : 7,36 × l'écart typique entre deux styles) : généré 0,16, cible 0,09 (mckenzie) ; valeur par source : groove2groove 0,02, jtd 0,03, lmd 0,04, mckenzie 0,09, pdmx 0,00, rwc 0,04, xmidi 0,02.
   Réglé par : `harmonium/profiles/wjazzd_swing/profile.toml` → `accompaniment.chords.comping` (15 entrées).
2. **comping — part d'anticipations (dernière croche)** (écart : 5,84 × l'écart typique entre deux styles) : généré 0,21, cible 0,12 (rwc) ; valeur par source : groove2groove 0,06, jtd 0,11, lmd 0,09, mckenzie 0,10, pdmx 0,06, rwc 0,12, xmidi 0,07.
   Réglé par : `harmonium/profiles/wjazzd_swing/profile.toml` → `accompaniment.chords.comping` (15 entrées) ; `harmonium/profiles/wjazzd_swing/profile.toml` → `accompaniment.chords.patterns` (1 entrées) ; `harmonium/profiles/wjazzd_swing/profile.toml` → `accompaniment.chords.phrases` (24 entrées) ; `harmonium/profiles/wjazzd_swing/profile.toml` → `accompaniment.chords.default_pattern` (0).
3. **comping — durée médiane** (écart : 4,04 × l'écart typique entre deux styles) : généré 1,00 temps, cible 0,63 temps (pdmx) ; valeur par source : groove2groove 0,50, jtd 0,42, lmd 0,42, mckenzie 0,29, pdmx 0,63, rwc 0,50, xmidi 0,38.
   Réglé par : `harmonium/profiles/wjazzd_swing/profile.toml` → `accompaniment.chords.comping` (15 entrées) ; `harmonium/profiles/wjazzd_swing/profile.toml` → `accompaniment.chords.patterns` (1 entrées) ; `harmonium/profiles/wjazzd_swing/profile.toml` → `accompaniment.chords.phrases` (24 entrées) ; `harmonium/profiles/wjazzd_swing/profile.toml` → `accompaniment.chords.default_pattern` (0).
4. **batterie — vélocité moyenne : kick** (écart : 3,18 × l'écart typique entre deux styles) : généré 29,0 MIDI, cible 42,7 MIDI (mckenzie) ; valeur par source : gmd 82,1, groove2groove 52,8, lmd 95,6, mckenzie 42,7, pdmx 85,0, rwc 59,8, xmidi 84,6.
   Réglé par : `harmonium/profiles/wjazzd_swing/percussion.toml` → `voices` (7 entrées (kick, pedal, ride, snare, tom, swirl…)) ; `harmonium/profiles/wjazzd_swing/dynamics.toml` → `percussion_velocity` ([[0.0, 0.7], [0.5, 1.0], [1.0, 1.3]]).
5. **comping — durée / écart à l'attaque suivante, médiane** (écart : 3,17 × l'écart typique entre deux styles) : généré 0,50, cible 0,78 (mckenzie) ; valeur par source : groove2groove 0,90, jtd 1,40, lmd 0,94, mckenzie 0,78, pdmx 0,94, rwc 0,88, xmidi 0,88.
   Réglé par : `harmonium/profiles/wjazzd_swing/profile.toml` → `accompaniment.chords.comping` (15 entrées) ; `harmonium/profiles/wjazzd_swing/profile.toml` → `accompaniment.chords.patterns` (1 entrées) ; `harmonium/profiles/wjazzd_swing/profile.toml` → `accompaniment.chords.phrases` (24 entrées) ; `harmonium/profiles/wjazzd_swing/profile.toml` → `accompaniment.chords.default_pattern` (0).

Grille utilisateur, plus grands écarts : comping — notes fantômes (< 60 % de la médiane) (7,82) ; comping — part d'anticipations (dernière croche) (7,02) ; comping — tierce présente (4,26) ; comping — durée médiane (4,04) ; comping — durée / écart à l'attaque suivante, médiane (3,10).

### Métriques : généré et références (grille par défaut)

Cellules : valeur de la source ; `d x` = distance de la distribution ou du vecteur au généré ; « écart » = moyenne des écarts normalisés sur les sources.


**basse**

| métrique | généré | `filobass` | `groove2groove` | `lmd` | `mckenzie` | `pdmx` | `rwc` | `wjazzd` | `xmidi` | écart |
|---|---|---|---|---|---|---|---|---|---|---|
| notes par mesure (moyenne) (notes) | 3,78 | 4,30 | 3,53 | 5,21 | 4,71 | 3,98 | 3,69 | — | 4,13 | 0,44 |
| probabilité d'attaque par pas | vecteur | d 0,06 | d 0,10 | d 0,12 | d 0,15 | d 0,06 | d 0,04 | — | d 0,11 | 0,64 |
| mesures couvertes par les motifs x/. de la banque | 0,50 | 0,88 | 0,74 | 0,63 | 0,43 | 0,75 | 0,79 | — | 0,60 | 0,70 |
| répétition du rythme (retards 1, 2, 4, 8) | vecteur | d 0,01 | d 0,16 | d 0,10 | d 0,41 | d 0,13 | d 0,04 | — | d 0,13 | 0,68 |
| répétition rythme + contour (retards 1, 2, 4, 8) | vecteur | d 0,02 | d 0,02 | d 0,09 | d 0,03 | d 0,15 | d 0,03 | d 0,02 | d 0,09 | 0,30 |
| degrés au premier temps | distribution | d 0,19 | d 0,16 | d 0,28 | d 0,39 | d 0,23 | d 0,25 | d 0,38 | d 0,20 | 1,35 |
| degrés aux autres temps | distribution | d 0,13 | d 0,23 | d 0,21 | d 0,08 | d 0,29 | d 0,14 | d 0,18 | d 0,20 | 0,79 |
| degrés hors temps | distribution | d 0,16 | d 0,29 | d 0,25 | d 0,11 | d 0,25 | d 0,17 | — | d 0,23 | 1,10 |
| intervalle à la fondamentale | distribution | d 0,11 | d 0,18 | d 0,17 | d 0,19 | d 0,22 | d 0,16 | d 0,22 | d 0,15 | 0,94 |
| approche de l'accord suivant | distribution | d 0,24 | d 0,06 | d 0,13 | d 0,18 | d 0,25 | d 0,12 | d 0,13 | d 0,09 | 0,93 |
| arrivée sur un changement d'accord | distribution | d 0,24 | d 0,16 | d 0,34 | d 0,52 | d 0,29 | d 0,31 | d 0,35 | d 0,26 | 1,31 |
| intervalles mélodiques | distribution | d 0,18 | d 0,32 | d 0,31 | d 0,24 | d 0,18 | d 0,15 | d 0,10 | d 0,22 | 0,69 |
| registre, médiane (MIDI) | 41,0 | 53,0 | 36,0 | 40,0 | 39,0 | 41,0 | 41,0 | 42,0 | 38,0 | 0,80 |
| registre, étendue p5–p95 (demi-tons) | 11,0 | 21,0 | 16,0 | 43,0 | 19,0 | 18,0 | 17,0 | 15,0 | 20,0 | 1,85 |
| durée médiane (temps) | 1,00 | 1,00 | 0,89 | 0,69 | 0,86 | 1,00 | 0,92 | — | 0,88 | 0,51 |
| durée / temps jusqu'à l'attaque suivante, médiane | 1,00 | 1,00 | 0,90 | 0,92 | 0,95 | 1,00 | 0,92 | — | 0,94 | 0,52 |
| part de notes détachées (< 0,5) | 0,00 | 0,00 | 0,07 | 0,19 | 0,12 | 0,12 | 0,07 | — | 0,08 | 1,51 |
| vélocité moyenne (MIDI) | 73,7 | — | 75,2 | 87,0 | 64,2 | 87,8 | 96,2 | — | 90,6 | 1,35 |
| vélocité, écart type (MIDI) | 17,2 | — | 12,6 | 24,8 | 19,9 | 12,4 | 13,3 | — | 19,7 | 1,06 |

**comping**

| métrique | généré | `groove2groove` | `jtd` | `lmd` | `mckenzie` | `pdmx` | `rwc` | `xmidi` | écart |
|---|---|---|---|---|---|---|---|---|---|
| attaques par mesure (moyenne) (attaques) | 1,77 | 4,29 | 10,3 | 6,36 | 8,08 | 2,98 | 4,68 | 5,49 | 1,25 |
| probabilité d'attaque par pas | vecteur | d 0,27 | d 0,71 | d 0,38 | d 0,53 | d 0,16 | d 0,23 | d 0,33 | 1,81 |
| mesures couvertes par les motifs x/. de la banque | 0,53 | 0,65 | 0,13 | 0,49 | 0,13 | 0,65 | 0,37 | 0,36 | 0,74 |
| part d'attaques hors temps | 0,57 | 0,22 | 0,62 | 0,45 | 0,58 | 0,31 | 0,47 | 0,43 | 1,56 |
| part d'anticipations (dernière croche) | 0,21 | 0,06 | 0,11 | 0,09 | 0,10 | 0,06 | 0,12 | 0,07 | 4,00 |
| répétition du rythme (retards 1, 2, 4, 8) | vecteur | d 0,19 | d 0,21 | d 0,10 | d 0,21 | d 0,34 | d 0,11 | d 0,09 | 0,89 |
| répétition rythme + classes de hauteur (retards 1, 2, 4, 8) | vecteur | d 0,02 | d 0,02 | d 0,02 | d 0,02 | d 0,17 | d 0,02 | d 0,02 | 0,47 |
| notes par attaque | distribution | d 0,51 | d 0,82 | d 0,63 | d 0,75 | d 0,36 | d 0,51 | d 0,61 | 2,57 |
| étendue d'un voicing, médiane (demi-tons) | 8,00 | 9,00 | 0,00 | 7,00 | 0,00 | 8,00 | 7,00 | 7,00 | 0,73 |
| attaques multi-notes dans les empilements les plus vus de la banque | 0,06 | 0,41 | 0,47 | 0,40 | 0,27 | 0,77 | 0,36 | 0,40 | 1,04 |
| tierce présente | 0,73 | 0,55 | — | 0,51 | 0,31 | 0,73 | 0,50 | 0,48 | 2,65 |
| septième présente | 0,58 | 0,46 | — | 0,28 | 0,28 | 0,45 | 0,34 | 0,31 | 2,28 |
| fondamentale présente | 0,28 | 0,54 | — | 0,55 | 0,35 | 0,68 | 0,51 | 0,50 | 2,73 |
| tierce et septième ensemble | 0,47 | 0,32 | — | 0,19 | 0,13 | 0,37 | 0,24 | 0,20 | 3,03 |
| tension diatonique présente | 0,28 | 0,16 | — | 0,17 | 0,29 | 0,12 | 0,19 | 0,17 | 1,96 |
| intervalles à la fondamentale présents | distribution | d 0,72 | — | d 0,75 | d 0,94 | d 0,68 | d 0,77 | d 0,77 | 1,85 |
| registre moyen d'un voicing, médiane (MIDI) | 61,3 | 58,0 | 66,5 | 59,3 | 64,3 | 64,0 | 61,8 | 61,8 | 0,40 |
| note la plus grave, médiane (MIDI) | 57,0 | 53,0 | 64,0 | 54,0 | 58,0 | 61,0 | 57,0 | 57,0 | 0,49 |
| note la plus aiguë, médiane (MIDI) | 66,0 | 62,0 | 70,0 | 65,0 | 69,0 | 67,0 | 67,0 | 66,0 | 0,30 |
| durée médiane (temps) | 1,00 | 0,50 | 0,42 | 0,42 | 0,29 | 0,63 | 0,50 | 0,38 | 3,72 |
| durée / écart à l'attaque suivante, médiane | 0,50 | 0,90 | 1,40 | 0,94 | 0,78 | 0,94 | 0,88 | 0,88 | 2,86 |
| part d'attaques détachées (< 0,5) | 0,43 | 0,37 | 0,13 | 0,21 | 0,25 | 0,33 | 0,27 | 0,23 | 1,77 |
| vélocité moyenne (MIDI) | 55,8 | 53,4 | 69,5 | 79,5 | 54,3 | 76,4 | 86,5 | 79,2 | 2,03 |
| vélocité, écart type (MIDI) | 16,4 | 14,1 | 14,9 | 22,9 | 19,3 | 15,4 | 20,9 | 22,2 | 1,38 |
| notes fantômes (< 60 % de la médiane) | 0,16 | 0,02 | 0,03 | 0,04 | 0,09 | 0,00 | 0,04 | 0,02 | 4,00 |

**batterie**

| métrique | généré | `gmd` | `groove2groove` | `lmd` | `mckenzie` | `pdmx` | `rwc` | `xmidi` | écart |
|---|---|---|---|---|---|---|---|---|---|
| coups par mesure : kick (coups) | 0,20 | 2,25 | 1,43 | 1,96 | 1,31 | 1,74 | 0,73 | 1,83 | 1,24 |
| coups par mesure : snare (coups) | 2,89 | 3,17 | 3,29 | 1,90 | 1,25 | 1,25 | 2,14 | 1,65 | 0,77 |
| coups par mesure : sidestick (coups) | 0,00 | 0,03 | 0,54 | 0,35 | 0,21 | 0,10 | 0,01 | 0,57 | 0,66 |
| coups par mesure : hat_closed (coups) | 0,00 | 0,35 | 1,86 | 2,79 | 0,11 | 1,37 | 0,78 | 2,75 | 0,74 |
| coups par mesure : hat_pedal (coups) | 0,52 | 2,16 | 0,79 | 0,53 | 1,17 | 0,90 | 1,10 | 0,50 | 1,18 |
| coups par mesure : hat_open (coups) | 0,00 | 0,34 | 0,33 | 0,29 | 0,21 | 0,79 | 0,34 | 0,40 | 1,53 |
| coups par mesure : ride (coups) | 3,25 | 3,14 | 2,89 | 3,27 | 4,49 | 2,27 | 3,22 | 3,04 | 0,48 |
| coups par mesure : ride_bell (coups) | 0,00 | 0,09 | 0,06 | 0,00 | 0,32 | 0,00 | 0,04 | 0,09 | 0,73 |
| coups par mesure : crash (coups) | 0,00 | 0,18 | 0,02 | 0,72 | 0,11 | 0,20 | 0,22 | 0,25 | 1,66 |
| coups par mesure : tom (coups) | 0,47 | 2,08 | 0,15 | 0,21 | 0,10 | 0,85 | 0,11 | 0,27 | 1,18 |
| probabilité par pas : kick | vecteur | grille ≠ | d 0,11 | d 0,15 | d 0,09 | d 0,14 | d 0,07 | d 0,14 | 0,92 |
| probabilité par pas : snare | vecteur | grille ≠ | d 0,17 | d 0,12 | d 0,06 | d 0,12 | d 0,08 | d 0,09 | 0,82 |
| probabilité par pas : hat_closed | vecteur | grille ≠ | d 0,15 | d 0,23 | d 0,01 | d 0,11 | d 0,07 | d 0,23 | 0,75 |
| probabilité par pas : hat_pedal | vecteur | grille ≠ | d 0,03 | d 0,01 | d 0,06 | d 0,04 | d 0,05 | d 0,03 | 0,56 |
| probabilité par pas : hat_open | vecteur | grille ≠ | d 0,03 | d 0,02 | d 0,02 | d 0,07 | d 0,03 | d 0,03 | 1,21 |
| probabilité par pas : ride | vecteur | grille ≠ | d 0,18 | d 0,13 | d 0,12 | d 0,21 | d 0,12 | d 0,19 | 2,87 |
| rôle qui porte la pulsation | distribution | d 0,22 | d 0,39 | d 0,35 | d 0,03 | d 0,48 | d 0,25 | d 0,41 | 0,82 |
| figure de la pulsation | distribution | d 0,31 | d 0,08 | d 0,30 | d 0,26 | d 0,29 | d 0,34 | d 0,25 | 0,85 |
| mesures couvertes par les motifs de grosse caisse de la banque | 0,91 | 0,51 | 0,88 | 0,87 | 0,71 | 0,92 | 0,89 | 0,77 | 1,00 |
| mesures couvertes par les motifs de caisse claire de la banque | 0,47 | 0,35 | 0,64 | 0,75 | 0,68 | 0,91 | 0,62 | 0,69 | 0,97 |
| mesures couvertes par les couples grosse caisse / caisse claire de la banque | 0,47 | 0,13 | 0,42 | 0,55 | 0,34 | 0,62 | 0,45 | 0,40 | 0,51 |
| répétition du couple grosse caisse / caisse claire (retards 1, 2, 4, 8) | vecteur | d 0,55 | d 0,18 | d 0,19 | d 0,47 | d 0,09 | d 0,37 | d 0,21 | 1,69 |
| vélocité moyenne : kick (MIDI) | 29,0 | 82,1 | 52,8 | 95,6 | 42,7 | 85,0 | 59,8 | 84,6 | 3,00 |
| vélocité moyenne : snare (MIDI) | 44,1 | 72,9 | 56,5 | 89,3 | 41,3 | 83,9 | 52,0 | 78,6 | 2,05 |
| vélocité moyenne : hat_closed (MIDI) | — | 91,9 | 66,4 | 89,4 | 62,9 | 85,1 | 59,6 | 79,0 | — |
| vélocité moyenne : hat_pedal (MIDI) | 66,1 | 64,4 | 79,5 | 92,2 | 63,0 | 81,7 | 85,7 | 85,5 | 1,65 |
| vélocité moyenne : hat_open (MIDI) | — | 99,6 | 62,4 | 58,5 | 51,5 | 86,4 | 70,2 | 76,8 | — |
| vélocité moyenne : ride (MIDI) | 71,9 | 69,9 | 72,7 | 75,4 | 64,6 | 82,4 | 73,3 | 81,9 | 0,69 |
| vélocité moyenne : crash (MIDI) | — | 99,9 | 59,4 | 66,7 | 56,6 | 83,2 | 65,9 | 79,2 | — |
| vélocité moyenne : tom (MIDI) | 78,1 | 86,6 | 54,9 | 72,4 | 53,9 | 88,5 | 76,1 | 85,3 | 1,21 |

**mise en place, tempo, swing**

| métrique | généré | `filobass` | `gmd` | `groove2groove` | `jtd` | `lmd` | `mckenzie` | `pdmx` | `rwc` | `wjazzd` | `xmidi` | écart |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| tempo, médiane (BPM) | 154 | 172 | 200 | 165 | 195 | 132 | 134 | 140 | 194 | 176 | 119 | 1,22 |
| graines dans la plage p10–p90 de la référence | 0,62 | 0,80 | 0,80 | 0,80 | 0,80 | 0,80 | 0,80 | 0,80 | 0,80 | 0,80 | 0,80 | 0,91 |
| position de la croche retardée, médiane | 0,69 | 0,50 | 0,61 | 0,70 | 0,64 | 0,68 | 0,69 | 0,60 | 0,67 | — | 0,62 | 0,87 |
| pièces en grille ternaire | 0,62 | 1,00 | 0,44 | 1,00 | 0,89 | 1,00 | 1,00 | 1,00 | 0,85 | 1,00 | 1,00 | 0,98 |
| basse : écart à la grille, écart type (ms) | 4,53 | — | — | — | — | — | 28,2 | — | — | — | — | 1,24 |
| basse : écart à la grille, médiane (ms) | 0,00 | — | — | — | — | — | 0,00 | — | — | — | — | 0,00 |
| comping : écart à la grille, écart type (ms) | 12,6 | — | — | 20,5 | 28,9 | 29,5 | 40,4 | — | — | — | 35,4 | 1,56 |
| comping : écart à la grille, médiane (ms) | 0,00 | — | — | 3,70 | -0,83 | 0,00 | 4,00 | — | — | — | 0,00 | 0,48 |
| batterie : écart à la grille, écart type (ms) | 11,3 | — | 29,3 | — | — | — | 29,8 | — | — | — | — | 1,63 |
| batterie : écart à la grille, médiane (ms) | 0,00 | — | -8,78 | — | — | — | 0,00 | — | — | — | — | 0,56 |
| kick : écart médian à la grille (ms) | -6,20 | — | -9,90 | — | — | — | 0,00 | — | — | — | — | 0,52 |
| snare : écart médian à la grille (ms) | 0,00 | — | -7,10 | — | — | — | 0,00 | — | — | — | — | 0,35 |
| hat_closed : écart médian à la grille (ms) | — | — | 2,90 | — | — | — | -20,8 | — | — | — | — | — |
| basse − grosse caisse, médiane (ms) | -2,36 | — | — | 0,00 | — | 0,00 | -9,70 | — | — | — | — | 1,08 |
| basse − grosse caisse, écart type (ms) | 5,65 | — | — | 6,01 | — | 8,83 | 24,4 | — | — | — | — | 0,69 |
| comping − caisse claire, médiane (ms) | -1,10 | — | — | 0,00 | — | 0,00 | 6,25 | — | — | — | — | 0,70 |
| comping − caisse claire, écart type (ms) | 5,85 | — | — | 17,6 | — | 15,5 | 28,7 | — | — | — | — | 1,40 |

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

## `country_bluegrass` — profil `gmd_country`

Distance moyenne **1,20** (grille par défaut), 1,17 (grille utilisateur). Tempos générés 91–163 BPM, 0 graines sur 16 détectées ternaires. Percussion hors rôles GMD : 0 % des coups. Accords du moteur non analysés : 0.

### Distance par couche et par source

| couche | `groove2groove` | `lmd` | `pdmx` | `xmidi` | couche | grille utilisateur |
|---|---|---|---|---|---|---|
| basse | 0,69 (19) | 1,77 (19) | 1,48 (19) | 1,25 (19) | **1,30** | 1,34 |
| comping | 1,27 (25) | 1,35 (25) | 1,05 (25) | 1,20 (25) | **1,22** | 1,34 |
| batterie | 0,88 (27) | 1,23 (27) | 1,51 (27) | 1,07 (27) | **1,17** | 1,17 |
| mise en place, tempo, swing | 1,11 (10) | 0,54 (4) | 0,59 (4) | 1,10 (4) | **0,84** | 0,84 |
| harmonie | — | 1,29 (13) | — | 1,68 (13) | **1,48** | — |

Entre parenthèses : nombre de métriques comparées à cette source.

### Les plus grands écarts

1. **comping — tierce présente** (écart : 5,59 × l'écart typique entre deux styles) : généré 1,00, cible 0,70 (pdmx) ; valeur par source : groove2groove 0,50, lmd 0,61, pdmx 0,70, xmidi 0,55.
   Réglé par : `harmonium/profiles/gmd_country/profile.toml` → `accompaniment.chords.voicing` ('close_triad') ; `harmonium/profiles/gmd_country/profile.toml` → `accompaniment.chords.color` (table de 2 champs) ; `harmonium/profiles/gmd_country/profile.toml` → `accompaniment.chords.spread.up_note_count` (3) ; `harmonium/profiles/gmd_country/profile.toml` → `accompaniment.chords.spread.max_spread_ratio` (0.4).
2. **comping — fondamentale présente** (écart : 4,54 × l'écart typique entre deux styles) : généré 1,00, cible 0,67 (pdmx) ; valeur par source : groove2groove 0,51, lmd 0,66, pdmx 0,67, xmidi 0,60.
   Réglé par : `harmonium/profiles/gmd_country/profile.toml` → `accompaniment.chords.voicing` ('close_triad') ; `harmonium/profiles/gmd_country/profile.toml` → `accompaniment.chords.color` (table de 2 champs) ; `harmonium/profiles/gmd_country/profile.toml` → `accompaniment.chords.spread.up_note_count` (3) ; `harmonium/profiles/gmd_country/profile.toml` → `accompaniment.chords.spread.max_spread_ratio` (0.4).
3. **harmonie — durée des accords (mesures par accord)** (écart : 4,50 × l'écart typique entre deux styles) : écart moyen 0,59 vs lmd ; plus grands écarts : classe demi_mesure : généré 0,00 pour cible 0,58; classe 1 : généré 0,81 pour cible 0,25; classe 2 : généré 0,18 pour cible 0,14.
   Réglé par : `harmonium/profiles/gmd_country/profile.toml` → `harmony` (table de 4 champs).
4. **mise en place, tempo, swing — comping : écart à la grille, médiane** (écart : 4,31 × l'écart typique entre deux styles) : généré -15,3 ms, cible 0,00 ms (groove2groove) ; valeur par source : groove2groove 0,00.
   Réglé par : `harmonium/profiles/gmd_country/profile.toml` → `performance.tracks.Chords.offsets` (16 valeurs) ; `harmonium/profiles/gmd_country/profile.toml` → `performance.tracks.Chords.jitter` (0.02).
5. **comping — vélocité, écart type** (écart : 3,80 × l'écart typique entre deux styles) : généré 9,96 MIDI, cible 12,7 MIDI (pdmx) ; valeur par source : groove2groove 17,8, lmd 25,4, pdmx 12,7, xmidi 22,9.
   Réglé par : `harmonium/profiles/gmd_country/profile.toml` → `accompaniment.chords.comping` (60 entrées) ; `harmonium/profiles/gmd_country/profile.toml` → `performance.tracks.Chords.velocity_min` (32) ; `harmonium/profiles/gmd_country/profile.toml` → `accompaniment.chords.spread.velocity_jitter` (4) ; `harmonium/profiles/gmd_country/dynamics.toml` → `chords_velocity` ([[0.0, 0.7], [0.5, 1.0], [1.0, 1.25]]).

Grille utilisateur, plus grands écarts : comping — tierce et septième ensemble (8,52) ; comping — septième présente (5,52) ; mise en place, tempo, swing — comping : écart à la grille, médiane (4,36) ; comping — vélocité, écart type (3,70) ; basse — registre, étendue p5–p95 (3,47).

### Métriques : généré et références (grille par défaut)

Cellules : valeur de la source ; `d x` = distance de la distribution ou du vecteur au généré ; « écart » = moyenne des écarts normalisés sur les sources.


**basse**

| métrique | généré | `groove2groove` | `lmd` | `pdmx` | `xmidi` | écart |
|---|---|---|---|---|---|---|
| notes par mesure (moyenne) (notes) | 3,71 | 3,75 | 4,92 | 2,73 | 4,14 | 0,55 |
| probabilité d'attaque par pas | vecteur | d 0,03 | d 0,10 | d 0,09 | d 0,07 | 0,51 |
| mesures couvertes par les motifs x/. de la banque | 0,95 | 0,59 | 0,49 | 0,57 | 0,44 | 1,31 |
| répétition du rythme (retards 1, 2, 4, 8) | vecteur | d 0,22 | d 0,32 | d 0,40 | d 0,25 | 1,44 |
| répétition rythme + contour (retards 1, 2, 4, 8) | vecteur | d 0,03 | d 0,18 | d 0,32 | d 0,15 | 0,89 |
| degrés au premier temps | distribution | d 0,25 | d 0,25 | d 0,21 | d 0,31 | 1,32 |
| degrés aux autres temps | distribution | d 0,36 | d 0,47 | d 0,21 | d 0,44 | 1,61 |
| degrés hors temps | distribution | d 0,28 | d 0,32 | d 0,80 | d 0,36 | 2,27 |
| intervalle à la fondamentale | distribution | d 0,27 | d 0,33 | d 0,21 | d 0,36 | 1,58 |
| approche de l'accord suivant | distribution | d 0,23 | d 0,20 | d 0,22 | d 0,20 | 1,33 |
| arrivée sur un changement d'accord | distribution | d 0,27 | d 0,31 | d 0,36 | d 0,40 | 1,42 |
| intervalles mélodiques | distribution | d 0,26 | d 0,43 | d 0,25 | d 0,30 | 1,00 |
| registre, médiane (MIDI) | 34,0 | 35,0 | 40,0 | 36,0 | 36,0 | 0,73 |
| registre, étendue p5–p95 (demi-tons) | 11,0 | 14,0 | 39,0 | 26,0 | 20,0 | 2,49 |
| durée médiane (temps) | 0,75 | 0,67 | 0,49 | 1,00 | 0,50 | 0,99 |
| durée / temps jusqu'à l'attaque suivante, médiane | 0,84 | 0,83 | 0,90 | 1,00 | 0,88 | 0,66 |
| part de notes détachées (< 0,5) | 0,04 | 0,09 | 0,21 | 0,00 | 0,08 | 1,26 |
| vélocité moyenne (MIDI) | 81,1 | 78,9 | 93,1 | 94,3 | 98,7 | 1,17 |
| vélocité, écart type (MIDI) | 8,62 | 13,5 | 23,6 | 17,3 | 18,4 | 2,34 |

**comping**

| métrique | généré | `groove2groove` | `lmd` | `pdmx` | `xmidi` | écart |
|---|---|---|---|---|---|---|
| attaques par mesure (moyenne) (attaques) | 5,82 | 6,86 | 7,08 | 3,66 | 6,94 | 0,41 |
| probabilité d'attaque par pas | vecteur | d 0,06 | d 0,11 | d 0,16 | d 0,08 | 0,50 |
| mesures couvertes par les motifs x/. de la banque | 0,85 | 0,33 | 0,35 | 0,64 | 0,35 | 1,53 |
| part d'attaques hors temps | 0,45 | 0,52 | 0,54 | 0,35 | 0,52 | 0,86 |
| part d'anticipations (dernière croche) | 0,13 | 0,12 | 0,12 | 0,09 | 0,12 | 0,77 |
| répétition du rythme (retards 1, 2, 4, 8) | vecteur | d 0,13 | d 0,09 | d 0,12 | d 0,09 | 0,53 |
| répétition rythme + classes de hauteur (retards 1, 2, 4, 8) | vecteur | d 0,08 | d 0,02 | d 0,06 | d 0,02 | 0,49 |
| notes par attaque | distribution | d 0,68 | d 0,63 | d 0,64 | d 0,62 | 2,76 |
| étendue d'un voicing, médiane (demi-tons) | 8,00 | 5,00 | 8,00 | 4,00 | 7,00 | 0,51 |
| attaques multi-notes dans les empilements les plus vus de la banque | 0,55 | 0,46 | 0,45 | 0,95 | 0,52 | 0,89 |
| tierce présente | 1,00 | 0,50 | 0,61 | 0,70 | 0,55 | 4,00 |
| septième présente | 0,00 | 0,40 | 0,15 | 0,11 | 0,19 | 2,11 |
| fondamentale présente | 1,00 | 0,51 | 0,66 | 0,67 | 0,60 | 3,95 |
| tierce et septième ensemble | 0,00 | 0,27 | 0,10 | 0,07 | 0,12 | 1,94 |
| tension diatonique présente | 0,00 | 0,07 | 0,07 | 0,01 | 0,11 | 1,28 |
| intervalles à la fondamentale présents | distribution | d 1,22 | d 0,77 | d 0,55 | d 0,96 | 2,09 |
| registre moyen d'un voicing, médiane (MIDI) | 62,8 | 58,5 | 58,5 | 60,5 | 59,7 | 0,57 |
| note la plus grave, médiane (MIDI) | 59,0 | 55,0 | 53,0 | 58,0 | 55,0 | 0,68 |
| note la plus aiguë, médiane (MIDI) | 67,0 | 63,0 | 65,0 | 63,0 | 64,0 | 0,49 |
| durée médiane (temps) | 0,50 | 0,47 | 0,45 | 0,95 | 0,50 | 0,97 |
| durée / écart à l'attaque suivante, médiane | 1,00 | 0,98 | 0,97 | 0,95 | 1,00 | 0,17 |
| part d'attaques détachées (< 0,5) | 0,04 | 0,14 | 0,24 | 0,04 | 0,14 | 1,07 |
| vélocité moyenne (MIDI) | 59,3 | 58,7 | 85,5 | 81,5 | 86,8 | 2,34 |
| vélocité, écart type (MIDI) | 9,96 | 17,8 | 25,4 | 12,7 | 22,9 | 3,03 |
| notes fantômes (< 60 % de la médiane) | 0,00 | 0,06 | 0,05 | 0,00 | 0,02 | 2,08 |

**batterie**

| métrique | généré | `groove2groove` | `lmd` | `pdmx` | `xmidi` | écart |
|---|---|---|---|---|---|---|
| coups par mesure : kick (coups) | 1,59 | 2,84 | 2,63 | 0,96 | 2,80 | 0,91 |
| coups par mesure : snare (coups) | 2,76 | 2,64 | 1,54 | 1,14 | 1,78 | 0,77 |
| coups par mesure : sidestick (coups) | 0,00 | 0,40 | 0,66 | 0,00 | 0,45 | 0,97 |
| coups par mesure : hat_closed (coups) | 7,05 | 5,11 | 4,93 | 1,11 | 5,02 | 1,56 |
| coups par mesure : hat_pedal (coups) | 0,00 | 0,22 | 0,70 | 1,36 | 0,70 | 1,74 |
| coups par mesure : hat_open (coups) | 0,00 | 0,50 | 0,29 | 0,04 | 0,37 | 1,19 |
| coups par mesure : ride (coups) | 0,31 | 0,62 | 0,87 | 1,34 | 0,86 | 0,69 |
| coups par mesure : ride_bell (coups) | 0,00 | 0,04 | 0,10 | 0,00 | 0,09 | 0,49 |
| coups par mesure : crash (coups) | 0,01 | 0,03 | 0,24 | 0,34 | 0,22 | 1,54 |
| coups par mesure : tom (coups) | 0,27 | 0,12 | 0,33 | 1,03 | 0,35 | 0,62 |
| probabilité par pas : kick | vecteur | d 0,08 | d 0,08 | d 0,06 | d 0,08 | 0,60 |
| probabilité par pas : snare | vecteur | d 0,06 | d 0,08 | d 0,11 | d 0,07 | 0,62 |
| probabilité par pas : hat_closed | vecteur | d 0,17 | d 0,18 | d 0,37 | d 0,18 | 1,24 |
| probabilité par pas : hat_pedal | vecteur | d 0,01 | d 0,03 | d 0,08 | d 0,05 | 0,69 |
| probabilité par pas : hat_open | vecteur | d 0,04 | d 0,02 | d 0,00 | d 0,02 | 0,77 |
| probabilité par pas : ride | vecteur | d 0,02 | d 0,03 | d 0,07 | d 0,03 | 0,68 |
| rôle qui porte la pulsation | distribution | d 0,13 | d 0,16 | d 0,30 | d 0,14 | 0,48 |
| figure de la pulsation | distribution | d 0,23 | d 0,32 | d 0,66 | d 0,29 | 1,20 |
| mesures couvertes par les motifs de grosse caisse de la banque | 0,60 | 0,72 | 0,69 | 0,69 | 0,60 | 0,85 |
| mesures couvertes par les motifs de caisse claire de la banque | 0,80 | 0,74 | 0,75 | 0,84 | 0,74 | 0,22 |
| mesures couvertes par les couples grosse caisse / caisse claire de la banque | 0,39 | 0,45 | 0,48 | 0,24 | 0,40 | 0,31 |
| répétition du couple grosse caisse / caisse claire (retards 1, 2, 4, 8) | vecteur | d 0,26 | d 0,36 | d 0,43 | d 0,27 | 1,89 |
| vélocité moyenne : kick (MIDI) | 92,0 | 76,5 | 98,5 | 93,8 | 100 | 0,59 |
| vélocité moyenne : snare (MIDI) | 90,5 | 72,8 | 97,2 | 88,7 | 97,3 | 0,69 |
| vélocité moyenne : hat_closed (MIDI) | 67,5 | 69,8 | 80,5 | 88,6 | 81,0 | 1,68 |
| vélocité moyenne : hat_pedal (MIDI) | — | 73,9 | 79,1 | 93,9 | 85,3 | — |
| vélocité moyenne : hat_open (MIDI) | — | 78,5 | 83,6 | — | 81,6 | — |
| vélocité moyenne : ride (MIDI) | 72,3 | 77,7 | 85,4 | 88,5 | 82,9 | 1,54 |
| vélocité moyenne : crash (MIDI) | — | 88,5 | 89,2 | 79,7 | 85,3 | — |
| vélocité moyenne : tom (MIDI) | 84,3 | 79,7 | 95,7 | 90,5 | 92,1 | 0,78 |

**mise en place, tempo, swing**

| métrique | généré | `groove2groove` | `lmd` | `pdmx` | `xmidi` | écart |
|---|---|---|---|---|---|---|
| tempo, médiane (BPM) | 121 | 115 | 105 | 148 | 119 | 0,58 |
| graines dans la plage p10–p90 de la référence | 0,88 | 0,80 | 0,80 | 0,80 | 0,80 | 1,02 |
| position de la croche retardée, médiane | 0,46 | 0,50 | 0,50 | 0,50 | 0,50 | 0,60 |
| pièces en grille ternaire | 0,00 | 0,24 | 0,26 | 0,00 | 0,17 | 0,50 |
| comping : écart à la grille, écart type (ms) | 3,35 | 27,6 | — | — | — | 2,07 |
| comping : écart à la grille, médiane (ms) | -15,3 | 0,00 | — | — | — | 4,00 |
| basse − grosse caisse, médiane (ms) | 0,00 | 0,00 | — | — | — | 0,00 |
| basse − grosse caisse, écart type (ms) | 4,97 | 9,36 | — | — | — | 0,41 |
| comping − caisse claire, médiane (ms) | 0,98 | 0,00 | — | — | — | 0,21 |
| comping − caisse claire, écart type (ms) | 5,15 | 17,6 | — | — | — | 1,17 |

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

Distance moyenne **1,15** (grille par défaut), 1,12 (grille utilisateur). Tempos générés 90–129 BPM, 0 graines sur 16 détectées ternaires. Percussion hors rôles GMD : 0 % des coups. Accords du moteur non analysés : 0.

### Distance par couche et par source

| couche | `gmd` | `groove2groove` | `guitarset` | `lmd` | `pdmx` | `rwc` | `xmidi` | couche | grille utilisateur |
|---|---|---|---|---|---|---|---|---|---|
| basse | — | 1,07 (19) | — | 1,43 (19) | 1,02 (19) | 1,07 (19) | 1,00 (19) | **1,12** | 1,18 |
| comping | — | 1,03 (25) | 0,91 (22) | 1,03 (25) | 1,01 (25) | 1,17 (25) | 0,93 (25) | **1,01** | 1,26 |
| batterie | 0,80 (29) | 1,24 (29) | — | 1,59 (29) | 1,75 (29) | 1,32 (27) | 1,45 (29) | **1,36** | 1,25 |
| mise en place, tempo, swing | 0,40 (9) | 0,81 (6) | 1,37 (6) | 0,46 (4) | 0,49 (4) | 0,90 (4) | 1,08 (4) | **0,79** | 0,79 |
| harmonie | — | — | — | 1,43 (13) | 1,54 (13) | 1,53 (13) | 1,47 (13) | **1,49** | — |

Entre parenthèses : nombre de métriques comparées à cette source.

### Les plus grands écarts

1. **harmonie — durée des accords (mesures par accord)** (écart : 5,16 × l'écart typique entre deux styles) : écart moyen 0,69 vs lmd ; plus grands écarts : classe demi_mesure : généré 0,00 pour cible 0,67; classe 1 : généré 0,87 pour cible 0,22; classe 2 : généré 0,13 pour cible 0,10.
   Réglé par : `harmonium/profiles/gmd_rock/profile.toml` → `harmony` (table de 4 champs).
2. **comping — fondamentale présente** (écart : 4,44 × l'écart typique entre deux styles) : généré 0,98, cible 0,75 (guitarset) ; valeur par source : groove2groove 0,55, guitarset 0,75, lmd 0,64, pdmx 0,63, rwc 0,44, xmidi 0,59.
   Réglé par : `harmonium/profiles/gmd_rock/profile.toml` → `accompaniment.chords.voicing` ('close_triad') ; `harmonium/profiles/gmd_rock/profile.toml` → `accompaniment.chords.note_count` (4) ; `harmonium/profiles/gmd_rock/profile.toml` → `accompaniment.chords.color` (table de 3 champs) ; `harmonium/profiles/gmd_rock/profile.toml` → `accompaniment.chords.spread.up_note_count` (3) ; `harmonium/profiles/gmd_rock/profile.toml` → `accompaniment.chords.spread.max_spread_ratio` (0.4).
3. **batterie — coups par mesure : hat_open** (écart : 3,34 × l'écart typique entre deux styles) : généré 0,00 coups, cible 0,52 coups (pdmx) ; valeur par source : gmd 0,77, groove2groove 0,87, lmd 0,79, pdmx 0,52, rwc 1,25, xmidi 0,87.
   Réglé par : `harmonium/profiles/gmd_rock/percussion.toml` → `patterns` (22 entrées) ; `harmonium/profiles/gmd_rock/percussion.toml` → `phrases` (42 entrées) ; `harmonium/profiles/gmd_rock/percussion.toml` → `voices` (10 entrées (kick, hat, open, pedal, ride, snare…)) ; `harmonium/profiles/gmd_rock/dynamics.toml` → `percussion_intensity` ([[0.0, -1.0], [0.5, 0.0], [1.0, 1.0]]) ; `harmonium/profiles/gmd_rock/dynamics.toml` → `density_percussion` ([[0.0, -1.0], [0.5, 0.0], [1.0, 1.0]]) ; `harmonium/profiles/gmd_rock/session.toml` → `variants[group=kit]` (3 entrées (room, standard, power)).
4. **basse — degrés hors temps** (écart : 2,90 × l'écart typique entre deux styles) : écart moyen 0,44 vs groove2groove ; plus grands écarts : classe root : généré 0,95 pour cible 0,52; classe fifth : généré 0,02 pour cible 0,17; classe third : généré 0,00 pour cible 0,10.
   Réglé par : `harmonium/profiles/gmd_rock/profile.toml` → `accompaniment.bass.motifs` (6 entrées) ; `harmonium/profiles/gmd_rock/profile.toml` → `accompaniment.bass.templates` (1 entrées).
5. **comping — notes par attaque** (écart : 2,81 × l'écart typique entre deux styles) : écart moyen 0,59 vs groove2groove ; plus grands écarts : classe 1 : généré 0,00 pour cible 0,32; classe 4 : généré 0,47 pour cible 0,17; classe 3 : généré 0,51 pour cible 0,22.
   Réglé par : `harmonium/profiles/gmd_rock/profile.toml` → `accompaniment.chords.voicing` ('close_triad') ; `harmonium/profiles/gmd_rock/profile.toml` → `accompaniment.chords.note_count` (4) ; `harmonium/profiles/gmd_rock/profile.toml` → `accompaniment.chords.color` (table de 3 champs) ; `harmonium/profiles/gmd_rock/profile.toml` → `accompaniment.chords.spread.up_note_count` (3) ; `harmonium/profiles/gmd_rock/profile.toml` → `accompaniment.chords.spread.max_spread_ratio` (0.4).

Grille utilisateur, plus grands écarts : comping — tierce et septième ensemble (7,98) ; comping — tierce présente (6,82) ; batterie — coups par mesure : hat_open (3,34) ; basse — degrés hors temps (2,92) ; basse — intervalle à la fondamentale (2,82).

### Métriques : généré et références (grille par défaut)

Cellules : valeur de la source ; `d x` = distance de la distribution ou du vecteur au généré ; « écart » = moyenne des écarts normalisés sur les sources.


**basse**

| métrique | généré | `groove2groove` | `lmd` | `pdmx` | `rwc` | `xmidi` | écart |
|---|---|---|---|---|---|---|---|
| notes par mesure (moyenne) (notes) | 6,54 | 5,07 | 6,15 | 5,10 | 8,66 | 5,46 | 1,07 |
| probabilité d'attaque par pas | vecteur | d 0,14 | d 0,13 | d 0,13 | d 0,20 | d 0,14 | 1,07 |
| mesures couvertes par les motifs x/. de la banque | 0,81 | 0,39 | 0,43 | 0,53 | 0,50 | 0,39 | 1,32 |
| répétition du rythme (retards 1, 2, 4, 8) | vecteur | d 0,14 | d 0,05 | d 0,10 | d 0,07 | d 0,03 | 0,38 |
| répétition rythme + contour (retards 1, 2, 4, 8) | vecteur | d 0,15 | d 0,07 | d 0,15 | d 0,05 | d 0,06 | 0,51 |
| degrés au premier temps | distribution | d 0,32 | d 0,39 | d 0,45 | d 0,72 | d 0,41 | 2,38 |
| degrés aux autres temps | distribution | d 0,37 | d 0,47 | d 0,52 | d 0,79 | d 0,48 | 2,30 |
| degrés hors temps | distribution | d 0,44 | d 0,52 | d 0,59 | d 0,65 | d 0,53 | 2,90 |
| intervalle à la fondamentale | distribution | d 0,39 | d 0,47 | d 0,54 | d 0,69 | d 0,49 | 2,79 |
| approche de l'accord suivant | distribution | d 0,26 | d 0,22 | d 0,27 | d 0,36 | d 0,20 | 1,63 |
| arrivée sur un changement d'accord | distribution | d 0,37 | d 0,45 | d 0,48 | d 0,72 | d 0,49 | 2,13 |
| intervalles mélodiques | distribution | d 0,30 | d 0,41 | d 0,36 | d 0,18 | d 0,32 | 1,02 |
| registre, médiane (MIDI) | 38,0 | 36,0 | 38,0 | 38,0 | 36,0 | 36,0 | 0,32 |
| registre, étendue p5–p95 (demi-tons) | 16,0 | 14,0 | 39,0 | 23,0 | 20,0 | 22,0 | 1,64 |
| durée médiane (temps) | 0,50 | 0,44 | 0,44 | 0,50 | 0,42 | 0,50 | 0,19 |
| durée / temps jusqu'à l'attaque suivante, médiane | 1,00 | 0,81 | 0,89 | 1,00 | 1,00 | 1,00 | 0,59 |
| part de notes détachées (< 0,5) | 0,00 | 0,15 | 0,21 | 0,12 | 0,03 | 0,06 | 1,88 |
| vélocité moyenne (MIDI) | 90,1 | 84,6 | 97,2 | 85,3 | 103 | 100 | 0,84 |
| vélocité, écart type (MIDI) | 11,4 | 14,3 | 22,6 | 15,3 | 14,2 | 17,6 | 1,33 |

**comping**

| métrique | généré | `groove2groove` | `guitarset` | `lmd` | `pdmx` | `rwc` | `xmidi` | écart |
|---|---|---|---|---|---|---|---|---|
| attaques par mesure (moyenne) (attaques) | 4,37 | 6,30 | 9,66 | 7,72 | 5,09 | 5,56 | 7,37 | 0,76 |
| probabilité d'attaque par pas | vecteur | d 0,14 | d 0,33 | d 0,21 | d 0,10 | d 0,13 | d 0,20 | 0,91 |
| mesures couvertes par les motifs x/. de la banque | 0,73 | 0,29 | 0,34 | 0,40 | 0,44 | 0,43 | 0,36 | 1,11 |
| part d'attaques hors temps | 0,34 | 0,53 | 0,59 | 0,56 | 0,48 | 0,53 | 0,57 | 2,11 |
| part d'anticipations (dernière croche) | 0,10 | 0,11 | 0,14 | 0,12 | 0,11 | 0,14 | 0,12 | 1,26 |
| répétition du rythme (retards 1, 2, 4, 8) | vecteur | d 0,15 | d 0,24 | d 0,07 | d 0,15 | d 0,05 | d 0,05 | 0,58 |
| répétition rythme + classes de hauteur (retards 1, 2, 4, 8) | vecteur | d 0,04 | d 0,05 | d 0,09 | d 0,18 | d 0,10 | d 0,08 | 0,97 |
| notes par attaque | distribution | d 0,59 | d 0,65 | d 0,63 | d 0,64 | d 0,79 | d 0,62 | 2,80 |
| étendue d'un voicing, médiane (demi-tons) | 12,0 | 7,00 | 7,00 | 8,00 | 7,00 | 7,00 | 7,00 | 1,24 |
| attaques multi-notes dans les empilements les plus vus de la banque | 0,51 | 0,43 | 0,70 | 0,44 | 0,79 | 1,00 | 0,55 | 0,82 |
| tierce présente | 0,50 | 0,51 | 0,39 | 0,51 | 0,50 | 0,43 | 0,45 | 0,58 |
| septième présente | 0,00 | 0,42 | 0,04 | 0,16 | 0,17 | 0,29 | 0,18 | 2,06 |
| fondamentale présente | 0,98 | 0,55 | 0,75 | 0,64 | 0,63 | 0,44 | 0,59 | 3,78 |
| tierce et septième ensemble | 0,00 | 0,30 | 0,02 | 0,10 | 0,10 | 0,25 | 0,11 | 1,98 |
| tension diatonique présente | 0,04 | 0,10 | 0,12 | 0,08 | 0,07 | 0,09 | 0,11 | 1,06 |
| intervalles à la fondamentale présents | distribution | d 0,93 | d 0,49 | d 0,63 | d 0,73 | d 1,24 | d 0,75 | 1,90 |
| registre moyen d'un voicing, médiane (MIDI) | 58,3 | 59,0 | 55,3 | 57,0 | 62,0 | 48,3 | 58,5 | 0,52 |
| note la plus grave, médiane (MIDI) | 52,0 | 55,0 | 50,0 | 50,0 | 59,0 | 45,0 | 53,0 | 0,66 |
| note la plus aiguë, médiane (MIDI) | 64,0 | 64,0 | 60,0 | 64,0 | 66,0 | 53,0 | 64,0 | 0,43 |
| durée médiane (temps) | 0,50 | 0,45 | 0,48 | 0,42 | 0,50 | 0,50 | 0,38 | 0,33 |
| durée / écart à l'attaque suivante, médiane | 1,00 | 0,96 | 1,02 | 0,98 | 0,95 | 0,99 | 1,00 | 0,16 |
| part d'attaques détachées (< 0,5) | 0,00 | 0,20 | 0,04 | 0,22 | 0,21 | 0,08 | 0,10 | 1,45 |
| vélocité moyenne (MIDI) | 82,3 | 65,2 | — | 88,0 | 84,2 | 103 | 90,2 | 1,31 |
| vélocité, écart type (MIDI) | 16,2 | 18,5 | — | 23,6 | 17,3 | 17,9 | 21,2 | 1,36 |
| notes fantômes (< 60 % de la médiane) | 0,04 | 0,03 | — | 0,05 | 0,01 | 0,04 | 0,02 | 0,73 |

**batterie**

| métrique | généré | `gmd` | `groove2groove` | `lmd` | `pdmx` | `rwc` | `xmidi` | écart |
|---|---|---|---|---|---|---|---|---|
| coups par mesure : kick (coups) | 2,25 | 3,60 | 3,52 | 3,30 | 2,61 | 4,15 | 3,31 | 1,03 |
| coups par mesure : snare (coups) | 4,64 | 3,72 | 2,89 | 2,26 | 1,75 | 3,61 | 2,54 | 1,43 |
| coups par mesure : sidestick (coups) | 0,00 | 0,09 | 0,28 | 0,24 | 0,56 | 0,01 | 0,19 | 0,58 |
| coups par mesure : hat_closed (coups) | 2,44 | 2,88 | 4,84 | 4,46 | 1,94 | 3,51 | 3,57 | 0,66 |
| coups par mesure : hat_pedal (coups) | 0,80 | 1,75 | 0,72 | 0,57 | 1,64 | 0,08 | 0,60 | 1,18 |
| coups par mesure : hat_open (coups) | 0,00 | 0,77 | 0,87 | 0,79 | 0,52 | 1,25 | 0,87 | 3,18 |
| coups par mesure : ride (coups) | 2,98 | 2,51 | 1,33 | 0,95 | 0,70 | 0,96 | 0,90 | 1,98 |
| coups par mesure : ride_bell (coups) | 0,00 | 0,18 | 0,23 | 0,14 | 0,14 | 0,00 | 0,15 | 1,19 |
| coups par mesure : crash (coups) | 0,32 | 0,55 | 0,15 | 0,51 | 0,55 | 0,74 | 0,55 | 1,91 |
| coups par mesure : tom (coups) | 1,40 | 1,45 | 0,47 | 0,62 | 1,06 | 0,44 | 0,69 | 1,49 |
| probabilité par pas : kick | vecteur | d 0,09 | d 0,10 | d 0,10 | d 0,08 | d 0,17 | d 0,09 | 0,83 |
| probabilité par pas : snare | vecteur | d 0,08 | d 0,11 | d 0,15 | d 0,18 | d 0,18 | d 0,13 | 1,09 |
| probabilité par pas : hat_closed | vecteur | d 0,06 | d 0,17 | d 0,13 | d 0,06 | d 0,16 | d 0,08 | 0,61 |
| probabilité par pas : hat_pedal | vecteur | d 0,07 | d 0,06 | d 0,06 | d 0,07 | d 0,05 | d 0,06 | 0,99 |
| probabilité par pas : hat_open | vecteur | d 0,04 | d 0,05 | d 0,05 | d 0,04 | d 0,08 | d 0,06 | 1,93 |
| probabilité par pas : ride | vecteur | d 0,08 | d 0,13 | d 0,14 | d 0,15 | d 0,13 | d 0,14 | 2,32 |
| rôle qui porte la pulsation | distribution | d 0,13 | d 0,36 | d 0,40 | d 0,32 | d 0,38 | d 0,39 | 0,88 |
| figure de la pulsation | distribution | d 0,33 | d 0,12 | d 0,07 | d 0,16 | d 0,26 | d 0,10 | 0,56 |
| mesures couvertes par les motifs de grosse caisse de la banque | 0,42 | 0,31 | 0,52 | 0,57 | 0,62 | 0,01 | 0,51 | 0,62 |
| mesures couvertes par les motifs de caisse claire de la banque | 0,56 | 0,46 | 0,62 | 0,75 | 0,83 | 0,68 | 0,67 | 0,59 |
| mesures couvertes par les couples grosse caisse / caisse claire de la banque | 0,17 | 0,11 | 0,28 | 0,37 | 0,42 | — | 0,30 | 0,76 |
| répétition du couple grosse caisse / caisse claire (retards 1, 2, 4, 8) | vecteur | d 0,07 | d 0,27 | d 0,43 | d 0,53 | d 0,26 | d 0,38 | 1,87 |
| vélocité moyenne : kick (MIDI) | 101 | 70,5 | 82,3 | 104 | 88,4 | 100 | 101 | 0,82 |
| vélocité moyenne : snare (MIDI) | 85,7 | 81,2 | 81,4 | 99,6 | 88,3 | 102 | 96,3 | 0,73 |
| vélocité moyenne : hat_closed (MIDI) | 63,1 | 74,8 | 74,0 | 83,8 | 87,1 | 67,3 | 83,7 | 2,07 |
| vélocité moyenne : hat_pedal (MIDI) | 78,3 | 74,5 | 77,9 | 88,5 | 83,8 | — | 87,8 | 0,69 |
| vélocité moyenne : hat_open (MIDI) | — | 66,8 | 78,4 | 91,5 | 86,6 | 86,7 | 88,7 | — |
| vélocité moyenne : ride (MIDI) | 77,9 | 71,2 | 83,5 | 91,4 | 94,3 | 81,8 | 87,2 | 1,25 |
| vélocité moyenne : crash (MIDI) | 82,3 | 85,0 | 89,8 | 89,9 | 93,0 | 98,5 | 90,7 | 0,87 |
| vélocité moyenne : tom (MIDI) | 80,8 | 81,9 | 64,2 | 93,5 | 94,1 | 89,9 | 92,8 | 1,13 |

**mise en place, tempo, swing**

| métrique | généré | `gmd` | `groove2groove` | `guitarset` | `lmd` | `pdmx` | `rwc` | `xmidi` | écart |
|---|---|---|---|---|---|---|---|---|---|
| tempo, médiane (BPM) | 106 | 100 | 118 | 124 | 116 | 120 | 120 | 119 | 0,55 |
| graines dans la plage p10–p90 de la référence | 1,00 | 0,80 | 0,80 | 0,80 | 0,80 | 0,80 | 0,80 | 0,80 | 1,41 |
| position de la croche retardée, médiane | 0,52 | 0,52 | 0,50 | 0,55 | 0,50 | 0,50 | 0,50 | 0,50 | 0,28 |
| pièces en grille ternaire | 0,00 | 0,13 | 0,05 | 0,08 | 0,10 | 0,08 | 0,00 | 0,09 | 0,22 |
| comping : écart à la grille, écart type (ms) | 1,85 | — | 21,1 | 27,4 | — | — | — | — | 1,91 |
| comping : écart à la grille, médiane (ms) | -5,21 | — | 0,00 | 8,14 | — | — | — | — | 2,61 |
| batterie : écart à la grille, écart type (ms) | 9,61 | 30,4 | — | — | — | — | — | — | 1,86 |
| batterie : écart à la grille, médiane (ms) | -2,05 | -3,41 | — | — | — | — | — | — | 0,17 |
| kick : écart médian à la grille (ms) | -4,20 | -6,10 | — | — | — | — | — | — | 0,20 |
| snare : écart médian à la grille (ms) | -3,00 | -3,70 | — | — | — | — | — | — | 0,07 |
| hat_closed : écart médian à la grille (ms) | -7,40 | -7,40 | — | — | — | — | — | — | 0,00 |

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

Distance moyenne **1,14** (grille par défaut), 1,02 (grille utilisateur). Tempos générés 80–105 BPM, 0 graines sur 16 détectées ternaires. Percussion hors rôles GMD : 0 % des coups. Accords du moteur non analysés : 0.

### Distance par couche et par source

| couche | `gmd` | `groove2groove` | `lmd` | couche | grille utilisateur |
|---|---|---|---|---|---|
| basse | — | 0,98 (19) | 1,66 (19) | **1,32** | 1,41 |
| comping | — | 1,06 (25) | 1,32 (25) | **1,19** | 1,21 |
| batterie | 1,34 (28) | 0,81 (28) | 1,12 (28) | **1,09** | 1,04 |
| mise en place, tempo, swing | 0,37 (9) | 0,59 (4) | 0,45 (4) | **0,47** | 0,43 |
| harmonie | — | — | 1,62 (13) | **1,62** | — |

Entre parenthèses : nombre de métriques comparées à cette source.

### Les plus grands écarts

1. **comping — tierce et septième ensemble** (écart : 6,54 × l'écart typique entre deux styles) : généré 0,73, cible 0,38 (groove2groove) ; valeur par source : groove2groove 0,38, lmd 0,13.
   Réglé par : `harmonium/profiles/gmd_soul/profile.toml` → `accompaniment.chords.voicing` ('drop2') ; `harmonium/profiles/gmd_soul/profile.toml` → `accompaniment.chords.color` (table de 5 champs).
2. **harmonie — durée des accords (mesures par accord)** (écart : 4,97 × l'écart typique entre deux styles) : écart moyen 0,70 vs lmd ; plus grands écarts : classe demi_mesure : généré 0,00 pour cible 0,70; classe 1 : généré 0,90 pour cible 0,21; classe 2 : généré 0,09 pour cible 0,07.
   Réglé par : `harmonium/profiles/gmd_soul/profile.toml` → `harmony` (table de 4 champs).
3. **comping — tension diatonique présente** (écart : 4,84 × l'écart typique entre deux styles) : généré 0,36, cible 0,12 (lmd) ; valeur par source : groove2groove 0,12, lmd 0,12.
   Réglé par : `harmonium/profiles/gmd_soul/profile.toml` → `accompaniment.chords.voicing` ('drop2') ; `harmonium/profiles/gmd_soul/profile.toml` → `accompaniment.chords.color` (table de 5 champs).
4. **basse — part de notes détachées (< 0,5)** (écart : 3,86 × l'écart typique entre deux styles) : généré 0,01, cible 0,23 (groove2groove) ; valeur par source : groove2groove 0,23, lmd 0,24.
   Réglé par : `harmonium/profiles/gmd_soul/profile.toml` → `accompaniment.bass.motifs` (5 entrées) ; `harmonium/profiles/gmd_soul/profile.toml` → `accompaniment.bass.templates` (1 entrées).
5. **harmonie — répétition de l'accord à 8 mesures** (écart : 3,39 × l'écart typique entre deux styles) : généré 0,06, cible 0,37 (lmd) ; valeur par source : lmd 0,37.
   Réglé par : `harmonium/profiles/gmd_soul/profile.toml` → `harmony` (table de 4 champs).

Grille utilisateur, plus grands écarts : comping — tension diatonique présente (4,79) ; comping — tierce présente (4,62) ; basse — part de notes détachées (< 0,5) (3,71) ; basse — registre, étendue p5–p95 (2,87) ; batterie — probabilité par pas : ride (2,18).

### Métriques : généré et références (grille par défaut)

Cellules : valeur de la source ; `d x` = distance de la distribution ou du vecteur au généré ; « écart » = moyenne des écarts normalisés sur les sources.


**basse**

| métrique | généré | `groove2groove` | `lmd` | écart |
|---|---|---|---|---|
| notes par mesure (moyenne) (notes) | 5,00 | 4,43 | 5,83 | 0,58 |
| probabilité d'attaque par pas | vecteur | d 0,19 | d 0,17 | 1,26 |
| mesures couvertes par les motifs x/. de la banque | 0,20 | 0,29 | 0,38 | 0,52 |
| répétition du rythme (retards 1, 2, 4, 8) | vecteur | d 0,05 | d 0,29 | 0,81 |
| répétition rythme + contour (retards 1, 2, 4, 8) | vecteur | d 0,05 | d 0,15 | 0,50 |
| degrés au premier temps | distribution | d 0,27 | d 0,34 | 1,60 |
| degrés aux autres temps | distribution | d 0,32 | d 0,38 | 1,54 |
| degrés hors temps | distribution | d 0,38 | d 0,48 | 2,29 |
| intervalle à la fondamentale | distribution | d 0,30 | d 0,37 | 1,79 |
| approche de l'accord suivant | distribution | d 0,22 | d 0,18 | 1,26 |
| arrivée sur un changement d'accord | distribution | d 0,31 | d 0,41 | 1,53 |
| intervalles mélodiques | distribution | d 0,39 | d 0,47 | 1,40 |
| registre, médiane (MIDI) | 36,0 | 36,0 | 39,0 | 0,40 |
| registre, étendue p5–p95 (demi-tons) | 19,0 | 15,0 | 41,0 | 2,44 |
| durée médiane (temps) | 0,75 | 0,42 | 0,42 | 1,55 |
| durée / temps jusqu'à l'attaque suivante, médiane | 0,99 | 0,77 | 0,83 | 1,87 |
| part de notes détachées (< 0,5) | 0,01 | 0,23 | 0,24 | 3,86 |
| vélocité moyenne (MIDI) | 89,4 | 85,4 | 93,1 | 0,40 |
| vélocité, écart type (MIDI) | 11,1 | 13,1 | 22,0 | 1,58 |

**comping**

| métrique | généré | `groove2groove` | `lmd` | écart |
|---|---|---|---|---|
| attaques par mesure (moyenne) (attaques) | 4,45 | 5,19 | 7,65 | 0,58 |
| probabilité d'attaque par pas | vecteur | d 0,14 | d 0,22 | 0,88 |
| mesures couvertes par les motifs x/. de la banque | 0,25 | 0,28 | 0,30 | 0,14 |
| part d'attaques hors temps | 0,55 | 0,58 | 0,59 | 0,36 |
| part d'anticipations (dernière croche) | 0,17 | 0,11 | 0,12 | 2,54 |
| répétition du rythme (retards 1, 2, 4, 8) | vecteur | d 0,13 | d 0,13 | 0,64 |
| répétition rythme + classes de hauteur (retards 1, 2, 4, 8) | vecteur | d 0,01 | d 0,09 | 0,57 |
| notes par attaque | distribution | d 0,62 | d 0,67 | 2,78 |
| étendue d'un voicing, médiane (demi-tons) | 9,00 | 8,00 | 9,00 | 0,13 |
| attaques multi-notes dans les empilements les plus vus de la banque | 0,25 | 0,38 | 0,35 | 0,53 |
| tierce présente | 0,88 | 0,59 | 0,52 | 3,98 |
| septième présente | 0,83 | 0,49 | 0,21 | 3,65 |
| fondamentale présente | 0,67 | 0,55 | 0,60 | 1,18 |
| tierce et septième ensemble | 0,73 | 0,38 | 0,13 | 4,00 |
| tension diatonique présente | 0,36 | 0,12 | 0,12 | 4,00 |
| intervalles à la fondamentale présents | distribution | d 0,74 | d 0,81 | 1,85 |
| registre moyen d'un voicing, médiane (MIDI) | 63,0 | 59,5 | 58,5 | 0,66 |
| note la plus grave, médiane (MIDI) | 58,0 | 56,0 | 52,0 | 0,72 |
| note la plus aiguë, médiane (MIDI) | 69,0 | 64,0 | 66,0 | 0,60 |
| durée médiane (temps) | 0,50 | 0,38 | 0,35 | 0,99 |
| durée / écart à l'attaque suivante, médiane | 1,00 | 0,90 | 0,94 | 0,55 |
| part d'attaques détachées (< 0,5) | 0,07 | 0,26 | 0,26 | 1,91 |
| vélocité moyenne (MIDI) | 70,3 | 59,7 | 86,4 | 1,64 |
| vélocité, écart type (MIDI) | 17,9 | 16,2 | 23,6 | 1,43 |
| notes fantômes (< 60 % de la médiane) | 0,03 | 0,05 | 0,05 | 1,09 |

**batterie**

| métrique | généré | `gmd` | `groove2groove` | `lmd` | écart |
|---|---|---|---|---|---|
| coups par mesure : kick (coups) | 2,51 | 3,72 | 3,71 | 3,35 | 0,96 |
| coups par mesure : snare (coups) | 3,66 | 4,41 | 1,98 | 2,05 | 1,05 |
| coups par mesure : sidestick (coups) | 0,00 | 0,13 | 0,35 | 0,44 | 0,78 |
| coups par mesure : hat_closed (coups) | 3,78 | 6,00 | 6,91 | 5,63 | 1,25 |
| coups par mesure : hat_pedal (coups) | 0,97 | 1,27 | 0,52 | 0,65 | 0,83 |
| coups par mesure : hat_open (coups) | 0,01 | 0,56 | 0,44 | 0,41 | 1,82 |
| coups par mesure : ride (coups) | 3,38 | 0,94 | 1,32 | 1,20 | 2,52 |
| coups par mesure : ride_bell (coups) | 0,00 | 0,31 | 0,07 | 0,09 | 1,33 |
| coups par mesure : crash (coups) | 0,00 | 0,18 | 0,02 | 0,31 | 1,32 |
| coups par mesure : tom (coups) | 0,73 | 0,32 | 0,38 | 0,45 | 0,82 |
| probabilité par pas : kick | vecteur | d 0,12 | d 0,14 | d 0,13 | 1,05 |
| probabilité par pas : snare | vecteur | d 0,09 | d 0,16 | d 0,15 | 1,05 |
| probabilité par pas : hat_closed | vecteur | d 0,16 | d 0,20 | d 0,15 | 0,96 |
| probabilité par pas : hat_pedal | vecteur | d 0,06 | d 0,08 | d 0,08 | 1,15 |
| probabilité par pas : hat_open | vecteur | d 0,03 | d 0,02 | d 0,02 | 0,92 |
| probabilité par pas : ride | vecteur | d 0,17 | d 0,19 | d 0,18 | 3,23 |
| rôle qui porte la pulsation | distribution | d 0,45 | d 0,46 | d 0,44 | 1,19 |
| figure de la pulsation | distribution | d 0,25 | d 0,24 | d 0,25 | 0,79 |
| mesures couvertes par les motifs de grosse caisse de la banque | 0,96 | 0,58 | 0,48 | 0,56 | 0,83 |
| mesures couvertes par les motifs de caisse claire de la banque | 0,81 | 0,50 | 0,85 | 0,77 | 0,51 |
| mesures couvertes par les couples grosse caisse / caisse claire de la banque | 0,62 | 0,30 | 0,38 | 0,36 | 1,28 |
| répétition du couple grosse caisse / caisse claire (retards 1, 2, 4, 8) | vecteur | d 0,26 | d 0,04 | d 0,11 | 0,77 |
| vélocité moyenne : kick (MIDI) | 74,7 | 45,1 | 75,2 | 99,3 | 1,35 |
| vélocité moyenne : snare (MIDI) | 85,5 | 70,7 | 84,7 | 93,1 | 0,65 |
| vélocité moyenne : hat_closed (MIDI) | 61,7 | 68,9 | 69,3 | 81,3 | 1,54 |
| vélocité moyenne : hat_pedal (MIDI) | 60,0 | 65,0 | 66,2 | 79,4 | 1,19 |
| vélocité moyenne : hat_open (MIDI) | — | 92,6 | 75,6 | 83,1 | — |
| vélocité moyenne : ride (MIDI) | 71,3 | 53,9 | 72,1 | 76,0 | 1,04 |
| vélocité moyenne : crash (MIDI) | — | 83,1 | 91,9 | 84,0 | — |
| vélocité moyenne : tom (MIDI) | 81,1 | 79,3 | 59,3 | 89,7 | 1,12 |

**mise en place, tempo, swing**

| métrique | généré | `gmd` | `groove2groove` | `lmd` | écart |
|---|---|---|---|---|---|
| tempo, médiane (BPM) | 102 | 102 | 120 | 99,0 | 0,33 |
| graines dans la plage p10–p90 de la référence | 0,88 | 0,80 | 0,80 | 0,80 | 0,63 |
| position de la croche retardée, médiane | 0,47 | 0,50 | 0,50 | 0,50 | 0,45 |
| pièces en grille ternaire | 0,00 | 0,07 | 0,09 | 0,14 | 0,30 |
| batterie : écart à la grille, écart type (ms) | 7,77 | 28,1 | — | — | 1,83 |
| batterie : écart à la grille, médiane (ms) | -16,8 | -13,1 | — | — | 0,48 |
| kick : écart médian à la grille (ms) | -18,4 | -15,5 | — | — | 0,30 |
| snare : écart médian à la grille (ms) | -13,6 | -11,7 | — | — | 0,19 |
| hat_closed : écart médian à la grille (ms) | -10,5 | -8,90 | — | — | 0,24 |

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

## `afrocuban_bolero` — profil `gmd_afrocuban`, variante imposée `sous_style=bolero`

Distance moyenne **1,52** (grille par défaut), 1,43 (grille utilisateur). Tempos générés 88–110 BPM, 0 graines sur 16 détectées ternaires. Percussion hors rôles GMD : 77 % des coups (hauteurs 70, 61, 60, 56, 62, 63, 73, 82). Accords du moteur non analysés : 0.

### Distance par couche et par source

| couche | `groove2groove` | `lmd` | `midi_archives` | couche | grille utilisateur |
|---|---|---|---|---|---|
| basse | 0,77 (19) | 1,67 (19) | 1,86 (19) | **1,43** | 1,44 |
| comping | 0,95 (25) | 1,54 (25) | 1,78 (25) | **1,42** | 1,45 |
| batterie | 2,24 (27) | 2,07 (27) | 1,87 (26) | **2,06** | 2,07 |
| mise en place, tempo, swing | 0,72 (10) | 0,26 (4) | 1,25 (10) | **0,74** | 0,75 |
| harmonie | — | 1,97 (13) | 1,87 (13) | **1,92** | — |

Entre parenthèses : nombre de métriques comparées à cette source.

### Les plus grands écarts

1. **comping — vélocité, écart type** (écart : 6,46 × l'écart typique entre deux styles) : généré 4,76 MIDI, cible 10,1 MIDI (groove2groove) ; valeur par source : groove2groove 10,1, lmd 33,8, midi_archives 19,8.
   Réglé par : `harmonium/profiles/gmd_afrocuban/profile.toml` → `accompaniment.chords.comping` (48 entrées) ; `harmonium/profiles/gmd_afrocuban/profile.toml` → `performance.tracks.Chords.velocity_min` (32) ; `harmonium/profiles/gmd_afrocuban/profile.toml` → `accompaniment.chords.spread.velocity_jitter` (4) ; `harmonium/profiles/gmd_afrocuban/dynamics.toml` → `chords_velocity` ([[0.0, 0.65], [0.5, 1.0], [1.0, 1.3]]).
2. **batterie — vélocité moyenne : hat_pedal** (écart : 6,17 × l'écart typique entre deux styles) : généré 36,4 MIDI, cible 66,2 MIDI (groove2groove) ; valeur par source : groove2groove 66,2, lmd 127, midi_archives 74,5.
   Réglé par : `harmonium/profiles/gmd_afrocuban/percussion.toml` → `voices` (24 entrées (kick, hat_pedal, hat_closed, ride, ride_bell, snare…)) ; `harmonium/profiles/gmd_afrocuban/dynamics.toml` → `percussion_velocity` ([[0.0, 0.6], [0.5, 1.0], [1.0, 1.3]]).
3. **mise en place, tempo, swing — comping : écart à la grille, médiane** (écart : 6,04 × l'écart typique entre deux styles) : généré -21,5 ms, cible 0,00 ms (groove2groove) ; valeur par source : groove2groove 0,00, midi_archives 0,00.
   Réglé par : `harmonium/profiles/gmd_afrocuban/profile.toml` → `performance.tracks.Chords.offsets` (16 valeurs) ; `harmonium/profiles/gmd_afrocuban/profile.toml` → `performance.tracks.Chords.jitter` (0.02).
4. **harmonie — durée des accords (mesures par accord)** (écart : 5,45 × l'écart typique entre deux styles) : écart moyen 0,75 vs midi_archives ; plus grands écarts : classe 1 : généré 0,91 pour cible 0,17; classe demi_mesure : généré 0,06 pour cible 0,48; classe 2 : généré 0,03 pour cible 0,27.
   Réglé par : `harmonium/profiles/gmd_afrocuban/profile.toml` → `harmony` (table de 3 champs) ; `harmonium/profiles/gmd_afrocuban/profile.toml` → `harmony.parts.Grille` (table de 2 champs).
5. **batterie — vélocité moyenne : snare** (écart : 5,14 × l'écart typique entre deux styles) : généré 36,3 MIDI, cible 86,5 MIDI (midi_archives) ; valeur par source : groove2groove 97,5, lmd 110, midi_archives 86,5.
   Réglé par : `harmonium/profiles/gmd_afrocuban/percussion.toml` → `voices` (24 entrées (kick, hat_pedal, hat_closed, ride, ride_bell, snare…)) ; `harmonium/profiles/gmd_afrocuban/dynamics.toml` → `percussion_velocity` ([[0.0, 0.6], [0.5, 1.0], [1.0, 1.3]]).

Grille utilisateur, plus grands écarts : batterie — vélocité moyenne : hat_pedal (6,16) ; mise en place, tempo, swing — comping : écart à la grille, médiane (5,99) ; comping — vélocité, écart type (5,86) ; batterie — vélocité moyenne : snare (5,10) ; basse — approche de l'accord suivant (3,48).

### Métriques : généré et références (grille par défaut)

Cellules : valeur de la source ; `d x` = distance de la distribution ou du vecteur au généré ; « écart » = moyenne des écarts normalisés sur les sources.


**basse**

| métrique | généré | `groove2groove` | `lmd` | `midi_archives` | écart |
|---|---|---|---|---|---|
| notes par mesure (moyenne) (notes) | 4,29 | 3,84 | 4,66 | 4,29 | 0,23 |
| probabilité d'attaque par pas | vecteur | d 0,04 | d 0,10 | d 0,11 | 0,60 |
| mesures couvertes par les motifs x/. de la banque | 0,59 | 0,85 | 0,72 | 0,21 | 1,05 |
| répétition du rythme (retards 1, 2, 4, 8) | vecteur | d 0,09 | d 0,35 | d 0,31 | 1,20 |
| répétition rythme + contour (retards 1, 2, 4, 8) | vecteur | d 0,08 | d 0,31 | d 0,13 | 0,91 |
| degrés au premier temps | distribution | d 0,00 | d 0,30 | d 0,14 | 0,75 |
| degrés aux autres temps | distribution | d 0,15 | d 0,23 | d 0,35 | 1,06 |
| degrés hors temps | distribution | d 0,38 | d 0,57 | d 0,55 | 2,65 |
| intervalle à la fondamentale | distribution | d 0,22 | d 0,24 | d 0,35 | 1,45 |
| approche de l'accord suivant | distribution | d 0,35 | d 0,34 | d 0,47 | 2,40 |
| arrivée sur un changement d'accord | distribution | d 0,05 | d 0,29 | d 0,41 | 1,05 |
| intervalles mélodiques | distribution | d 0,32 | d 0,63 | d 0,49 | 1,55 |
| registre, médiane (MIDI) | 41,0 | 38,0 | 35,0 | 36,0 | 1,24 |
| registre, étendue p5–p95 (demi-tons) | 10,0 | 18,0 | 15,0 | 36,0 | 2,29 |
| durée médiane (temps) | 0,50 | 0,82 | 0,50 | 0,47 | 0,55 |
| durée / temps jusqu'à l'attaque suivante, médiane | 0,86 | 0,90 | 1,00 | 0,60 | 1,44 |
| part de notes détachées (< 0,5) | 0,06 | 0,02 | 0,16 | 0,38 | 2,08 |
| vélocité moyenne (MIDI) | 66,6 | 72,8 | 109 | 100 | 2,71 |
| vélocité, écart type (MIDI) | 6,12 | 7,08 | 19,4 | 13,4 | 1,75 |

**comping**

| métrique | généré | `groove2groove` | `lmd` | `midi_archives` | écart |
|---|---|---|---|---|---|
| attaques par mesure (moyenne) (attaques) | 7,96 | 10,8 | 3,31 | 6,81 | 0,85 |
| probabilité d'attaque par pas | vecteur | d 0,34 | d 0,33 | d 0,22 | 1,44 |
| mesures couvertes par les motifs x/. de la banque | 0,82 | 0,47 | 0,33 | 0,12 | 1,05 |
| part d'attaques hors temps | 0,31 | 0,61 | 0,50 | 0,42 | 2,12 |
| part d'anticipations (dernière croche) | 0,08 | 0,13 | 0,13 | 0,12 | 2,15 |
| répétition du rythme (retards 1, 2, 4, 8) | vecteur | d 0,16 | d 0,06 | d 0,08 | 0,50 |
| répétition rythme + classes de hauteur (retards 1, 2, 4, 8) | vecteur | d 0,01 | d 0,09 | d 0,06 | 0,58 |
| notes par attaque | distribution | d 0,38 | d 0,32 | d 0,36 | 1,53 |
| étendue d'un voicing, médiane (demi-tons) | 7,00 | 3,00 | 7,00 | 7,00 | 0,34 |
| attaques multi-notes dans les empilements les plus vus de la banque | 0,31 | 0,62 | 0,73 | 0,67 | 1,41 |
| tierce présente | 0,65 | 0,49 | 0,57 | 0,57 | 1,48 |
| septième présente | 0,30 | 0,41 | 0,14 | 0,09 | 1,57 |
| fondamentale présente | 0,34 | 0,37 | 0,58 | 0,59 | 1,98 |
| tierce et septième ensemble | 0,20 | 0,25 | 0,07 | 0,04 | 1,55 |
| tension diatonique présente | 0,06 | 0,05 | 0,09 | 0,04 | 0,39 |
| intervalles à la fondamentale présents | distribution | d 0,35 | d 0,42 | d 0,46 | 0,98 |
| registre moyen d'un voicing, médiane (MIDI) | 65,7 | 61,0 | 61,0 | 53,0 | 1,22 |
| note la plus grave, médiane (MIDI) | 62,0 | 57,0 | 58,0 | 48,0 | 1,38 |
| note la plus aiguë, médiane (MIDI) | 69,0 | 64,0 | 65,0 | 58,0 | 1,01 |
| durée médiane (temps) | 0,50 | 0,47 | 0,93 | 0,25 | 1,73 |
| durée / écart à l'attaque suivante, médiane | 1,00 | 1,12 | 0,98 | 0,72 | 0,97 |
| part d'attaques détachées (< 0,5) | 0,01 | 0,05 | 0,24 | 0,35 | 2,10 |
| vélocité moyenne (MIDI) | 52,7 | 55,6 | 78,9 | 88,0 | 2,52 |
| vélocité, écart type (MIDI) | 4,76 | 10,1 | 33,8 | 19,8 | 3,37 |
| notes fantômes (< 60 % de la médiane) | 0,00 | 0,01 | 0,04 | 0,02 | 1,37 |

**batterie**

| métrique | généré | `groove2groove` | `lmd` | `midi_archives` | écart |
|---|---|---|---|---|---|
| coups par mesure : kick (coups) | 1,23 | 2,26 | 2,65 | 2,21 | 1,01 |
| coups par mesure : snare (coups) | 0,93 | 0,13 | 1,43 | 7,87 | 1,67 |
| coups par mesure : sidestick (coups) | 0,23 | 0,65 | 0,35 | 0,00 | 0,66 |
| coups par mesure : hat_closed (coups) | 1,39 | 1,67 | 2,12 | 1,85 | 0,26 |
| coups par mesure : hat_pedal (coups) | 0,43 | 1,88 | 0,83 | 0,28 | 1,56 |
| coups par mesure : hat_open (coups) | 0,16 | 0,23 | 2,08 | 0,05 | 1,57 |
| coups par mesure : ride (coups) | 0,00 | 2,46 | 0,08 | 0,17 | 1,02 |
| coups par mesure : ride_bell (coups) | 0,00 | 0,49 | 0,66 | 0,00 | 2,67 |
| coups par mesure : crash (coups) | 0,00 | 0,00 | 0,43 | 0,14 | 1,48 |
| coups par mesure : tom (coups) | 0,03 | 0,37 | 0,22 | 0,25 | 0,59 |
| probabilité par pas : kick | vecteur | d 0,06 | d 0,09 | d 0,05 | 0,53 |
| probabilité par pas : snare | vecteur | d 0,06 | d 0,03 | d 0,61 | 1,58 |
| probabilité par pas : hat_closed | vecteur | d 0,02 | d 0,05 | d 0,06 | 0,24 |
| probabilité par pas : hat_pedal | vecteur | d 0,09 | d 0,02 | d 0,03 | 0,78 |
| probabilité par pas : hat_open | vecteur | d 0,00 | d 0,12 | d 0,01 | 1,51 |
| probabilité par pas : ride | vecteur | d 0,15 | d 0,00 | d 0,00 | 0,95 |
| rôle qui porte la pulsation | distribution | d 0,65 | d 0,46 | d 0,08 | 1,06 |
| figure de la pulsation | distribution | d 0,45 | d 0,28 | d 0,24 | 1,04 |
| mesures couvertes par les motifs de grosse caisse de la banque | 1,00 | 1,00 | 0,56 | 0,37 | 0,75 |
| mesures couvertes par les motifs de caisse claire de la banque | 0,98 | 0,99 | 0,92 | 0,48 | 0,80 |
| mesures couvertes par les couples grosse caisse / caisse claire de la banque | 0,20 | 0,97 | 0,48 | 0,25 | 1,74 |
| répétition du couple grosse caisse / caisse claire (retards 1, 2, 4, 8) | vecteur | d 0,63 | d 0,44 | d 0,29 | 2,61 |
| vélocité moyenne : kick (MIDI) | 48,8 | 60,0 | 97,2 | 106 | 2,81 |
| vélocité moyenne : snare (MIDI) | 36,3 | 97,5 | 110 | 86,5 | 4,00 |
| vélocité moyenne : hat_closed (MIDI) | 36,2 | 61,3 | 85,0 | 73,7 | 3,79 |
| vélocité moyenne : hat_pedal (MIDI) | 36,4 | 66,2 | 127 | 74,5 | 3,83 |
| vélocité moyenne : hat_open (MIDI) | 39,9 | 59,9 | 47,0 | — | 1,78 |
| vélocité moyenne : ride (MIDI) | — | 71,5 | — | 64,9 | — |
| vélocité moyenne : crash (MIDI) | — | — | 123 | 79,8 | — |
| vélocité moyenne : tom (MIDI) | — | 68,5 | 97,2 | 81,6 | — |

**mise en place, tempo, swing**

| métrique | généré | `groove2groove` | `lmd` | `midi_archives` | écart |
|---|---|---|---|---|---|
| tempo, médiane (BPM) | 95,5 | 105 | 90,0 | 114 | 0,52 |
| graines dans la plage p10–p90 de la référence | 0,75 | 0,80 | 0,80 | 0,80 | 0,60 |
| position de la croche retardée, médiane | 0,50 | 0,50 | 0,50 | 0,52 | 0,10 |
| pièces en grille ternaire | 0,00 | 0,00 | 0,00 | 0,50 | 0,50 |
| comping : écart à la grille, écart type (ms) | 22,6 | 21,7 | — | 40,0 | 0,78 |
| comping : écart à la grille, médiane (ms) | -21,5 | 0,00 | — | 0,00 | 4,00 |
| basse − grosse caisse, médiane (ms) | 0,00 | 0,00 | — | 0,00 | 0,00 |
| basse − grosse caisse, écart type (ms) | 1,79 | 5,74 | — | 5,68 | 0,37 |
| comping − caisse claire, médiane (ms) | 7,89 | 0,00 | — | 0,00 | 1,73 |
| comping − caisse claire, écart type (ms) | 23,4 | 22,8 | — | 23,5 | 0,03 |

**harmonie**

| métrique | généré | `lmd` | `midi_archives` | écart |
|---|---|---|---|---|
| changements d'accord par mesure (médiane) (changements) | 0,98 | 1,55 | 0,73 | 1,27 |
| durée des accords (mesures par accord) | distribution | d 0,80 | d 0,75 | 4,00 |
| accords distincts sur 16 mesures (médiane) (accords) | 7,00 | 7,80 | 4,29 | 1,21 |
| accords distincts sur 32 mesures (médiane) (accords) | 8,00 | 10,0 | 6,00 | 1,12 |
| fenêtres de 8 mesures sur ≤ 2 accords | 0,00 | 0,00 | 0,40 | 1,12 |
| répétition de l'accord à 8 mesures | 0,41 | 0,27 | 0,56 | 1,59 |
| répétition de l'accord à 16 mesures | 0,58 | 0,23 | 0,37 | 3,30 |
| qualités d'accord (part du temps) | distribution | d 0,34 | d 0,51 | 1,09 |
| part d'accords de dominante | 0,35 | 0,10 | 0,10 | 1,72 |
| part de dominantes secondaires | 0,08 | 0,01 | 0,04 | 1,06 |
| degrés des accords (part du temps) | distribution | d 0,29 | d 0,27 | 1,52 |
| part du temps sur des racines hors gamme | 0,01 | 0,10 | 0,13 | 2,18 |
| part de pièces en mode mineur | 0,00 | 0,50 | 0,25 | 2,56 |

## `afrocuban_cha_cha` — profil `gmd_afrocuban`, variante imposée `sous_style=cha_cha`

Distance moyenne **1,30** (grille par défaut), 1,28 (grille utilisateur). Tempos générés 115–135 BPM, 0 graines sur 16 détectées ternaires. Percussion hors rôles GMD : 77 % des coups (hauteurs 73, 70, 56, 60, 62, 63, 64). Accords du moteur non analysés : 0.

### Distance par couche et par source

| couche | `groove2groove` | `midi_archives` | couche | grille utilisateur |
|---|---|---|---|---|
| basse | 0,79 (19) | 1,58 (19) | **1,18** | 1,17 |
| comping | 1,01 (25) | 1,25 (25) | **1,13** | 1,27 |
| batterie | 1,84 (27) | 2,33 (27) | **2,09** | 2,08 |
| mise en place, tempo, swing | 0,84 (10) | 0,38 (4) | **0,61** | 0,60 |
| harmonie | — | 1,49 (13) | **1,49** | — |

Entre parenthèses : nombre de métriques comparées à cette source.

### Les plus grands écarts

1. **harmonie — durée des accords (mesures par accord)** (écart : 5,84 × l'écart typique entre deux styles) : écart moyen 0,83 vs midi_archives ; plus grands écarts : classe 1 : généré 0,92 pour cible 0,10; classe demi_mesure : généré 0,00 pour cible 0,82; classe 4 : généré 0,00 pour cible 0,01.
   Réglé par : `harmonium/profiles/gmd_afrocuban/profile.toml` → `harmony` (table de 3 champs) ; `harmonium/profiles/gmd_afrocuban/profile.toml` → `harmony.parts.Grille` (table de 2 champs).
2. **batterie — vélocité moyenne : hat_closed** (écart : 5,80 × l'écart typique entre deux styles) : généré 38,6 MIDI, cible 68,7 MIDI (groove2groove) ; valeur par source : groove2groove 68,7, midi_archives 94,6.
   Réglé par : `harmonium/profiles/gmd_afrocuban/percussion.toml` → `voices` (24 entrées (kick, hat_pedal, hat_closed, ride, ride_bell, snare…)) ; `harmonium/profiles/gmd_afrocuban/dynamics.toml` → `percussion_velocity` ([[0.0, 0.6], [0.5, 1.0], [1.0, 1.3]]).
3. **batterie — vélocité moyenne : hat_open** (écart : 5,72 × l'écart typique entre deux styles) : généré 42,4 MIDI, cible 80,7 MIDI (groove2groove) ; valeur par source : groove2groove 80,7, midi_archives 91,0.
   Réglé par : `harmonium/profiles/gmd_afrocuban/percussion.toml` → `voices` (24 entrées (kick, hat_pedal, hat_closed, ride, ride_bell, snare…)) ; `harmonium/profiles/gmd_afrocuban/dynamics.toml` → `percussion_velocity` ([[0.0, 0.6], [0.5, 1.0], [1.0, 1.3]]).
4. **mise en place, tempo, swing — comping : écart à la grille, médiane** (écart : 5,13 × l'écart typique entre deux styles) : généré -18,3 ms, cible 0,00 ms (groove2groove) ; valeur par source : groove2groove 0,00.
   Réglé par : `harmonium/profiles/gmd_afrocuban/profile.toml` → `performance.tracks.Chords.offsets` (16 valeurs) ; `harmonium/profiles/gmd_afrocuban/profile.toml` → `performance.tracks.Chords.jitter` (0.02).
5. **comping — vélocité, écart type** (écart : 4,58 × l'écart typique entre deux styles) : généré 6,55 MIDI, cible 16,1 MIDI (groove2groove) ; valeur par source : groove2groove 16,1, midi_archives 20,4.
   Réglé par : `harmonium/profiles/gmd_afrocuban/profile.toml` → `accompaniment.chords.comping` (48 entrées) ; `harmonium/profiles/gmd_afrocuban/profile.toml` → `performance.tracks.Chords.velocity_min` (32) ; `harmonium/profiles/gmd_afrocuban/profile.toml` → `accompaniment.chords.spread.velocity_jitter` (4) ; `harmonium/profiles/gmd_afrocuban/dynamics.toml` → `chords_velocity` ([[0.0, 0.65], [0.5, 1.0], [1.0, 1.3]]).

Grille utilisateur, plus grands écarts : batterie — vélocité moyenne : hat_closed (5,76) ; batterie — vélocité moyenne : hat_open (5,66) ; mise en place, tempo, swing — comping : écart à la grille, médiane (5,13) ; comping — tierce présente (4,26) ; comping — tierce et septième ensemble (3,94).

### Métriques : généré et références (grille par défaut)

Cellules : valeur de la source ; `d x` = distance de la distribution ou du vecteur au généré ; « écart » = moyenne des écarts normalisés sur les sources.


**basse**

| métrique | généré | `groove2groove` | `midi_archives` | écart |
|---|---|---|---|---|
| notes par mesure (moyenne) (notes) | 4,63 | 4,00 | 4,17 | 0,45 |
| probabilité d'attaque par pas | vecteur | d 0,05 | d 0,07 | 0,46 |
| mesures couvertes par les motifs x/. de la banque | 0,75 | 0,69 | 0,76 | 0,94 |
| répétition du rythme (retards 1, 2, 4, 8) | vecteur | d 0,19 | d 0,32 | 1,22 |
| répétition rythme + contour (retards 1, 2, 4, 8) | vecteur | d 0,04 | d 0,14 | 0,46 |
| degrés au premier temps | distribution | d 0,00 | d 0,39 | 1,01 |
| degrés aux autres temps | distribution | d 0,16 | d 0,42 | 1,26 |
| degrés hors temps | distribution | d 0,42 | d 0,57 | 2,64 |
| intervalle à la fondamentale | distribution | d 0,20 | d 0,30 | 1,36 |
| approche de l'accord suivant | distribution | d 0,40 | d 0,45 | 2,64 |
| arrivée sur un changement d'accord | distribution | d 0,08 | d 0,37 | 0,97 |
| intervalles mélodiques | distribution | d 0,29 | d 0,31 | 0,97 |
| registre, médiane (MIDI) | 41,0 | 37,0 | 39,0 | 0,80 |
| registre, étendue p5–p95 (demi-tons) | 10,0 | 18,0 | 19,0 | 1,87 |
| durée médiane (temps) | 0,50 | 0,57 | 0,52 | 0,21 |
| durée / temps jusqu'à l'attaque suivante, médiane | 0,91 | 0,80 | 0,72 | 1,48 |
| part de notes détachées (< 0,5) | 0,03 | 0,05 | 0,22 | 1,72 |
| vélocité moyenne (MIDI) | 78,5 | 79,6 | 104 | 1,36 |
| vélocité, écart type (MIDI) | 6,71 | 12,1 | 17,0 | 1,90 |

**comping**

| métrique | généré | `groove2groove` | `midi_archives` | écart |
|---|---|---|---|---|
| attaques par mesure (moyenne) (attaques) | 4,65 | 5,66 | 5,46 | 0,27 |
| probabilité d'attaque par pas | vecteur | d 0,07 | d 0,11 | 0,46 |
| mesures couvertes par les motifs x/. de la banque | 0,70 | 0,57 | 0,61 | 0,51 |
| part d'attaques hors temps | 0,37 | 0,49 | 0,50 | 1,36 |
| part d'anticipations (dernière croche) | 0,07 | 0,11 | 0,09 | 1,57 |
| répétition du rythme (retards 1, 2, 4, 8) | vecteur | d 0,05 | d 0,19 | 0,59 |
| répétition rythme + classes de hauteur (retards 1, 2, 4, 8) | vecteur | d 0,06 | d 0,05 | 0,57 |
| notes par attaque | distribution | d 0,62 | d 0,73 | 2,90 |
| étendue d'un voicing, médiane (demi-tons) | 15,0 | 12,0 | 11,0 | 0,90 |
| attaques multi-notes dans les empilements les plus vus de la banque | 0,01 | 0,39 | 0,49 | 1,61 |
| tierce présente | 0,95 | 0,64 | 0,66 | 3,99 |
| septième présente | 0,38 | 0,54 | 0,44 | 1,14 |
| fondamentale présente | 0,46 | 0,46 | 0,47 | 0,10 |
| tierce et septième ensemble | 0,37 | 0,44 | 0,40 | 0,76 |
| tension diatonique présente | 0,05 | 0,09 | 0,07 | 0,63 |
| intervalles à la fondamentale présents | distribution | d 0,60 | d 0,50 | 1,32 |
| registre moyen d'un voicing, médiane (MIDI) | 64,0 | 60,7 | 62,0 | 0,44 |
| note la plus grave, médiane (MIDI) | 57,0 | 54,0 | 56,0 | 0,36 |
| note la plus aiguë, médiane (MIDI) | 70,0 | 65,0 | 69,0 | 0,45 |
| durée médiane (temps) | 0,50 | 0,41 | 0,29 | 1,10 |
| durée / écart à l'attaque suivante, médiane | 0,75 | 0,80 | 0,58 | 0,76 |
| part d'attaques détachées (< 0,5) | 0,17 | 0,35 | 0,43 | 2,22 |
| vélocité moyenne (MIDI) | 64,7 | 64,7 | 86,9 | 1,36 |
| vélocité, écart type (MIDI) | 6,55 | 16,1 | 20,4 | 3,87 |
| notes fantômes (< 60 % de la médiane) | 0,00 | 0,02 | 0,02 | 1,13 |

**batterie**

| métrique | généré | `groove2groove` | `midi_archives` | écart |
|---|---|---|---|---|
| coups par mesure : kick (coups) | 0,76 | 2,11 | 3,04 | 1,60 |
| coups par mesure : snare (coups) | 0,28 | 1,00 | 1,36 | 0,70 |
| coups par mesure : sidestick (coups) | 0,93 | 1,31 | 0,66 | 0,83 |
| coups par mesure : hat_closed (coups) | 3,96 | 3,00 | 5,13 | 0,55 |
| coups par mesure : hat_pedal (coups) | 0,00 | 0,89 | 0,16 | 1,23 |
| coups par mesure : hat_open (coups) | 0,13 | 0,21 | 0,57 | 1,03 |
| coups par mesure : ride (coups) | 0,00 | 1,06 | 0,32 | 0,78 |
| coups par mesure : ride_bell (coups) | 0,00 | 0,09 | 0,27 | 1,52 |
| coups par mesure : crash (coups) | 0,00 | 0,01 | 0,18 | 0,74 |
| coups par mesure : tom (coups) | 0,13 | 0,14 | 1,04 | 1,09 |
| probabilité par pas : kick | vecteur | d 0,09 | d 0,14 | 0,90 |
| probabilité par pas : snare | vecteur | d 0,05 | d 0,07 | 0,46 |
| probabilité par pas : hat_closed | vecteur | d 0,06 | d 0,07 | 0,37 |
| probabilité par pas : hat_pedal | vecteur | d 0,06 | d 0,01 | 0,52 |
| probabilité par pas : hat_open | vecteur | d 0,01 | d 0,03 | 0,69 |
| probabilité par pas : ride | vecteur | d 0,07 | d 0,02 | 0,78 |
| rôle qui porte la pulsation | distribution | d 0,40 | d 0,16 | 0,76 |
| figure de la pulsation | distribution | d 0,24 | d 0,17 | 0,65 |
| mesures couvertes par les motifs de grosse caisse de la banque | 0,81 | 0,98 | 0,79 | 0,46 |
| mesures couvertes par les motifs de caisse claire de la banque | 0,68 | 0,91 | 0,88 | 0,82 |
| mesures couvertes par les couples grosse caisse / caisse claire de la banque | 0,13 | 0,72 | 0,55 | 1,92 |
| répétition du couple grosse caisse / caisse claire (retards 1, 2, 4, 8) | vecteur | d 0,52 | d 0,63 | 3,29 |
| vélocité moyenne : kick (MIDI) | 54,3 | 63,5 | 98,5 | 1,98 |
| vélocité moyenne : snare (MIDI) | 39,0 | 70,5 | 94,8 | 3,32 |
| vélocité moyenne : hat_closed (MIDI) | 38,6 | 68,7 | 94,6 | 4,00 |
| vélocité moyenne : hat_pedal (MIDI) | — | 78,9 | 108 | — |
| vélocité moyenne : hat_open (MIDI) | 42,4 | 80,7 | 91,0 | 4,00 |
| vélocité moyenne : ride (MIDI) | — | 80,5 | 92,0 | — |
| vélocité moyenne : crash (MIDI) | — | 70,1 | 101 | — |
| vélocité moyenne : tom (MIDI) | 50,1 | 73,1 | 98,5 | 3,20 |

**mise en place, tempo, swing**

| métrique | généré | `groove2groove` | `midi_archives` | écart |
|---|---|---|---|---|
| tempo, médiane (BPM) | 124 | 125 | 126 | 0,05 |
| graines dans la plage p10–p90 de la référence | 1,00 | 0,80 | 0,80 | 1,12 |
| position de la croche retardée, médiane | 0,50 | 0,50 | 0,50 | 0,00 |
| pièces en grille ternaire | 0,00 | 0,00 | 0,00 | 0,00 |
| comping : écart à la grille, écart type (ms) | 2,69 | 13,5 | — | 0,92 |
| comping : écart à la grille, médiane (ms) | -18,3 | 0,00 | — | 4,00 |
| basse − grosse caisse, médiane (ms) | 0,00 | 0,00 | — | 0,00 |
| basse − grosse caisse, écart type (ms) | 1,39 | 4,78 | — | 0,32 |
| comping − caisse claire, médiane (ms) | -3,82 | 0,00 | — | 0,84 |
| comping − caisse claire, écart type (ms) | 3,13 | 11,2 | — | 0,77 |

**harmonie**

| métrique | généré | `midi_archives` | écart |
|---|---|---|---|
| changements d'accord par mesure (médiane) (changements) | 0,93 | 1,37 | 1,36 |
| durée des accords (mesures par accord) | distribution | d 0,83 | 4,00 |
| accords distincts sur 16 mesures (médiane) (accords) | 5,33 | 5,92 | 0,41 |
| accords distincts sur 32 mesures (médiane) (accords) | 7,00 | 8,67 | 0,93 |
| fenêtres de 8 mesures sur ≤ 2 accords | 0,19 | 0,19 | 0,00 |
| répétition de l'accord à 8 mesures | 0,33 | 0,28 | 0,47 |
| répétition de l'accord à 16 mesures | 0,42 | 0,35 | 0,78 |
| qualités d'accord (part du temps) | distribution | d 0,47 | 1,20 |
| part d'accords de dominante | 0,38 | 0,17 | 1,41 |
| part de dominantes secondaires | 0,06 | 0,03 | 0,64 |
| degrés des accords (part du temps) | distribution | d 0,39 | 2,15 |
| part du temps sur des racines hors gamme | 0,00 | 0,09 | 1,83 |
| part de pièces en mode mineur | 0,25 | 0,40 | 1,02 |

## `afrocuban_mambo` — profil `gmd_afrocuban`, variante imposée `sous_style=mambo`

Distance moyenne **1,35** (grille par défaut), 1,38 (grille utilisateur). Tempos générés 123–200 BPM, 0 graines sur 16 détectées ternaires. Percussion hors rôles GMD : 90 % des coups (hauteurs 56, 62, 70, 74, 64, 65, 61). Accords du moteur non analysés : 0.

### Distance par couche et par source

| couche | `groove2groove` | `midi_archives` | couche | grille utilisateur |
|---|---|---|---|---|
| basse | 0,47 (19) | 1,45 (19) | **0,96** | 0,92 |
| comping | 1,00 (25) | 1,42 (25) | **1,21** | 1,20 |
| batterie | 1,52 (25) | 2,31 (25) | **1,92** | 1,95 |
| mise en place, tempo, swing | 1,13 (6) | 1,78 (12) | **1,45** | 1,45 |
| harmonie | — | 1,20 (13) | **1,20** | — |

Entre parenthèses : nombre de métriques comparées à cette source.

### Les plus grands écarts

1. **comping — tierce présente** (écart : 6,99 × l'écart typique entre deux styles) : généré 0,90, cible 0,47 (groove2groove) ; valeur par source : groove2groove 0,47, midi_archives 0,30.
   Réglé par : `harmonium/profiles/gmd_afrocuban/profile.toml` → `accompaniment.chords.voicing` ('drop2') ; `harmonium/profiles/gmd_afrocuban/profile.toml` → `accompaniment.chords.color` (table de 2 champs) ; `harmonium/profiles/gmd_afrocuban/profile.toml` → `accompaniment.chords.spread.up_note_count` (3) ; `harmonium/profiles/gmd_afrocuban/profile.toml` → `accompaniment.chords.spread.max_spread_ratio` (0.4).
2. **harmonie — durée des accords (mesures par accord)** (écart : 5,20 × l'écart typique entre deux styles) : écart moyen 0,74 vs midi_archives ; plus grands écarts : classe 1 : généré 0,95 pour cible 0,21; classe demi_mesure : généré 0,00 pour cible 0,71; classe 4 : généré 0,00 pour cible 0,02.
   Réglé par : `harmonium/profiles/gmd_afrocuban/profile.toml` → `harmony` (table de 3 champs) ; `harmonium/profiles/gmd_afrocuban/profile.toml` → `harmony.parts.Grille` (table de 2 champs).
3. **batterie — coups par mesure : crash** (écart : 4,52 × l'écart typique entre deux styles) : généré 0,00 coups, cible 0,00 coups (groove2groove) ; valeur par source : groove2groove 0,00, midi_archives 1,16.
   Réglé par : `harmonium/profiles/gmd_afrocuban/percussion.toml` → `patterns` (108 entrées) ; `harmonium/profiles/gmd_afrocuban/percussion.toml` → `phrases` (216 entrées) ; `harmonium/profiles/gmd_afrocuban/percussion.toml` → `voices` (24 entrées (kick, hat_pedal, hat_closed, ride, ride_bell, snare…)) ; `harmonium/profiles/gmd_afrocuban/dynamics.toml` → `percussion_intensity` ([[0.0, -1.0], [0.5, 0.0], [1.0, 1.0]]) ; `harmonium/profiles/gmd_afrocuban/dynamics.toml` → `density_percussion` ([[0.0, 0.0], [1.0, 0.0]]) ; `harmonium/profiles/gmd_afrocuban/session.toml` → `variants[group=kit]` (5 entrées (standard, room, power, jazz, balais)).
4. **mise en place, tempo, swing — comping : écart à la grille, médiane** (écart : 4,28 × l'écart typique entre deux styles) : généré -13,9 ms, cible 0,00 ms (midi_archives) ; valeur par source : groove2groove 2,70, midi_archives 0,00.
   Réglé par : `harmonium/profiles/gmd_afrocuban/profile.toml` → `performance.tracks.Chords.offsets` (16 valeurs) ; `harmonium/profiles/gmd_afrocuban/profile.toml` → `performance.tracks.Chords.jitter` (0.02).
5. **batterie — vélocité moyenne : hat_closed** (écart : 4,16 × l'écart typique entre deux styles) : généré 42,1 MIDI, cible 72,5 MIDI (midi_archives) ; valeur par source : groove2groove 73,5, midi_archives 72,5.
   Réglé par : `harmonium/profiles/gmd_afrocuban/percussion.toml` → `voices` (24 entrées (kick, hat_pedal, hat_closed, ride, ride_bell, snare…)) ; `harmonium/profiles/gmd_afrocuban/dynamics.toml` → `percussion_velocity` ([[0.0, 0.6], [0.5, 1.0], [1.0, 1.3]]).

Grille utilisateur, plus grands écarts : comping — tierce et septième ensemble (7,96) ; comping — tierce présente (7,82) ; batterie — vélocité moyenne : ride (7,20) ; batterie — coups par mesure : crash (4,52) ; mise en place, tempo, swing — comping : écart à la grille, médiane (4,32).

### Métriques : généré et références (grille par défaut)

Cellules : valeur de la source ; `d x` = distance de la distribution ou du vecteur au généré ; « écart » = moyenne des écarts normalisés sur les sources.


**basse**

| métrique | généré | `groove2groove` | `midi_archives` | écart |
|---|---|---|---|---|
| notes par mesure (moyenne) (notes) | 4,56 | 3,63 | 6,27 | 1,09 |
| probabilité d'attaque par pas | vecteur | d 0,06 | d 0,13 | 0,68 |
| mesures couvertes par les motifs x/. de la banque | 0,70 | 0,71 | 0,45 | 0,23 |
| répétition du rythme (retards 1, 2, 4, 8) | vecteur | d 0,21 | d 0,44 | 1,56 |
| répétition rythme + contour (retards 1, 2, 4, 8) | vecteur | d 0,01 | d 0,27 | 0,74 |
| degrés au premier temps | distribution | d 0,00 | d 0,52 | 1,37 |
| degrés aux autres temps | distribution | d 0,10 | d 0,51 | 1,32 |
| degrés hors temps | distribution | d 0,05 | d 0,47 | 1,37 |
| intervalle à la fondamentale | distribution | d 0,08 | d 0,45 | 1,44 |
| approche de l'accord suivant | distribution | d 0,14 | d 0,43 | 1,78 |
| arrivée sur un changement d'accord | distribution | d 0,14 | d 0,48 | 1,31 |
| intervalles mélodiques | distribution | d 0,11 | d 0,15 | 0,43 |
| registre, médiane (MIDI) | 40,0 | 36,0 | 39,0 | 0,66 |
| registre, étendue p5–p95 (demi-tons) | 19,0 | 17,0 | 24,0 | 0,77 |
| durée médiane (temps) | 0,75 | 0,78 | 0,47 | 0,73 |
| durée / temps jusqu'à l'attaque suivante, médiane | 0,92 | 0,89 | 0,87 | 0,39 |
| part de notes détachées (< 0,5) | 0,02 | 0,03 | 0,22 | 1,64 |
| vélocité moyenne (MIDI) | 91,5 | 88,6 | 101 | 0,67 |
| vélocité, écart type (MIDI) | 11,9 | 15,1 | 19,9 | 1,35 |

**comping**

| métrique | généré | `groove2groove` | `midi_archives` | écart |
|---|---|---|---|---|
| attaques par mesure (moyenne) (attaques) | 5,82 | 7,81 | 9,37 | 0,82 |
| probabilité d'attaque par pas | vecteur | d 0,14 | d 0,27 | 0,99 |
| mesures couvertes par les motifs x/. de la banque | 0,75 | 0,35 | 0,16 | 1,02 |
| part d'attaques hors temps | 0,57 | 0,68 | 0,69 | 1,26 |
| part d'anticipations (dernière croche) | 0,14 | 0,13 | 0,11 | 1,02 |
| répétition du rythme (retards 1, 2, 4, 8) | vecteur | d 0,11 | d 0,21 | 0,78 |
| répétition rythme + classes de hauteur (retards 1, 2, 4, 8) | vecteur | d 0,08 | d 0,13 | 1,14 |
| notes par attaque | distribution | d 0,73 | d 0,81 | 3,32 |
| étendue d'un voicing, médiane (demi-tons) | 15,0 | 9,00 | 12,0 | 1,16 |
| attaques multi-notes dans les empilements les plus vus de la banque | 0,06 | 0,53 | 0,57 | 1,82 |
| tierce présente | 0,90 | 0,47 | 0,30 | 4,00 |
| septième présente | 0,21 | 0,39 | 0,24 | 0,98 |
| fondamentale présente | 0,44 | 0,35 | 0,32 | 1,21 |
| tierce et septième ensemble | 0,21 | 0,21 | 0,04 | 1,20 |
| tension diatonique présente | 0,10 | 0,09 | 0,10 | 0,11 |
| intervalles à la fondamentale présents | distribution | d 0,65 | d 0,71 | 1,64 |
| registre moyen d'un voicing, médiane (MIDI) | 64,0 | 62,7 | 63,0 | 0,19 |
| note la plus grave, médiane (MIDI) | 57,0 | 57,0 | 57,0 | 0,00 |
| note la plus aiguë, médiane (MIDI) | 71,0 | 67,0 | 69,0 | 0,45 |
| durée médiane (temps) | 0,50 | 0,36 | 0,25 | 1,43 |
| durée / écart à l'attaque suivante, médiane | 0,98 | 0,91 | 0,73 | 1,10 |
| part d'attaques détachées (< 0,5) | 0,22 | 0,10 | 0,29 | 0,96 |
| vélocité moyenne (MIDI) | 63,4 | 61,1 | 89,4 | 1,74 |
| vélocité, écart type (MIDI) | 9,99 | 16,0 | 21,8 | 3,17 |
| notes fantômes (< 60 % de la médiane) | 0,06 | 0,03 | 0,04 | 1,61 |

**batterie**

| métrique | généré | `groove2groove` | `midi_archives` | écart |
|---|---|---|---|---|
| coups par mesure : kick (coups) | 0,88 | 1,36 | 4,01 | 1,59 |
| coups par mesure : snare (coups) | 0,02 | 0,40 | 1,01 | 0,53 |
| coups par mesure : sidestick (coups) | 0,00 | 0,26 | 0,01 | 0,35 |
| coups par mesure : hat_closed (coups) | 1,71 | 3,95 | 1,23 | 0,71 |
| coups par mesure : hat_pedal (coups) | 0,02 | 0,58 | 1,07 | 1,88 |
| coups par mesure : hat_open (coups) | 0,00 | 0,00 | 0,34 | 0,67 |
| coups par mesure : ride (coups) | 0,02 | 0,00 | 2,16 | 1,22 |
| coups par mesure : ride_bell (coups) | 0,00 | 0,00 | 0,45 | 1,91 |
| coups par mesure : crash (coups) | 0,00 | 0,00 | 1,16 | 2,00 |
| coups par mesure : tom (coups) | 0,65 | 0,71 | 2,17 | 1,87 |
| probabilité par pas : kick | vecteur | d 0,04 | d 0,19 | 0,91 |
| probabilité par pas : snare | vecteur | d 0,02 | d 0,04 | 0,27 |
| probabilité par pas : hat_closed | vecteur | d 0,14 | d 0,12 | 0,72 |
| probabilité par pas : hat_pedal | vecteur | d 0,04 | d 0,06 | 0,72 |
| probabilité par pas : hat_open | vecteur | d 0,00 | d 0,02 | 0,45 |
| probabilité par pas : ride | vecteur | d 0,00 | d 0,15 | 1,39 |
| rôle qui porte la pulsation | distribution | d 0,00 | d 0,62 | 0,82 |
| figure de la pulsation | distribution | d 0,28 | d 0,62 | 1,45 |
| mesures couvertes par les motifs de grosse caisse de la banque | 0,78 | 1,00 | 0,53 | 0,50 |
| mesures couvertes par les motifs de caisse claire de la banque | 1,00 | 0,96 | 0,68 | 0,68 |
| mesures couvertes par les couples grosse caisse / caisse claire de la banque | 0,51 | 0,91 | 0,35 | 1,06 |
| répétition du couple grosse caisse / caisse claire (retards 1, 2, 4, 8) | vecteur | d 0,46 | d 0,42 | 2,52 |
| vélocité moyenne : kick (MIDI) | 59,3 | 75,0 | 96,3 | 1,96 |
| vélocité moyenne : snare (MIDI) | — | 81,4 | 90,2 | — |
| vélocité moyenne : hat_closed (MIDI) | 42,1 | 73,5 | 72,5 | 4,00 |
| vélocité moyenne : hat_pedal (MIDI) | — | 84,3 | 90,0 | — |
| vélocité moyenne : hat_open (MIDI) | — | — | 92,4 | — |
| vélocité moyenne : ride (MIDI) | — | — | 107 | — |
| vélocité moyenne : crash (MIDI) | — | — | 104 | — |
| vélocité moyenne : tom (MIDI) | 51,3 | 74,9 | 93,1 | 3,23 |

**mise en place, tempo, swing**

| métrique | généré | `groove2groove` | `midi_archives` | écart |
|---|---|---|---|---|
| tempo, médiane (BPM) | 184 | 180 | 116 | 1,63 |
| graines dans la plage p10–p90 de la référence | 1,00 | 0,80 | 0,80 | 1,25 |
| position de la croche retardée, médiane | 0,46 | 0,50 | 0,66 | 1,80 |
| pièces en grille ternaire | 0,00 | 0,00 | 0,10 | 0,15 |
| basse : écart à la grille, écart type (ms) | 8,34 | — | 12,8 | 0,23 |
| basse : écart à la grille, médiane (ms) | -12,2 | — | 0,00 | 2,58 |
| comping : écart à la grille, écart type (ms) | 3,21 | 17,4 | 21,3 | 1,38 |
| comping : écart à la grille, médiane (ms) | -13,9 | 2,70 | 0,00 | 3,95 |
| batterie : écart à la grille, écart type (ms) | 3,88 | — | 27,3 | 2,10 |
| batterie : écart à la grille, médiane (ms) | 0,00 | — | 0,00 | 0,00 |
| kick : écart médian à la grille (ms) | 0,00 | — | 0,00 | 0,00 |
| snare : écart médian à la grille (ms) | — | — | 0,00 | — |
| hat_closed : écart médian à la grille (ms) | 0,00 | — | 0,00 | 0,00 |
| basse − grosse caisse, médiane (ms) | — | — | 0,00 | — |
| basse − grosse caisse, écart type (ms) | — | — | 14,4 | — |
| comping − caisse claire, médiane (ms) | — | — | 0,00 | — |
| comping − caisse claire, écart type (ms) | — | — | 4,04 | — |

**harmonie**

| métrique | généré | `midi_archives` | écart |
|---|---|---|---|
| changements d'accord par mesure (médiane) (changements) | 0,95 | 1,24 | 0,90 |
| durée des accords (mesures par accord) | distribution | d 0,74 | 4,00 |
| accords distincts sur 16 mesures (médiane) (accords) | 4,00 | 4,90 | 0,62 |
| accords distincts sur 32 mesures (médiane) (accords) | 6,00 | 6,50 | 0,28 |
| fenêtres de 8 mesures sur ≤ 2 accords | 0,31 | 0,34 | 0,13 |
| répétition de l'accord à 8 mesures | 0,38 | 0,46 | 0,95 |
| répétition de l'accord à 16 mesures | 0,41 | 0,47 | 0,71 |
| qualités d'accord (part du temps) | distribution | d 0,55 | 1,42 |
| part d'accords de dominante | 0,22 | 0,17 | 0,33 |
| part de dominantes secondaires | 0,03 | 0,05 | 0,50 |
| degrés des accords (part du temps) | distribution | d 0,31 | 1,71 |
| part du temps sur des racines hors gamme | 0,06 | 0,12 | 1,16 |
| part de pièces en mode mineur | 0,38 | 0,33 | 0,28 |

## `afrocuban_son` — profil `gmd_afrocuban`, variante imposée `sous_style=son`

Distance moyenne **1,60** (grille par défaut), 1,50 (grille utilisateur). Tempos générés 109–170 BPM, 7 graines sur 16 détectées ternaires. Percussion hors rôles GMD : 62 % des coups (hauteurs 73, 75, 56, 62, 60, 63, 61, 74). Accords du moteur non analysés : 0.

### Distance par couche et par source

| couche | `groove2groove` | `midi_archives:salsa` | couche | grille utilisateur |
|---|---|---|---|---|
| basse | 0,84 (19) | — | **0,84** | 0,85 |
| comping | 1,25 (25) | — | **1,25** | 1,38 |
| batterie | 2,56 (26) | — | **2,56** | 2,57 |
| mise en place, tempo, swing | 1,43 (10) | — | **1,43** | 1,18 |
| harmonie | — | 1,94 (13) | **1,94*** | — |

Entre parenthèses : nombre de métriques comparées à cette source.

### Les plus grands écarts

1. **batterie — vélocité moyenne : ride** (écart : 8,62 × l'écart typique entre deux styles) : généré 26,9 MIDI, cible 90,3 MIDI (groove2groove) ; valeur par source : groove2groove 90,3.
   Réglé par : `harmonium/profiles/gmd_afrocuban/percussion.toml` → `voices` (24 entrées (kick, hat_pedal, hat_closed, ride, ride_bell, snare…)) ; `harmonium/profiles/gmd_afrocuban/dynamics.toml` → `percussion_velocity` ([[0.0, 0.6], [0.5, 1.0], [1.0, 1.3]]).
2. **batterie — vélocité moyenne : hat_pedal** (écart : 7,67 × l'écart typique entre deux styles) : généré 21,5 MIDI, cible 87,2 MIDI (groove2groove) ; valeur par source : groove2groove 87,2.
   Réglé par : `harmonium/profiles/gmd_afrocuban/percussion.toml` → `voices` (24 entrées (kick, hat_pedal, hat_closed, ride, ride_bell, snare…)) ; `harmonium/profiles/gmd_afrocuban/dynamics.toml` → `percussion_velocity` ([[0.0, 0.6], [0.5, 1.0], [1.0, 1.3]]).
3. **comping — tierce présente** (écart : 5,78 × l'écart typique entre deux styles) : généré 0,89, cible 0,47 (groove2groove) ; valeur par source : groove2groove 0,47.
   Réglé par : `harmonium/profiles/gmd_afrocuban/profile.toml` → `accompaniment.chords.voicing` ('drop2') ; `harmonium/profiles/gmd_afrocuban/profile.toml` → `accompaniment.chords.color` (table de 2 champs) ; `harmonium/profiles/gmd_afrocuban/profile.toml` → `accompaniment.chords.spread.up_note_count` (3) ; `harmonium/profiles/gmd_afrocuban/profile.toml` → `accompaniment.chords.spread.max_spread_ratio` (0.4).
4. **mise en place, tempo, swing — comping : écart à la grille, médiane** (écart : 4,30 × l'écart typique entre deux styles) : généré -15,3 ms, cible 0,00 ms (groove2groove) ; valeur par source : groove2groove 0,00.
   Réglé par : `harmonium/profiles/gmd_afrocuban/profile.toml` → `performance.tracks.Chords.offsets` (16 valeurs) ; `harmonium/profiles/gmd_afrocuban/profile.toml` → `performance.tracks.Chords.jitter` (0.02).
5. **batterie — coups par mesure : sidestick** (écart : 4,25 × l'écart typique entre deux styles) : généré 1,66 coups, cible 0,00 coups (groove2groove) ; valeur par source : groove2groove 0,00.
   Réglé par : `harmonium/profiles/gmd_afrocuban/percussion.toml` → `patterns` (108 entrées) ; `harmonium/profiles/gmd_afrocuban/percussion.toml` → `phrases` (216 entrées) ; `harmonium/profiles/gmd_afrocuban/percussion.toml` → `voices` (24 entrées (kick, hat_pedal, hat_closed, ride, ride_bell, snare…)) ; `harmonium/profiles/gmd_afrocuban/dynamics.toml` → `percussion_intensity` ([[0.0, -1.0], [0.5, 0.0], [1.0, 1.0]]) ; `harmonium/profiles/gmd_afrocuban/dynamics.toml` → `density_percussion` ([[0.0, 0.0], [1.0, 0.0]]) ; `harmonium/profiles/gmd_afrocuban/session.toml` → `variants[group=kit]` (5 entrées (standard, room, power, jazz, balais)).

Grille utilisateur, plus grands écarts : batterie — vélocité moyenne : ride (8,55) ; batterie — vélocité moyenne : hat_pedal (7,66) ; comping — tierce et septième ensemble (6,55) ; comping — tierce présente (6,47) ; mise en place, tempo, swing — comping : écart à la grille, médiane (4,57).

### Métriques : généré et références (grille par défaut)

Cellules : valeur de la source ; `d x` = distance de la distribution ou du vecteur au généré ; « écart » = moyenne des écarts normalisés sur les sources.


**basse**

| métrique | généré | `groove2groove` | écart |
|---|---|---|---|
| notes par mesure (moyenne) (notes) | 4,35 | 3,79 | 0,46 |
| probabilité d'attaque par pas | vecteur | d 0,14 | 0,97 |
| mesures couvertes par les motifs x/. de la banque | 0,21 | 0,51 | 1,17 |
| répétition du rythme (retards 1, 2, 4, 8) | vecteur | d 0,05 | 0,25 |
| répétition rythme + contour (retards 1, 2, 4, 8) | vecteur | d 0,02 | 0,08 |
| degrés au premier temps | distribution | d 0,01 | 0,08 |
| degrés aux autres temps | distribution | d 0,23 | 0,98 |
| degrés hors temps | distribution | d 0,28 | 1,48 |
| intervalle à la fondamentale | distribution | d 0,14 | 0,74 |
| approche de l'accord suivant | distribution | d 0,09 | 0,58 |
| arrivée sur un changement d'accord | distribution | d 0,73 | 3,10 |
| intervalles mélodiques | distribution | d 0,37 | 1,20 |
| registre, médiane (MIDI) | 41,0 | 37,0 | 1,06 |
| registre, étendue p5–p95 (demi-tons) | 10,0 | 19,0 | 1,98 |
| durée médiane (temps) | 0,50 | 0,75 | 1,17 |
| durée / temps jusqu'à l'attaque suivante, médiane | 0,91 | 0,89 | 0,20 |
| part de notes détachées (< 0,5) | 0,13 | 0,03 | 1,55 |
| vélocité moyenne (MIDI) | 87,2 | 87,7 | 0,05 |
| vélocité, écart type (MIDI) | 13,4 | 10,8 | 0,62 |

**comping**

| métrique | généré | `groove2groove` | écart |
|---|---|---|---|
| attaques par mesure (moyenne) (attaques) | 3,91 | 5,49 | 0,47 |
| probabilité d'attaque par pas | vecteur | d 0,17 | 0,84 |
| mesures couvertes par les motifs x/. de la banque | 0,01 | 0,71 | 2,80 |
| part d'attaques hors temps | 0,50 | 0,60 | 1,11 |
| part d'anticipations (dernière croche) | 0,07 | 0,13 | 2,82 |
| répétition du rythme (retards 1, 2, 4, 8) | vecteur | d 0,15 | 0,72 |
| répétition rythme + classes de hauteur (retards 1, 2, 4, 8) | vecteur | d 0,08 | 0,89 |
| notes par attaque | distribution | d 0,81 | 3,49 |
| étendue d'un voicing, médiane (demi-tons) | 15,0 | 15,0 | 0,00 |
| attaques multi-notes dans les empilements les plus vus de la banque | 0,00 | 0,70 | 2,79 |
| tierce présente | 0,89 | 0,47 | 4,00 |
| septième présente | 0,35 | 0,39 | 0,44 |
| fondamentale présente | 0,48 | 0,30 | 2,09 |
| tierce et septième ensemble | 0,35 | 0,19 | 2,18 |
| tension diatonique présente | 0,11 | 0,14 | 0,57 |
| intervalles à la fondamentale présents | distribution | d 0,70 | 1,68 |
| registre moyen d'un voicing, médiane (MIDI) | 64,5 | 66,0 | 0,25 |
| note la plus grave, médiane (MIDI) | 57,0 | 57,0 | 0,00 |
| note la plus aiguë, médiane (MIDI) | 71,0 | 74,0 | 0,45 |
| durée médiane (temps) | 0,50 | 0,51 | 0,07 |
| durée / écart à l'attaque suivante, médiane | 0,50 | 0,83 | 2,28 |
| part d'attaques détachées (< 0,5) | 0,44 | 0,09 | 3,56 |
| vélocité moyenne (MIDI) | 65,9 | 71,5 | 0,68 |
| vélocité, écart type (MIDI) | 15,0 | 11,5 | 1,38 |
| notes fantômes (< 60 % de la médiane) | 0,03 | 0,01 | 0,83 |

**batterie**

| métrique | généré | `groove2groove` | écart |
|---|---|---|---|
| coups par mesure : kick (coups) | 1,80 | 0,57 | 1,09 |
| coups par mesure : snare (coups) | 1,66 | 0,24 | 1,10 |
| coups par mesure : sidestick (coups) | 1,66 | 0,00 | 4,00 |
| coups par mesure : hat_closed (coups) | 0,00 | 3,13 | 1,63 |
| coups par mesure : hat_pedal (coups) | 3,51 | 3,58 | 0,16 |
| coups par mesure : hat_open (coups) | 0,00 | 0,01 | 0,04 |
| coups par mesure : ride (coups) | 0,96 | 0,84 | 0,14 |
| coups par mesure : ride_bell (coups) | 0,00 | 0,00 | 0,00 |
| coups par mesure : crash (coups) | 0,00 | 0,00 | 0,00 |
| coups par mesure : tom (coups) | 0,03 | 0,07 | 0,09 |
| probabilité par pas : kick | vecteur | d 0,10 | 0,83 |
| probabilité par pas : snare | vecteur | d 0,11 | 0,83 |
| probabilité par pas : hat_closed | vecteur | d 0,20 | 1,09 |
| probabilité par pas : hat_pedal | vecteur | d 0,25 | 4,00 |
| probabilité par pas : hat_open | vecteur | d 0,00 | 0,02 |
| probabilité par pas : ride | vecteur | d 0,06 | 1,02 |
| rôle qui porte la pulsation | distribution | d 0,76 | 2,01 |
| figure de la pulsation | distribution | d 0,26 | 0,82 |
| mesures couvertes par les motifs de grosse caisse de la banque | 0,04 | 1,00 | 3,84 |
| mesures couvertes par les motifs de caisse claire de la banque | 0,03 | 0,99 | 3,83 |
| mesures couvertes par les couples grosse caisse / caisse claire de la banque | 0,01 | 0,98 | 3,86 |
| répétition du couple grosse caisse / caisse claire (retards 1, 2, 4, 8) | vecteur | d 0,61 | 3,52 |
| vélocité moyenne : kick (MIDI) | 36,3 | 84,0 | 3,54 |
| vélocité moyenne : snare (MIDI) | 27,6 | 92,2 | 4,00 |
| vélocité moyenne : hat_closed (MIDI) | — | 88,9 | — |
| vélocité moyenne : hat_pedal (MIDI) | 21,5 | 87,2 | 4,00 |
| vélocité moyenne : hat_open (MIDI) | — | 101 | — |
| vélocité moyenne : ride (MIDI) | 26,9 | 90,3 | 4,00 |
| vélocité moyenne : tom (MIDI) | — | 84,8 | — |

**mise en place, tempo, swing**

| métrique | généré | `groove2groove` | écart |
|---|---|---|---|
| tempo, médiane (BPM) | 143 | 145 | 0,09 |
| graines dans la plage p10–p90 de la référence | 0,62 | 0,80 | 0,70 |
| position de la croche retardée, médiane | 0,71 | 0,50 | 3,15 |
| pièces en grille ternaire | 0,44 | 0,00 | 1,30 |
| comping : écart à la grille, écart type (ms) | 28,9 | 12,6 | 1,39 |
| comping : écart à la grille, médiane (ms) | -15,3 | 0,00 | 4,00 |
| basse − grosse caisse, médiane (ms) | 0,00 | 0,00 | 0,00 |
| basse − grosse caisse, écart type (ms) | 1,26 | 8,09 | 0,64 |
| comping − caisse claire, médiane (ms) | -1,66 | 0,00 | 0,36 |
| comping − caisse claire, écart type (ms) | 2,89 | 8,65 | 0,55 |

**harmonie**

| métrique | généré | `midi_archives:salsa` | écart |
|---|---|---|---|
| changements d'accord par mesure (médiane) (changements) | 0,96 | 1,42 | 1,42 |
| durée des accords (mesures par accord) | distribution | d 0,58 | 4,00 |
| accords distincts sur 16 mesures (médiane) (accords) | 4,67 | 8,00 | 2,29 |
| accords distincts sur 32 mesures (médiane) (accords) | 6,00 | 11,5 | 3,07 |
| fenêtres de 8 mesures sur ≤ 2 accords | 0,08 | 0,11 | 0,13 |
| répétition de l'accord à 8 mesures | 0,47 | 0,32 | 1,61 |
| répétition de l'accord à 16 mesures | 0,55 | 0,20 | 4,00 |
| qualités d'accord (part du temps) | distribution | d 0,56 | 1,44 |
| part d'accords de dominante | 0,36 | 0,20 | 1,12 |
| part de dominantes secondaires | 0,04 | 0,03 | 0,03 |
| degrés des accords (part du temps) | distribution | d 0,31 | 1,67 |
| part du temps sur des racines hors gamme | 0,01 | 0,12 | 2,22 |
| part de pièces en mode mineur | 0,00 | 0,29 | 1,95 |

## `afrocuban_songo` — profil `gmd_afrocuban`, variante imposée `sous_style=songo`

Distance moyenne **1,24** (grille par défaut), 1,22 (grille utilisateur). Tempos générés 108–130 BPM, 0 graines sur 16 détectées ternaires. Percussion hors rôles GMD : 56 % des coups (hauteurs 74, 82, 56, 63, 62, 64, 60, 70). Accords du moteur non analysés : 0.

### Distance par couche et par source

| couche | `gmd` | `groove2groove` | couche | grille utilisateur |
|---|---|---|---|---|
| basse | — | 0,78 (19) | **0,78** | 0,76 |
| comping | — | 1,05 (25) | **1,05** | 1,02 |
| batterie | 1,60 (27) | 2,36 (27) | **1,98** | 1,97 |
| mise en place, tempo, swing | 0,85 (8) | 1,41 (10) | **1,13** | 1,13 |
| harmonie | — | — | **—** | — |

Entre parenthèses : nombre de métriques comparées à cette source.

### Les plus grands écarts

1. **mise en place, tempo, swing — comping : écart à la grille, médiane** (écart : 10,8 × l'écart typique entre deux styles) : généré -20,8 ms, cible 17,6 ms (groove2groove) ; valeur par source : groove2groove 17,6.
   Réglé par : `harmonium/profiles/gmd_afrocuban/profile.toml` → `performance.tracks.Chords.offsets` (16 valeurs) ; `harmonium/profiles/gmd_afrocuban/profile.toml` → `performance.tracks.Chords.jitter` (0.02).
2. **batterie — vélocité moyenne : hat_pedal** (écart : 5,86 × l'écart typique entre deux styles) : généré 31,1 MIDI, cible 72,6 MIDI (gmd) ; valeur par source : gmd 72,6, groove2groove 90,0.
   Réglé par : `harmonium/profiles/gmd_afrocuban/percussion.toml` → `voices` (24 entrées (kick, hat_pedal, hat_closed, ride, ride_bell, snare…)) ; `harmonium/profiles/gmd_afrocuban/dynamics.toml` → `percussion_velocity` ([[0.0, 0.6], [0.5, 1.0], [1.0, 1.3]]).
3. **batterie — vélocité moyenne : ride** (écart : 5,78 × l'écart typique entre deux styles) : généré 35,2 MIDI, cible 74,7 MIDI (gmd) ; valeur par source : gmd 74,7, groove2groove 80,8.
   Réglé par : `harmonium/profiles/gmd_afrocuban/percussion.toml` → `voices` (24 entrées (kick, hat_pedal, hat_closed, ride, ride_bell, snare…)) ; `harmonium/profiles/gmd_afrocuban/dynamics.toml` → `percussion_velocity` ([[0.0, 0.6], [0.5, 1.0], [1.0, 1.3]]).
4. **batterie — coups par mesure : ride_bell** (écart : 5,76 × l'écart typique entre deux styles) : généré 0,87 coups, cible 1,36 coups (gmd) ; valeur par source : gmd 1,36, groove2groove 0,00.
   Réglé par : `harmonium/profiles/gmd_afrocuban/percussion.toml` → `patterns` (108 entrées) ; `harmonium/profiles/gmd_afrocuban/percussion.toml` → `phrases` (216 entrées) ; `harmonium/profiles/gmd_afrocuban/percussion.toml` → `voices` (24 entrées (kick, hat_pedal, hat_closed, ride, ride_bell, snare…)) ; `harmonium/profiles/gmd_afrocuban/dynamics.toml` → `percussion_intensity` ([[0.0, -1.0], [0.5, 0.0], [1.0, 1.0]]) ; `harmonium/profiles/gmd_afrocuban/dynamics.toml` → `density_percussion` ([[0.0, 0.0], [1.0, 0.0]]) ; `harmonium/profiles/gmd_afrocuban/session.toml` → `variants[group=kit]` (5 entrées (standard, room, power, jazz, balais)).
5. **mise en place, tempo, swing — comping − caisse claire, médiane** (écart : 5,37 × l'écart typique entre deux styles) : généré -0,97 ms, cible 23,5 ms (groove2groove) ; valeur par source : groove2groove 23,5.
   Réglé par : `harmonium/profiles/gmd_afrocuban/profile.toml` → `performance.tracks.Chords.offsets` (16 valeurs) ; `harmonium/profiles/gmd_afrocuban/profile.toml` → `performance.tracks.Chords.jitter` (0.02) ; `harmonium/profiles/gmd_afrocuban/profile.toml` → `performance.tracks.PercussionHigh.voices` (5 entrées).

Grille utilisateur, plus grands écarts : mise en place, tempo, swing — comping : écart à la grille, médiane (10,8) ; comping — tierce et septième ensemble (6,35) ; comping — tierce présente (6,07) ; batterie — vélocité moyenne : hat_pedal (5,83) ; batterie — coups par mesure : ride_bell (5,76).

### Métriques : généré et références (grille par défaut)

Cellules : valeur de la source ; `d x` = distance de la distribution ou du vecteur au généré ; « écart » = moyenne des écarts normalisés sur les sources.


**basse**

| métrique | généré | `groove2groove` | écart |
|---|---|---|---|
| notes par mesure (moyenne) (notes) | 4,36 | 3,98 | 0,31 |
| probabilité d'attaque par pas | vecteur | d 0,07 | 0,49 |
| mesures couvertes par les motifs x/. de la banque | 0,88 | 0,74 | 0,55 |
| répétition du rythme (retards 1, 2, 4, 8) | vecteur | d 0,13 | 0,63 |
| répétition rythme + contour (retards 1, 2, 4, 8) | vecteur | d 0,04 | 0,20 |
| degrés au premier temps | distribution | d 0,01 | 0,06 |
| degrés aux autres temps | distribution | d 0,45 | 1,96 |
| degrés hors temps | distribution | d 0,16 | 0,86 |
| intervalle à la fondamentale | distribution | d 0,17 | 0,94 |
| approche de l'accord suivant | distribution | d 0,08 | 0,51 |
| arrivée sur un changement d'accord | distribution | d 0,04 | 0,16 |
| intervalles mélodiques | distribution | d 0,36 | 1,17 |
| registre, médiane (MIDI) | 41,0 | 37,0 | 1,06 |
| registre, étendue p5–p95 (demi-tons) | 10,0 | 19,0 | 1,98 |
| durée médiane (temps) | 0,50 | 0,75 | 1,17 |
| durée / temps jusqu'à l'attaque suivante, médiane | 0,92 | 0,90 | 0,20 |
| part de notes détachées (< 0,5) | 0,01 | 0,04 | 0,48 |
| vélocité moyenne (MIDI) | 84,4 | 86,3 | 0,19 |
| vélocité, écart type (MIDI) | 6,29 | 12,7 | 1,55 |

**comping**

| métrique | généré | `groove2groove` | écart |
|---|---|---|---|
| attaques par mesure (moyenne) (attaques) | 4,58 | 6,76 | 0,64 |
| probabilité d'attaque par pas | vecteur | d 0,15 | 0,74 |
| mesures couvertes par les motifs x/. de la banque | 0,63 | 0,51 | 0,47 |
| part d'attaques hors temps | 0,75 | 0,77 | 0,19 |
| part d'anticipations (dernière croche) | 0,22 | 0,16 | 3,01 |
| répétition du rythme (retards 1, 2, 4, 8) | vecteur | d 0,13 | 0,65 |
| répétition rythme + classes de hauteur (retards 1, 2, 4, 8) | vecteur | d 0,05 | 0,56 |
| notes par attaque | distribution | d 0,78 | 3,37 |
| étendue d'un voicing, médiane (demi-tons) | 15,0 | 15,0 | 0,00 |
| attaques multi-notes dans les empilements les plus vus de la banque | 0,03 | 0,74 | 2,84 |
| tierce présente | 0,83 | 0,49 | 4,00 |
| septième présente | 0,32 | 0,39 | 0,66 |
| fondamentale présente | 0,50 | 0,34 | 1,82 |
| tierce et septième ensemble | 0,32 | 0,17 | 2,01 |
| tension diatonique présente | 0,17 | 0,15 | 0,42 |
| intervalles à la fondamentale présents | distribution | d 0,54 | 1,30 |
| registre moyen d'un voicing, médiane (MIDI) | 64,5 | 64,0 | 0,08 |
| note la plus grave, médiane (MIDI) | 57,0 | 57,0 | 0,00 |
| note la plus aiguë, médiane (MIDI) | 71,0 | 70,0 | 0,15 |
| durée médiane (temps) | 0,50 | 0,50 | 0,00 |
| durée / écart à l'attaque suivante, médiane | 0,50 | 1,00 | 3,45 |
| part d'attaques détachées (< 0,5) | 0,31 | 0,11 | 2,01 |
| vélocité moyenne (MIDI) | 65,5 | 66,8 | 0,17 |
| vélocité, écart type (MIDI) | 7,33 | 14,4 | 2,76 |
| notes fantômes (< 60 % de la médiane) | 0,00 | 0,00 | 0,01 |

**batterie**

| métrique | généré | `gmd` | `groove2groove` | écart |
|---|---|---|---|---|
| coups par mesure : kick (coups) | 3,28 | 4,89 | 2,42 | 1,09 |
| coups par mesure : snare (coups) | 5,37 | 9,59 | 0,45 | 3,55 |
| coups par mesure : sidestick (coups) | 0,00 | 1,00 | 0,08 | 1,38 |
| coups par mesure : hat_closed (coups) | 0,00 | 0,80 | 1,47 | 0,59 |
| coups par mesure : hat_pedal (coups) | 3,15 | 4,94 | 2,20 | 3,11 |
| coups par mesure : hat_open (coups) | 0,00 | 0,24 | 0,02 | 0,51 |
| coups par mesure : ride (coups) | 1,80 | 2,67 | 1,75 | 0,52 |
| coups par mesure : ride_bell (coups) | 0,87 | 1,36 | 0,00 | 4,00 |
| coups par mesure : crash (coups) | 0,00 | 0,08 | 0,03 | 0,43 |
| coups par mesure : tom (coups) | 0,38 | 1,66 | 0,21 | 1,72 |
| probabilité par pas : kick | vecteur | d 0,10 | d 0,12 | 0,88 |
| probabilité par pas : snare | vecteur | d 0,26 | d 0,33 | 2,30 |
| probabilité par pas : hat_closed | vecteur | d 0,05 | d 0,09 | 0,39 |
| probabilité par pas : hat_pedal | vecteur | d 0,11 | d 0,18 | 2,32 |
| probabilité par pas : hat_open | vecteur | d 0,02 | d 0,00 | 0,30 |
| probabilité par pas : ride | vecteur | d 0,06 | d 0,08 | 1,27 |
| rôle qui porte la pulsation | distribution | d 0,22 | d 0,63 | 1,13 |
| figure de la pulsation | distribution | d 0,42 | d 0,63 | 1,68 |
| mesures couvertes par les motifs de grosse caisse de la banque | 0,40 | 0,79 | 0,97 | 2,48 |
| mesures couvertes par les motifs de caisse claire de la banque | 0,01 | 0,22 | 0,98 | 2,36 |
| mesures couvertes par les couples grosse caisse / caisse claire de la banque | 0,00 | 0,13 | 0,88 | 2,00 |
| répétition du couple grosse caisse / caisse claire (retards 1, 2, 4, 8) | vecteur | d 0,04 | d 0,45 | 1,39 |
| vélocité moyenne : kick (MIDI) | 46,7 | 54,7 | 68,2 | 1,10 |
| vélocité moyenne : snare (MIDI) | 31,1 | 60,9 | 89,0 | 3,25 |
| vélocité moyenne : hat_closed (MIDI) | — | 62,6 | 61,3 | — |
| vélocité moyenne : hat_pedal (MIDI) | 31,1 | 72,6 | 90,0 | 4,00 |
| vélocité moyenne : hat_open (MIDI) | — | 98,1 | 82,4 | — |
| vélocité moyenne : ride (MIDI) | 35,2 | 74,7 | 80,8 | 4,00 |
| vélocité moyenne : crash (MIDI) | — | 86,3 | 92,4 | — |
| vélocité moyenne : tom (MIDI) | 41,6 | 97,1 | 85,9 | 4,00 |

**mise en place, tempo, swing**

| métrique | généré | `gmd` | `groove2groove` | écart |
|---|---|---|---|---|
| tempo, médiane (BPM) | 120 | 120 | 170 | 1,14 |
| graines dans la plage p10–p90 de la référence | 0,19 | 0,80 | 0,80 | 1,62 |
| position de la croche retardée, médiane | 0,46 | 0,49 | 0,50 | 0,53 |
| pièces en grille ternaire | 0,00 | 0,00 | 0,00 | 0,00 |
| comping : écart à la grille, écart type (ms) | 2,48 | — | 13,2 | 0,91 |
| comping : écart à la grille, médiane (ms) | -20,8 | — | 17,6 | 4,00 |
| batterie : écart à la grille, écart type (ms) | 7,18 | 25,4 | — | 1,63 |
| batterie : écart à la grille, médiane (ms) | -21,2 | -13,5 | — | 0,98 |
| kick : écart médian à la grille (ms) | -21,7 | -12,5 | — | 0,96 |
| snare : écart médian à la grille (ms) | -20,7 | -12,5 | — | 0,82 |
| hat_closed : écart médian à la grille (ms) | — | -6,30 | — | — |
| basse − grosse caisse, médiane (ms) | 0,00 | — | 0,00 | 0,00 |
| basse − grosse caisse, écart type (ms) | 1,46 | — | 5,01 | 0,33 |
| comping − caisse claire, médiane (ms) | -0,97 | — | 23,5 | 4,00 |
| comping − caisse claire, écart type (ms) | 1,56 | — | 12,7 | 1,06 |

## `country_ballad_straight` — profil `gmd_country`, variante imposée `sous_style=ballad`

Distance moyenne **0,92** (grille par défaut), 0,91 (grille utilisateur). Tempos générés 71–119 BPM, 0 graines sur 16 détectées ternaires. Percussion hors rôles GMD : 0 % des coups. Accords du moteur non analysés : 0.

### Distance par couche et par source

| couche | `groove2groove` | couche | grille utilisateur |
|---|---|---|---|
| basse | 0,76 (19) | **0,76** | 0,78 |
| comping | 1,41 (25) | **1,41** | 1,45 |
| batterie | 0,99 (26) | **0,99** | 0,91 |
| mise en place, tempo, swing | 0,53 (8) | **0,53** | 0,51 |
| harmonie | — | **—** | — |

Entre parenthèses : nombre de métriques comparées à cette source.

### Les plus grands écarts

1. **comping — tierce présente** (écart : 6,52 × l'écart typique entre deux styles) : généré 1,00, cible 0,52 (groove2groove) ; valeur par source : groove2groove 0,52.
   Réglé par : `harmonium/profiles/gmd_country/profile.toml` → `accompaniment.chords.voicing` ('close_triad') ; `harmonium/profiles/gmd_country/profile.toml` → `accompaniment.chords.color` (table de 2 champs) ; `harmonium/profiles/gmd_country/profile.toml` → `accompaniment.chords.spread.up_note_count` (3) ; `harmonium/profiles/gmd_country/profile.toml` → `accompaniment.chords.spread.max_spread_ratio` (0.4).
2. **comping — fondamentale présente** (écart : 5,79 × l'écart typique entre deux styles) : généré 1,00, cible 0,50 (groove2groove) ; valeur par source : groove2groove 0,50.
   Réglé par : `harmonium/profiles/gmd_country/profile.toml` → `accompaniment.chords.voicing` ('close_triad') ; `harmonium/profiles/gmd_country/profile.toml` → `accompaniment.chords.color` (table de 2 champs) ; `harmonium/profiles/gmd_country/profile.toml` → `accompaniment.chords.spread.up_note_count` (3) ; `harmonium/profiles/gmd_country/profile.toml` → `accompaniment.chords.spread.max_spread_ratio` (0.4).
3. **comping — vélocité, écart type** (écart : 4,03 × l'écart typique entre deux styles) : généré 8,79 MIDI, cible 19,1 MIDI (groove2groove) ; valeur par source : groove2groove 19,1.
   Réglé par : `harmonium/profiles/gmd_country/profile.toml` → `accompaniment.chords.comping` (60 entrées) ; `harmonium/profiles/gmd_country/profile.toml` → `performance.tracks.Chords.velocity_min` (32) ; `harmonium/profiles/gmd_country/profile.toml` → `accompaniment.chords.spread.velocity_jitter` (4) ; `harmonium/profiles/gmd_country/dynamics.toml` → `chords_velocity` ([[0.0, 0.7], [0.5, 1.0], [1.0, 1.25]]).
4. **comping — notes fantômes (< 60 % de la médiane)** (écart : 3,33 × l'écart typique entre deux styles) : généré 0,01, cible 0,07 (groove2groove) ; valeur par source : groove2groove 0,07.
   Réglé par : `harmonium/profiles/gmd_country/profile.toml` → `accompaniment.chords.comping` (60 entrées) ; `harmonium/profiles/gmd_country/profile.toml` → `accompaniment.chords.spread.velocity_jitter` (4).
5. **comping — mesures couvertes par les motifs x/. de la banque** (écart : 2,53 × l'écart typique entre deux styles) : généré 1,00, cible 0,37 (groove2groove) ; valeur par source : groove2groove 0,37.
   Réglé par : `harmonium/profiles/gmd_country/profile.toml` → `accompaniment.chords.comping` (60 entrées) ; `harmonium/profiles/gmd_country/profile.toml` → `accompaniment.chords.patterns` (1 entrées) ; `harmonium/profiles/gmd_country/profile.toml` → `accompaniment.chords.phrases` (70 entrées) ; `harmonium/profiles/gmd_country/profile.toml` → `accompaniment.chords.default_pattern` (0).

Grille utilisateur, plus grands écarts : comping — tierce présente (6,42) ; comping — fondamentale présente (5,79) ; comping — vélocité, écart type (3,83) ; comping — notes fantômes (< 60 % de la médiane) (3,76) ; comping — mesures couvertes par les motifs x/. de la banque (2,53).

### Métriques : généré et références (grille par défaut)

Cellules : valeur de la source ; `d x` = distance de la distribution ou du vecteur au généré ; « écart » = moyenne des écarts normalisés sur les sources.


**basse**

| métrique | généré | `groove2groove` | écart |
|---|---|---|---|
| notes par mesure (moyenne) (notes) | 2,52 | 3,05 | 0,44 |
| probabilité d'attaque par pas | vecteur | d 0,04 | 0,28 |
| mesures couvertes par les motifs x/. de la banque | 1,00 | 0,70 | 1,21 |
| répétition du rythme (retards 1, 2, 4, 8) | vecteur | d 0,18 | 0,85 |
| répétition rythme + contour (retards 1, 2, 4, 8) | vecteur | d 0,07 | 0,37 |
| degrés au premier temps | distribution | d 0,22 | 1,13 |
| degrés aux autres temps | distribution | d 0,22 | 0,96 |
| degrés hors temps | distribution | d 0,26 | 1,38 |
| intervalle à la fondamentale | distribution | d 0,22 | 1,21 |
| approche de l'accord suivant | distribution | d 0,24 | 1,46 |
| arrivée sur un changement d'accord | distribution | d 0,24 | 1,02 |
| intervalles mélodiques | distribution | d 0,21 | 0,66 |
| registre, médiane (MIDI) | 35,0 | 34,0 | 0,27 |
| registre, étendue p5–p95 (demi-tons) | 11,0 | 13,0 | 0,44 |
| durée médiane (temps) | 1,25 | 0,98 | 1,27 |
| durée / temps jusqu'à l'attaque suivante, médiane | 0,86 | 0,90 | 0,39 |
| part de notes détachées (< 0,5) | 0,04 | 0,11 | 1,09 |
| vélocité moyenne (MIDI) | 76,1 | 77,0 | 0,10 |
| vélocité, écart type (MIDI) | 5,78 | 13,1 | 1,78 |

**comping**

| métrique | généré | `groove2groove` | écart |
|---|---|---|---|
| attaques par mesure (moyenne) (attaques) | 4,17 | 5,44 | 0,38 |
| probabilité d'attaque par pas | vecteur | d 0,08 | 0,39 |
| mesures couvertes par les motifs x/. de la banque | 1,00 | 0,37 | 2,53 |
| part d'attaques hors temps | 0,40 | 0,47 | 0,67 |
| part d'anticipations (dernière croche) | 0,12 | 0,12 | 0,24 |
| répétition du rythme (retards 1, 2, 4, 8) | vecteur | d 0,15 | 0,75 |
| répétition rythme + classes de hauteur (retards 1, 2, 4, 8) | vecteur | d 0,07 | 0,71 |
| notes par attaque | distribution | d 0,72 | 3,11 |
| étendue d'un voicing, médiane (demi-tons) | 8,00 | 5,00 | 0,77 |
| attaques multi-notes dans les empilements les plus vus de la banque | 0,59 | 0,43 | 0,62 |
| tierce présente | 1,00 | 0,52 | 4,00 |
| septième présente | 0,00 | 0,41 | 4,00 |
| fondamentale présente | 1,00 | 0,50 | 4,00 |
| tierce et septième ensemble | 0,00 | 0,28 | 3,77 |
| tension diatonique présente | 0,00 | 0,07 | 1,40 |
| intervalles à la fondamentale présents | distribution | d 1,23 | 2,93 |
| registre moyen d'un voicing, médiane (MIDI) | 62,8 | 58,0 | 0,79 |
| note la plus grave, médiane (MIDI) | 59,0 | 54,0 | 0,90 |
| note la plus aiguë, médiane (MIDI) | 67,0 | 62,0 | 0,76 |
| durée médiane (temps) | 0,50 | 0,77 | 1,98 |
| durée / écart à l'attaque suivante, médiane | 1,00 | 1,00 | 0,00 |
| part d'attaques détachées (< 0,5) | 0,00 | 0,06 | 0,64 |
| vélocité moyenne (MIDI) | 56,9 | 57,8 | 0,12 |
| vélocité, écart type (MIDI) | 8,79 | 19,1 | 4,00 |
| notes fantômes (< 60 % de la médiane) | 0,01 | 0,07 | 3,33 |

**batterie**

| métrique | généré | `groove2groove` | écart |
|---|---|---|---|
| coups par mesure : kick (coups) | 1,41 | 2,68 | 1,12 |
| coups par mesure : snare (coups) | 3,33 | 1,81 | 1,18 |
| coups par mesure : sidestick (coups) | 0,05 | 0,65 | 1,54 |
| coups par mesure : hat_closed (coups) | 6,45 | 6,39 | 0,03 |
| coups par mesure : hat_pedal (coups) | 0,00 | 0,15 | 0,35 |
| coups par mesure : hat_open (coups) | 0,00 | 0,11 | 0,43 |
| coups par mesure : ride (coups) | 0,00 | 0,27 | 0,31 |
| coups par mesure : ride_bell (coups) | 0,00 | 0,01 | 0,08 |
| coups par mesure : crash (coups) | 0,01 | 0,04 | 0,23 |
| coups par mesure : tom (coups) | 0,28 | 0,06 | 0,52 |
| probabilité par pas : kick | vecteur | d 0,09 | 0,67 |
| probabilité par pas : snare | vecteur | d 0,12 | 0,91 |
| probabilité par pas : hat_closed | vecteur | d 0,11 | 0,60 |
| probabilité par pas : hat_pedal | vecteur | d 0,01 | 0,15 |
| probabilité par pas : hat_open | vecteur | d 0,01 | 0,24 |
| probabilité par pas : ride | vecteur | d 0,02 | 0,31 |
| rôle qui porte la pulsation | distribution | d 0,04 | 0,11 |
| figure de la pulsation | distribution | d 0,19 | 0,60 |
| mesures couvertes par les motifs de grosse caisse de la banque | 0,89 | 0,82 | 0,28 |
| mesures couvertes par les motifs de caisse claire de la banque | 0,70 | 0,91 | 0,83 |
| mesures couvertes par les couples grosse caisse / caisse claire de la banque | 0,32 | 0,59 | 1,07 |
| répétition du couple grosse caisse / caisse claire (retards 1, 2, 4, 8) | vecteur | d 0,33 | 1,90 |
| vélocité moyenne : kick (MIDI) | 91,2 | 72,9 | 1,36 |
| vélocité moyenne : snare (MIDI) | 91,6 | 76,4 | 1,27 |
| vélocité moyenne : hat_closed (MIDI) | 68,1 | 64,5 | 0,48 |
| vélocité moyenne : hat_pedal (MIDI) | — | 72,0 | — |
| vélocité moyenne : hat_open (MIDI) | — | 72,8 | — |
| vélocité moyenne : ride (MIDI) | — | 68,5 | — |
| vélocité moyenne : crash (MIDI) | — | 80,6 | — |
| vélocité moyenne : tom (MIDI) | 84,1 | 90,8 | 0,70 |

**mise en place, tempo, swing**

| métrique | généré | `groove2groove` | écart |
|---|---|---|---|
| tempo, médiane (BPM) | 101 | 82,5 | 0,84 |
| graines dans la plage p10–p90 de la référence | 1,00 | 0,80 | 0,80 |
| position de la croche retardée, médiane | 0,46 | 0,50 | 0,60 |
| pièces en grille ternaire | 0,00 | 0,00 | 0,00 |
| basse − grosse caisse, médiane (ms) | 0,00 | 0,00 | 0,00 |
| basse − grosse caisse, écart type (ms) | 5,85 | 10,2 | 0,41 |
| comping − caisse claire, médiane (ms) | 2,12 | 0,00 | 0,46 |
| comping − caisse claire, écart type (ms) | 7,16 | 17,2 | 0,95 |

## `country_bluegrass_straight` — profil `gmd_country`, variante imposée `sous_style=bluegrass`

Distance moyenne **0,95** (grille par défaut), 0,99 (grille utilisateur). Tempos générés 87–159 BPM, 0 graines sur 16 détectées ternaires. Percussion hors rôles GMD : 0 % des coups. Accords du moteur non analysés : 0.

### Distance par couche et par source

| couche | `groove2groove` | couche | grille utilisateur |
|---|---|---|---|
| basse | 0,66 (19) | **0,66** | 0,70 |
| comping | 1,10 (25) | **1,10** | 1,30 |
| batterie | 1,07 (25) | **1,07** | 0,98 |
| mise en place, tempo, swing | 0,98 (10) | **0,98** | 1,00 |
| harmonie | — | **—** | — |

Entre parenthèses : nombre de métriques comparées à cette source.

### Les plus grands écarts

1. **comping — tierce présente** (écart : 6,50 × l'écart typique entre deux styles) : généré 1,00, cible 0,53 (groove2groove) ; valeur par source : groove2groove 0,53.
   Réglé par : `harmonium/profiles/gmd_country/profile.toml` → `accompaniment.chords.voicing` ('close_triad') ; `harmonium/profiles/gmd_country/profile.toml` → `accompaniment.chords.color` (table de 2 champs) ; `harmonium/profiles/gmd_country/profile.toml` → `accompaniment.chords.spread.up_note_count` (3) ; `harmonium/profiles/gmd_country/profile.toml` → `accompaniment.chords.spread.max_spread_ratio` (0.4).
2. **comping — fondamentale présente** (écart : 5,24 × l'écart typique entre deux styles) : généré 1,00, cible 0,55 (groove2groove) ; valeur par source : groove2groove 0,55.
   Réglé par : `harmonium/profiles/gmd_country/profile.toml` → `accompaniment.chords.voicing` ('close_triad') ; `harmonium/profiles/gmd_country/profile.toml` → `accompaniment.chords.color` (table de 2 champs) ; `harmonium/profiles/gmd_country/profile.toml` → `accompaniment.chords.spread.up_note_count` (3) ; `harmonium/profiles/gmd_country/profile.toml` → `accompaniment.chords.spread.max_spread_ratio` (0.4).
3. **mise en place, tempo, swing — comping : écart à la grille, médiane** (écart : 3,95 × l'écart typique entre deux styles) : généré -14,1 ms, cible 0,00 ms (groove2groove) ; valeur par source : groove2groove 0,00.
   Réglé par : `harmonium/profiles/gmd_country/profile.toml` → `performance.tracks.Chords.offsets` (16 valeurs) ; `harmonium/profiles/gmd_country/profile.toml` → `performance.tracks.Chords.jitter` (0.02).
4. **batterie — coups par mesure : ride** (écart : 2,52 × l'écart typique entre deux styles) : généré 0,00 coups, cible 2,23 coups (groove2groove) ; valeur par source : groove2groove 2,23.
   Réglé par : `harmonium/profiles/gmd_country/percussion.toml` → `patterns` (144 entrées) ; `harmonium/profiles/gmd_country/percussion.toml` → `phrases` (159 entrées) ; `harmonium/profiles/gmd_country/percussion.toml` → `voices` (10 entrées (kick, crash, hat, open, ride, sidestick…)) ; `harmonium/profiles/gmd_country/dynamics.toml` → `percussion_intensity` ([[0.0, -1.0], [0.5, 0.0], [1.0, 1.0]]) ; `harmonium/profiles/gmd_country/dynamics.toml` → `density_percussion` ([[0.0, -1.0], [0.5, 0.0], [1.0, 1.0]]) ; `harmonium/profiles/gmd_country/session.toml` → `variants[group=kit]` (4 entrées (standard, room, balais, power)).
5. **batterie — probabilité par pas : ride** (écart : 2,50 × l'écart typique entre deux styles) : écart moyen 0,14 vs groove2groove ; plus grands écarts : pas 0 : généré 0,00 pour cible 0,28; pas 4 : généré 0,00 pour cible 0,27; pas 8 : généré 0,00 pour cible 0,24.
   Réglé par : `harmonium/profiles/gmd_country/percussion.toml` → `patterns` (144 entrées) ; `harmonium/profiles/gmd_country/percussion.toml` → `phrases` (159 entrées) ; `harmonium/profiles/gmd_country/percussion.toml` → `voices` (10 entrées (kick, crash, hat, open, ride, sidestick…)) ; `harmonium/profiles/gmd_country/dynamics.toml` → `percussion_intensity` ([[0.0, -1.0], [0.5, 0.0], [1.0, 1.0]]) ; `harmonium/profiles/gmd_country/dynamics.toml` → `density_percussion` ([[0.0, -1.0], [0.5, 0.0], [1.0, 1.0]]) ; `harmonium/profiles/gmd_country/session.toml` → `variants[group=kit]` (4 entrées (standard, room, balais, power)).

Grille utilisateur, plus grands écarts : comping — tierce et septième ensemble (6,58) ; comping — tierce présente (6,40) ; mise en place, tempo, swing — comping : écart à la grille, médiane (4,10) ; comping — durée / écart à l'attaque suivante, médiane (3,24) ; comping — part d'attaques détachées (< 0,5) (2,94).

### Métriques : généré et références (grille par défaut)

Cellules : valeur de la source ; `d x` = distance de la distribution ou du vecteur au généré ; « écart » = moyenne des écarts normalisés sur les sources.


**basse**

| métrique | généré | `groove2groove` | écart |
|---|---|---|---|
| notes par mesure (moyenne) (notes) | 3,82 | 4,61 | 0,65 |
| probabilité d'attaque par pas | vecteur | d 0,08 | 0,56 |
| mesures couvertes par les motifs x/. de la banque | 0,96 | 0,66 | 1,20 |
| répétition du rythme (retards 1, 2, 4, 8) | vecteur | d 0,08 | 0,39 |
| répétition rythme + contour (retards 1, 2, 4, 8) | vecteur | d 0,10 | 0,51 |
| degrés au premier temps | distribution | d 0,23 | 1,20 |
| degrés aux autres temps | distribution | d 0,22 | 0,97 |
| degrés hors temps | distribution | d 0,29 | 1,53 |
| intervalle à la fondamentale | distribution | d 0,25 | 1,36 |
| approche de l'accord suivant | distribution | d 0,19 | 1,16 |
| arrivée sur un changement d'accord | distribution | d 0,25 | 1,07 |
| intervalles mélodiques | distribution | d 0,26 | 0,85 |
| registre, médiane (MIDI) | 35,0 | 36,0 | 0,27 |
| registre, étendue p5–p95 (demi-tons) | 11,0 | 17,0 | 1,32 |
| durée médiane (temps) | 0,75 | 0,73 | 0,09 |
| durée / temps jusqu'à l'attaque suivante, médiane | 0,75 | 0,80 | 0,49 |
| part de notes détachées (< 0,5) | 0,01 | 0,04 | 0,46 |
| vélocité moyenne (MIDI) | 76,5 | 79,2 | 0,28 |
| vélocité, écart type (MIDI) | 9,01 | 11,0 | 0,49 |

**comping**

| métrique | généré | `groove2groove` | écart |
|---|---|---|---|
| attaques par mesure (moyenne) (attaques) | 5,07 | 8,07 | 0,88 |
| probabilité d'attaque par pas | vecteur | d 0,19 | 0,92 |
| mesures couvertes par les motifs x/. de la banque | 0,93 | 0,39 | 2,16 |
| part d'attaques hors temps | 0,58 | 0,71 | 1,34 |
| part d'anticipations (dernière croche) | 0,15 | 0,16 | 0,22 |
| répétition du rythme (retards 1, 2, 4, 8) | vecteur | d 0,14 | 0,71 |
| répétition rythme + classes de hauteur (retards 1, 2, 4, 8) | vecteur | d 0,06 | 0,62 |
| notes par attaque | distribution | d 0,63 | 2,72 |
| étendue d'un voicing, médiane (demi-tons) | 8,00 | 8,00 | 0,00 |
| attaques multi-notes dans les empilements les plus vus de la banque | 0,54 | 0,36 | 0,70 |
| tierce présente | 1,00 | 0,53 | 4,00 |
| septième présente | 0,00 | 0,43 | 4,00 |
| fondamentale présente | 1,00 | 0,55 | 4,00 |
| tierce et septième ensemble | 0,00 | 0,31 | 4,00 |
| tension diatonique présente | 0,00 | 0,08 | 1,54 |
| intervalles à la fondamentale présents | distribution | d 1,16 | 2,77 |
| registre moyen d'un voicing, médiane (MIDI) | 62,7 | 59,5 | 0,53 |
| note la plus grave, médiane (MIDI) | 59,0 | 55,0 | 0,72 |
| note la plus aiguë, médiane (MIDI) | 67,0 | 64,0 | 0,45 |
| durée médiane (temps) | 0,25 | 0,33 | 0,59 |
| durée / écart à l'attaque suivante, médiane | 0,98 | 0,97 | 0,07 |
| part d'attaques détachées (< 0,5) | 0,39 | 0,18 | 2,23 |
| vélocité moyenne (MIDI) | 63,4 | 64,0 | 0,07 |
| vélocité, écart type (MIDI) | 14,5 | 15,4 | 0,36 |
| notes fantômes (< 60 % de la médiane) | 0,02 | 0,05 | 1,59 |

**batterie**

| métrique | généré | `groove2groove` | écart |
|---|---|---|---|
| coups par mesure : kick (coups) | 0,91 | 3,36 | 2,16 |
| coups par mesure : snare (coups) | 3,22 | 2,39 | 0,65 |
| coups par mesure : sidestick (coups) | 0,00 | 0,27 | 0,69 |
| coups par mesure : hat_closed (coups) | 7,85 | 3,91 | 2,05 |
| coups par mesure : hat_pedal (coups) | 0,00 | 0,60 | 1,40 |
| coups par mesure : hat_open (coups) | 0,00 | 0,26 | 1,03 |
| coups par mesure : ride (coups) | 0,00 | 2,23 | 2,52 |
| coups par mesure : ride_bell (coups) | 0,00 | 0,01 | 0,08 |
| coups par mesure : crash (coups) | 0,00 | 0,02 | 0,16 |
| coups par mesure : tom (coups) | 0,00 | 0,22 | 0,52 |
| probabilité par pas : kick | vecteur | d 0,15 | 1,21 |
| probabilité par pas : snare | vecteur | d 0,08 | 0,65 |
| probabilité par pas : hat_closed | vecteur | d 0,32 | 1,77 |
| probabilité par pas : hat_pedal | vecteur | d 0,04 | 0,59 |
| probabilité par pas : hat_open | vecteur | d 0,02 | 0,58 |
| probabilité par pas : ride | vecteur | d 0,14 | 2,51 |
| rôle qui porte la pulsation | distribution | d 0,33 | 0,87 |
| figure de la pulsation | distribution | d 0,63 | 2,03 |
| mesures couvertes par les motifs de grosse caisse de la banque | 1,00 | 0,76 | 0,97 |
| mesures couvertes par les motifs de caisse claire de la banque | 0,58 | 0,82 | 0,95 |
| mesures couvertes par les couples grosse caisse / caisse claire de la banque | 0,11 | 0,55 | 1,73 |
| répétition du couple grosse caisse / caisse claire (retards 1, 2, 4, 8) | vecteur | d 0,22 | 1,28 |
| vélocité moyenne : kick (MIDI) | 89,1 | 79,9 | 0,68 |
| vélocité moyenne : snare (MIDI) | 84,6 | 70,9 | 1,15 |
| vélocité moyenne : hat_closed (MIDI) | 67,6 | 67,3 | 0,04 |
| vélocité moyenne : hat_pedal (MIDI) | — | 72,5 | — |
| vélocité moyenne : hat_open (MIDI) | — | 72,6 | — |
| vélocité moyenne : ride (MIDI) | — | 73,6 | — |
| vélocité moyenne : crash (MIDI) | — | 90,3 | — |
| vélocité moyenne : tom (MIDI) | — | 86,8 | — |

**mise en place, tempo, swing**

| métrique | généré | `groove2groove` | écart |
|---|---|---|---|
| tempo, médiane (BPM) | 130 | 120 | 0,45 |
| graines dans la plage p10–p90 de la référence | 1,00 | 0,80 | 0,80 |
| position de la croche retardée, médiane | 0,46 | 0,50 | 0,60 |
| pièces en grille ternaire | 0,00 | 0,00 | 0,00 |
| comping : écart à la grille, écart type (ms) | 3,70 | 18,1 | 1,23 |
| comping : écart à la grille, médiane (ms) | -14,1 | 0,00 | 3,95 |
| basse − grosse caisse, médiane (ms) | 0,00 | 0,00 | 0,00 |
| basse − grosse caisse, écart type (ms) | 4,60 | 7,08 | 0,23 |
| comping − caisse claire, médiane (ms) | -0,93 | 0,00 | 0,20 |
| comping − caisse claire, écart type (ms) | 5,18 | 18,1 | 1,22 |

## `country_boom_chick_straight` — profil `gmd_country`, variante imposée `sous_style=train_beat`

Distance moyenne **0,92** (grille par défaut), 0,95 (grille utilisateur). Tempos générés 110–135 BPM, 0 graines sur 16 détectées ternaires. Percussion hors rôles GMD : 0 % des coups. Accords du moteur non analysés : 0.

### Distance par couche et par source

| couche | `groove2groove` | couche | grille utilisateur |
|---|---|---|---|
| basse | 0,50 (19) | **0,50** | 0,64 |
| comping | 1,51 (25) | **1,51** | 1,49 |
| batterie | 1,17 (26) | **1,17** | 1,18 |
| mise en place, tempo, swing | 0,48 (4) | **0,48** | 0,48 |
| harmonie | — | **—** | — |

Entre parenthèses : nombre de métriques comparées à cette source.

### Les plus grands écarts

1. **comping — notes fantômes (< 60 % de la médiane)** (écart : 13,4 × l'écart typique entre deux styles) : généré 0,28, cible 0,06 (groove2groove) ; valeur par source : groove2groove 0,06.
   Réglé par : `harmonium/profiles/gmd_country/profile.toml` → `accompaniment.chords.comping` (60 entrées) ; `harmonium/profiles/gmd_country/profile.toml` → `accompaniment.chords.spread.velocity_jitter` (4).
2. **comping — fondamentale présente** (écart : 7,92 × l'écart typique entre deux styles) : généré 1,00, cible 0,32 (groove2groove) ; valeur par source : groove2groove 0,32.
   Réglé par : `harmonium/profiles/gmd_country/profile.toml` → `accompaniment.chords.voicing` ('close_triad') ; `harmonium/profiles/gmd_country/profile.toml` → `accompaniment.chords.color` (table de 2 champs) ; `harmonium/profiles/gmd_country/profile.toml` → `accompaniment.chords.spread.up_note_count` (3) ; `harmonium/profiles/gmd_country/profile.toml` → `accompaniment.chords.spread.max_spread_ratio` (0.4).
3. **comping — tierce présente** (écart : 7,74 × l'écart typique entre deux styles) : généré 1,00, cible 0,43 (groove2groove) ; valeur par source : groove2groove 0,43.
   Réglé par : `harmonium/profiles/gmd_country/profile.toml` → `accompaniment.chords.voicing` ('close_triad') ; `harmonium/profiles/gmd_country/profile.toml` → `accompaniment.chords.color` (table de 2 champs) ; `harmonium/profiles/gmd_country/profile.toml` → `accompaniment.chords.spread.up_note_count` (3) ; `harmonium/profiles/gmd_country/profile.toml` → `accompaniment.chords.spread.max_spread_ratio` (0.4).
4. **batterie — coups par mesure : snare** (écart : 4,83 × l'écart typique entre deux styles) : généré 9,59 coups, cible 3,38 coups (groove2groove) ; valeur par source : groove2groove 3,38.
   Réglé par : `harmonium/profiles/gmd_country/percussion.toml` → `patterns` (144 entrées) ; `harmonium/profiles/gmd_country/percussion.toml` → `phrases` (159 entrées) ; `harmonium/profiles/gmd_country/percussion.toml` → `voices` (10 entrées (kick, crash, hat, open, ride, sidestick…)) ; `harmonium/profiles/gmd_country/dynamics.toml` → `percussion_intensity` ([[0.0, -1.0], [0.5, 0.0], [1.0, 1.0]]) ; `harmonium/profiles/gmd_country/dynamics.toml` → `density_percussion` ([[0.0, -1.0], [0.5, 0.0], [1.0, 1.0]]) ; `harmonium/profiles/gmd_country/session.toml` → `variants[group=kit]` (4 entrées (standard, room, balais, power)).
5. **batterie — mesures couvertes par les couples grosse caisse / caisse claire de la banque** (écart : 3,61 × l'écart typique entre deux styles) : généré 0,00, cible 0,90 (groove2groove) ; valeur par source : groove2groove 0,90.
   Réglé par : `harmonium/profiles/gmd_country/percussion.toml` → `patterns` (144 entrées) ; `harmonium/profiles/gmd_country/percussion.toml` → `phrases` (159 entrées) ; `harmonium/profiles/gmd_country/percussion.toml` → `voices` (10 entrées (kick, crash, hat, open, ride, sidestick…)) ; `harmonium/profiles/gmd_country/dynamics.toml` → `percussion_intensity` ([[0.0, -1.0], [0.5, 0.0], [1.0, 1.0]]) ; `harmonium/profiles/gmd_country/dynamics.toml` → `density_percussion` ([[0.0, -1.0], [0.5, 0.0], [1.0, 1.0]]) ; `harmonium/profiles/gmd_country/session.toml` → `variants[group=kit]` (4 entrées (standard, room, balais, power)).

Grille utilisateur, plus grands écarts : comping — notes fantômes (< 60 % de la médiane) (12,8) ; comping — tierce et septième ensemble (8,31) ; comping — fondamentale présente (7,92) ; batterie — coups par mesure : snare (4,66) ; batterie — mesures couvertes par les couples grosse caisse / caisse claire de la banque (3,49).

### Métriques : généré et références (grille par défaut)

Cellules : valeur de la source ; `d x` = distance de la distribution ou du vecteur au généré ; « écart » = moyenne des écarts normalisés sur les sources.


**basse**

| métrique | généré | `groove2groove` | écart |
|---|---|---|---|
| notes par mesure (moyenne) (notes) | 3,37 | 3,59 | 0,18 |
| probabilité d'attaque par pas | vecteur | d 0,02 | 0,17 |
| mesures couvertes par les motifs x/. de la banque | 1,00 | 0,93 | 0,28 |
| répétition du rythme (retards 1, 2, 4, 8) | vecteur | d 0,19 | 0,94 |
| répétition rythme + contour (retards 1, 2, 4, 8) | vecteur | d 0,02 | 0,12 |
| degrés au premier temps | distribution | d 0,26 | 1,36 |
| degrés aux autres temps | distribution | d 0,23 | 0,98 |
| degrés hors temps | distribution | d 0,22 | 1,16 |
| intervalle à la fondamentale | distribution | d 0,22 | 1,21 |
| approche de l'accord suivant | distribution | d 0,17 | 1,05 |
| arrivée sur un changement d'accord | distribution | d 0,28 | 1,20 |
| intervalles mélodiques | distribution | d 0,19 | 0,63 |
| registre, médiane (MIDI) | 35,0 | 36,0 | 0,27 |
| registre, étendue p5–p95 (demi-tons) | 11,0 | 14,0 | 0,66 |
| durée médiane (temps) | 0,75 | 0,79 | 0,19 |
| durée / temps jusqu'à l'attaque suivante, médiane | 0,75 | 0,80 | 0,49 |
| part de notes détachées (< 0,5) | 0,14 | 0,09 | 0,83 |
| vélocité moyenne (MIDI) | 84,5 | 84,4 | 0,01 |
| vélocité, écart type (MIDI) | 9,57 | 11,3 | 0,41 |

**comping**

| métrique | généré | `groove2groove` | écart |
|---|---|---|---|
| attaques par mesure (moyenne) (attaques) | 6,75 | 4,26 | 0,74 |
| probabilité d'attaque par pas | vecteur | d 0,19 | 0,91 |
| mesures couvertes par les motifs x/. de la banque | 0,05 | 0,58 | 2,13 |
| part d'attaques hors temps | 0,45 | 0,40 | 0,51 |
| part d'anticipations (dernière croche) | 0,15 | 0,11 | 1,73 |
| répétition du rythme (retards 1, 2, 4, 8) | vecteur | d 0,14 | 0,68 |
| répétition rythme + classes de hauteur (retards 1, 2, 4, 8) | vecteur | d 0,07 | 0,74 |
| notes par attaque | distribution | d 0,92 | 3,96 |
| étendue d'un voicing, médiane (demi-tons) | 8,00 | 2,00 | 1,54 |
| attaques multi-notes dans les empilements les plus vus de la banque | 0,29 | 0,90 | 2,43 |
| tierce présente | 1,00 | 0,43 | 4,00 |
| septième présente | 0,00 | 0,33 | 3,30 |
| fondamentale présente | 1,00 | 0,32 | 4,00 |
| tierce et septième ensemble | 0,00 | 0,17 | 2,28 |
| tension diatonique présente | 0,00 | 0,04 | 0,82 |
| intervalles à la fondamentale présents | distribution | d 1,30 | 3,11 |
| registre moyen d'un voicing, médiane (MIDI) | 62,7 | 59,5 | 0,53 |
| note la plus grave, médiane (MIDI) | 59,0 | 57,0 | 0,36 |
| note la plus aiguë, médiane (MIDI) | 67,0 | 62,0 | 0,76 |
| durée médiane (temps) | 0,50 | 0,88 | 2,79 |
| durée / écart à l'attaque suivante, médiane | 1,00 | 0,97 | 0,21 |
| part d'attaques détachées (< 0,5) | 0,08 | 0,16 | 0,83 |
| vélocité moyenne (MIDI) | 59,0 | 68,4 | 1,15 |
| vélocité, écart type (MIDI) | 20,0 | 14,1 | 2,29 |
| notes fantômes (< 60 % de la médiane) | 0,28 | 0,06 | 4,00 |

**batterie**

| métrique | généré | `groove2groove` | écart |
|---|---|---|---|
| coups par mesure : kick (coups) | 0,18 | 2,86 | 2,37 |
| coups par mesure : snare (coups) | 9,59 | 3,38 | 4,00 |
| coups par mesure : sidestick (coups) | 0,00 | 0,00 | 0,00 |
| coups par mesure : hat_closed (coups) | 0,86 | 3,07 | 1,15 |
| coups par mesure : hat_pedal (coups) | 0,00 | 0,00 | 0,00 |
| coups par mesure : hat_open (coups) | 0,00 | 0,01 | 0,04 |
| coups par mesure : ride (coups) | 0,00 | 0,53 | 0,60 |
| coups par mesure : ride_bell (coups) | 0,00 | 0,00 | 0,00 |
| coups par mesure : crash (coups) | 0,01 | 0,00 | 0,08 |
| coups par mesure : tom (coups) | 0,29 | 0,01 | 0,66 |
| probabilité par pas : kick | vecteur | d 0,17 | 1,33 |
| probabilité par pas : snare | vecteur | d 0,40 | 3,09 |
| probabilité par pas : hat_closed | vecteur | d 0,14 | 0,77 |
| probabilité par pas : hat_pedal | vecteur | d 0,00 | 0,00 |
| probabilité par pas : hat_open | vecteur | d 0,00 | 0,02 |
| probabilité par pas : ride | vecteur | d 0,03 | 0,60 |
| rôle qui porte la pulsation | distribution | d 0,09 | 0,23 |
| figure de la pulsation | distribution | d 0,54 | 1,75 |
| mesures couvertes par les motifs de grosse caisse de la banque | 0,99 | 0,99 | 0,01 |
| mesures couvertes par les motifs de caisse claire de la banque | 0,47 | 0,98 | 2,03 |
| mesures couvertes par les couples grosse caisse / caisse claire de la banque | 0,00 | 0,90 | 3,61 |
| répétition du couple grosse caisse / caisse claire (retards 1, 2, 4, 8) | vecteur | d 0,20 | 1,14 |
| vélocité moyenne : kick (MIDI) | 97,6 | 74,0 | 1,75 |
| vélocité moyenne : snare (MIDI) | 46,8 | 55,8 | 0,75 |
| vélocité moyenne : hat_closed (MIDI) | 68,3 | 71,6 | 0,44 |
| vélocité moyenne : hat_open (MIDI) | — | 39,4 | — |
| vélocité moyenne : ride (MIDI) | — | 63,0 | — |
| vélocité moyenne : tom (MIDI) | 84,2 | 57,3 | 2,81 |

**mise en place, tempo, swing**

| métrique | généré | `groove2groove` | écart |
|---|---|---|---|
| tempo, médiane (BPM) | 126 | 125 | 0,02 |
| graines dans la plage p10–p90 de la référence | 0,44 | 0,80 | 1,45 |
| position de la croche retardée, médiane | 0,47 | 0,50 | 0,45 |
| pièces en grille ternaire | 0,00 | 0,00 | 0,00 |

## `country_classic_straight` — profil `gmd_country`, variante imposée `sous_style=two_step`

Distance moyenne **1,11** (grille par défaut), 1,12 (grille utilisateur). Tempos générés 109–165 BPM, 0 graines sur 16 détectées ternaires. Percussion hors rôles GMD : 0 % des coups. Accords du moteur non analysés : 0.

### Distance par couche et par source

| couche | `groove2groove` | couche | grille utilisateur |
|---|---|---|---|
| basse | 0,71 (19) | **0,71** | 0,79 |
| comping | 1,35 (25) | **1,35** | 1,38 |
| batterie | 1,31 (27) | **1,31** | 1,24 |
| mise en place, tempo, swing | 1,06 (6) | **1,06** | 1,07 |
| harmonie | — | **—** | — |

Entre parenthèses : nombre de métriques comparées à cette source.

### Les plus grands écarts

1. **comping — tierce présente** (écart : 6,94 × l'écart typique entre deux styles) : généré 1,00, cible 0,49 (groove2groove) ; valeur par source : groove2groove 0,49.
   Réglé par : `harmonium/profiles/gmd_country/profile.toml` → `accompaniment.chords.voicing` ('close_triad') ; `harmonium/profiles/gmd_country/profile.toml` → `accompaniment.chords.color` (table de 2 champs) ; `harmonium/profiles/gmd_country/profile.toml` → `accompaniment.chords.spread.up_note_count` (3) ; `harmonium/profiles/gmd_country/profile.toml` → `accompaniment.chords.spread.max_spread_ratio` (0.4).
2. **comping — fondamentale présente** (écart : 5,89 × l'écart typique entre deux styles) : généré 1,00, cible 0,49 (groove2groove) ; valeur par source : groove2groove 0,49.
   Réglé par : `harmonium/profiles/gmd_country/profile.toml` → `accompaniment.chords.voicing` ('close_triad') ; `harmonium/profiles/gmd_country/profile.toml` → `accompaniment.chords.color` (table de 2 champs) ; `harmonium/profiles/gmd_country/profile.toml` → `accompaniment.chords.spread.up_note_count` (3) ; `harmonium/profiles/gmd_country/profile.toml` → `accompaniment.chords.spread.max_spread_ratio` (0.4).
3. **comping — vélocité, écart type** (écart : 4,42 × l'écart typique entre deux styles) : généré 6,44 MIDI, cible 17,7 MIDI (groove2groove) ; valeur par source : groove2groove 17,7.
   Réglé par : `harmonium/profiles/gmd_country/profile.toml` → `accompaniment.chords.comping` (60 entrées) ; `harmonium/profiles/gmd_country/profile.toml` → `performance.tracks.Chords.velocity_min` (32) ; `harmonium/profiles/gmd_country/profile.toml` → `accompaniment.chords.spread.velocity_jitter` (4) ; `harmonium/profiles/gmd_country/dynamics.toml` → `chords_velocity` ([[0.0, 0.7], [0.5, 1.0], [1.0, 1.25]]).
4. **comping — notes fantômes (< 60 % de la médiane)** (écart : 4,07 × l'écart typique entre deux styles) : généré 0,00, cible 0,07 (groove2groove) ; valeur par source : groove2groove 0,07.
   Réglé par : `harmonium/profiles/gmd_country/profile.toml` → `accompaniment.chords.comping` (60 entrées) ; `harmonium/profiles/gmd_country/profile.toml` → `accompaniment.chords.spread.velocity_jitter` (4).
5. **mise en place, tempo, swing — comping : écart à la grille, médiane** (écart : 3,79 × l'écart typique entre deux styles) : généré -13,5 ms, cible 0,00 ms (groove2groove) ; valeur par source : groove2groove 0,00.
   Réglé par : `harmonium/profiles/gmd_country/profile.toml` → `performance.tracks.Chords.offsets` (16 valeurs) ; `harmonium/profiles/gmd_country/profile.toml` → `performance.tracks.Chords.jitter` (0.02).

Grille utilisateur, plus grands écarts : comping — tierce et septième ensemble (7,16) ; comping — tierce présente (6,86) ; comping — vélocité, écart type (4,30) ; comping — notes fantômes (< 60 % de la médiane) (3,96) ; mise en place, tempo, swing — comping : écart à la grille, médiane (3,84).

### Métriques : généré et références (grille par défaut)

Cellules : valeur de la source ; `d x` = distance de la distribution ou du vecteur au généré ; « écart » = moyenne des écarts normalisés sur les sources.


**basse**

| métrique | généré | `groove2groove` | écart |
|---|---|---|---|
| notes par mesure (moyenne) (notes) | 3,33 | 3,59 | 0,22 |
| probabilité d'attaque par pas | vecteur | d 0,02 | 0,18 |
| mesures couvertes par les motifs x/. de la banque | 1,00 | 0,82 | 0,72 |
| répétition du rythme (retards 1, 2, 4, 8) | vecteur | d 0,28 | 1,34 |
| répétition rythme + contour (retards 1, 2, 4, 8) | vecteur | d 0,06 | 0,34 |
| degrés au premier temps | distribution | d 0,23 | 1,22 |
| degrés aux autres temps | distribution | d 0,29 | 1,27 |
| degrés hors temps | distribution | d 0,29 | 1,55 |
| intervalle à la fondamentale | distribution | d 0,28 | 1,49 |
| approche de l'accord suivant | distribution | d 0,18 | 1,12 |
| arrivée sur un changement d'accord | distribution | d 0,25 | 1,07 |
| intervalles mélodiques | distribution | d 0,26 | 0,84 |
| registre, médiane (MIDI) | 35,0 | 36,0 | 0,27 |
| registre, étendue p5–p95 (demi-tons) | 11,0 | 14,0 | 0,66 |
| durée médiane (temps) | 0,75 | 0,73 | 0,09 |
| durée / temps jusqu'à l'attaque suivante, médiane | 0,75 | 0,80 | 0,49 |
| part de notes détachées (< 0,5) | 0,02 | 0,06 | 0,72 |
| vélocité moyenne (MIDI) | 77,8 | 80,4 | 0,27 |
| vélocité, écart type (MIDI) | 7,85 | 14,5 | 1,63 |

**comping**

| métrique | généré | `groove2groove` | écart |
|---|---|---|---|
| attaques par mesure (moyenne) (attaques) | 5,87 | 7,04 | 0,35 |
| probabilité d'attaque par pas | vecteur | d 0,09 | 0,43 |
| mesures couvertes par les motifs x/. de la banque | 1,00 | 0,44 | 2,25 |
| part d'attaques hors temps | 0,38 | 0,50 | 1,22 |
| part d'anticipations (dernière croche) | 0,11 | 0,13 | 1,12 |
| répétition du rythme (retards 1, 2, 4, 8) | vecteur | d 0,11 | 0,56 |
| répétition rythme + classes de hauteur (retards 1, 2, 4, 8) | vecteur | d 0,07 | 0,76 |
| notes par attaque | distribution | d 0,68 | 2,93 |
| étendue d'un voicing, médiane (demi-tons) | 8,00 | 5,00 | 0,77 |
| attaques multi-notes dans les empilements les plus vus de la banque | 0,56 | 0,52 | 0,16 |
| tierce présente | 1,00 | 0,49 | 4,00 |
| septième présente | 0,00 | 0,39 | 3,89 |
| fondamentale présente | 1,00 | 0,49 | 4,00 |
| tierce et septième ensemble | 0,00 | 0,27 | 3,67 |
| tension diatonique présente | 0,00 | 0,06 | 1,27 |
| intervalles à la fondamentale présents | distribution | d 1,20 | 2,87 |
| registre moyen d'un voicing, médiane (MIDI) | 62,7 | 57,5 | 0,86 |
| note la plus grave, médiane (MIDI) | 59,0 | 54,0 | 0,90 |
| note la plus aiguë, médiane (MIDI) | 67,0 | 61,0 | 0,91 |
| durée médiane (temps) | 0,50 | 0,48 | 0,15 |
| durée / écart à l'attaque suivante, médiane | 1,00 | 0,99 | 0,07 |
| part d'attaques détachées (< 0,5) | 0,10 | 0,11 | 0,14 |
| vélocité moyenne (MIDI) | 54,1 | 56,2 | 0,25 |
| vélocité, écart type (MIDI) | 6,44 | 17,7 | 4,00 |
| notes fantômes (< 60 % de la médiane) | 0,00 | 0,07 | 4,00 |

**batterie**

| métrique | généré | `groove2groove` | écart |
|---|---|---|---|
| coups par mesure : kick (coups) | 0,39 | 2,86 | 2,18 |
| coups par mesure : snare (coups) | 3,77 | 2,78 | 0,77 |
| coups par mesure : sidestick (coups) | 0,00 | 0,32 | 0,82 |
| coups par mesure : hat_closed (coups) | 6,64 | 4,73 | 0,99 |
| coups par mesure : hat_pedal (coups) | 0,00 | 0,27 | 0,63 |
| coups par mesure : hat_open (coups) | 0,00 | 0,24 | 0,95 |
| coups par mesure : ride (coups) | 0,64 | 0,82 | 0,20 |
| coups par mesure : ride_bell (coups) | 0,00 | 0,10 | 0,85 |
| coups par mesure : crash (coups) | 0,01 | 0,01 | 0,00 |
| coups par mesure : tom (coups) | 0,30 | 0,21 | 0,21 |
| probabilité par pas : kick | vecteur | d 0,15 | 1,23 |
| probabilité par pas : snare | vecteur | d 0,09 | 0,67 |
| probabilité par pas : hat_closed | vecteur | d 0,17 | 0,94 |
| probabilité par pas : hat_pedal | vecteur | d 0,02 | 0,27 |
| probabilité par pas : hat_open | vecteur | d 0,01 | 0,54 |
| probabilité par pas : ride | vecteur | d 0,02 | 0,41 |
| rôle qui porte la pulsation | distribution | d 0,09 | 0,23 |
| figure de la pulsation | distribution | d 0,25 | 0,80 |
| mesures couvertes par les motifs de grosse caisse de la banque | 0,98 | 0,92 | 0,26 |
| mesures couvertes par les motifs de caisse claire de la banque | 0,36 | 0,85 | 1,94 |
| mesures couvertes par les couples grosse caisse / caisse claire de la banque | 0,02 | 0,65 | 2,49 |
| répétition du couple grosse caisse / caisse claire (retards 1, 2, 4, 8) | vecteur | d 0,43 | 2,49 |
| vélocité moyenne : kick (MIDI) | 97,1 | 76,2 | 1,55 |
| vélocité moyenne : snare (MIDI) | 79,6 | 75,7 | 0,33 |
| vélocité moyenne : hat_closed (MIDI) | 67,6 | 69,0 | 0,19 |
| vélocité moyenne : hat_pedal (MIDI) | — | 78,3 | — |
| vélocité moyenne : hat_open (MIDI) | — | 65,2 | — |
| vélocité moyenne : ride (MIDI) | 70,8 | 82,4 | 1,58 |
| vélocité moyenne : crash (MIDI) | — | 72,6 | — |
| vélocité moyenne : tom (MIDI) | 84,2 | 67,2 | 1,78 |

**mise en place, tempo, swing**

| métrique | généré | `groove2groove` | écart |
|---|---|---|---|
| tempo, médiane (BPM) | 136 | 135 | 0,05 |
| graines dans la plage p10–p90 de la référence | 1,00 | 0,80 | 0,80 |
| position de la croche retardée, médiane | 0,46 | 0,50 | 0,60 |
| pièces en grille ternaire | 0,00 | 0,00 | 0,00 |
| comping : écart à la grille, écart type (ms) | 2,52 | 15,8 | 1,14 |
| comping : écart à la grille, médiane (ms) | -13,5 | 0,00 | 3,79 |

## `country_contemporary_straight` — profil `gmd_country`, variante imposée `sous_style=contemporary`

Distance moyenne **0,83** (grille par défaut), 0,85 (grille utilisateur). Tempos générés 91–139 BPM, 0 graines sur 16 détectées ternaires. Percussion hors rôles GMD : 0 % des coups. Accords du moteur non analysés : 0.

### Distance par couche et par source

| couche | `groove2groove` | couche | grille utilisateur |
|---|---|---|---|
| basse | 0,75 (19) | **0,75** | 0,78 |
| comping | 1,34 (25) | **1,34** | 1,34 |
| batterie | 0,82 (27) | **0,82** | 0,86 |
| mise en place, tempo, swing | 0,43 (8) | **0,43** | 0,43 |
| harmonie | — | **—** | — |

Entre parenthèses : nombre de métriques comparées à cette source.

### Les plus grands écarts

1. **comping — tierce présente** (écart : 6,96 × l'écart typique entre deux styles) : généré 1,00, cible 0,49 (groove2groove) ; valeur par source : groove2groove 0,49.
   Réglé par : `harmonium/profiles/gmd_country/profile.toml` → `accompaniment.chords.voicing` ('close_triad') ; `harmonium/profiles/gmd_country/profile.toml` → `accompaniment.chords.color` (table de 2 champs) ; `harmonium/profiles/gmd_country/profile.toml` → `accompaniment.chords.spread.up_note_count` (3) ; `harmonium/profiles/gmd_country/profile.toml` → `accompaniment.chords.spread.max_spread_ratio` (0.4).
2. **comping — fondamentale présente** (écart : 5,54 × l'écart typique entre deux styles) : généré 1,00, cible 0,52 (groove2groove) ; valeur par source : groove2groove 0,52.
   Réglé par : `harmonium/profiles/gmd_country/profile.toml` → `accompaniment.chords.voicing` ('close_triad') ; `harmonium/profiles/gmd_country/profile.toml` → `accompaniment.chords.color` (table de 2 champs) ; `harmonium/profiles/gmd_country/profile.toml` → `accompaniment.chords.spread.up_note_count` (3) ; `harmonium/profiles/gmd_country/profile.toml` → `accompaniment.chords.spread.max_spread_ratio` (0.4).
3. **comping — notes fantômes (< 60 % de la médiane)** (écart : 5,17 × l'écart typique entre deux styles) : généré 0,00, cible 0,09 (groove2groove) ; valeur par source : groove2groove 0,09.
   Réglé par : `harmonium/profiles/gmd_country/profile.toml` → `accompaniment.chords.comping` (60 entrées) ; `harmonium/profiles/gmd_country/profile.toml` → `accompaniment.chords.spread.velocity_jitter` (4).
4. **batterie — coups par mesure : hat_open** (écart : 5,06 × l'écart typique entre deux styles) : généré 0,00 coups, cible 1,28 coups (groove2groove) ; valeur par source : groove2groove 1,28.
   Réglé par : `harmonium/profiles/gmd_country/percussion.toml` → `patterns` (144 entrées) ; `harmonium/profiles/gmd_country/percussion.toml` → `phrases` (159 entrées) ; `harmonium/profiles/gmd_country/percussion.toml` → `voices` (10 entrées (kick, crash, hat, open, ride, sidestick…)) ; `harmonium/profiles/gmd_country/dynamics.toml` → `percussion_intensity` ([[0.0, -1.0], [0.5, 0.0], [1.0, 1.0]]) ; `harmonium/profiles/gmd_country/dynamics.toml` → `density_percussion` ([[0.0, -1.0], [0.5, 0.0], [1.0, 1.0]]) ; `harmonium/profiles/gmd_country/session.toml` → `variants[group=kit]` (4 entrées (standard, room, balais, power)).
5. **comping — vélocité, écart type** (écart : 3,75 × l'écart typique entre deux styles) : généré 9,67 MIDI, cible 19,2 MIDI (groove2groove) ; valeur par source : groove2groove 19,2.
   Réglé par : `harmonium/profiles/gmd_country/profile.toml` → `accompaniment.chords.comping` (60 entrées) ; `harmonium/profiles/gmd_country/profile.toml` → `performance.tracks.Chords.velocity_min` (32) ; `harmonium/profiles/gmd_country/profile.toml` → `accompaniment.chords.spread.velocity_jitter` (4) ; `harmonium/profiles/gmd_country/dynamics.toml` → `chords_velocity` ([[0.0, 0.7], [0.5, 1.0], [1.0, 1.25]]).

Grille utilisateur, plus grands écarts : comping — tierce et septième ensemble (7,01) ; comping — tierce présente (6,89) ; batterie — coups par mesure : hat_open (5,06) ; comping — notes fantômes (< 60 % de la médiane) (5,01) ; comping — vélocité, écart type (3,61).

### Métriques : généré et références (grille par défaut)

Cellules : valeur de la source ; `d x` = distance de la distribution ou du vecteur au généré ; « écart » = moyenne des écarts normalisés sur les sources.


**basse**

| métrique | généré | `groove2groove` | écart |
|---|---|---|---|
| notes par mesure (moyenne) (notes) | 3,98 | 4,53 | 0,46 |
| probabilité d'attaque par pas | vecteur | d 0,05 | 0,34 |
| mesures couvertes par les motifs x/. de la banque | 1,00 | 0,59 | 1,65 |
| répétition du rythme (retards 1, 2, 4, 8) | vecteur | d 0,22 | 1,06 |
| répétition rythme + contour (retards 1, 2, 4, 8) | vecteur | d 0,05 | 0,25 |
| degrés au premier temps | distribution | d 0,28 | 1,44 |
| degrés aux autres temps | distribution | d 0,36 | 1,57 |
| degrés hors temps | distribution | d 0,26 | 1,39 |
| intervalle à la fondamentale | distribution | d 0,27 | 1,46 |
| approche de l'accord suivant | distribution | d 0,25 | 1,54 |
| arrivée sur un changement d'accord | distribution | d 0,30 | 1,28 |
| intervalles mélodiques | distribution | d 0,18 | 0,59 |
| registre, médiane (MIDI) | 35,0 | 34,0 | 0,27 |
| registre, étendue p5–p95 (demi-tons) | 11,0 | 13,0 | 0,44 |
| durée médiane (temps) | 0,50 | 0,46 | 0,19 |
| durée / temps jusqu'à l'attaque suivante, médiane | 0,93 | 0,85 | 0,79 |
| part de notes détachées (< 0,5) | 0,04 | 0,14 | 1,70 |
| vélocité moyenne (MIDI) | 82,8 | 83,0 | 0,02 |
| vélocité, écart type (MIDI) | 8,39 | 12,0 | 0,87 |

**comping**

| métrique | généré | `groove2groove` | écart |
|---|---|---|---|
| attaques par mesure (moyenne) (attaques) | 6,25 | 6,57 | 0,10 |
| probabilité d'attaque par pas | vecteur | d 0,08 | 0,41 |
| mesures couvertes par les motifs x/. de la banque | 1,00 | 0,40 | 2,39 |
| part d'attaques hors temps | 0,46 | 0,51 | 0,52 |
| part d'anticipations (dernière croche) | 0,13 | 0,13 | 0,21 |
| répétition du rythme (retards 1, 2, 4, 8) | vecteur | d 0,12 | 0,61 |
| répétition rythme + classes de hauteur (retards 1, 2, 4, 8) | vecteur | d 0,07 | 0,81 |
| notes par attaque | distribution | d 0,71 | 3,06 |
| étendue d'un voicing, médiane (demi-tons) | 8,00 | 7,00 | 0,26 |
| attaques multi-notes dans les empilements les plus vus de la banque | 0,53 | 0,52 | 0,05 |
| tierce présente | 1,00 | 0,49 | 4,00 |
| septième présente | 0,00 | 0,39 | 3,83 |
| fondamentale présente | 1,00 | 0,52 | 4,00 |
| tierce et septième ensemble | 0,00 | 0,26 | 3,51 |
| tension diatonique présente | 0,00 | 0,07 | 1,34 |
| intervalles à la fondamentale présents | distribution | d 1,22 | 2,92 |
| registre moyen d'un voicing, médiane (MIDI) | 62,8 | 58,0 | 0,79 |
| note la plus grave, médiane (MIDI) | 59,0 | 54,0 | 0,90 |
| note la plus aiguë, médiane (MIDI) | 67,0 | 62,0 | 0,76 |
| durée médiane (temps) | 0,50 | 0,48 | 0,15 |
| durée / écart à l'attaque suivante, médiane | 1,00 | 0,97 | 0,21 |
| part d'attaques détachées (< 0,5) | 0,01 | 0,14 | 1,34 |
| vélocité moyenne (MIDI) | 60,1 | 61,8 | 0,20 |
| vélocité, écart type (MIDI) | 9,67 | 19,2 | 3,75 |
| notes fantômes (< 60 % de la médiane) | 0,00 | 0,09 | 4,00 |

**batterie**

| métrique | généré | `groove2groove` | écart |
|---|---|---|---|
| coups par mesure : kick (coups) | 1,89 | 3,00 | 0,98 |
| coups par mesure : snare (coups) | 2,36 | 1,99 | 0,29 |
| coups par mesure : sidestick (coups) | 0,00 | 0,18 | 0,46 |
| coups par mesure : hat_closed (coups) | 7,20 | 5,98 | 0,63 |
| coups par mesure : hat_pedal (coups) | 0,00 | 0,05 | 0,12 |
| coups par mesure : hat_open (coups) | 0,00 | 1,28 | 4,00 |
| coups par mesure : ride (coups) | 0,20 | 0,29 | 0,10 |
| coups par mesure : ride_bell (coups) | 0,00 | 0,06 | 0,51 |
| coups par mesure : crash (coups) | 0,01 | 0,04 | 0,23 |
| coups par mesure : tom (coups) | 0,29 | 0,16 | 0,31 |
| probabilité par pas : kick | vecteur | d 0,07 | 0,55 |
| probabilité par pas : snare | vecteur | d 0,04 | 0,28 |
| probabilité par pas : hat_closed | vecteur | d 0,16 | 0,91 |
| probabilité par pas : hat_pedal | vecteur | d 0,00 | 0,05 |
| probabilité par pas : hat_open | vecteur | d 0,08 | 2,91 |
| probabilité par pas : ride | vecteur | d 0,01 | 0,10 |
| rôle qui porte la pulsation | distribution | d 0,19 | 0,49 |
| figure de la pulsation | distribution | d 0,19 | 0,61 |
| mesures couvertes par les motifs de grosse caisse de la banque | 0,70 | 0,77 | 0,28 |
| mesures couvertes par les motifs de caisse claire de la banque | 0,94 | 0,90 | 0,15 |
| mesures couvertes par les couples grosse caisse / caisse claire de la banque | 0,54 | 0,61 | 0,28 |
| répétition du couple grosse caisse / caisse claire (retards 1, 2, 4, 8) | vecteur | d 0,22 | 1,26 |
| vélocité moyenne : kick (MIDI) | 91,8 | 86,4 | 0,40 |
| vélocité moyenne : snare (MIDI) | 94,5 | 88,0 | 0,54 |
| vélocité moyenne : hat_closed (MIDI) | 67,5 | 75,2 | 1,04 |
| vélocité moyenne : hat_pedal (MIDI) | — | 63,4 | — |
| vélocité moyenne : hat_open (MIDI) | — | 83,2 | — |
| vélocité moyenne : ride (MIDI) | 72,0 | 78,6 | 0,90 |
| vélocité moyenne : crash (MIDI) | — | 97,6 | — |
| vélocité moyenne : tom (MIDI) | 84,2 | 88,7 | 0,47 |

**mise en place, tempo, swing**

| métrique | généré | `groove2groove` | écart |
|---|---|---|---|
| tempo, médiane (BPM) | 121 | 115 | 0,27 |
| graines dans la plage p10–p90 de la référence | 1,00 | 0,80 | 0,80 |
| position de la croche retardée, médiane | 0,46 | 0,50 | 0,60 |
| pièces en grille ternaire | 0,00 | 0,00 | 0,00 |
| basse − grosse caisse, médiane (ms) | 0,00 | 0,00 | 0,00 |
| basse − grosse caisse, écart type (ms) | 4,87 | 9,94 | 0,47 |
| comping − caisse claire, médiane (ms) | 1,92 | 0,00 | 0,42 |
| comping − caisse claire, écart type (ms) | 5,18 | 15,1 | 0,94 |
