<!-- Généré par `python -m harmonium_lab.styles.bank.report` ; ne pas éditer à la main. -->

Cellule = pièces (fiabilité : a = assez, j = juste, p = peu) ; `avant → après` quand l'effectif change.

### Effectifs totaux — Les 13 styles d'E1

Somme des sources directes (proxys exclus), pièces avant → après (mesures non vides après).

| Style | Basse | Comping | Batterie |
|---|---|---|---|
| `swing` | 404 → 5016 (514 455 mes.) | 1234 → 5761 (573 075 mes.) | 37 → 4695 (487 160 mes.) |
| `ballad` | 24 → 249 (26 068 mes.) | 15 → 224 (25 348 mes.) | 16 → 223 (24 056 mes.) |
| `jazz_waltz` | 13 → 40 (5 064 mes.) | 7 → 47 (5 636 mes.) | 10 → 40 (4 777 mes.) |
| `bossa` | 8 → 211 (35 815 mes.) | 54 → 258 (37 327 mes.) | 11 → 217 (36 569 mes.) |
| `samba` | 5 → 91 (18 371 mes.) | 4 → 140 (19 403 mes.) | 10 → 146 (19 336 mes.) |
| `baiao` | 0 → 4 (990 mes.) | 0 → 4 (990 mes.) | 3 → 7 (1 201 mes.) |
| `afrocuban` | 12 → 406 (71 490 mes.) | 11 → 414 (72 048 mes.) | 18 → 409 (66 421 mes.) |
| `funk` | 92 → 319 (50 940 mes.) | 122 → 349 (49 006 mes.) | 147 → 361 (51 794 mes.) |
| `soul` | 330 → 590 (60 432 mes.) | 330 → 654 (64 363 mes.) | 339 → 584 (58 062 mes.) |
| `reggae` | 165 → 478 (47 520 mes.) | 164 → 473 (40 495 mes.) | 173 → 485 (49 377 mes.) |
| `rock` | 741 → 6909 (692 526 mes.) | 786 → 6818 (659 910 mes.) | 870 → 7148 (711 407 mes.) |
| `pop` | 456 → 5721 (605 978 mes.) | 1296 → 6053 (585 228 mes.) | 445 → 5898 (627 024 mes.) |
| `blues_shuffle` | 9 → 407 (68 084 mes.) | 10 → 485 (71 248 mes.) | 19 → 475 (69 054 mes.) |

### Effectifs totaux — Styles hors liste

Somme des sources directes (proxys exclus), pièces avant → après (mesures non vides après).

| Style | Basse | Comping | Batterie |
|---|---|---|---|
| `hiphop` | 0 → 294 (36 878 mes.) | 0 → 268 (31 323 mes.) | 0 → 417 (44 118 mes.) |
| `disco` | 0 → 242 (27 719 mes.) | 0 → 216 (21 837 mes.) | 0 → 223 (25 863 mes.) |
| `afrobeat` | 0 → 5 (369 mes.) | 0 → 4 (260 mes.) | 0 → 21 (1 628 mes.) |
| `second_line` | 0 → 4 (990 mes.) | 0 → 5 (1 049 mes.) | 0 → 8 (1 322 mes.) |

### Effectifs totaux — Candidats de nouveaux styles

Somme des sources directes (proxys exclus), pièces avant → après (mesures non vides après).

| Style | Basse | Comping | Batterie |
|---|---|---|---|
| `country_bluegrass` | 0 → 7071 (739 763 mes.) | 0 → 7157 (725 125 mes.) | 0 → 7161 (727 882 mes.) |
| `gospel` | 0 → 267 (37 577 mes.) | 0 → 272 (37 920 mes.) | 0 → 242 (35 512 mes.) |
| `manouche` | 0 → 4 (985 mes.) | 0 → 4 (985 mes.) | 0 → 4 (999 mes.) |
| `trad_jazz` | 0 → 7 (635 mes.) | 0 → 50 (7 003 mes.) | 0 → 8 (1 374 mes.) |
| `bolero` | 0 → 12 (2 956 mes.) | 0 → 12 (2 956 mes.) | 0 → 10 (2 033 mes.) |
| `tango` | 0 → 25 (6 083 mes.) | 0 → 31 (6 416 mes.) | 0 → 28 (6 310 mes.) |
| `chacarera` | 0 → 0 (0 mes.) | 0 → 1 (45 mes.) | 0 → 4 (263 mes.) |

