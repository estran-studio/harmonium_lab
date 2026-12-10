# Banque de référence par style — agrandie et classée (021/L2)

Phase 021, tâche L2 (labo). Produit : `references/styles/<style>.json` régénérés (une entrée par source, jamais fusionnée), règle de classement en données (`src/harmonium_lab/styles/bank/rules.json`), journaux par pièce, manifestes, ce document. Les tableaux « avant / après » complets, générés, sont dans [`bank/tables.md`](bank/tables.md) ; les verdicts du contrôle manuel dans [`bank/audit-sample.jsonl`](bank/audit-sample.jsonl) ; les sources inventoriées (URL, licence, taille, état) dans [`corpus/sources-styles.md`](../../corpus/sources-styles.md) § 021/L2.

Ce fichier n'est pas généré : le texte est écrit à la main, les chiffres viennent des JSON de ce dossier.

## Résumé

- **Avant (S1, phase 020)** : 2259 pièces de basse, 4033 de comping et 2098 de batterie pour les 13 styles d'E1, aucune pour les styles hors liste. **Après** : 20441 / 21680 / 20688 (sources directes, proxys exclus), et 11 styles supplémentaires mesurés sur 12 demandés ; `afro_12_8` n'a aucune pièce (voir Limites).
- Les sommes mélangent des sources de natures différentes (jeu humain, MIDI amateur, motifs d'arrangeur synthétiques, genre grossier) : **ne jamais les lire comme un effectif homogène**. Chaque source garde sa fiabilité (`assez`, `juste`, `peu`) et sa note dans les JSON ; les sources ajoutées par L2 sont toutes plafonnées à `juste`.
- Classement : vote d'étiquettes indépendantes + contraintes physiques (mètre, feel, tempo), score de confiance par pièce, seuil 0,60, marge 0,10, rejets journalisés (`corpus/<source>/classification.jsonl`).
- Contrôle manuel de 112 pièces Lakh (métadonnées seules, aucune écoute) : **80 % correctes ou plausibles**, 20 % douteuses ou fausses, concentrées sur les groupes à une seule étiquette faible et sur les petits styles (voir Contrôle manuel).

## Sources de la banque

| Source | Rôle | Parcourus | Analysés | Pièces acceptées | Étiquette de genre |
|---|---|---|---|---|---|
| lmd | Lakh MIDI matched (3 MIDI/morceau MSD au plus, avant : 1) | 37425 | 14496 | 8708 | vote de 7 signaux (tagtraum CD1/CD2/CD2C, AllMusic MAGD+MASD, Last.fm, titre MSD, texte MIDI) |
| groove2groove | Motifs Band-in-a-Box synthétiques (252 mesures, 120 BPM) | 8133 | 7789 | 6505 | nom de style de l'éditeur (excellent) ; rendu d'arrangeur, pas un jeu humain |
| pdmx | Partitions MuseScore d'amateurs (MIDI exportés) | 39998 | 4157 | 724 | genre et tags déclarés par l'auteur (faible) |
| midicaps | MIDI de Lakh-full non appariés à MSD | 168385 | 4883 | 8 | genre prédit par classifieur audio (très faible, seul n'atteint jamais le seuil) |
| xmidi | MIDI scrapés, échantillon stratifié | 108023 | 28380 | 16629 | genre grossier du nom de fichier |
| mckenzie | Doug McKenzie, piano jazz (standards) | 306 | 306 | 129 | site entièrement jazz ; style fin par mètre, tempo, feel |

Sources de S1 inchangées et rejouées : `wjazzd`, `filobass`, `jtd`, `guitarset`, `pop909`, `gmd` (désormais aussi hors familles E1 : hip-hop, disco, afrobeat, second line, country, gospel, chacarera), `dubroom`, `rwc`. Non accessibles ou non ingérées (MetaMIDI, GigaMIDI, Discover MIDI, Los Angeles MIDI, Slakh, JAAH, iReal Pro, etc.) : motif et état dans `corpus/sources-styles.md`.

## Effectifs avant → après

Pièces (un fichier MIDI ou un enregistrement par pièce) ; somme des sources directes, proxys `wjazzd:*` et `guitarset:*` exclus ; mesures non vides après entre parenthèses. « Avant » = S1 tel que sur `main` au 2026-12-06 (`bank/before-s1.json`).

### Les 13 styles d'E1

| Style | Basse | Comping | Batterie |
|---|---|---|---|
| `swing` | 404 → 5016 (514 455) | 1234 → 5761 (573 075) | 37 → 4695 (487 160) |
| `ballad` | 24 → 249 (26 068) | 15 → 224 (25 348) | 16 → 223 (24 056) |
| `jazz_waltz` | 13 → 40 (5 064) | 7 → 47 (5 636) | 10 → 40 (4 777) |
| `bossa` | 8 → 211 (35 815) | 54 → 258 (37 327) | 11 → 217 (36 569) |
| `samba` | 5 → 91 (18 371) | 4 → 140 (19 403) | 10 → 146 (19 336) |
| `baiao` | 0 → 4 (990) | 0 → 4 (990) | 3 → 7 (1 201) |
| `afrocuban` | 12 → 406 (71 490) | 11 → 414 (72 048) | 18 → 409 (66 421) |
| `funk` | 92 → 319 (50 940) | 122 → 349 (49 006) | 147 → 361 (51 794) |
| `soul` | 330 → 590 (60 432) | 330 → 654 (64 363) | 339 → 584 (58 062) |
| `reggae` | 165 → 478 (47 520) | 164 → 473 (40 495) | 173 → 485 (49 377) |
| `rock` | 741 → 6909 (692 526) | 786 → 6818 (659 910) | 870 → 7148 (711 407) |
| `pop` | 456 → 5721 (605 978) | 1296 → 6053 (585 228) | 445 → 5898 (627 024) |
| `blues_shuffle` | 9 → 407 (68 084) | 10 → 485 (71 248) | 19 → 475 (69 054) |

### Styles hors liste

| Style | Basse | Comping | Batterie |
|---|---|---|---|
| `hiphop` | 0 → 294 (36 878) | 0 → 268 (31 323) | 0 → 417 (44 118) |
| `disco` | 0 → 242 (27 719) | 0 → 216 (21 837) | 0 → 223 (25 863) |
| `afrobeat` | 0 → 5 (369) | 0 → 4 (260) | 0 → 21 (1 628) |
| `second_line` | 0 → 4 (990) | 0 → 5 (1 049) | 0 → 8 (1 322) |

### Candidats de nouveaux styles

| Style | Basse | Comping | Batterie |
|---|---|---|---|
| `country_bluegrass` | 0 → 7071 (739 763) | 0 → 7157 (725 125) | 0 → 7161 (727 882) |
| `gospel` | 0 → 267 (37 577) | 0 → 272 (37 920) | 0 → 242 (35 512) |
| `manouche` | 0 → 4 (985) | 0 → 4 (985) | 0 → 4 (999) |
| `trad_jazz` | 0 → 7 (635) | 0 → 50 (7 003) | 0 → 8 (1 374) |
| `bolero` | 0 → 12 (2 956) | 0 → 12 (2 956) | 0 → 10 (2 033) |
| `tango` | 0 → 25 (6 083) | 0 → 31 (6 416) | 0 → 28 (6 310) |
| `chacarera` | 0 → 0 (0) | 0 → 1 (45) | 0 → 4 (263) |

### Style × source (avant → après, par rôle)

Cellule : pièces (fiabilité a = assez, j = juste, p = peu). La dernière colonne compte les morceaux MSD distincts (lmd), les styles Band-in-a-Box distincts (groove2groove), les titres ou fichiers distincts (autres).

| Style | Source | Basse | Comping | Batterie | Distincts |
|---|---|---|---|---|---|
| `swing` | filobass | 48 (a) |  |  | 12 |
| `swing` | gmd |  |  | 16 (j) | 2 |
| `swing` | groove2groove | 0 → 510 (j) | 0 → 530 (j) | 0 → 530 (j) | 122 |
| `swing` | guitarset:jazz |  | 36 (a) |  | 6 |
| `swing` | jtd |  | 1204 (a) |  | 34 |
| `swing` | lmd | 11 (j) → 42 (j) | 14 (j) → 50 (j) | 8 (j) → 38 (j) | 39 |
| `swing` | mckenzie | 0 → 66 (j) | 0 → 62 (j) | 0 → 65 (j) | 84 |
| `swing` | pdmx | 0 → 30 (j) | 0 → 35 (j) | 0 → 31 (j) | 51 |
| `swing` | rwc | 13 (j) | 16 (j) | 13 (j) | 16 |
| `swing` | wjazzd | 332 (a) |  |  | 65 |
| `swing` | xmidi | 0 → 3975 (j) | 0 → 3864 (j) | 0 → 4002 (j) | 4198 |
| `ballad` | groove2groove | 0 → 62 (j) | 0 → 64 (j) | 0 → 60 (j) | 16 |
| `ballad` | lmd | 16 (j) → 50 (j) | 14 (j) → 54 (j) | 15 (j) → 39 (j) | 54 |
| `ballad` | mckenzie | 0 → 16 (j) | 0 → 20 (j) | 0 → 17 (j) | 26 |
| `ballad` | rwc | 1 (p) | 1 (p) | 1 (p) | 1 |
| `ballad` | wjazzd | 7 (j) |  |  | 5 |
| `ballad` | xmidi | 0 → 113 (j) | 0 → 85 (j) | 0 → 106 (j) | 122 |
| `jazz_waltz` | gmd |  |  | 2 (p) | 1 |
| `jazz_waltz` | lmd | 6 (j) → 20 (j) | 7 (j) → 23 (j) | 8 (j) → 21 (j) | 13 |
| `jazz_waltz` | mckenzie | 0 → 11 (j) | 0 → 13 (j) | 0 → 11 (j) | 16 |
| `jazz_waltz` | pdmx | 0 → 2 (p) | 0 → 11 (j) | 0 → 6 (j) | 14 |
| `jazz_waltz` | wjazzd | 7 (j) |  |  | 5 |
| `bossa` | gmd |  |  | 2 (p) | 1 |
| `bossa` | groove2groove | 0 → 190 (j) | 0 → 192 (j) | 0 → 192 (j) | 34 |
| `bossa` | guitarset |  | 36 (a) |  | 6 |
| `bossa` | lmd | 5 (j) → 11 (j) | 15 (j) → 23 (j) | 7 (j) → 15 (j) | 18 |
| `bossa` | mckenzie | 0 → 2 (p) | 0 → 1 (p) | 0 → 2 (p) | 2 |
| `bossa` | pdmx | 0 → 5 (j) | 0 → 3 (j) | 0 → 4 (j) | 6 |
| `bossa` | rwc | 3 (j) | 3 (j) | 2 (p) | 3 |
| `bossa` | wjazzd:latin_jazz | 23 (a) |  |  | 13 |
| `samba` | gmd |  |  | 7 (j) | 2 |
| `samba` | groove2groove | 0 → 88 (j) | 0 → 132 (j) | 0 → 132 (j) | 19 |
| `samba` | lmd | 2 (p) → 0 | 1 (p) → 3 (j) |  | 2 |
| `samba` | pdmx |  | 0 → 2 (p) | 0 → 4 (j) | 5 |
| `samba` | rwc | 3 (j) | 3 (j) | 3 (j) | 3 |
| `baiao` | gmd |  |  | 3 (j) | 2 |
| `baiao` | groove2groove | 0 → 4 (j) | 0 → 4 (j) | 0 → 4 (j) | 1 |
| `afrocuban` | gmd |  |  | 7 (j) | 2 |
| `afrocuban` | groove2groove | 0 → 387 (j) | 0 → 392 (j) | 0 → 384 (j) | 70 |
| `afrocuban` | lmd | 12 (j) → 19 (j) | 11 (j) → 22 (j) | 11 (j) → 18 (j) | 22 |
| `funk` | gmd |  |  | 50 (a) | 4 |
| `funk` | groove2groove | 0 → 219 (j) | 0 → 223 (j) | 0 → 217 (j) | 42 |
| `funk` | guitarset |  | 36 (a) |  | 6 |
| `funk` | lmd | 89 (j) | 83 (j) → 80 (j) | 94 (j) → 83 (j) | 64 |
| `funk` | pdmx | 0 → 8 (j) | 0 → 7 (j) | 0 → 8 (j) | 12 |
| `funk` | rwc | 3 (j) | 3 (j) | 3 (j) | 3 |
| `funk` | wjazzd:funk_jazz | 16 (a) |  |  | 9 |
| `soul` | gmd |  |  | 28 (a) | 4 |
| `soul` | groove2groove | 0 → 163 (j) | 0 → 157 (j) | 0 → 159 (j) | 27 |
| `soul` | lmd | 328 (j) → 425 (j) | 328 (j) → 493 (j) | 309 (j) → 395 (j) | 399 |
| `soul` | pdmx |  | 0 → 2 (p) |  | 2 |
| `soul` | rwc | 2 (p) | 2 (p) | 2 (p) | 2 |
| `reggae` | dubroom | 106 (j) | 106 (j) | 106 (j) | 1 |
| `reggae` | gmd |  |  | 4 (j) | 2 |
| `reggae` | groove2groove | 0 → 272 (j) | 0 → 264 (j) | 0 → 272 (j) | 26 |
| `reggae` | lmd | 56 (j) → 93 (j) | 55 (j) → 94 (j) | 60 (j) → 96 (j) | 86 |
| `reggae` | midicaps | 0 → 4 (j) | 0 → 6 (j) | 0 → 4 (j) | 7 |
| `reggae` | rwc | 3 (j) | 3 (j) | 3 (j) | 3 |
| `rock` | gmd |  |  | 186 (a) | 9 |
| `rock` | groove2groove | 0 → 1047 (j) | 0 → 1019 (j) | 0 → 1067 (j) | 185 |
| `rock` | guitarset |  | 36 (a) |  | 6 |
| `rock` | lmd | 738 (j) → 2380 (j) | 747 (j) → 2566 (j) | 681 (j) → 2240 (j) | 2009 |
| `rock` | pdmx | 0 → 142 (j) | 0 → 178 (j) | 0 → 180 (j) | 287 |
| `rock` | rwc | 3 (j) | 3 (j) | 3 (j) | 3 |
| `rock` | xmidi | 0 → 3337 (j) | 0 → 3016 (j) | 0 → 3472 (j) | 3863 |
| `pop` | gmd |  |  | 15 (a) | 4 |
| `pop` | groove2groove | 0 → 1016 (j) | 0 → 922 (j) | 0 → 1100 (j) | 231 |
| `pop` | guitarset:singer_songwriter |  | 36 (a) |  | 6 |
| `pop` | lmd | 383 (j) → 1106 (j) | 338 (j) → 1042 (j) | 358 (j) → 1027 (j) | 963 |
| `pop` | pdmx | 0 → 106 (j) | 0 → 134 (j) | 0 → 129 (j) | 250 |
| `pop` | pop909 |  | 880 (a) |  | 880 |
| `pop` | rwc | 73 (j) | 78 (j) | 72 (j) | 79 |
| `pop` | xmidi | 0 → 3420 (j) | 0 → 2997 (j) | 0 → 3555 (j) | 3799 |
| `blues_shuffle` | gmd |  |  | 10 (a) | 5 |
| `blues_shuffle` | groove2groove | 0 → 376 (j) | 0 → 445 (j) | 0 → 435 (j) | 70 |
| `blues_shuffle` | lmd | 8 (j) → 30 (j) | 9 (j) → 36 (j) | 8 (j) → 28 (j) | 29 |
| `blues_shuffle` | pdmx |  | 0 → 3 (j) | 0 → 1 (p) | 3 |
| `blues_shuffle` | rwc | 1 (p) | 1 (p) | 1 (p) | 1 |
| `hiphop` | gmd |  |  | 0 → 30 (a) | 3 |
| `hiphop` | groove2groove | 0 → 80 (j) | 0 → 70 (j) | 0 → 80 (j) | 20 |
| `hiphop` | lmd | 0 → 202 (j) | 0 → 188 (j) | 0 → 281 (j) | 256 |
| `hiphop` | pdmx | 0 → 12 (j) | 0 → 10 (j) | 0 → 26 (j) | 40 |
| `disco` | gmd |  |  | 0 → 5 (j) | 2 |
| `disco` | groove2groove | 0 → 11 (j) | 0 → 11 (j) | 0 → 11 (j) | 3 |
| `disco` | lmd | 0 → 224 (j) | 0 → 197 (j) | 0 → 198 (j) | 177 |
| `disco` | pdmx | 0 → 7 (j) | 0 → 8 (j) | 0 → 9 (j) | 9 |
| `afrobeat` | gmd |  |  | 0 → 15 (j) | 2 |
| `afrobeat` | lmd | 0 → 4 (j) | 0 → 3 (j) | 0 → 5 (j) | 3 |
| `afrobeat` | pdmx | 0 → 1 (p) | 0 → 1 (p) | 0 → 1 (p) | 1 |
| `second_line` | gmd |  |  | 0 → 3 (j) | 2 |
| `second_line` | groove2groove | 0 → 4 (j) | 0 → 4 (j) | 0 → 4 (j) | 1 |
| `second_line` | lmd |  |  | 0 → 1 (p) | 1 |
| `second_line` | mckenzie |  | 0 → 1 (p) |  | 1 |
| `country_bluegrass` | gmd |  |  | 0 → 2 (p) | 2 |
| `country_bluegrass` | groove2groove | 0 → 1407 (j) | 0 → 1602 (j) | 0 → 1542 (j) | 253 |
| `country_bluegrass` | lmd | 0 → 1269 (j) | 0 → 1282 (j) | 0 → 1110 (j) | 937 |
| `country_bluegrass` | midicaps | 0 → 1 (p) | 0 → 1 (p) | 0 → 1 (p) | 1 |
| `country_bluegrass` | pdmx | 0 → 4 (j) | 0 → 15 (j) | 0 → 5 (j) | 19 |
| `country_bluegrass` | xmidi | 0 → 4390 (j) | 0 → 4257 (j) | 0 → 4501 (j) | 4647 |
| `gospel` | gmd |  |  | 0 → 1 (p) | 1 |
| `gospel` | groove2groove | 0 → 92 (j) | 0 → 92 (j) | 0 → 90 (j) | 23 |
| `gospel` | lmd | 0 → 170 (j) | 0 → 169 (j) | 0 → 147 (j) | 145 |
| `gospel` | pdmx | 0 → 5 (j) | 0 → 11 (j) | 0 → 4 (j) | 15 |
| `manouche` | groove2groove | 0 → 4 (j) | 0 → 4 (j) | 0 → 4 (j) | 1 |
| `trad_jazz` | groove2groove |  | 0 → 8 (j) | 0 → 4 (j) | 3 |
| `trad_jazz` | lmd | 0 → 5 (j) | 0 → 37 (j) | 0 → 3 (j) | 21 |
| `trad_jazz` | pdmx | 0 → 2 (p) | 0 → 5 (j) | 0 → 1 (p) | 7 |
| `bolero` | groove2groove | 0 → 12 (j) | 0 → 12 (j) | 0 → 10 (j) | 3 |
| `tango` | groove2groove | 0 → 24 (j) | 0 → 24 (j) | 0 → 24 (j) | 6 |
| `tango` | lmd | 0 → 1 (p) | 0 → 5 (j) | 0 → 4 (j) | 6 |
| `tango` | pdmx |  | 0 → 2 (p) |  | 2 |
| `chacarera` | gmd |  |  | 0 → 3 (j) | 1 |
| `chacarera` | pdmx |  | 0 → 1 (p) | 0 → 1 (p) | 1 |

## Règle de classement

Une règle **en données** (`src/harmonium_lab/styles/bank/rules.json`, version `L2-021-1`) ; le code (`bank/rules.py`) ne connaît aucun style par son nom. Déterministe, reproductible, sans tirage. Pour une pièce et un style :

1. **Étiquettes** : chaque groupe d'étiquettes qui porte un jeton du style donne une probabilité `q` :

| Groupe | Signal | q |
|---|---|---|
| `tt` | tagtraum (CD1, CD2, CD2C) | 0,80 si ≥ 2 fichiers sur 3 portent le jeton, 0,55 si un seul (ne passe jamais seul) |
| `aa` | AllMusic (MAGD 21 genres, MASD 25 styles) | 0,70 ; 0,80 si MAGD et MASD concordent |
| `lf` | tags sociaux Last.fm | 0,60 × min(1, valeur/60) ; 0,85 pour un tag spécifique ; tags ≥ 40 seulement |
| `ti` | mot du titre | 0,50 |
| `mx` | texte embarqué dans le MIDI | 0,40 |
| `mc` | genre prédit MidiCaps | 0,35 (jazz), 0,40 (reggae) ; précision mesurée 0,33–0,64, voir Calibration |
| `pd` | genre déclaré (PDMX) | 0,60 |
| `bn` | nom de style Band-in-a-Box | 0,90 |
| `sl` | étiquette du site source | 0,70 |
| `xg` | genre du nom de fichier XMIDI | 0,60 (exactement au seuil : tout facteur physique < 1 rejette) |

2. **Confiance d'étiquettes** = 1 − Π(1 − q) sur les groupes présents (noisy-OR : deux sources indépendantes qui concordent valent plus qu'une). Un jeton de veto (genre incompatible déclaré par tagtraum, AllMusic ou un tag) multiplie par 0,3.
3. **Facteur physique** (lu dans le fichier) : mètre hors liste du style → rejet ; feel (droit/ternaire détecté) hors liste → ×0,6 (rejet pour swing et blues shuffle, « dur ») ; tempo hors plage → ×0,8 si l'écart ≤ 15 %, ×0,5 si ≤ 35 %, rejet au-delà.
4. **Décision** : le style est retenu si `confiance × facteur ≥ 0,60` (seuil), s'il passe devant le suivant d'au moins 0,10 (marge, sinon `ambiguous`), et si, parmi les styles au-dessus du seuil, ceux qui portent une preuve **spécifique** (tag spécifique, titre, texte MIDI, nom BiaB) l'emportent sur ceux qui n'ont que du genre large. Préfiltre : une pièce n'est lue (MIDI décodé) que si ses étiquettes seules donnent ≥ 0,30 à un style.
5. **Journal** : chaque pièce analysée reçoit une ligne `corpus/<source>/classification.jsonl` (`id`, style ou rejet, confiance, groupes, second candidat, mètre, BPM, feel, et pour Lakh l'accord entre familles). Causes de rejet : `low_confidence`, `ambiguous`, `physical:{meter,feel,tempo}`, `meter_unsupported`, `signature_change`, `free_tempo`, `no_role` (aucune piste basse/comping/batterie reconnue), `too_short`, `unreadable`.

Contraintes par style (mètre, feel, tempo, groupes) : tableau généré dans [`bank/tables.md`](bank/tables.md).

### Rejets

| Source | Analysés | accepted | ambiguous | free_tempo | low_confidence | meter_unsupported | no_role | physical:feel | physical:meter | physical:tempo | signature_change | too_short | unreadable |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| groove2groove | 7789 | 6505 | 961 |  | 48 |  | 42 | 208 | 11 | 12 |  | 2 |  |
| lmd | 14496 | 8708 | 296 | 117 | 2090 | 298 | 1125 | 205 | 357 | 16 | 1216 | 43 | 25 |
| mckenzie | 306 | 129 |  | 8 | 26 |  | 90 | 49 |  |  | 3 |  | 1 |
| midicaps | 4883 | 8 |  | 74 | 3313 | 130 | 243 | 816 | 95 | 2 | 202 |  |  |
| pdmx | 4157 | 724 | 87 | 69 | 696 | 833 | 934 | 84 | 121 | 8 | 584 | 17 |  |
| xmidi | 28380 | 16629 |  |  | 369 |  | 218 | 11126 |  | 9 |  | 29 |  |

Un MIDI sans signal d'étiquette ≥ 0,30 n'est pas analysé (`no_label_signal` dans `bank/summary.json` : lmd 22 929, midicaps 142 202, pdmx 35 839). XMIDI n'a que le genre du nom de fichier ; ses 11 126 rejets `physical:feel` viennent du jazz quantifié en croches droites (le swing exige un feel ternaire détecté).

### Accord entre familles d'étiquettes (Lakh)

Sur les 8708 pièces Lakh acceptées, on rejoue le vote avec la famille « taxonomie » seule (tagtraum + AllMusic) et avec la famille « tags » seule (Last.fm + titre + texte MIDI). Quand **les deux** familles décident (2616 pièces), elles donnent le **même style dans 98.3%** des cas ; 3553 pièces ne tiennent que par la taxonomie, 2428 que par les tags, 111 ni l'une ni l'autre seule (le vote ne passe le seuil que combiné). La matrice complète est dans `bank/tables.md`. Un accord élevé ne prouve pas la justesse (les deux familles partagent le même genre « grossier » : tagtraum rock et AllMusic pop_rock), il prouve que le classement ne dépend pas d'une seule base.

## Contrôle manuel (métadonnées seules, aucune écoute)

Tirage déterministe de 6 pièces Lakh acceptées par style (SHA256 de `021-l2:id`, 112 pièces, 20 styles ayant des pièces Lakh), lecture de l'artiste, du titre MSD et des étiquettes ; verdict : `ok` (le style est évident), `plausible` (défendable, non vérifiable sans écoute), `douteux`, `faux`. Seuls les verdicts sont versionnés (`bank/audit-sample.jsonl`), pas les titres.

Résultat global : ok 64, plausible 25, douteux 17, faux 6 → **79% corrects ou plausibles**.

| Style | n | ok | plausible | douteux | faux |
|---|---|---|---|---|---|
| `swing` | 6 | 3 | 1 | 2 | 0 |
| `ballad` | 6 | 2 | 1 | 2 | 1 |
| `jazz_waltz` | 6 | 4 | 1 | 1 | 0 |
| `bossa` | 6 | 5 | 0 | 1 | 0 |
| `samba` | 3 | 2 | 1 | 0 | 0 |
| `afrocuban` | 6 | 1 | 2 | 2 | 1 |
| `funk` | 6 | 3 | 2 | 1 | 0 |
| `soul` | 6 | 3 | 2 | 1 | 0 |
| `reggae` | 6 | 5 | 1 | 0 | 0 |
| `rock` | 6 | 5 | 1 | 0 | 0 |
| `pop` | 6 | 5 | 1 | 0 | 0 |
| `blues_shuffle` | 6 | 4 | 2 | 0 | 0 |
| `hiphop` | 6 | 5 | 0 | 0 | 1 |
| `disco` | 6 | 6 | 0 | 0 | 0 |
| `afrobeat` | 6 | 2 | 0 | 4 | 0 |
| `second_line` | 1 | 0 | 1 | 0 | 0 |
| `country_bluegrass` | 6 | 6 | 0 | 0 | 0 |
| `gospel` | 6 | 3 | 0 | 3 | 0 |
| `trad_jazz` | 6 | 0 | 6 | 0 | 0 |
| `tango` | 6 | 0 | 3 | 0 | 3 |

| Confiance | n | corrects ou plausibles | douteux ou faux |
|---|---|---|---|
| < 0,70 | 15 | 14 | 1 |
| 0,70–0,79 | 22 | 12 | 10 |
| 0,80–0,89 | 41 | 30 | 11 |
| ≥ 0,90 | 34 | 33 | 1 |

Lecture : les styles « de masse » à étiquettes riches (rock, pop, reggae, disco, country, hip-hop, blues) sont classés correctement dans la quasi-totalité des cas ; les erreurs viennent de (a) un groupe unique et faible : AllMusic seul à 0,70–0,80 (`big_band` sur de la pop des années 60 classée ballade, `rnb_soul` sur un saxophone instrumental, CCM classé gospel), titre + texte MIDI seuls (`Tango` pour deux pièces d'Albéniz, « Mambo » pour une chanson de pop grecque) ; (b) des erreurs d'étiquette de la source (tagtraum `rap` sur « If You Leave Me Now ») ; (c) des styles proches pris l'un pour l'autre (merengue ou rumba flamenca vers afro-cubain, ragtime vers trad jazz, jazz trad vers swing) ; (d) le mètre : « Take Five » (5/4) accepté en 4/4. Les bandes de confiance confirment que **le score est informatif** : une pièce ≥ 0,90 est correcte 97 % du temps, la bande 0,70–0,79 (groupe AllMusic seul) seulement 55 %. Les JSON gardent par source `bank.confidence.share_ge_0_8` ; pour calibrer un profil sur les petits styles (afrobeat, tango, gospel, afro-cubain, ballade Lakh), filtrer à ≥ 0,90 est conseillé et demande de rejouer `styles.build` avec un seuil plus haut.

Les autres sources ne sont pas auditées pièce à pièce : Groove2Groove porte le nom de style de l'éditeur (le classement ne fait que le projeter sur nos styles, et le contrôle des correspondances est dans `rules.json`) ; XMIDI n'a pas de métadonnées hors genre ; PDMX et MidiCaps n'ont pas de titre versionné. Le risque propre à Groove2Groove est inverse : un style Band-in-a-Box « Country 8 Beat » est un motif, pas une interprétation.

## Calibration de l'étiquette MidiCaps

MidiCaps donne le genre **prédit** par un classifieur sur le rendu audio du MIDI. Précision mesurée contre tagtraum sur les MIDI communs (6 320 ; `bank/calibration-midicaps.json`) : country 0.00 (n = 5), jazz 0.36 (n = 74), pop 0.33 (n = 3980), reggae 0.38 (n = 21), rock 0.64 (n = 2017). C'est trop faible pour classer seul : MidiCaps ne compte que `mc` = 0,35 (0,40 reggae), ce qui exige un second signal (titre, texte MIDI) pour atteindre 0,60. Résultat : 8 pièces seulement sur 4 883 analysées (reggae 7, country 1). La source est donc inerte : elle sert de garde-fou (calibrée, documentée), pas de volume.

## Fiabilité

Règle S1 inchangée (`measure.RELIABILITY_RULE`) : `assez` / `juste` / `peu` selon l'effectif de pièces et de mesures. Plafonds ajoutés ou conservés par source : `lmd`, `groove2groove`, `pdmx`, `midicaps`, `xmidi`, `mckenzie`, `rwc`, `dubroom` ne dépassent jamais `juste` (note `reliability_note` dans chaque JSON). Les `assez` restants sont des sources humaines vérifiées (WJazzD, JTD, FiloBass, GuitarSet, POP909, GMD).

## Calcul, échantillonnage et reprise

- **Lakh matched** parcouru en entier (37 425 MIDI ayant un score d'appariement ≥ 0,70, jusqu'à 3 par morceau MSD) ; seuls les 14 496 qui ont un signal d'étiquette ≥ 0,30 sont décodés.
- **Groove2Groove, PDMX, MidiCaps** : parcourus en entier.
- **XMIDI : échantillon stratifié** (108 023 MIDI ; 28 380 analysés) : jazz 100 %, country 20 %, rock 15 %, pop 15 %, les autres genres (classique, traditionnel) ignorés ; sélection par SHA256 du nom de fichier (`rules.json` § `sampling`). Fait pour borner le calcul sur une machine partagée ; rejouer avec des fractions de 1,0 est possible, au prix de ≈ 4 h sur cette machine chargée.
- **Reprise** : les résultats de classement sont écrits par tranches de 1 000 candidats (`corpus/<source>/raw/shards/`, cache hors dépôt) ; une tranche écrite n'est jamais recalculée, une modification de `rules.json` invalide toutes les tranches. Un arrêt de la machine perd au plus une tranche. Les statistiques (`references/styles/*.json`) sont ensuite recalculées à partir des tranches en quelques minutes.
- **Principe VII** : le dépôt ne contient que des statistiques, manifestes (SHA256 par archive, ou par fichier pour McKenzie), VERSION et journaux de classification (identifiants et étiquettes, pas de note MIDI). Les bruts sont dans `~/orca/harmonium-cache/`. Les statistiques issues de Lakh, XMIDI, PDMX, MidiCaps ou McKenzie ne sont pas des données redistribuables ni des droits d'usage : un profil moteur calibré dessus doit faire son propre examen juridique.

## Limites

- **Les nouveaux gros effectifs sont majoritairement faibles** : `swing` passe de 404 à 5 016 pièces de basse, dont 3 975 de XMIDI (genre « jazz » grossier, transcriptions amateurs) ; `country_bluegrass` 7 071 dont 4 390 XMIDI ; `rock` et `pop` de même (XMIDI = la moitié ou plus de leurs pièces de basse). Pour un profil, préférer les sources à étiquette fine (Groove2Groove, Lakh ≥ 0,9, McKenzie, WJazzD, JTD, GMD).
- **Groove2Groove est synthétique** (un éditeur, 120 BPM, motifs quantifiés) : excellent pour la forme d'un motif par style, nul pour la micro-mise en place humaine. Ses 2 872 styles sont comptés séparément (`Distincts`).
- **Pas de profil moteur** pour les onze styles ajoutés : leurs JSON n'ont pas de champ `profile`, donc `make styles-distance` (L3) ne les compare pas encore au moteur.
- **Pas de sous-style** : les afro-cubains par sous-style (son, mambo, etc.) sont l'objet de L1 ; ici `afrocuban` est global.
- **Styles quasi vides** : `baiao` 4 pièces (Groove2Groove seul), `afrobeat` 5, `second_line` 4, `manouche` 4, `chacarera` 1, `trad_jazz` 7 de basse, `afro_12_8` 0 (aucune source ouverte trouvée avec étiquette fiable). Ils figurent pour rendre l'absence visible ; aucun profil ne doit s'en inspirer.
- **Doublons** : jusqu'à 3 MIDI par morceau MSD dans Lakh, éventuellement des reprises d'un même morceau chez PDMX ; la colonne `Distincts` donne les morceaux MSD uniques ; Lakh-matched et MidiCaps sont disjoints (21 300 MIDI de MidiCaps exclus car déjà dans Lakh-matched), XMIDI est disjoint de Lakh sur 20 000 MD5 vérifiés.
- **Contrôle manuel limité** à Lakh (112 pièces) : environ 20 % d'erreurs à la confiance minimale. Voir Contrôle manuel.
- **Non accessibles** : MetaMIDI (accès sur demande), GigaMIDI (jeton Hugging Face), Discover MIDI (29 Go de doublons probables). Ils agrandiraient surtout les styles de masse ; le propriétaire peut les demander.

## Reproduire

```sh
make styles-measures                 # = python -m harmonium_lab.styles.build --all  (cache vérifié, reprise par tranches)
python -m harmonium_lab.styles.bank.report            # bank/tables.md
python -m harmonium_lab.styles.bank.audit lmd 6       # tirage pour le contrôle manuel (/tmp, non versionné)
```

## Sous-groupe transversal `train_beat` (country, 021/P4)

`references/styles/country_train_beat_straight.json` : styles Band-in-a-Box dont le **nom long** dit « train beat » (`C_VINCE`, `C_VINCE2`) et que L2 a acceptés dans `country_bluegrass` : 2 styles, 8 pièces, un seul éditeur, jeu aux balais séquencé (caisse claire en croches ou doubles croches, vélocité ≈ 45, aucune grosse caisse). Groupe transversal : ces styles restent aussi dans leur groupe de genre (`classic`), dont la référence ne change pas. `NR_DIRK+` (« Train-Beat Nashville Rock ») est classé `rock` par L2 : exclu. Le groupe `boom_chick` (Chet Atkins, Judds, « Contemporary Country Brushes ») garde son fichier mais n'est plus associé au profil (`profile` et `engine_variants` retirés : ce n'est pas un train beat). Règle dans `country_build.OVERLAYS` ; motifs vus dans ≥ 1 style (`MIN_STYLES`).