### Contraintes et groupes par style (`rules.json`)

| Style | Palier | Mètre | Feel | Tempo (BPM) | Groupes d'étiquettes utilisés |
|---|---|---|---|---|---|
| `swing` | E1 | 4/4 | ternary (dur) | 80–320 | tt, aa, lf, ti, mc, pd, sl, xg |
| `ballad` | E1 | 4/4, 12/8, 6/8 | any | 38–79 | tt, aa, lf, ti, mc, pd, sl, xg |
| `jazz_waltz` | E1 | 3/4 | any | 70–300 | tt, aa, lf, ti, mc, pd, sl, xg |
| `bossa` | E1 | 4/4, 2/4 | straight | 80–185 | lf, ti, mx, pd, bn |
| `samba` | E1 | 2/4, 4/4 | straight | 80–230 | lf, ti, mx, pd, bn |
| `baiao` | E1 | 2/4, 4/4 | straight | 70–165 | lf, ti, mx, pd, bn |
| `afrocuban` | E1 | 4/4, 2/4 | any | 70–270 | lf, ti, mx, pd, bn |
| `funk` | E1 | 4/4 | any | 70–150 | lf, ti, mx, mc, pd, bn |
| `soul` | E1 | 4/4, 12/8, 6/8 | any | 50–150 | aa, lf, ti, mx, pd, bn |
| `reggae` | E1 | 4/4, 12/8 | any | 55–160 | tt, aa, lf, ti, mx, mc, pd, bn |
| `rock` | E1 | 4/4 | any | 60–220 | tt, aa, lf, ti, mx, pd, bn, xg |
| `pop` | E1 | 4/4 | any | 60–200 | tt, aa, lf, mx, pd, bn, xg |
| `blues_shuffle` | E1 | 4/4, 12/8, 6/8 | ternary (dur) | 60–210 | tt, aa, lf, ti, mx, mc, pd, bn |
| `hiphop` | hors_liste | 4/4 | any | 60–125 | tt, aa, lf, ti, mx, mc, pd, bn |
| `disco` | hors_liste | 4/4 | straight | 98–138 | lf, ti, mx, pd, bn |
| `afrobeat` | hors_liste | 4/4, 12/8, 6/8 | any | 85–145 | lf, ti, mx, pd, bn |
| `second_line` | hors_liste | 4/4, 2/4 | any | 70–150 | lf, ti, mx, pd, bn |
| `country_bluegrass` | candidat | 4/4, 2/4, 3/4 | any | 55–260 | tt, aa, lf, ti, mx, mc, pd, bn, xg |
| `gospel` | candidat | 4/4, 12/8, 6/8, 3/4 | any | 48–170 | aa, lf, ti, mx, pd, bn |
| `manouche` | candidat | 4/4 | any | 110–330 | lf, ti, mx, pd, bn |
| `trad_jazz` | candidat | 4/4, 2/4 | any | 90–260 | lf, ti, mx, pd, bn |
| `afro_12_8` | candidat | 12/8, 6/8 | any | 60–170 | lf, ti, mx, pd, bn |
| `bolero` | candidat | 4/4, 2/4 | any | 48–105 | lf, ti, mx, pd, bn |
| `tango` | candidat | 4/4, 2/4 | any | 48–150 | lf, ti, mx, pd, bn |
| `chacarera` | candidat | 6/8, 3/4, 12/8 | any | 60–200 | lf, ti, mx, pd, bn |

### Classement : parcourus, rejets, acceptés, accord entre familles

| Source | Parcourus | Sans signal d'étiquette | Analysés | accepted | ambiguous | free_tempo | low_confidence | meter_unsupported | no_role | physical:feel | physical:meter | physical:tempo | signature_change | too_short | unreadable |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| groove2groove | 8133 | 344 | 7789 | 6505 | 961 |  | 48 |  | 42 | 208 | 11 | 12 |  | 2 |  |
| lmd | 37425 | 22929 | 14496 | 8708 | 296 | 117 | 2090 | 298 | 1125 | 205 | 357 | 16 | 1216 | 43 | 25 |
| mckenzie | 306 |  |  | 129 |  | 8 | 26 |  | 90 | 49 |  |  | 3 |  | 1 |
| midicaps | 168385 | 142202 | 4883 | 8 |  | 74 | 3313 | 130 | 243 | 816 | 95 | 2 | 202 |  |  |
| pdmx | 39998 | 35839 | 4157 | 724 | 87 | 69 | 696 | 833 | 934 | 84 | 121 | 8 | 584 | 17 |  |
| xmidi | 108023 |  | 28380 | 16629 |  |  | 369 |  | 218 | 11126 |  | 9 |  | 29 |  |

Pièces acceptées par style et par source :

| Style | groove2groove | lmd | mckenzie | midicaps | pdmx | xmidi |
|---|---|---|---|---|---|---|
| `afrobeat` |  | 6 |  |  | 1 |  |
| `afrocuban` | 392 | 30 |  |  |  |  |
| `baiao` | 4 |  |  |  |  |  |
| `ballad` | 64 | 73 | 26 |  |  | 122 |
| `blues_shuffle` | 445 | 41 |  |  | 3 |  |
| `bolero` | 12 |  |  |  |  |  |
| `bossa` | 192 | 25 | 2 |  | 6 |  |
| `chacarera` |  |  |  |  | 1 |  |
| `country_bluegrass` | 1623 | 1626 |  | 1 | 19 | 4647 |
| `disco` | 11 | 310 |  |  | 9 |  |
| `funk` | 223 | 111 |  |  | 12 |  |
| `gospel` | 92 | 243 |  |  | 15 |  |
| `hiphop` | 80 | 385 |  |  | 40 |  |
| `jazz_waltz` |  | 24 | 16 |  | 14 |  |
| `manouche` | 4 |  |  |  |  |  |
| `pop` | 1141 | 1574 |  |  | 250 | 3799 |
| `reggae` | 272 | 136 |  | 7 |  |  |
| `rock` | 1071 | 3375 |  |  | 287 | 3863 |
| `samba` | 132 | 3 |  |  | 5 |  |
| `second_line` | 4 | 1 | 1 |  |  |  |
| `soul` | 163 | 639 |  |  | 2 |  |
| `swing` | 544 | 59 | 84 |  | 51 | 4198 |
| `tango` | 24 | 9 |  |  | 2 |  |
| `trad_jazz` | 12 | 38 |  |  | 7 |  |

Accord entre familles d'étiquettes indépendantes sur les pièces LMD acceptées (lignes : style que donneraient tagtraum + AllMusic seuls ; colonnes : style que donneraient Last.fm + titre + texte MIDI seuls ; `none` = la famille ne décide pas) :

| taxonomie ↓ / tags → | afrobeat | afrocuban | ballad | blues_shuffle | bossa | country_bluegrass | disco | funk | gospel | hiphop | jazz_waltz | none | pop | reggae | rock | samba | second_line | soul | swing | tango | trad_jazz | total |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `ballad` |  |  | 11 |  |  |  |  |  |  |  |  | 54 |  |  |  |  |  |  |  |  | 1 | 66 |
| `blues_shuffle` |  |  |  | 11 |  |  |  |  |  |  |  | 12 |  |  |  |  |  |  |  |  |  | 23 |
| `country_bluegrass` |  |  |  |  |  | 701 |  |  |  |  |  | 657 |  |  |  |  |  |  |  |  |  | 1358 |
| `gospel` |  |  |  |  |  |  |  |  | 4 |  |  | 211 |  |  |  |  |  |  |  |  |  | 215 |
| `hiphop` |  | 3 |  |  |  |  | 2 |  |  | 113 |  | 204 |  |  |  |  |  |  |  |  |  | 322 |
| `jazz_waltz` |  |  |  |  |  |  |  |  |  |  | 1 | 19 |  |  |  |  |  |  |  |  |  | 20 |
| `none` | 6 | 30 | 6 | 18 | 24 | 258 | 307 | 102 | 27 | 58 | 4 | 111 | 375 | 36 | 622 | 3 | 1 | 488 | 19 | 8 | 36 | 2539 |
| `pop` |  |  |  |  |  |  |  |  |  |  |  | 732 | 442 |  | 14 |  |  |  |  |  |  | 1188 |
| `reggae` |  |  |  |  |  |  |  |  |  |  |  | 36 |  | 64 |  |  |  |  |  |  |  | 100 |
| `rock` |  |  |  |  |  | 8 |  |  |  |  |  | 1522 | 3 |  | 1142 |  |  |  |  | 1 |  | 2676 |
| `soul` |  |  |  |  | 1 |  | 1 | 10 |  |  |  | 91 |  |  |  |  |  | 58 |  |  |  | 161 |
| `swing` |  |  |  |  |  |  |  |  |  |  |  | 15 |  |  |  |  |  |  | 24 |  | 1 | 40 |

### Détail par style et par source

### Les 13 styles d'E1

#### `swing` (profil `wjazzd_swing`)

| Source | Basse | Comping | Batterie | Morceaux/styles distincts (après) |
|---|---|---|---|---|
| filobass | 48 (a) |  |  | 12 |
| gmd |  |  | 16 (j) | 2 |
| groove2groove | 0 → 510 (j) | 0 → 530 (j) | 0 → 530 (j) | 122 |
| guitarset:jazz |  | 36 (a) |  | 6 |
| jtd |  | 1204 (a) |  | 34 |
| lmd | 11 (j) → 42 (j) | 14 (j) → 50 (j) | 8 (j) → 38 (j) | 39 |
| mckenzie | 0 → 66 (j) | 0 → 62 (j) | 0 → 65 (j) | 84 |
| pdmx | 0 → 30 (j) | 0 → 35 (j) | 0 → 31 (j) | 51 |
| rwc | 13 (j) | 16 (j) | 13 (j) | 16 |
| wjazzd | 332 (a) |  |  | 65 |
| xmidi | 0 → 3975 (j) | 0 → 3864 (j) | 0 → 4002 (j) | 4198 |

#### `ballad` (profil `wjazzd_ballad`)

| Source | Basse | Comping | Batterie | Morceaux/styles distincts (après) |
|---|---|---|---|---|
| groove2groove | 0 → 62 (j) | 0 → 64 (j) | 0 → 60 (j) | 16 |
| lmd | 16 (j) → 50 (j) | 14 (j) → 54 (j) | 15 (j) → 39 (j) | 54 |
| mckenzie | 0 → 16 (j) | 0 → 20 (j) | 0 → 17 (j) | 26 |
| rwc | 1 (p) | 1 (p) | 1 (p) | 1 |
| wjazzd | 7 (j) |  |  | 5 |
| xmidi | 0 → 113 (j) | 0 → 85 (j) | 0 → 106 (j) | 122 |

#### `jazz_waltz` (profil `gmd_jazz_waltz`)

| Source | Basse | Comping | Batterie | Morceaux/styles distincts (après) |
|---|---|---|---|---|
| gmd |  |  | 2 (p) | 1 |
| lmd | 6 (j) → 20 (j) | 7 (j) → 23 (j) | 8 (j) → 21 (j) | 13 |
| mckenzie | 0 → 11 (j) | 0 → 13 (j) | 0 → 11 (j) | 16 |
| pdmx | 0 → 2 (p) | 0 → 11 (j) | 0 → 6 (j) | 14 |
| wjazzd | 7 (j) |  |  | 5 |

#### `bossa` (profil `gmd_latin_brazilian_bossa`)

| Source | Basse | Comping | Batterie | Morceaux/styles distincts (après) |
|---|---|---|---|---|
| gmd |  |  | 2 (p) | 1 |
| groove2groove | 0 → 190 (j) | 0 → 192 (j) | 0 → 192 (j) | 34 |
| guitarset |  | 36 (a) |  | 6 |
| lmd | 5 (j) → 11 (j) | 15 (j) → 23 (j) | 7 (j) → 15 (j) | 18 |
| mckenzie | 0 → 2 (p) | 0 → 1 (p) | 0 → 2 (p) | 2 |
| pdmx | 0 → 5 (j) | 0 → 3 (j) | 0 → 4 (j) | 6 |
| rwc | 3 (j) | 3 (j) | 2 (p) | 3 |
| wjazzd:latin_jazz | 23 (a) |  |  | 13 |

#### `samba` (profil `gmd_latin_brazilian_samba`)

| Source | Basse | Comping | Batterie | Morceaux/styles distincts (après) |
|---|---|---|---|---|
| gmd |  |  | 7 (j) | 2 |
| groove2groove | 0 → 88 (j) | 0 → 132 (j) | 0 → 132 (j) | 19 |
| lmd | 2 (p) → 0 | 1 (p) → 3 (j) |  | 2 |
| pdmx |  | 0 → 2 (p) | 0 → 4 (j) | 5 |
| rwc | 3 (j) | 3 (j) | 3 (j) | 3 |

#### `baiao` (profil `gmd_latin_brazilian_baiao`)

| Source | Basse | Comping | Batterie | Morceaux/styles distincts (après) |
|---|---|---|---|---|
| gmd |  |  | 3 (j) | 2 |
| groove2groove | 0 → 4 (j) | 0 → 4 (j) | 0 → 4 (j) | 1 |

#### `afrocuban` (profil `gmd_afrocuban`)

| Source | Basse | Comping | Batterie | Morceaux/styles distincts (après) |
|---|---|---|---|---|
| gmd |  |  | 7 (j) | 2 |
| groove2groove | 0 → 387 (j) | 0 → 392 (j) | 0 → 384 (j) | 70 |
| lmd | 12 (j) → 19 (j) | 11 (j) → 22 (j) | 11 (j) → 18 (j) | 22 |

#### `funk` (profil `gmd_funk`)

| Source | Basse | Comping | Batterie | Morceaux/styles distincts (après) |
|---|---|---|---|---|
| gmd |  |  | 50 (a) | 4 |
| groove2groove | 0 → 219 (j) | 0 → 223 (j) | 0 → 217 (j) | 42 |
| guitarset |  | 36 (a) |  | 6 |
| lmd | 89 (j) → 89 (j) | 83 (j) → 80 (j) | 94 (j) → 83 (j) | 64 |
| pdmx | 0 → 8 (j) | 0 → 7 (j) | 0 → 8 (j) | 12 |
| rwc | 3 (j) | 3 (j) | 3 (j) | 3 |
| wjazzd:funk_jazz | 16 (a) |  |  | 9 |

#### `soul` (profil `gmd_soul`)

| Source | Basse | Comping | Batterie | Morceaux/styles distincts (après) |
|---|---|---|---|---|
| gmd |  |  | 28 (a) | 4 |
| groove2groove | 0 → 163 (j) | 0 → 157 (j) | 0 → 159 (j) | 27 |
| lmd | 328 (j) → 425 (j) | 328 (j) → 493 (j) | 309 (j) → 395 (j) | 399 |
| pdmx |  | 0 → 2 (p) |  | 2 |
| rwc | 2 (p) | 2 (p) | 2 (p) | 2 |

#### `reggae` (profil `gmd_reggae`)

| Source | Basse | Comping | Batterie | Morceaux/styles distincts (après) |
|---|---|---|---|---|
| dubroom | 106 (j) | 106 (j) | 106 (j) | 1 |
| gmd |  |  | 4 (j) | 2 |
| groove2groove | 0 → 272 (j) | 0 → 264 (j) | 0 → 272 (j) | 26 |
| lmd | 56 (j) → 93 (j) | 55 (j) → 94 (j) | 60 (j) → 96 (j) | 86 |
| midicaps | 0 → 4 (j) | 0 → 6 (j) | 0 → 4 (j) | 7 |
| rwc | 3 (j) | 3 (j) | 3 (j) | 3 |

#### `rock` (profil `gmd_rock`)

| Source | Basse | Comping | Batterie | Morceaux/styles distincts (après) |
|---|---|---|---|---|
| gmd |  |  | 186 (a) | 9 |
| groove2groove | 0 → 1047 (j) | 0 → 1019 (j) | 0 → 1067 (j) | 185 |
| guitarset |  | 36 (a) |  | 6 |
| lmd | 738 (j) → 2380 (j) | 747 (j) → 2566 (j) | 681 (j) → 2240 (j) | 2009 |
| pdmx | 0 → 142 (j) | 0 → 178 (j) | 0 → 180 (j) | 287 |
| rwc | 3 (j) | 3 (j) | 3 (j) | 3 |
| xmidi | 0 → 3337 (j) | 0 → 3016 (j) | 0 → 3472 (j) | 3863 |

#### `pop` (profil `gmd_pop`)

| Source | Basse | Comping | Batterie | Morceaux/styles distincts (après) |
|---|---|---|---|---|
| gmd |  |  | 15 (a) | 4 |
| groove2groove | 0 → 1016 (j) | 0 → 922 (j) | 0 → 1100 (j) | 231 |
| guitarset:singer_songwriter |  | 36 (a) |  | 6 |
| lmd | 383 (j) → 1106 (j) | 338 (j) → 1042 (j) | 358 (j) → 1027 (j) | 963 |
| pdmx | 0 → 106 (j) | 0 → 134 (j) | 0 → 129 (j) | 250 |
| pop909 |  | 880 (a) |  | 880 |
| rwc | 73 (j) | 78 (j) | 72 (j) | 79 |
| xmidi | 0 → 3420 (j) | 0 → 2997 (j) | 0 → 3555 (j) | 3799 |

#### `blues_shuffle` (profil `gmd_blues_shuffle`)

| Source | Basse | Comping | Batterie | Morceaux/styles distincts (après) |
|---|---|---|---|---|
| gmd |  |  | 10 (a) | 5 |
| groove2groove | 0 → 376 (j) | 0 → 445 (j) | 0 → 435 (j) | 70 |
| lmd | 8 (j) → 30 (j) | 9 (j) → 36 (j) | 8 (j) → 28 (j) | 29 |
| pdmx |  | 0 → 3 (j) | 0 → 1 (p) | 3 |
| rwc | 1 (p) | 1 (p) | 1 (p) | 1 |

### Styles hors liste

#### `hiphop` (styles hors liste)

| Source | Basse | Comping | Batterie | Morceaux/styles distincts (après) |
|---|---|---|---|---|
| gmd |  |  | 0 → 30 (a) | 3 |
| groove2groove | 0 → 80 (j) | 0 → 70 (j) | 0 → 80 (j) | 20 |
| lmd | 0 → 202 (j) | 0 → 188 (j) | 0 → 281 (j) | 256 |
| pdmx | 0 → 12 (j) | 0 → 10 (j) | 0 → 26 (j) | 40 |

#### `disco` (styles hors liste)

| Source | Basse | Comping | Batterie | Morceaux/styles distincts (après) |
|---|---|---|---|---|
| gmd |  |  | 0 → 5 (j) | 2 |
| groove2groove | 0 → 11 (j) | 0 → 11 (j) | 0 → 11 (j) | 3 |
| lmd | 0 → 224 (j) | 0 → 197 (j) | 0 → 198 (j) | 177 |
| pdmx | 0 → 7 (j) | 0 → 8 (j) | 0 → 9 (j) | 9 |

#### `afrobeat` (styles hors liste)

| Source | Basse | Comping | Batterie | Morceaux/styles distincts (après) |
|---|---|---|---|---|
| gmd |  |  | 0 → 15 (j) | 2 |
| lmd | 0 → 4 (j) | 0 → 3 (j) | 0 → 5 (j) | 3 |
| pdmx | 0 → 1 (p) | 0 → 1 (p) | 0 → 1 (p) | 1 |

#### `second_line` (styles hors liste)

| Source | Basse | Comping | Batterie | Morceaux/styles distincts (après) |
|---|---|---|---|---|
| gmd |  |  | 0 → 3 (j) | 2 |
| groove2groove | 0 → 4 (j) | 0 → 4 (j) | 0 → 4 (j) | 1 |
| lmd |  |  | 0 → 1 (p) | 1 |
| mckenzie |  | 0 → 1 (p) |  | 1 |

### Candidats de nouveaux styles

#### `country_bluegrass` (candidats de nouveaux styles)

| Source | Basse | Comping | Batterie | Morceaux/styles distincts (après) |
|---|---|---|---|---|
| gmd |  |  | 0 → 2 (p) | 2 |
| groove2groove | 0 → 1407 (j) | 0 → 1602 (j) | 0 → 1542 (j) | 253 |
| lmd | 0 → 1269 (j) | 0 → 1282 (j) | 0 → 1110 (j) | 937 |
| midicaps | 0 → 1 (p) | 0 → 1 (p) | 0 → 1 (p) | 1 |
| pdmx | 0 → 4 (j) | 0 → 15 (j) | 0 → 5 (j) | 19 |
| xmidi | 0 → 4390 (j) | 0 → 4257 (j) | 0 → 4501 (j) | 4647 |

#### `gospel` (candidats de nouveaux styles)

| Source | Basse | Comping | Batterie | Morceaux/styles distincts (après) |
|---|---|---|---|---|
| gmd |  |  | 0 → 1 (p) | 1 |
| groove2groove | 0 → 92 (j) | 0 → 92 (j) | 0 → 90 (j) | 23 |
| lmd | 0 → 170 (j) | 0 → 169 (j) | 0 → 147 (j) | 145 |
| pdmx | 0 → 5 (j) | 0 → 11 (j) | 0 → 4 (j) | 15 |

#### `manouche` (candidats de nouveaux styles)

| Source | Basse | Comping | Batterie | Morceaux/styles distincts (après) |
|---|---|---|---|---|
| groove2groove | 0 → 4 (j) | 0 → 4 (j) | 0 → 4 (j) | 1 |

#### `trad_jazz` (candidats de nouveaux styles)

| Source | Basse | Comping | Batterie | Morceaux/styles distincts (après) |
|---|---|---|---|---|
| groove2groove |  | 0 → 8 (j) | 0 → 4 (j) | 3 |
| lmd | 0 → 5 (j) | 0 → 37 (j) | 0 → 3 (j) | 21 |
| pdmx | 0 → 2 (p) | 0 → 5 (j) | 0 → 1 (p) | 7 |

#### `bolero` (candidats de nouveaux styles)

| Source | Basse | Comping | Batterie | Morceaux/styles distincts (après) |
|---|---|---|---|---|
| groove2groove | 0 → 12 (j) | 0 → 12 (j) | 0 → 10 (j) | 3 |

#### `tango` (candidats de nouveaux styles)

| Source | Basse | Comping | Batterie | Morceaux/styles distincts (après) |
|---|---|---|---|---|
| groove2groove | 0 → 24 (j) | 0 → 24 (j) | 0 → 24 (j) | 6 |
| lmd | 0 → 1 (p) | 0 → 5 (j) | 0 → 4 (j) | 6 |
| pdmx |  | 0 → 2 (p) |  | 2 |

#### `chacarera` (candidats de nouveaux styles)

| Source | Basse | Comping | Batterie | Morceaux/styles distincts (après) |
|---|---|---|---|---|
| gmd |  |  | 0 → 3 (j) | 1 |
| pdmx |  | 0 → 1 (p) | 0 → 1 (p) | 1 |

