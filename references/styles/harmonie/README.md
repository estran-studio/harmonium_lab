# Harmonie par style et sous-style (021/H1)

Grilles d'accords **relatives à la tonique** : rythme harmonique, accords distincts, vamp, sections, progressions de 2 à 4 accords, qualités, dominantes secondaires, emprunts, mode, répétition. Mesures : `src/harmonium_lab/styles/harmony_stats.py` (la **même fonction** pour le corpus et le moteur) ; sources : `harmony_sources.py` ; ce fichier est écrit par `make harmony-measures` (`harmony_report.py readme`).

Moteur mesuré : commit `04e1a5f`, `TUNING_VERSION` 39, 16 graines × 48 mesures, **profil sans grille utilisateur**, sous-styles par `--force-variant sous_style=…`, `--record-truth` (`measure.chord_changes`). Aucune grille d'œuvre n'est versionnée (principe VII) : statistiques, centiles et suites génériques de ≤ 4 accords vues dans ≥ 2 pièces.

## 0. Ce qu'il faut retenir

1. **Groove2Groove et GuitarSet ne portent aucune harmonie propre au style.** Les 2 400 grilles de Groove2Groove (`charts/`) sont tirées au hasard : chaque style Band-in-a-Box en reçoit 4 (`train`) ou 60 (`val`/`test`/`itest`), une même grille est jouée dans ~5 styles ; GuitarSet joue les **mêmes trois progressions** (I-IV-I-V-IV-I ; IVm-bVII7-bIII-bVI-IIø-V7-Im ; I-V-VIm-IIIm-IV-I-IV-V) dans ses cinq styles. Leur harmonie est donc **un témoin** (`temoins.json` : 1,37 changement d'accord par mesure, 10 accords distincts sur 16 mesures pour Groove2Groove) et jamais une cible : toute valeur d'harmonie lue dans les JSON `groove2groove` de la banque (accords de la grille ABC, P3) décrit le tirage de grilles, pas le style.
2. **Pour un sous-style afro-cubain, il n'existe aucune source temporelle solide.** Il reste des MIDI d'amateurs aux accords **inférés** (bolero 8 pièces, cha-cha 10, mambo 6, son/salsa 10 ; fiabilité `juste` au mieux, biais § 4) et Chordonomicon (bolero 1 518 + 612 chansons, salsa 269 proxy du son, son cubano 39, mambo 31, cha-cha 7), des **événements d'accord sans durée** étiquetés par l'artiste. Le rythme harmonique des sous-styles afro-cubains **n'est donc pas mesuré** : une mesure par accord y est une [INFERENCE] de métier. Aucune source pour guajira, guaracha, timba, rumba, mozambique, songo (seul le témoin Groove2Groove).
3. **Le moteur (main) donne exactement la même harmonie aux cinq sous-styles** et au défaut : 0,5 changement d'accord par mesure (84 % des accords durent 2 mesures, 14 % 4), 3 accords distincts sur 16 comme sur 32 mesures, 56 % de pièces **entièrement en vamp** (≤ 2 accords sur chaque fenêtre de 8 mesures), une seule boucle de 16 mesures répétée (répétition à 16 mesures : 1,00), 86 % de septièmes, 46 % d'accords de dominante, aucune dominante secondaire, aucun emprunt. Les références (Chordonomicon : 5 à 6 accords distincts sur 16 changements, 3–4 % de vamp pour le bolero et la salsa (14–23 % pour le son cubano), 8,5–10 % de dominantes secondaires pour le bolero, 22–45 % de mineur) sont **toutes plus mobiles** ; les écarts d'harmonie moyens du moteur sont 2,3 (mambo) à 2,9 (son) en unités « distance entre deux styles de la banque » (§ 2).
4. **Ailleurs dans la banque** (références directes, médiane des sources annotées sinon inférées ; moteur / référence) : le funk change d'accord moitié moins vite (0,31 / 1,51 par mesure) et vampe trop (74 % / 37 %) avec 66 % de dominantes (18 %) ; le swing change plus vite (1,52 / 1,02) mais n'a presque aucune racine chromatique (1 % / 10 %) ; le soul et le blues_shuffle sont en septièmes à 97–100 % (38 % / 46 %) ; pop, rock, country et reggae sont en triades pures (0 % de septièmes ; 9–32 % dans le corpus, 13 % pour le reggae) ; le moteur se lit presque toujours en **majeur** (mineur mesuré : 0 % pour swing, ballad, soul, rock, country, reggae, bossa, samba ; 6–12 % pour blues_shuffle et pop) pour 16–50 % dans la banque (funk : 69 % / 50 %). Le jazz_waltz et le baiao n'ont que 7 solos (peu de morceaux distincts) et 16 événements Chordonomicon : ne pas en tirer de cible.
5. **Mesure** : l'estimateur de tonique retrouve la tonique annotée de 86 % des 880 chansons de POP909 (9 % de confusions relatif majeur / mineur) ; les accords inférés surestiment de 13 % les changements d'accord et sous-estiment de 28 % les dominantes (§ 4). Les sources à accords inférés sont des ordres de grandeur, pas des cibles exactes.
6. **Propositions** (§ 5, `propositions.json`) : 4 banques de boucles de 16 mesures (bolero 4, son 6, cha-cha 5, mambo 6 boucles), songo = banque du son. Elles sont dérivées des suites fréquentes et du mode des sources ci-dessus ; la part de montuno et les durées (un accord par mesure) sont des [INFERENCE] à trancher à l'écoute.

## 1. Lire les chiffres

- **Source séparée, jamais sommée.** Chaque colonne est une source ; la « référence » est la **médiane** de ses sources directes (à défaut ses proxys) de fiabilité assez ou juste, de type *temporel* (accords avec durée). Une valeur d'une source à accords **inférés** (MIDI d'amateurs) est biaisée (§ 4).
- **Fiabilité** (même esprit que S1) : `assez` ≥ 8 grilles **distinctes**, ≥ 3 interprètes, ≥ 300 mesures ; `juste` ≥ 3 grilles et ≥ 60 mesures ; `peu` en dessous. On compte les grilles distinctes, pas les pièces : GuitarSet a 180 pièces et 3 grilles. Plafond `juste` pour les accords inférés et les étiquettes d'artiste.
- **Rôle** : `reference` (étiquette directe), `proxy` (étiquette voisine : `latin_jazz` de WJazzD pour la bossa, `salsa` pour le son, `blues` pour le blues_shuffle, `jazz` pour le swing), `control` (la grille ne dépend pas du style).
- **Chordonomicon** donne des *événements d'accord* sans durée : ni rythme harmonique ni mesures ; « 16 accords distincts » y veut dire 16 changements consécutifs. Le moteur y est comparé par sa **vue événements** (un accord par changement).
- **Écart** = |moteur − référence| / échelle, échelle = écart type entre les styles de la valeur de référence (plancher 10 % de la valeur typique), plafonné à 4 : la règle de `engine_distance` (1,0 = aussi loin que deux styles de la banque l'un de l'autre).

### Sources

| source | accords | étiquette de style | licence | rôle |
|---|---|---|---|---|
| chordonomicon | annotés par des amateurs, sans durée | tags Spotify **de l'artiste** (pas de la chanson) ou genre principal du jeu de données : faible à moyenne | CC-BY-NC-4.0 (Hugging Face ailsntua/Chordonomicon ; accords d'amateurs, statistiques seules) | référence / proxy |
| dubroom | inférés des notes (gabarits par demi-mesure) | dossier de reggae : bonne | CC-BY-NC-SA-4.0 | référence / proxy |
| filobass | annotés | morceaux de jazz (standards) : bonne pour le swing | CC-BY-4.0 | référence / proxy |
| groove2groove | grille ABC écrite pour la tâche | nom de style Band-in-a-Box, mais **grilles tirées au hasard** (4 par style en `train`, 60 en `val`/`test`/`itest`, chaque grille jouée dans ~5 styles) : aucune information d'harmonie propre au style | CC-BY-NC-4.0 (README de l'archive ; Zenodo 3958000) | témoin |
| guitarset | annotés (jam) | style du protocole d'enregistrement, mais **les mêmes trois grilles pour les cinq styles** : aucune information d'harmonie propre au style | CC-BY-4.0 | témoin |
| lmd | inférés des notes (gabarits par demi-mesure) | règle de vote `bank/rules.json` sur tags Last.fm et titres : moyenne | CC-BY-4.0 (compilation ; droits des œuvres non garantis) | référence / proxy |
| lmd_clean | inférés des notes (gabarits par demi-mesure) | titre : moyenne | CC-BY-4.0 (compilation ; droits des œuvres non garantis) | référence / proxy |
| mckenzie | inférés des notes (gabarits par demi-mesure) | recueils de standards : moyenne | droits réservés à l'auteur (statistiques seules) | référence / proxy |
| midi_archives | inférés des notes (gabarits par demi-mesure) | titre : moyenne | inconnue (statistiques seules) | référence / proxy |
| midicaps | inférés des notes (gabarits par demi-mesure) | légendes automatiques : faible | CC-BY-SA-4.0 (compilation ; droits des œuvres Lakh non garantis) | référence / proxy |
| pdmx | inférés des notes (gabarits par demi-mesure) | genre de la partition (MuseScore) : faible | CC0 / CC-BY-4.0 selon partition (sous-ensemble sans conflit de licence) | référence / proxy |
| pop909 | annotés (au temps) | aucune étiquette de style : tout le corpus est « pop » chinoise : moyenne | MIT | référence / proxy |
| rwc | inférés des notes (gabarits par demi-mesure) | genre RWC : bonne mais 100 morceaux | CC-BY-NC-SA-4.0 (Zenodo) ; Pledge AIST recherche non redistribuable | référence / proxy |
| wjazzd | annotés (au temps) | native : `rhythmfeel` du solo (SWING, BALLAD, LATIN, FUNK) et mètre 3/4 : bonne | ODbL-1.0+DbCL-1.0 | référence / proxy |
| xmidi | inférés des notes (gabarits par demi-mesure) | genre du jeu de données (6 genres) : faible | licence non publiée (statistiques seules) | référence / proxy |

Non retenues : **forum iReal Pro** (`robots.txt` : `Disallow` pour `ClaudeBot`, `anthropic-ai`, `Claude-Web` et signal de contenu `ai-train=no` ; même règle que Full Partituras en L1 : pas de contournement), **ChoCo** (standards et corpus de pop sans étiquette de style : rien que WJazzD n'apporte déjà), **MidiCaps** (résumé d'accords sans ordre : la légende ne porte pas la grille ; la source reste ici pour ses MIDI inférés), **JTD** (aucun accord), **Wikifonia** (service fermé : aucune copie libre trouvée), **Chordonomicon** est retenu mais ses chansons sont des grilles d'amateurs (Ultimate Guitar) étiquetées par l'artiste (Spotify) : pas de durée, pas de fiabilité `assez`.

### Témoins : ce que « n'importe quel style » donne

Les grilles de Groove2Groove (`charts/`, 2 400 grilles ; chaque style Band-in-a-Box en reçoit 4 ou 60 **tirées au hasard**, une grille jouée dans ~5 styles) et les trois progressions de GuitarSet (jouées dans les cinq styles) ne portent **aucune harmonie propre au style**. Elles servent de point de comparaison de la mesure, jamais de cible.

| témoin | grilles | changements/mesure (p50) | accords distincts /16 (p50) | vamp | septièmes | dominantes secondaires | mineur |
|---|---:|---:|---:|---:|---:|---:|---:|
| g2g_charts | 2400 | 1.37 | 10.2 | 0.01 | 0.77 | 0.12 | 0.23 |
| guitarset | 3 | 0.88 | 6 | 0.33 | 0.08 | 0.05 | 0.33 |

## 2. Moteur et référence, style par style

`réf.` = médiane des sources directes temporelles (n entre parenthèses). Le tableau d'un style donne ensuite la valeur de chaque source.

### afrobeat — pas de profil moteur
Sources : `lmd` (reference, peu, 2 pièces / 2 grilles) ; `pdmx` (reference, peu, 1 pièces / 1 grilles)

### baiao — profil `gmd_latin_brazilian_baiao`
Sources : `chordo:baiao` (reference, juste, 8 pièces / 8 grilles) ; `chordo:forro` (proxy, juste, 8 pièces / 8 grilles)

En événements d'accord (sans durée ; moteur = changements d'accord) :

| mesure | moteur | `chordo:baiao` | `chordo:forro` |
|---|---:|---:|---:|
| accords distincts sur 16 mesures (médiane) | 3 | 5.87 | 4.25 |
| accords distincts sur 32 mesures (médiane) | — | 7.29 | 5 |
| part de fenêtres de 8 mesures en vamp (≤ 2 accords) | 0.93 | 0.02 | 0.19 |
| part de temps en accords de septième | 0.56 | 0.44 | 0.14 |
| part d'accords de dominante | 0.56 | 0.35 | 0.09 |
| part de dominantes secondaires | 0.31 | 0.11 | 0.01 |
| part de temps sur des racines hors gamme | 0.00 | 0.03 | 0.10 |
| part de pièces en mode mineur | 0.00 | 0.50 | 0.62 |
| répétition de l'accord à 8 mesures | 1 | 0.37 | 0.29 |
| répétition de l'accord à 16 mesures | 1 | 0.28 | 0.31 |

### ballad — profil `wjazzd_ballad`
Sources : `lmd` (reference, juste, 34 pièces / 29 grilles) ; `mckenzie` (reference, juste, 11 pièces / 11 grilles) ; `rwc` (reference, peu, 1 pièces / 1 grilles) ; `wjazzd` (reference, juste, 7 pièces / 7 grilles) ; `xmidi` (reference, juste, 79 pièces / 68 grilles)

Référence : sources direct, annotés.

| mesure | moteur | réf. (n) | écart | `lmd` | `mckenzie` | `rwc` | `wjazzd` | `xmidi` |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| changements d'accord par mesure (médiane) | 1.32 | 1.32 (1) | 0.00 | 1.52 | 1.85 | 1.71 | 1.32 | 1.71 |
| accords distincts sur 16 mesures (médiane) | 6.5 | 8.75 (1) | 1.75 | 8 | 10.75 | 13 | 8.75 | 7.67 |
| accords distincts sur 32 mesures (médiane) | 9 | 11 (1) | 1.09 | 10 | 17 | 19 | 11 | 10 |
| part de fenêtres de 8 mesures en vamp (≤ 2 accords) | 0.00 | 0.11 (1) | 0.74 | 0.08 | 0.00 | 0.00 | 0.11 | 0.08 |
| part de temps en accords de septième | 0.96 | 0.82 (1) | 0.63 | 0.45 | 0.75 | 0.69 | 0.82 | 0.56 |
| part d'accords de dominante | 0.36 | 0.45 (1) | 0.52 | 0.16 | 0.20 | 0.18 | 0.45 | 0.20 |
| part de dominantes secondaires | 0.16 | 0.12 (1) | 0.65 | 0.03 | 0.03 | 0.04 | 0.12 | 0.04 |
| part de temps sur des racines hors gamme | 0.03 | 0.16 (1) | 3.4 | 0.09 | 0.16 | 0.23 | 0.16 | 0.10 |
| part de pièces en mode mineur | 0.00 | 0.29 (1) | 1.77 | 0.47 | 0.55 | 0.00 | 0.29 | 0.34 |
| répétition de l'accord à 8 mesures | 0.66 | 0.27 (1) | 4 | 0.29 | 0.09 | 0.00 | 0.27 | 0.27 |
| répétition de l'accord à 16 mesures | 0.57 | 0.46 (1) | 1.36 | 0.28 | 0.15 | 0.17 | 0.46 | 0.29 |

Écart d'harmonie moyen : **1.45**.

### blues_shuffle — profil `gmd_blues_shuffle`
Sources : `chordo:blues` (proxy, juste, 1457 pièces / 1408 grilles) ; `chordo:chicago blues` (proxy, juste, 241 pièces / 237 grilles) ; `chordo:electric blues` (proxy, juste, 1858 pièces / 1814 grilles) ; `chordo:jazz blues` (proxy, juste, 565 pièces / 565 grilles) ; `chordo:texas blues` (proxy, juste, 205 pièces / 204 grilles) ; `lmd` (reference, juste, 26 pièces / 18 grilles) ; `rwc` (reference, peu, 1 pièces / 1 grilles) ; `wjazzd:blues` (reference, assez, 94 pièces / 84 grilles)

Référence : sources direct, annotés.

| mesure | moteur | réf. (n) | écart | `lmd` | `rwc` | `wjazzd:blues` |
|---|---:|---:|---:|---:|---:|---:|
| changements d'accord par mesure (médiane) | 0.66 | 0.83 (1) | 0.62 | 1.48 | 1.56 | 0.83 |
| accords distincts sur 16 mesures (médiane) | 4.17 | 5 (1) | 0.65 | 4.75 | 7.29 | 5 |
| accords distincts sur 32 mesures (médiane) | 4 | 5 (1) | 0.55 | 6 | 10.33 | 5 |
| part de fenêtres de 8 mesures en vamp (≤ 2 accords) | 0.25 | 0.19 (1) | 0.43 | 0.25 | 0.07 | 0.19 |
| part de temps en accords de septième | 1.00 | 0.90 (1) | 0.43 | 0.46 | 0.67 | 0.90 |
| part d'accords de dominante | 0.83 | 0.73 (1) | 0.56 | 0.18 | 0.41 | 0.73 |
| part de dominantes secondaires | 0.19 | 0.22 (1) | 0.53 | 0.03 | 0.07 | 0.22 |
| part de temps sur des racines hors gamme | 0.00 | 0.03 (1) | 0.85 | 0.03 | 0.04 | 0.03 |
| part de pièces en mode mineur | 0.19 | 0.09 (1) | 0.63 | 0.23 | 0.00 | 0.09 |
| répétition de l'accord à 8 mesures | 0.43 | 0.34 (1) | 1.05 | 0.35 | 0.15 | 0.34 |
| répétition de l'accord à 16 mesures | 0.45 | 0.37 (1) | 0.95 | 0.39 | 0.18 | 0.37 |

Écart d'harmonie moyen : **0.66**.

En événements d'accord (sans durée ; moteur = changements d'accord) :

| mesure | moteur | `chordo:blues` | `chordo:chicago blues` | `chordo:electric blues` | `chordo:jazz blues` | `chordo:texas blues` |
|---|---:|---:|---:|---:|---:|---:|
| accords distincts sur 16 mesures (médiane) | 4 | 4 | 3.75 | 4.67 | 6 | 4 |
| accords distincts sur 32 mesures (médiane) | 5.5 | 5 | 4 | 5 | 7 | 4.57 |
| part de fenêtres de 8 mesures en vamp (≤ 2 accords) | 0.00 | 0.07 | 0.05 | 0.06 | 0.05 | 0.09 |
| part de temps en accords de septième | 1.00 | 0.25 | 0.37 | 0.19 | 0.37 | 0.29 |
| part d'accords de dominante | 0.83 | 0.21 | 0.35 | 0.14 | 0.26 | 0.24 |
| part de dominantes secondaires | 0.19 | 0.04 | 0.06 | 0.03 | 0.07 | 0.04 |
| part de temps sur des racines hors gamme | 0.00 | 0.04 | 0.03 | 0.06 | 0.05 | 0.06 |
| part de pièces en mode mineur | 0.19 | 0.20 | 0.14 | 0.28 | 0.19 | 0.23 |
| répétition de l'accord à 8 mesures | 0.11 | 0.33 | 0.29 | 0.30 | 0.26 | 0.34 |
| répétition de l'accord à 16 mesures | 0.46 | 0.32 | 0.30 | 0.28 | 0.25 | 0.32 |

### bossa — profil `gmd_latin_brazilian_bossa`
Sources : `chordo:bossa nova` (reference, juste, 419 pièces / 416 grilles) ; `lmd` (reference, juste, 11 pièces / 11 grilles) ; `mckenzie` (reference, peu, 1 pièces / 1 grilles) ; `pdmx` (reference, peu, 2 pièces / 2 grilles) ; `rwc` (reference, juste, 3 pièces / 3 grilles) ; `wjazzd:latin_jazz` (proxy, assez, 23 pièces / 22 grilles)

Référence : sources direct, inférés.

| mesure | moteur | réf. (n) | écart | `lmd` | `mckenzie` | `pdmx` | `rwc` | `wjazzd:latin_jazz` |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| changements d'accord par mesure (médiane) | 1 | 1.27 (2) | 1.01 | 1.33 | 0.93 | 1.29 | 1.22 | 0.88 |
| accords distincts sur 16 mesures (médiane) | 3.5 | 7.36 (2) | 3 | 6.71 | 11.93 | 7.83 | 8 | 8 |
| accords distincts sur 32 mesures (médiane) | 3.5 | 10.5 (2) | 3.83 | 8.33 | 18.43 | 11.12 | 12.67 | 9 |
| part de fenêtres de 8 mesures en vamp (≤ 2 accords) | 0.00 | 0.05 (2) | 0.32 | 0.07 | 0.00 | 0.00 | 0.02 | 0.16 |
| part de temps en accords de septième | 1.00 | 0.59 (2) | 1.82 | 0.43 | 0.73 | 0.52 | 0.75 | 0.73 |
| part d'accords de dominante | 0.26 | 0.17 (2) | 0.49 | 0.17 | 0.29 | 0.12 | 0.18 | 0.44 |
| part de dominantes secondaires | 0.03 | 0.03 (2) | 0.05 | 0.02 | 0.03 | 0.01 | 0.05 | 0.13 |
| part de temps sur des racines hors gamme | 0.00 | 0.11 (2) | 2.94 | 0.12 | 0.07 | 0.14 | 0.11 | 0.08 |
| part de pièces en mode mineur | 0.00 | 0.30 (2) | 1.87 | 0.27 | 1 | 1 | 0.33 | 0.26 |
| répétition de l'accord à 8 mesures | 0.62 | 0.23 (2) | 4 | 0.27 | 0.02 | 0.25 | 0.20 | 0.37 |
| répétition de l'accord à 16 mesures | 1 | 0.31 (2) | 4 | 0.21 | 0.08 | 0.16 | 0.41 | 0.55 |

Écart d'harmonie moyen : **2.12**.

En événements d'accord (sans durée ; moteur = changements d'accord) :

| mesure | moteur | `chordo:bossa nova` |
|---|---:|---:|
| accords distincts sur 16 mesures (médiane) | 4 | 7 |
| accords distincts sur 32 mesures (médiane) | 4 | 8 |
| part de fenêtres de 8 mesures en vamp (≤ 2 accords) | 0.00 | 0.07 |
| part de temps en accords de septième | 1 | 0.49 |
| part d'accords de dominante | 0.26 | 0.23 |
| part de dominantes secondaires | 0.07 | 0.07 |
| part de temps sur des racines hors gamme | 0.00 | 0.09 |
| part de pièces en mode mineur | 0.00 | 0.34 |
| répétition de l'accord à 8 mesures | 0.88 | 0.25 |
| répétition de l'accord à 16 mesures | 0.88 | 0.23 |

### country_bluegrass — profil `gmd_country`
Sources : `chordo:g:country` (reference, juste, 2483 pièces / 2446 grilles) ; `lmd` (reference, juste, 978 pièces / 621 grilles) ; `midicaps` (reference, peu, 1 pièces / 1 grilles) ; `pdmx` (reference, peu, 2 pièces / 2 grilles) ; `xmidi` (reference, juste, 4030 pièces / 3809 grilles)

Référence : sources direct, inférés.

| mesure | moteur | réf. (n) | écart | `lmd` | `midicaps` | `pdmx` | `xmidi` |
|---|---:|---:|---:|---:|---:|---:|---:|
| changements d'accord par mesure (médiane) | 0.80 | 1.22 (2) | 1.52 | 1.1 | 1 | 0.93 | 1.33 |
| accords distincts sur 16 mesures (médiane) | 3.67 | 5.62 (2) | 1.52 | 5.25 | 4 | 5.36 | 6 |
| accords distincts sur 32 mesures (médiane) | 4 | 7.08 (2) | 1.69 | 6.5 | 4 | 7.25 | 7.67 |
| part de fenêtres de 8 mesures en vamp (≤ 2 accords) | 0.00 | 0.12 (2) | 0.77 | 0.12 | 0.00 | 0.16 | 0.11 |
| part de temps en accords de septième | 0.00 | 0.31 (2) | 1.39 | 0.26 | 0.28 | 0.11 | 0.36 |
| part d'accords de dominante | 0.00 | 0.11 (2) | 0.64 | 0.10 | 0.23 | 0.05 | 0.12 |
| part de dominantes secondaires | 0.00 | 0.02 (2) | 0.37 | 0.02 | 0.00 | 0.00 | 0.02 |
| part de temps sur des racines hors gamme | 0.00 | 0.05 (2) | 1.38 | 0.05 | 0.00 | 0.06 | 0.06 |
| part de pièces en mode mineur | 0.00 | 0.16 (2) | 0.97 | 0.09 | 0.00 | 0.00 | 0.23 |
| répétition de l'accord à 8 mesures | 0.39 | 0.36 (2) | 0.38 | 0.40 | 0.39 | 0.41 | 0.32 |
| répétition de l'accord à 16 mesures | 0.56 | 0.34 (2) | 2.54 | 0.37 | 1 | 0.53 | 0.30 |

Écart d'harmonie moyen : **1.2**.

En événements d'accord (sans durée ; moteur = changements d'accord) :

| mesure | moteur | `chordo:g:country` |
|---|---:|---:|
| accords distincts sur 16 mesures (médiane) | 4 | 4.14 |
| accords distincts sur 32 mesures (médiane) | 4 | 4.67 |
| part de fenêtres de 8 mesures en vamp (≤ 2 accords) | 0.00 | 0.05 |
| part de temps en accords de septième | 0.00 | 0.08 |
| part d'accords de dominante | 0.00 | 0.06 |
| part de dominantes secondaires | 0.00 | 0.01 |
| part de temps sur des racines hors gamme | 0.00 | 0.03 |
| part de pièces en mode mineur | 0.00 | 0.15 |
| répétition de l'accord à 8 mesures | 0.33 | 0.34 |
| répétition de l'accord à 16 mesures | 0.30 | 0.31 |

### disco — pas de profil moteur
Sources : `lmd` (reference, juste, 141 pièces / 89 grilles) ; `pdmx` (reference, juste, 6 pièces / 6 grilles)

### funk — profil `gmd_funk`
Sources : `chordo:funk` (reference, juste, 847 pièces / 842 grilles) ; `lmd` (reference, juste, 66 pièces / 32 grilles) ; `pdmx` (reference, juste, 6 pièces / 6 grilles) ; `rwc` (reference, juste, 3 pièces / 3 grilles) ; `wjazzd:funk_jazz` (proxy, assez, 16 pièces / 13 grilles)

Référence : sources direct, inférés.

| mesure | moteur | réf. (n) | écart | `lmd` | `pdmx` | `rwc` | `wjazzd:funk_jazz` |
|---|---:|---:|---:|---:|---:|---:|---:|
| changements d'accord par mesure (médiane) | 0.83 | 1.51 (3) | 2.5 | 1.45 | 1.51 | 1.58 | 1 |
| accords distincts sur 16 mesures (médiane) | 3 | 4.11 (3) | 0.86 | 4.11 | 6.5 | 3.12 | 2.67 |
| accords distincts sur 32 mesures (médiane) | 5 | 5.67 (3) | 0.37 | 5.67 | 9 | 4.5 | 2.5 |
| part de fenêtres de 8 mesures en vamp (≤ 2 accords) | 0.50 | 0.37 (3) | 0.87 | 0.37 | 0.21 | 0.49 | 0.68 |
| part de temps en accords de septième | 0.90 | 0.55 (3) | 1.54 | 0.39 | 0.55 | 0.76 | 0.55 |
| part d'accords de dominante | 0.51 | 0.18 (3) | 1.84 | 0.17 | 0.18 | 0.30 | 0.34 |
| part de dominantes secondaires | 0.06 | 0.02 (3) | 0.85 | 0.04 | 0.02 | 0.00 | 0.04 |
| part de temps sur des racines hors gamme | 0.03 | 0.07 (3) | 1.08 | 0.04 | 0.08 | 0.07 | 0.08 |
| part de pièces en mode mineur | 0.62 | 0.50 (3) | 0.77 | 0.35 | 0.50 | 0.67 | 0.38 |
| répétition de l'accord à 8 mesures | 0.56 | 0.44 (3) | 1.46 | 0.44 | 0.34 | 0.47 | 0.70 |
| répétition de l'accord à 16 mesures | 0.16 | 0.36 (3) | 2.36 | 0.41 | 0.26 | 0.36 | 0.82 |

Écart d'harmonie moyen : **1.32**.

En événements d'accord (sans durée ; moteur = changements d'accord) :

| mesure | moteur | `chordo:funk` |
|---|---:|---:|
| accords distincts sur 16 mesures (médiane) | 5 | 5.2 |
| accords distincts sur 32 mesures (médiane) | 5 | 6 |
| part de fenêtres de 8 mesures en vamp (≤ 2 accords) | 0.37 | 0.10 |
| part de temps en accords de septième | 0.87 | 0.31 |
| part d'accords de dominante | 0.51 | 0.09 |
| part de dominantes secondaires | 0.06 | 0.02 |
| part de temps sur des racines hors gamme | 0.04 | 0.07 |
| part de pièces en mode mineur | 0.62 | 0.35 |
| répétition de l'accord à 8 mesures | 0.53 | 0.31 |
| répétition de l'accord à 16 mesures | 0.18 | 0.27 |

### gospel — pas de profil moteur
Sources : `lmd` (reference, juste, 116 pièces / 96 grilles) ; `pdmx` (reference, juste, 3 pièces / 3 grilles)

### hiphop — pas de profil moteur
Sources : `lmd` (reference, juste, 111 pièces / 92 grilles) ; `pdmx` (reference, peu, 2 pièces / 2 grilles)

### jazz_waltz — profil `gmd_jazz_waltz`
Sources : `lmd` (reference, juste, 20 pièces / 10 grilles) ; `mckenzie` (reference, juste, 9 pièces / 9 grilles) ; `pdmx` (reference, peu, 2 pièces / 2 grilles) ; `wjazzd` (reference, juste, 7 pièces / 6 grilles)

Référence : sources direct, annotés.

| mesure | moteur | réf. (n) | écart | `lmd` | `mckenzie` | `pdmx` | `wjazzd` |
|---|---:|---:|---:|---:|---:|---:|---:|
| changements d'accord par mesure (médiane) | 1.32 | 0.26 (1) | 3.89 | 0.84 | 0.90 | 0.72 | 0.26 |
| accords distincts sur 16 mesures (médiane) | 7 | 3.17 (1) | 2.98 | 7.75 | 10.29 | 6.17 | 3.17 |
| accords distincts sur 32 mesures (médiane) | 9 | 5 (1) | 2.19 | 10.5 | 16.17 | 6.75 | 5 |
| part de fenêtres de 8 mesures en vamp (≤ 2 accords) | 0.00 | 0.68 (1) | 4 | 0.08 | 0.00 | 0.33 | 0.68 |
| part de temps en accords de septième | 0.96 | 0.58 (1) | 1.74 | 0.63 | 0.73 | 0.32 | 0.58 |
| part d'accords de dominante | 0.36 | 0.04 (1) | 1.87 | 0.17 | 0.22 | 0.10 | 0.04 |
| part de dominantes secondaires | 0.16 | 0.00 (1) | 2.76 | 0.04 | 0.03 | 0.00 | 0.00 |
| part de temps sur des racines hors gamme | 0.02 | 0.16 (1) | 3.75 | 0.09 | 0.16 | 0.05 | 0.16 |
| part de pièces en mode mineur | 0.00 | 0.71 (1) | 4 | 0.75 | 0.11 | 0.50 | 0.71 |
| répétition de l'accord à 8 mesures | 0.64 | 0.53 (1) | 1.31 | 0.32 | 0.07 | 0.27 | 0.53 |
| répétition de l'accord à 16 mesures | 0.55 | 0.59 (1) | 0.42 | 0.32 | 0.10 | 0.72 | 0.59 |

Écart d'harmonie moyen : **2.63**.

### pop — profil `gmd_pop`
Sources : `chordo:g:pop` (reference, juste, 2490 pièces / 2423 grilles) ; `lmd` (reference, juste, 722 pièces / 544 grilles) ; `pdmx` (reference, juste, 47 pièces / 47 grilles) ; `pop909` (reference, assez, 880 pièces / 879 grilles) ; `rwc` (reference, juste, 73 pièces / 73 grilles) ; `xmidi` (reference, juste, 2738 pièces / 2623 grilles)

Référence : sources direct, annotés.

| mesure | moteur | réf. (n) | écart | `lmd` | `pdmx` | `pop909` | `rwc` | `xmidi` |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| changements d'accord par mesure (médiane) | 0.96 | 1.45 (1) | 1.8 | 1.3 | 1.29 | 1.45 | 1.29 | 1.34 |
| accords distincts sur 16 mesures (médiane) | 4.33 | 6 (1) | 1.3 | 5.39 | 5 | 6 | 6.4 | 5.6 |
| accords distincts sur 32 mesures (médiane) | 4.5 | 7.5 (1) | 1.64 | 7 | 6.33 | 7.5 | 8.75 | 7.5 |
| part de fenêtres de 8 mesures en vamp (≤ 2 accords) | 0.00 | 0.04 (1) | 0.30 | 0.16 | 0.22 | 0.04 | 0.14 | 0.16 |
| part de temps en accords de septième | 0.00 | 0.09 (1) | 0.39 | 0.27 | 0.24 | 0.09 | 0.40 | 0.35 |
| part d'accords de dominante | 0.00 | 0.01 (1) | 0.08 | 0.08 | 0.07 | 0.01 | 0.11 | 0.11 |
| part de dominantes secondaires | 0.00 | 0.00 (1) | 0.08 | 0.01 | 0.01 | 0.00 | 0.02 | 0.02 |
| part de temps sur des racines hors gamme | 0.00 | 0.04 (1) | 0.97 | 0.08 | 0.09 | 0.04 | 0.09 | 0.08 |
| part de pièces en mode mineur | 0.12 | 0.38 (1) | 1.6 | 0.25 | 0.43 | 0.38 | 0.29 | 0.34 |
| répétition de l'accord à 8 mesures | 0.18 | 0.37 (1) | 2.25 | 0.38 | 0.44 | 0.37 | 0.30 | 0.35 |
| répétition de l'accord à 16 mesures | 0.54 | 0.29 (1) | 2.85 | 0.32 | 0.38 | 0.29 | 0.21 | 0.31 |

Écart d'harmonie moyen : **1.21**.

En événements d'accord (sans durée ; moteur = changements d'accord) :

| mesure | moteur | `chordo:g:pop` |
|---|---:|---:|
| accords distincts sur 16 mesures (médiane) | 4.25 | 4.67 |
| accords distincts sur 32 mesures (médiane) | 4.5 | 5 |
| part de fenêtres de 8 mesures en vamp (≤ 2 accords) | 0.00 | 0.04 |
| part de temps en accords de septième | 0.00 | 0.09 |
| part d'accords de dominante | 0.00 | 0.04 |
| part de dominantes secondaires | 0.00 | 0.01 |
| part de temps sur des racines hors gamme | 0.00 | 0.03 |
| part de pièces en mode mineur | 0.06 | 0.31 |
| répétition de l'accord à 8 mesures | 0.24 | 0.36 |
| répétition de l'accord à 16 mesures | 0.19 | 0.32 |

### reggae — profil `gmd_reggae`
Sources : `chordo:g:reggae` (reference, juste, 2470 pièces / 2223 grilles) ; `dubroom` (reference, juste, 106 pièces / 105 grilles) ; `lmd` (reference, juste, 66 pièces / 46 grilles) ; `midicaps` (reference, juste, 3 pièces / 3 grilles) ; `rwc` (reference, juste, 3 pièces / 3 grilles)

Référence : sources direct, inférés.

| mesure | moteur | réf. (n) | écart | `dubroom` | `lmd` | `midicaps` | `rwc` |
|---|---:|---:|---:|---:|---:|---:|---:|
| changements d'accord par mesure (médiane) | 0.78 | 1.02 (4) | 0.90 | 1.03 | 1.3 | 1.01 | 1.02 |
| accords distincts sur 16 mesures (médiane) | 3.67 | 4.86 (4) | 0.93 | 3.39 | 4.83 | 4.89 | 5 |
| accords distincts sur 32 mesures (médiane) | 4 | 6.25 (4) | 1.23 | 4.37 | 6 | 6.5 | 7 |
| part de fenêtres de 8 mesures en vamp (≤ 2 accords) | 0.19 | 0.28 (4) | 0.62 | 0.45 | 0.23 | 0.33 | 0.00 |
| part de temps en accords de septième | 0.00 | 0.13 (4) | 0.59 | 0.15 | 0.28 | 0.10 | 0.11 |
| part d'accords de dominante | 0.00 | 0.02 (4) | 0.13 | 0.03 | 0.07 | 0.02 | 0.01 |
| part de dominantes secondaires | 0.00 | 0.00 (4) | 0.02 | 0.00 | 0.01 | 0.00 | 0.00 |
| part de temps sur des racines hors gamme | 0.00 | 0.08 (4) | 1.95 | 0.09 | 0.07 | 0.00 | 0.08 |
| part de pièces en mode mineur | 0.00 | 0.49 (4) | 3.05 | 0.25 | 0.32 | 0.67 | 0.67 |
| répétition de l'accord à 8 mesures | 0.24 | 0.54 (4) | 3.56 | 0.53 | 0.44 | 0.57 | 0.55 |
| répétition de l'accord à 16 mesures | 0.50 | 0.44 (4) | 0.70 | 0.48 | 0.42 | 0.45 | 0.36 |

Écart d'harmonie moyen : **1.24**.

En événements d'accord (sans durée ; moteur = changements d'accord) :

| mesure | moteur | `chordo:g:reggae` |
|---|---:|---:|
| accords distincts sur 16 mesures (médiane) | 3.75 | 4 |
| accords distincts sur 32 mesures (médiane) | 4 | 4 |
| part de fenêtres de 8 mesures en vamp (≤ 2 accords) | 0.00 | 0.14 |
| part de temps en accords de septième | 0.00 | 0.06 |
| part d'accords de dominante | 0.00 | 0.02 |
| part de dominantes secondaires | 0.00 | 0.01 |
| part de temps sur des racines hors gamme | 0.00 | 0.03 |
| part de pièces en mode mineur | 0.00 | 0.37 |
| répétition de l'accord à 8 mesures | 0.27 | 0.47 |
| répétition de l'accord à 16 mesures | 0.45 | 0.44 |

### rock — profil `gmd_rock`
Sources : `chordo:g:rock` (reference, juste, 2478 pièces / 2468 grilles) ; `lmd` (reference, juste, 1787 pièces / 1206 grilles) ; `pdmx` (reference, juste, 97 pièces / 96 grilles) ; `rwc` (reference, juste, 3 pièces / 3 grilles) ; `xmidi` (reference, juste, 2669 pièces / 2536 grilles)

Référence : sources direct, inférés.

| mesure | moteur | réf. (n) | écart | `lmd` | `pdmx` | `rwc` | `xmidi` |
|---|---:|---:|---:|---:|---:|---:|---:|
| changements d'accord par mesure (médiane) | 0.88 | 1.27 (4) | 1.45 | 1.26 | 1.29 | 1.12 | 1.4 |
| accords distincts sur 16 mesures (médiane) | 5.33 | 5.08 (4) | 0.19 | 5 | 5 | 5.17 | 5.5 |
| accords distincts sur 32 mesures (médiane) | 8 | 6.92 (4) | 0.59 | 6.5 | 6 | 7.67 | 7.33 |
| part de fenêtres de 8 mesures en vamp (≤ 2 accords) | 0.00 | 0.19 (4) | 1.3 | 0.19 | 0.21 | 0.20 | 0.17 |
| part de temps en accords de septième | 0.00 | 0.32 (4) | 1.42 | 0.28 | 0.29 | 0.44 | 0.35 |
| part d'accords de dominante | 0.00 | 0.09 (4) | 0.52 | 0.08 | 0.08 | 0.10 | 0.11 |
| part de dominantes secondaires | 0.00 | 0.01 (4) | 0.25 | 0.01 | 0.01 | 0.02 | 0.02 |
| part de temps sur des racines hors gamme | 0.05 | 0.07 (4) | 0.57 | 0.07 | 0.06 | 0.12 | 0.07 |
| part de pièces en mode mineur | 0.00 | 0.32 (4) | 2.01 | 0.27 | 0.34 | 0.33 | 0.32 |
| répétition de l'accord à 8 mesures | 0.13 | 0.37 (4) | 2.78 | 0.40 | 0.43 | 0.33 | 0.33 |
| répétition de l'accord à 16 mesures | 0.27 | 0.31 (4) | 0.49 | 0.33 | 0.37 | 0.25 | 0.30 |

Écart d'harmonie moyen : **1.05**.

En événements d'accord (sans durée ; moteur = changements d'accord) :

| mesure | moteur | `chordo:g:rock` |
|---|---:|---:|
| accords distincts sur 16 mesures (médiane) | 6.5 | 4.8 |
| accords distincts sur 32 mesures (médiane) | 8 | 5.33 |
| part de fenêtres de 8 mesures en vamp (≤ 2 accords) | 0.00 | 0.06 |
| part de temps en accords de septième | 0.00 | 0.09 |
| part d'accords de dominante | 0.00 | 0.05 |
| part de dominantes secondaires | 0.00 | 0.01 |
| part de temps sur des racines hors gamme | 0.06 | 0.05 |
| part de pièces en mode mineur | 0.00 | 0.29 |
| répétition de l'accord à 8 mesures | 0.13 | 0.32 |
| répétition de l'accord à 16 mesures | 0.19 | 0.28 |

### samba — profil `gmd_latin_brazilian_samba`
Sources : `chordo:samba` (reference, juste, 209 pièces / 208 grilles) ; `rwc` (reference, juste, 3 pièces / 3 grilles)

Référence : sources direct, inférés.

| mesure | moteur | réf. (n) | écart | `rwc` |
|---|---:|---:|---:|---:|
| changements d'accord par mesure (médiane) | 0.90 | 1.34 (1) | 1.62 | 1.34 |
| accords distincts sur 16 mesures (médiane) | 7 | 6 (1) | 0.78 | 6 |
| accords distincts sur 32 mesures (médiane) | 7 | 7.33 (1) | 0.18 | 7.33 |
| part de fenêtres de 8 mesures en vamp (≤ 2 accords) | 0.00 | 0.02 (1) | 0.16 | 0.02 |
| part de temps en accords de septième | 0.87 | 0.52 (1) | 1.55 | 0.52 |
| part d'accords de dominante | 0.28 | 0.21 (1) | 0.41 | 0.21 |
| part de dominantes secondaires | 0.09 | 0.02 (1) | 1.2 | 0.02 |
| part de temps sur des racines hors gamme | 0.00 | 0.16 (1) | 4 | 0.16 |
| part de pièces en mode mineur | 0.00 | 0.33 (1) | 2.06 | 0.33 |
| répétition de l'accord à 8 mesures | 0.84 | 0.43 (1) | 4 | 0.43 |
| répétition de l'accord à 16 mesures | 1 | 0.32 (1) | 4 | 0.32 |

Écart d'harmonie moyen : **1.81**.

En événements d'accord (sans durée ; moteur = changements d'accord) :

| mesure | moteur | `chordo:samba` |
|---|---:|---:|
| accords distincts sur 16 mesures (médiane) | 7 | 6 |
| accords distincts sur 32 mesures (médiane) | 7 | 7.83 |
| part de fenêtres de 8 mesures en vamp (≤ 2 accords) | 0.00 | 0.08 |
| part de temps en accords de septième | 0.88 | 0.50 |
| part d'accords de dominante | 0.28 | 0.26 |
| part de dominantes secondaires | 0.09 | 0.08 |
| part de temps sur des racines hors gamme | 0.00 | 0.06 |
| part de pièces en mode mineur | 0.00 | 0.38 |
| répétition de l'accord à 8 mesures | 0.38 | 0.29 |
| répétition de l'accord à 16 mesures | 0.38 | 0.26 |

### soul — profil `gmd_soul`
Sources : `chordo:g:soul` (reference, juste, 2490 pièces / 2445 grilles) ; `lmd` (reference, juste, 324 pièces / 197 grilles) ; `rwc` (reference, peu, 2 pièces / 2 grilles)

Référence : sources direct, inférés.

| mesure | moteur | réf. (n) | écart | `lmd` | `rwc` |
|---|---:|---:|---:|---:|---:|
| changements d'accord par mesure (médiane) | 0.90 | 1.36 (1) | 1.69 | 1.36 | 1.14 |
| accords distincts sur 16 mesures (médiane) | 6 | 5.5 (1) | 0.39 | 5.5 | 5.43 |
| accords distincts sur 32 mesures (médiane) | 7 | 7 (1) | 0.00 | 7 | 7.33 |
| part de fenêtres de 8 mesures en vamp (≤ 2 accords) | 0.00 | 0.16 (1) | 1.1 | 0.16 | 0.21 |
| part de temps en accords de septième | 0.97 | 0.38 (1) | 2.65 | 0.38 | 0.64 |
| part d'accords de dominante | 0.33 | 0.10 (1) | 1.28 | 0.10 | 0.13 |
| part de dominantes secondaires | 0.05 | 0.02 (1) | 0.51 | 0.02 | 0.00 |
| part de temps sur des racines hors gamme | 0.00 | 0.06 (1) | 1.42 | 0.06 | 0.12 |
| part de pièces en mode mineur | 0.00 | 0.24 (1) | 1.47 | 0.24 | 1 |
| répétition de l'accord à 8 mesures | 0.06 | 0.37 (1) | 3.71 | 0.37 | 0.18 |
| répétition de l'accord à 16 mesures | 0.50 | 0.38 (1) | 1.39 | 0.38 | 0.08 |

Écart d'harmonie moyen : **1.42**.

En événements d'accord (sans durée ; moteur = changements d'accord) :

| mesure | moteur | `chordo:g:soul` |
|---|---:|---:|
| accords distincts sur 16 mesures (médiane) | 6.25 | 4.8 |
| accords distincts sur 32 mesures (médiane) | 7.5 | 5 |
| part de fenêtres de 8 mesures en vamp (≤ 2 accords) | 0.00 | 0.08 |
| part de temps en accords de septième | 0.97 | 0.25 |
| part d'accords de dominante | 0.33 | 0.07 |
| part de dominantes secondaires | 0.05 | 0.02 |
| part de temps sur des racines hors gamme | 0.00 | 0.05 |
| part de pièces en mode mineur | 0.00 | 0.38 |
| répétition de l'accord à 8 mesures | 0.14 | 0.36 |
| répétition de l'accord à 16 mesures | 0.16 | 0.32 |

### swing — profil `wjazzd_swing`
Sources : `chordo:g:jazz` (proxy, juste, 2488 pièces / 2465 grilles) ; `chordo:bebop` (proxy, juste, 89 pièces / 89 grilles) ; `chordo:cool jazz` (proxy, juste, 80 pièces / 80 grilles) ; `chordo:hard bop` (proxy, juste, 51 pièces / 51 grilles) ; `chordo:swing` (reference, juste, 491 pièces / 491 grilles) ; `chordo:vintage jazz` (proxy, juste, 103 pièces / 103 grilles) ; `filobass` (reference, assez, 48 pièces / 46 grilles) ; `lmd` (reference, juste, 35 pièces / 24 grilles) ; `mckenzie` (reference, juste, 44 pièces / 43 grilles) ; `pdmx` (reference, juste, 18 pièces / 17 grilles) ; `rwc` (reference, juste, 13 pièces / 13 grilles) ; `wjazzd` (reference, assez, 327 pièces / 298 grilles) ; `xmidi` (reference, juste, 3664 pièces / 2828 grilles)

Référence : sources direct, annotés.

| mesure | moteur | réf. (n) | écart | `filobass` | `lmd` | `mckenzie` | `pdmx` | `rwc` | `wjazzd` | `xmidi` |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| changements d'accord par mesure (médiane) | 1.52 | 1.02 (2) | 1.85 | 1.03 | 1.51 | 1.8 | 1.65 | 1.58 | 1 | 1.62 |
| accords distincts sur 16 mesures (médiane) | 6.33 | 7.17 (2) | 0.65 | 7.83 | 8.25 | 10.78 | 5.71 | 9.86 | 6.5 | 8 |
| accords distincts sur 32 mesures (médiane) | 9 | 9.25 (2) | 0.14 | 10 | 11 | 16.42 | 7.25 | 15.25 | 8.5 | 11.33 |
| part de fenêtres de 8 mesures en vamp (≤ 2 accords) | 0.03 | 0.09 (2) | 0.41 | 0.06 | 0.07 | 0.01 | 0.18 | 0.03 | 0.12 | 0.06 |
| part de temps en accords de septième | 0.84 | 0.85 (2) | 0.05 | 0.89 | 0.47 | 0.69 | 0.47 | 0.56 | 0.82 | 0.54 |
| part d'accords de dominante | 0.54 | 0.49 (2) | 0.32 | 0.48 | 0.16 | 0.22 | 0.23 | 0.22 | 0.49 | 0.20 |
| part de dominantes secondaires | 0.24 | 0.18 (2) | 1.14 | 0.18 | 0.02 | 0.03 | 0.03 | 0.04 | 0.17 | 0.04 |
| part de temps sur des racines hors gamme | 0.01 | 0.10 (2) | 2.2 | 0.10 | 0.11 | 0.17 | 0.09 | 0.14 | 0.09 | 0.11 |
| part de pièces en mode mineur | 0.00 | 0.25 (2) | 1.55 | 0.21 | 0.40 | 0.57 | 0.44 | 0.31 | 0.29 | 0.40 |
| répétition de l'accord à 8 mesures | 0.33 | 0.28 (2) | 0.55 | 0.27 | 0.16 | 0.08 | 0.30 | 0.13 | 0.30 | 0.21 |
| répétition de l'accord à 16 mesures | 0.35 | 0.46 (2) | 1.18 | 0.45 | 0.26 | 0.10 | 0.37 | 0.17 | 0.46 | 0.24 |

Écart d'harmonie moyen : **0.91**.

En événements d'accord (sans durée ; moteur = changements d'accord) :

| mesure | moteur | `chordo:g:jazz` | `chordo:bebop` | `chordo:cool jazz` | `chordo:hard bop` | `chordo:swing` | `chordo:vintage jazz` |
|---|---:|---:|---:|---:|---:|---:|---:|
| accords distincts sur 16 mesures (médiane) | 8.5 | 5 | 5.73 | 8 | 4.78 | 7 | 7 |
| accords distincts sur 32 mesures (médiane) | 11 | 6 | 6 | 10 | 5 | 9 | 8 |
| part de fenêtres de 8 mesures en vamp (≤ 2 accords) | 0.00 | 0.06 | 0.06 | 0.04 | 0.06 | 0.02 | 0.01 |
| part de temps en accords de septième | 0.81 | 0.23 | 0.36 | 0.58 | 0.33 | 0.42 | 0.38 |
| part d'accords de dominante | 0.54 | 0.14 | 0.19 | 0.28 | 0.17 | 0.28 | 0.30 |
| part de dominantes secondaires | 0.24 | 0.04 | 0.06 | 0.09 | 0.05 | 0.09 | 0.10 |
| part de temps sur des racines hors gamme | 0.01 | 0.06 | 0.08 | 0.09 | 0.05 | 0.07 | 0.05 |
| part de pièces en mode mineur | 0.00 | 0.28 | 0.24 | 0.25 | 0.25 | 0.20 | 0.11 |
| répétition de l'accord à 8 mesures | 0.36 | 0.29 | 0.26 | 0.18 | 0.38 | 0.21 | 0.19 |
| répétition de l'accord à 16 mesures | 0.44 | 0.28 | 0.26 | 0.20 | 0.33 | 0.20 | 0.17 |

### trad_jazz — pas de profil moteur
Sources : `lmd` (reference, juste, 5 pièces / 3 grilles) ; `pdmx` (reference, peu, 1 pièces / 1 grilles)

### Synthèse : écart d'harmonie du moteur par style

| style | écart moyen | sources |
|---|---:|---|
| afrocuban_son | 2.79 | référence proxy, inférés |
| jazz_waltz | 2.63 | 3 sources temporelles |
| afrocuban_bolero | 2.51 | référence direct, inférés |
| afrocuban_cha_cha | 2.41 | référence direct, inférés |
| afrocuban_mambo | 2.17 | référence direct, inférés |
| bossa | 2.12 | 3 sources temporelles |
| samba | 1.81 | 1 sources temporelles |
| ballad | 1.45 | 4 sources temporelles |
| soul | 1.42 | 1 sources temporelles |
| funk | 1.32 | 4 sources temporelles |
| reggae | 1.24 | 4 sources temporelles |
| pop | 1.21 | 5 sources temporelles |
| country_bluegrass | 1.2 | 2 sources temporelles |
| rock | 1.05 | 4 sources temporelles |
| baiao | — | aucune source temporelle |
| swing | 0.91 | 7 sources temporelles |
| blues_shuffle | 0.66 | 2 sources temporelles |

## 3. Afro-cubain : le moteur donne la même harmonie aux cinq sous-styles

| mesure | bolero | cha_cha | mambo | son | songo |
|---|---:|---:|---:|---:|---:|
| changements d'accord par mesure (médiane) | 0.50 | 0.50 | 0.50 | 0.50 | 0.50 |
| accords distincts sur 16 mesures (médiane) | 3 | 3 | 3 | 3 | 3 |
| accords distincts sur 32 mesures (médiane) | 3 | 3 | 3 | 3 | 3 |
| part de fenêtres de 8 mesures en vamp (≤ 2 accords) | 0.56 | 0.56 | 0.56 | 0.56 | 0.56 |
| part de temps en accords de septième | 0.86 | 0.86 | 0.86 | 0.86 | 0.86 |
| part d'accords de dominante | 0.46 | 0.46 | 0.46 | 0.46 | 0.46 |
| part de dominantes secondaires | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| part de temps sur des racines hors gamme | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| part de pièces en mode mineur | 0.56 | 0.56 | 0.56 | 0.56 | 0.56 |
| répétition de l'accord à 8 mesures | 0.81 | 0.81 | 0.81 | 0.81 | 0.81 |
| répétition de l'accord à 16 mesures | 1 | 1 | 1 | 1 | 1 |

### afrocuban_son

| mesure | moteur | `lmd:salsa` | `lmd_clean:salsa` | `midi_archives:salsa` |
|---|---:|---:|---:|---:|
| fiabilité | | peu (2 p.) | peu (1 p.) | juste (7 p.) |
| changements d'accord par mesure (médiane) | 0.50 | 1.14 | 1.46 | 1.42 |
| accords distincts sur 16 mesures (médiane) | 3 | 5.09 | 3.14 | 8 |
| accords distincts sur 32 mesures (médiane) | 3 | 6.33 | 4 | 11.5 |
| part de fenêtres de 8 mesures en vamp (≤ 2 accords) | 0.56 | 0.28 | 0.40 | 0.11 |
| part de temps en accords de septième | 0.86 | 0.29 | 0.55 | 0.52 |
| part d'accords de dominante | 0.46 | 0.16 | 0.08 | 0.20 |
| part de dominantes secondaires | 0.00 | 0.00 | 0.00 | 0.03 |
| part de temps sur des racines hors gamme | 0.00 | 0.03 | 0.00 | 0.12 |
| part de pièces en mode mineur | 0.56 | 1 | 1 | 0.29 |
| répétition de l'accord à 8 mesures | 0.81 | 0.39 | 0.47 | 0.32 |
| répétition de l'accord à 16 mesures | 1 | 0.29 | 0.42 | 0.20 |

Événements d'accord (sans durée) :

| mesure | moteur | `chordo:salsa` | `chordo:son cubano` | `chordo:son cubano clasico` |
|---|---:|---:|---:|---:|
| fiabilité | | juste (269 p.) | juste (32 p.) | juste (7 p.) |
| accords distincts sur 16 mesures (médiane) | 3 | 5.33 | 5 | 4 |
| accords distincts sur 32 mesures (médiane) | — | 6 | 5 | 5 |
| part de fenêtres de 8 mesures en vamp (≤ 2 accords) | 0.33 | 0.04 | 0.14 | 0.23 |
| part de temps en accords de septième | 0.87 | 0.12 | 0.27 | 0.25 |
| part d'accords de dominante | 0.46 | 0.09 | 0.26 | 0.24 |
| part de dominantes secondaires | 0.06 | 0.02 | 0.08 | 0.03 |
| part de temps sur des racines hors gamme | 0.00 | 0.03 | 0.03 | 0.00 |
| part de pièces en mode mineur | 0.56 | 0.36 | 0.38 | 0.71 |
| répétition de l'accord à 8 mesures | 0.75 | 0.31 | 0.37 | 0.33 |
| répétition de l'accord à 16 mesures | 1 | 0.30 | 0.36 | 0.39 |

Suites les plus fréquentes (degrés relatifs à la tonique ; `m` mineur, `7` dominante, `ø` demi-diminué, `°` diminué ; fréquence = part moyenne par pièce) :

| source | 2 accords | 3 accords | 4 accords |
|---|---|---|---|
| `chordo:salsa` | V-I (0.06), IV-V (0.05), IV-I (0.04), I-IV (0.04) | IV-V-I (0.03), VIm-IV-V (0.02), V-I-VIm (0.02), V-I-IV (0.01) | VIm-IV-V-I (0.01), I-VIm-IV-V (0.01), IV-V-I-VIm (0.01), V-I-VIm-IV (0.01) |
| `chordo:son cubano` | V7-I (0.09), I-V7 (0.07), V7-Im (0.06), V-Im (0.04) | I-V7-I (0.07), V7-I-V7 (0.04), I-IV-I (0.03), Im-V-Im (0.03) | V7-I-V7-I (0.04), I-V7-I-V7 (0.03), V7-Im-V7-Im (0.02), I-IV-I-IV (0.02) |
| `chordo:son cubano clasico` | V7-Im (0.14), V-Im (0.08), Im-V7 (0.07), Im-IVm (0.07) | Im-V7-Im (0.08), V7-Im-IVm (0.06), Im-IVm-V7 (0.05), IVm-V7-Im (0.05) | V7-Im-IVm-V7 (0.05), Im-IVm-V7-Im (0.05), IVm-V7-Im-IVm (0.05), IVm-Im-V7-Im (0.01) |
| `midi_archives:salsa` | Im-Vsus (0.02), IIsus-bVI (0.02), IIsus-II7 (0.01), V7-Isus (0.01) | I-Vm-IVsus (0.01), I7-Vm-I (0.01), I7-Vsus-I7 (0.01), II7-I°-Vm (0.01) | I7-Vm-I-Vm (0.01), I7-Vsus-I7-Vm (0.01), II7-I°-Vm-I7 (0.01), IIsus-II7-I°-Vm (0.01) |

### afrocuban_bolero

| mesure | moteur | `lmd` | `lmd_clean` | `midi_archives` |
|---|---:|---:|---:|---:|
| fiabilité | | juste (4 p.) | peu (1 p.) | juste (4 p.) |
| changements d'accord par mesure (médiane) | 0.50 | 1.55 | 1.2 | 0.73 |
| accords distincts sur 16 mesures (médiane) | 3 | 7.8 | 3.83 | 4.29 |
| accords distincts sur 32 mesures (médiane) | 3 | 10 | 5.33 | 6 |
| part de fenêtres de 8 mesures en vamp (≤ 2 accords) | 0.56 | 0.00 | 0.46 | 0.40 |
| part de temps en accords de septième | 0.86 | 0.21 | 0.17 | 0.16 |
| part d'accords de dominante | 0.46 | 0.10 | 0.03 | 0.10 |
| part de dominantes secondaires | 0.00 | 0.01 | 0.01 | 0.04 |
| part de temps sur des racines hors gamme | 0.00 | 0.10 | 0.01 | 0.13 |
| part de pièces en mode mineur | 0.56 | 0.50 | 0.00 | 0.25 |
| répétition de l'accord à 8 mesures | 0.81 | 0.27 | 0.22 | 0.56 |
| répétition de l'accord à 16 mesures | 1 | 0.23 | 0.33 | 0.37 |

Événements d'accord (sans durée) :

| mesure | moteur | `chordo:bolero` | `chordo:bolero mexicano` |
|---|---:|---:|---:|
| fiabilité | | juste (1518 p.) | juste (612 p.) |
| accords distincts sur 16 mesures (médiane) | 3 | 6 | 6 |
| accords distincts sur 32 mesures (médiane) | — | 7.5 | 8 |
| part de fenêtres de 8 mesures en vamp (≤ 2 accords) | 0.33 | 0.03 | 0.03 |
| part de temps en accords de septième | 0.87 | 0.30 | 0.36 |
| part d'accords de dominante | 0.46 | 0.28 | 0.34 |
| part de dominantes secondaires | 0.06 | 0.09 | 0.10 |
| part de temps sur des racines hors gamme | 0.00 | 0.04 | 0.04 |
| part de pièces en mode mineur | 0.56 | 0.29 | 0.22 |
| répétition de l'accord à 8 mesures | 0.75 | 0.26 | 0.25 |
| répétition de l'accord à 16 mesures | 1 | 0.23 | 0.23 |

Suites les plus fréquentes (degrés relatifs à la tonique ; `m` mineur, `7` dominante, `ø` demi-diminué, `°` diminué ; fréquence = part moyenne par pièce) :

| source | 2 accords | 3 accords | 4 accords |
|---|---|---|---|
| `chordo:bolero` | V7-I (0.10), I-V7 (0.05), V7-Im (0.05), IIm-V7 (0.04) | I-V7-I (0.04), V7-I-V7 (0.03), IIm-V7-I (0.03), Im-V7-Im (0.02) | V7-I-V7-I (0.03), I-V7-I-V7 (0.02), V7-I-I7-IV (0.01), V7-Im-V7-Im (0.01) |
| `chordo:bolero mexicano` | V7-I (0.14), I-V7 (0.07), IIm-V7 (0.06), V7-Im (0.05) | I-V7-I (0.06), V7-I-V7 (0.05), IIm-V7-I (0.04), I-I7-IV (0.02) | V7-I-V7-I (0.04), I-V7-I-V7 (0.03), V7-I-I7-IV (0.02), V7-IIm-V7-I (0.01) |

### afrocuban_cha_cha

| mesure | moteur | `midi_archives` |
|---|---:|---:|
| fiabilité | | juste (10 p.) |
| changements d'accord par mesure (médiane) | 0.50 | 1.37 |
| accords distincts sur 16 mesures (médiane) | 3 | 5.92 |
| accords distincts sur 32 mesures (médiane) | 3 | 8.67 |
| part de fenêtres de 8 mesures en vamp (≤ 2 accords) | 0.56 | 0.19 |
| part de temps en accords de septième | 0.86 | 0.39 |
| part d'accords de dominante | 0.46 | 0.17 |
| part de dominantes secondaires | 0.00 | 0.03 |
| part de temps sur des racines hors gamme | 0.00 | 0.09 |
| part de pièces en mode mineur | 0.56 | 0.40 |
| répétition de l'accord à 8 mesures | 0.81 | 0.28 |
| répétition de l'accord à 16 mesures | 1 | 0.35 |

Événements d'accord (sans durée) :

| mesure | moteur | `chordo:cha-cha-cha` |
|---|---:|---:|
| fiabilité | | juste (7 p.) |
| accords distincts sur 16 mesures (médiane) | 3 | 5.62 |
| accords distincts sur 32 mesures (médiane) | — | 7.12 |
| part de fenêtres de 8 mesures en vamp (≤ 2 accords) | 0.33 | 0.15 |
| part de temps en accords de septième | 0.87 | 0.28 |
| part d'accords de dominante | 0.46 | 0.24 |
| part de dominantes secondaires | 0.06 | 0.07 |
| part de temps sur des racines hors gamme | 0.00 | 0.01 |
| part de pièces en mode mineur | 0.56 | 0.43 |
| répétition de l'accord à 8 mesures | 0.75 | 0.31 |
| répétition de l'accord à 16 mesures | 1 | 0.22 |

Suites les plus fréquentes (degrés relatifs à la tonique ; `m` mineur, `7` dominante, `ø` demi-diminué, `°` diminué ; fréquence = part moyenne par pièce) :

| source | 2 accords | 3 accords | 4 accords |
|---|---|---|---|
| `chordo:cha-cha-cha` | V7-Im (0.08), V-Im (0.06), Im-IVm (0.05), IVm-V7 (0.04) | IVm-V7-Im (0.04), Im-V7-Im (0.03), Im-I7-IVm (0.02), V7-Im-I7 (0.02) | Im-V7-Im-I7 (0.02), V7-Im-I7-IVm (0.02), I7-IVm-V7-Im (0.02), Im-I7-IVm-V7 (0.02) |
| `midi_archives` | Im-IV7 (0.03), I-II (0.02), II-I (0.02), V7-V (0.02) | IV7-Im-IV7 (0.02), Im-IV7-Im (0.01), V-V7-V (0.01), V7-V-V7 (0.01) | Im-IV7-Im-IV7 (0.01), IIm-bVII°-Im-IV7 (0.01), IV7-Im-IV7-bVII (0.01), bVII-bIII-IV-Isus (0.01) |

### afrocuban_mambo

| mesure | moteur | `midi_archives` |
|---|---:|---:|
| fiabilité | | juste (6 p.) |
| changements d'accord par mesure (médiane) | 0.50 | 1.24 |
| accords distincts sur 16 mesures (médiane) | 3 | 4.9 |
| accords distincts sur 32 mesures (médiane) | 3 | 6.5 |
| part de fenêtres de 8 mesures en vamp (≤ 2 accords) | 0.56 | 0.34 |
| part de temps en accords de septième | 0.86 | 0.59 |
| part d'accords de dominante | 0.46 | 0.17 |
| part de dominantes secondaires | 0.00 | 0.05 |
| part de temps sur des racines hors gamme | 0.00 | 0.12 |
| part de pièces en mode mineur | 0.56 | 0.33 |
| répétition de l'accord à 8 mesures | 0.81 | 0.46 |
| répétition de l'accord à 16 mesures | 1 | 0.47 |

Événements d'accord (sans durée) :

| mesure | moteur | `chordo:mambo` |
|---|---:|---:|
| fiabilité | | juste (31 p.) |
| accords distincts sur 16 mesures (médiane) | 3 | 5.33 |
| accords distincts sur 32 mesures (médiane) | — | 7 |
| part de fenêtres de 8 mesures en vamp (≤ 2 accords) | 0.33 | 0.10 |
| part de temps en accords de septième | 0.87 | 0.21 |
| part d'accords de dominante | 0.46 | 0.19 |
| part de dominantes secondaires | 0.06 | 0.06 |
| part de temps sur des racines hors gamme | 0.00 | 0.04 |
| part de pièces en mode mineur | 0.56 | 0.45 |
| répétition de l'accord à 8 mesures | 0.75 | 0.34 |
| répétition de l'accord à 16 mesures | 1 | 0.30 |

Suites les plus fréquentes (degrés relatifs à la tonique ; `m` mineur, `7` dominante, `ø` demi-diminué, `°` diminué ; fréquence = part moyenne par pièce) :

| source | 2 accords | 3 accords | 4 accords |
|---|---|---|---|
| `chordo:mambo` | V7-I (0.05), V7-Im (0.04), V-Im (0.04), Im-bVII (0.04) | I-V7-I (0.02), V-Im-bVII (0.02), Im-V7-Im (0.02), Im-V-Im (0.02) | Im-bVII-Im-bVII (0.01), V7-I-V7-I (0.01), I-V7-I-V7 (0.01), bVII-bVI-V-Im (0.01) |
| `midi_archives` | I-IIm (0.07), IIm-I (0.06), IVm-bVII7 (0.04), bVI-Isus (0.03) | Isus-bVI-Isus (0.01), bVI-Isus-bVI (0.01) | Isus-bVI-Isus-bVI (0.00) |

### afrocuban_songo

Aucune source directe : seules des grilles témoins (indépendantes du style).

### afrocuban_guajira

| mesure | moteur | `midi_archives` |
|---|---:|---:|
| fiabilité | | peu (1 p.) |
| changements d'accord par mesure (médiane) | — | 1.08 |
| accords distincts sur 16 mesures (médiane) | — | 4.5 |
| accords distincts sur 32 mesures (médiane) | — | 5.5 |
| part de fenêtres de 8 mesures en vamp (≤ 2 accords) | — | 0.11 |
| part de temps en accords de septième | — | 0.48 |
| part d'accords de dominante | — | 0.40 |
| part de dominantes secondaires | — | 0.27 |
| part de temps sur des racines hors gamme | — | 0.14 |
| part de pièces en mode mineur | — | 0.00 |
| répétition de l'accord à 8 mesures | — | 0.74 |
| répétition de l'accord à 16 mesures | — | 0.71 |

Suites les plus fréquentes (degrés relatifs à la tonique ; `m` mineur, `7` dominante, `ø` demi-diminué, `°` diminué ; fréquence = part moyenne par pièce) :

| source | 2 accords | 3 accords | 4 accords |
|---|---|---|---|

### afrocuban_guaracha

Événements d'accord (sans durée) :

| mesure | moteur | `chordo:guaracha` |
|---|---:|---:|
| fiabilité | | peu (1 p.) |
| accords distincts sur 16 mesures (médiane) | — | 4 |
| accords distincts sur 32 mesures (médiane) | — | — |
| part de fenêtres de 8 mesures en vamp (≤ 2 accords) | — | 0.00 |
| part de temps en accords de septième | — | 0.00 |
| part d'accords de dominante | — | 0.00 |
| part de dominantes secondaires | — | 0.00 |
| part de temps sur des racines hors gamme | — | 0.00 |
| part de pièces en mode mineur | — | 0.00 |
| répétition de l'accord à 8 mesures | — | 0.38 |
| répétition de l'accord à 16 mesures | — | 0.25 |

Suites les plus fréquentes (degrés relatifs à la tonique ; `m` mineur, `7` dominante, `ø` demi-diminué, `°` diminué ; fréquence = part moyenne par pièce) :

| source | 2 accords | 3 accords | 4 accords |
|---|---|---|---|

### afrocuban_timba

Événements d'accord (sans durée) :

| mesure | moteur | `chordo:timba` |
|---|---:|---:|
| fiabilité | | juste (3 p.) |
| accords distincts sur 16 mesures (médiane) | — | 5.33 |
| accords distincts sur 32 mesures (médiane) | — | 6 |
| part de fenêtres de 8 mesures en vamp (≤ 2 accords) | — | 0.00 |
| part de temps en accords de septième | — | 0.01 |
| part d'accords de dominante | — | 0.00 |
| part de dominantes secondaires | — | 0.00 |
| part de temps sur des racines hors gamme | — | 0.05 |
| part de pièces en mode mineur | — | 0.33 |
| répétition de l'accord à 8 mesures | — | 0.19 |
| répétition de l'accord à 16 mesures | — | 0.19 |

Suites les plus fréquentes (degrés relatifs à la tonique ; `m` mineur, `7` dominante, `ø` demi-diminué, `°` diminué ; fréquence = part moyenne par pièce) :

| source | 2 accords | 3 accords | 4 accords |
|---|---|---|---|

## 4. Ce que l'inférence des accords change (biais de mesure)

Sur 80 pièces de Groove2Groove, la grille ABC est la vérité ; les mêmes pièces mesurées avec les accords **inférés** de leurs notes (la chaîne des MIDI d'amateurs) donnent :

| mesure | grille exacte | accords inférés |
|---|---:|---:|
| changes_per_bar | 1.39 | 1.57 |
| distinct_per_16 | 10.4 | 10.87 |
| dominant_share | 0.40 | 0.28 |
| tonic_time_share | 0.23 | 0.16 |
| seventh_share | 0.79 | 0.72 |

Les sources à accords inférés surestiment les changements d'accord et sous-estiment les dominantes et la tonique : leurs valeurs sont des ordres de grandeur, jamais une cible exacte. Les JSON de la banque ne sont pas corrigés du biais (aucune correction n'est inventée) ; il est publié ici et dans `biais-inference.json`.

## 5. Propositions de banques de boucles (sous-styles afro-cubains)

Source de vérité : `propositions.json` (écrit par `src/harmonium_lab/styles/harmony_proposals.py`, qui refuse une boucle ≠ 16 mesures ou des poids ≠ 1). Chaque boucle fait exactement 16 mesures de 4 temps ; une boucle est tirée à chaque chorus selon son poids. Degrés relatifs à la tonique du mode ; `·` sépare les mesures, `×n` = n mesures sur l'accord, `IIm7+V7` = les deux moitiés d'une mesure. `cuerpo+montuno` = 8 mesures de cuerpo puis 8 de montuno. **Ces banques sont des propositions dérivées des statistiques, pas des mesures** : ce qui vient du métier faute de source est marqué `[INFERENCE]`, et les poids de structure restent à trancher à l'écoute.

### bolero

- Chordonomicon `bolero` (1 518 chansons) et `bolero mexicano` (612) : V7→I dans 53–69 % des chansons, IIm-V7-I 29–44 %, I-I7-IV (V7/IV) 23–31 %, I-V7-I-V7 16–25 %, mineur 22–29 %, dominantes secondaires 8,5–10 % des accords, dominantes 28–34 %, iv mineur 3 %, 6 accords distincts sur 16 changements, quasi aucun vamp (3 %)
- MIDI d'amateurs (4 pièces `lmd`, 4 `midi_archives`) : accords inférés, biaisés : ordre de grandeur seulement
- [INFERENCE] un accord par mesure (boléro lent, 68–100) avec ii-V en demi-mesures aux cadences ; aucune source temporelle ne le prouve

Poids par mode : majeur 0.75, mineur 0.25 ; par structure : cuerpo 1.00, cuerpo+montuno 0.00, montuno 0.00.

| boucle | mode | structure | poids | 16 mesures |
|---|---|---|---:|---|
| `bolero_maj_iiV` | major | cuerpo | 0.35 | I · VIm · IIm7 · V7 · I · I7 · IV · IVm · I · VIm · IIm7 · V7 · I · IIm7+V7 · I · V7 |
| `bolero_maj_shuttle` | major | cuerpo | 0.25 | I · V7 · I · V7 · I · I7 · IV · IVm · I · V7 · I · VI7 · IIm7 · V7 · I · V7 |
| `bolero_maj_II7` | major | cuerpo | 0.15 | I · I · II7 · V7 · I · VIm · II7 · V7 · I · I7 · IV · IVm · I · V7 · I · V7 |
| `bolero_min` | minor | cuerpo | 0.25 | Im · Im · V7 · Im · IVm · IVm · Im · V7 · Im · IVm · Im · V7 · Im · bVI · IIm7b5 · V7 |

Banque proposée mesurée comme le corpus (48 mesures = la boucle trois fois, répétée selon le poids) contre la référence :

| mesure | banque proposée | réf. temporelle (médiane) | réf. événements (médiane) | moteur actuel |
|---|---:|---:|---:|---:|
| changements d'accord par mesure (médiane) | 1 | 1.14 | — | 0.50 |
| accords distincts sur 16 mesures (médiane) | 7 | 6.04 | 6 | 3 |
| accords distincts sur 32 mesures (médiane) | 7 | 8 | 7.75 | 3 |
| part de fenêtres de 8 mesures en vamp (≤ 2 accords) | 0.00 | 0.20 | 0.03 | 0.56 |
| part de temps en accords de septième | 0.41 | 0.18 | 0.33 | 0.86 |
| part d'accords de dominante | 0.35 | 0.10 | 0.31 | 0.46 |
| part de dominantes secondaires | 0.08 | 0.03 | 0.09 | 0.00 |
| part de temps sur des racines hors gamme | 0.00 | 0.11 | 0.04 | 0.00 |
| part de pièces en mode mineur | 0.25 | 0.38 | 0.25 | 0.56 |
| répétition de l'accord à 8 mesures | 0.43 | 0.42 | 0.26 | 0.81 |
| répétition de l'accord à 16 mesures | 1 | 0.30 | 0.23 | 1 |

### son

- Chordonomicon `son cubano` (32) et `son cubano clasico` (7) : V7-I 44 %, I-V7 38 %, I-V7-I 38 %, V7-I-V7-I 31 %, V7-Im 31 %, Im-IVm 57 % (clásico), mineur 37 % (clásico 71 %), dominantes 24–26 %, vamp 14–23 % des fenêtres de 8 événements ; `salsa` (269, proxy) : IV-V-I 33 %, I-IV-V 17 %, mineur 36 %
- MIDI `salsa` des archives (7, accords inférés) : 4 pièces sur 7 finissent sur un vamp (corps puis vamp), 8 accords distincts sur 16 mesures (inférence bruitée)
- [INFERENCE] montuno = alternance I–V7 ou I–IV–V7–IV à une mesure par accord (métier ; la banque ne l'écrit pas en grille) ; part de montuno fixée au-dessus du mesuré (~0,3 de fenêtres en vamp contre 0,14–0,23) parce qu'une grille d'amateur abrège le montuno ; à trancher à l'écoute

Poids par mode : majeur 0.60, mineur 0.40 ; par structure : cuerpo 0.52, cuerpo+montuno 0.34, montuno 0.14.

| boucle | mode | structure | poids | 16 mesures |
|---|---|---|---:|---|
| `son_maj_cuerpo` | major | cuerpo | 0.32 | I · V7 · I · V7 · I · I7 · IV · V7 · I · VIm · IIm7 · V7 · I · IV · V7 · I |
| `son_maj_cuerpo_montuno` | major | cuerpo+montuno | 0.20 | I · V7 · I · V7 · I · I7 · IV · V7 · I · IV · V7 · IV · I · IV · V7 · IV |
| `son_maj_montuno` | major | montuno | 0.08 | I · IV · V7 · IV · I · IV · V7 · IV · I · IV · V7 · IV · I · IV · V7 · IV |
| `son_min_cuerpo` | minor | cuerpo | 0.20 | Im · V7 · Im · V7 · Im · IVm · V7 · Im · Im · bVI · IIm7b5 · V7 · Im · IVm · V7 · Im |
| `son_min_cuerpo_montuno` | minor | cuerpo+montuno | 0.14 | Im · IVm · V7 · Im · Im · bVI · V7 · V7 · Im · IVm · V7 · Im · Im · IVm · V7 · Im |
| `son_min_montuno` | minor | montuno | 0.06 | Im · V7 · Im · V7 · Im · V7 · Im · V7 · Im · V7 · Im · V7 · Im · V7 · Im · V7 |

Banque proposée mesurée comme le corpus (48 mesures = la boucle trois fois, répétée selon le poids) contre la référence :

| mesure | banque proposée | réf. temporelle (médiane) | réf. événements (médiane) | moteur actuel |
|---|---:|---:|---:|---:|
| changements d'accord par mesure (médiane) | 0.96 | 1.42 | — | 0.50 |
| accords distincts sur 16 mesures (médiane) | 5 | 8 | 5 | 3 |
| accords distincts sur 32 mesures (médiane) | 5 | 11.5 | 5 | 3 |
| part de fenêtres de 8 mesures en vamp (≤ 2 accords) | 0.06 | 0.11 | 0.14 | 0.56 |
| part de temps en accords de septième | 0.37 | 0.52 | 0.25 | 0.86 |
| part d'accords de dominante | 0.37 | 0.20 | 0.24 | 0.46 |
| part de dominantes secondaires | 0.06 | 0.03 | 0.03 | 0.00 |
| part de temps sur des racines hors gamme | 0.00 | 0.12 | 0.03 | 0.00 |
| part de pièces en mode mineur | 0.34 | 0.29 | 0.38 | 0.56 |
| répétition de l'accord à 8 mesures | 0.56 | 0.32 | 0.33 | 0.81 |
| répétition de l'accord à 16 mesures | 1 | 0.20 | 0.36 | 1 |

### cha_cha

- Chordonomicon `cha-cha-cha` (7 chansons : `peu`) : Im-V7-Im 43 %, IVm-V7-Im 43 %, Im-I7-IVm 43 %, mineur 43 % ; MIDI `midi_archives` (10 pièces, inférés) : Im-IV7-Im-IV7 30 % (vamp dorien), mineur 40 %, 19 % de fenêtres en vamp, forme de 32 mesures dans 20 % des pièces
- [INFERENCE] la banque majeure n'a aucune source propre (la mesure ne dit rien du cha-cha majeur) : boléro léger, gardée à 60 % de poids ; à écouter

Poids par mode : majeur 0.60, mineur 0.40 ; par structure : cuerpo 0.57, cuerpo+montuno 0.35, montuno 0.08.

| boucle | mode | structure | poids | 16 mesures |
|---|---|---|---:|---|
| `cha_min_cuerpo` | minor | cuerpo | 0.22 | Im · Im · IVm · V7 · Im · Im · I7 · IVm · Im · V7 · Im · Im · IVm · V7 · Im · V7 |
| `cha_min_montuno_dorien` | minor | montuno | 0.08 | Im · IV7 · Im · IV7 · Im · IV7 · Im · IV7 · Im · IV7 · Im · IV7 · Im · IV7 · Im · IV7 |
| `cha_min_cuerpo_montuno` | minor | cuerpo+montuno | 0.10 | Im · IVm · V7 · Im · Im · I7 · IVm · V7 · Im · IV7 · Im · IV7 · Im · IV7 · Im · IV7 |
| `cha_maj_cuerpo` | major | cuerpo | 0.35 | I · I · IV · V7 · I · VIm · IIm7 · V7 · I · I7 · IV · IVm · I · V7 · I · V7 |
| `cha_maj_cuerpo_montuno` | major | cuerpo+montuno | 0.25 | I · VIm · IIm7 · V7 · I · I7 · IV · V7 · I · IV · V7 · IV · I · IV · V7 · IV |

Banque proposée mesurée comme le corpus (48 mesures = la boucle trois fois, répétée selon le poids) contre la référence :

| mesure | banque proposée | réf. temporelle (médiane) | réf. événements (médiane) | moteur actuel |
|---|---:|---:|---:|---:|
| changements d'accord par mesure (médiane) | 0.94 | 1.37 | — | 0.50 |
| accords distincts sur 16 mesures (médiane) | 6 | 5.92 | 5.62 | 3 |
| accords distincts sur 32 mesures (médiane) | 6 | 8.67 | 7.12 | 3 |
| part de fenêtres de 8 mesures en vamp (≤ 2 accords) | 0.13 | 0.19 | 0.15 | 0.56 |
| part de temps en accords de septième | 0.38 | 0.39 | 0.28 | 0.86 |
| part d'accords de dominante | 0.37 | 0.17 | 0.24 | 0.46 |
| part de dominantes secondaires | 0.06 | 0.03 | 0.07 | 0.00 |
| part de temps sur des racines hors gamme | 0.00 | 0.09 | 0.01 | 0.00 |
| part de pièces en mode mineur | 0.40 | 0.40 | 0.43 | 0.56 |
| répétition de l'accord à 8 mesures | 0.37 | 0.28 | 0.31 | 0.81 |
| répétition de l'accord à 16 mesures | 1 | 0.35 | 0.22 | 1 |

### mambo

- Chordonomicon `mambo` (31 chansons) : mineur 45 %, V-Im 23 %, Im-bVII 29 %, V7-I 32 %, Im-IVm 32 %, Im-bVII-Im et bVII-bVI-V-Im (cadence andalouse) 6–10 %, vamp 10 % des fenêtres de 8 événements
- MIDI `midi_archives` (6 pièces, accords inférés) : 83 % de pièces qui alternent corps et vamp, 34 % de fenêtres en vamp, mineur 33 %, IVm-bVII7 et bVI-Isus fréquents
- [INFERENCE] vamps à deux accords (Im–bVII, I–IV) : le mambo d'orchestre répète un riff sur deux accords entre les chorus de cuivres

Poids par mode : majeur 0.55, mineur 0.45 ; par structure : cuerpo 0.45, cuerpo+montuno 0.30, montuno 0.25.

| boucle | mode | structure | poids | 16 mesures |
|---|---|---|---:|---|
| `mambo_min_cuerpo` | minor | cuerpo | 0.20 | Im×2 · bVII · bVI · V7×2 · Im×2 · IVm · V7 · Im · bVII · bVI · V7 · Im · V7 |
| `mambo_min_montuno` | minor | montuno | 0.15 | Im · bVII · Im · bVII · Im · bVII · Im · bVII · Im · bVII · Im · bVII · Im · bVII · Im · bVII |
| `mambo_min_cuerpo_montuno` | minor | cuerpo+montuno | 0.10 | Im · IVm · V7 · Im · Im · bVII · bVI · V7 · Im · bVII · Im · bVII · Im · bVII · Im · bVII |
| `mambo_maj_cuerpo` | major | cuerpo | 0.25 | I · V7 · I · V7 · I · IV · I · V7 · I · I7 · IV · IVm · I · IIm7 · V7 · I |
| `mambo_maj_montuno` | major | montuno | 0.10 | I · IV · I · IV · I · IV · I · IV · I · IV · I · IV · I · IV · I · IV |
| `mambo_maj_cuerpo_montuno` | major | cuerpo+montuno | 0.20 | I · V7 · I · V7 · I · I7 · IV · V7 · I · IV · V7 · IV · I · IV · V7 · IV |

Banque proposée mesurée comme le corpus (48 mesures = la boucle trois fois, répétée selon le poids) contre la référence :

| mesure | banque proposée | réf. temporelle (médiane) | réf. événements (médiane) | moteur actuel |
|---|---:|---:|---:|---:|
| changements d'accord par mesure (médiane) | 0.96 | 1.24 | — | 0.50 |
| accords distincts sur 16 mesures (médiane) | 5 | 4.9 | 5.33 | 3 |
| accords distincts sur 32 mesures (médiane) | 5 | 6.5 | 7 | 3 |
| part de fenêtres de 8 mesures en vamp (≤ 2 accords) | 0.30 | 0.34 | 0.10 | 0.56 |
| part de temps en accords de septième | 0.24 | 0.59 | 0.21 | 0.86 |
| part d'accords de dominante | 0.23 | 0.17 | 0.19 | 0.46 |
| part de dominantes secondaires | 0.03 | 0.05 | 0.06 | 0.00 |
| part de temps sur des racines hors gamme | 0.00 | 0.12 | 0.04 | 0.00 |
| part de pièces en mode mineur | 0.30 | 0.33 | 0.45 | 0.56 |
| répétition de l'accord à 8 mesures | 0.45 | 0.46 | 0.34 | 0.81 |
| répétition de l'accord à 16 mesures | 1 | 0.47 | 0.30 | 1 |

### songo

- Aucune source d'harmonie propre au songo (Groove2Groove seul : grilles indépendantes du style) : banque du son, [INFERENCE]

Banque : celle du `son`.

Limites : la mesure « vamp » (≤ 2 accords sur 8 mesures) ne voit pas un montuno à trois accords (I–IV–V7–IV) : la part de montuno se lit dans les poids de structure. Le mode de la banque proposée est lu par le même estimateur de tonique que le corpus (il lit parfois mineur un montuno Im–bVII, d'où 0,30–0,34 mesuré pour 0,40–0,45 écrit).

## 6. Funk et blues : forme et vamps (021/G1)

### Blues : la référence devient WJazzD « Blues » (annoté)

`wjazzd:blues` : solos dont la composition porte le gabarit natif « Blues » (`composition_info.template`), en 4/4 ; accords **annotés au temps**. C'est un blues de jazz (bebop, hard bop, trad), pas un shuffle de Chicago : la forme et les accords y sont mesurés, pas le jeu. Il passe devant LMD (accords **inférés**, 26 pièces) par la règle du palier (accord annoté avant inféré, § 1) ; LMD reste dans le fichier. Constat de mesure : LMD donne 46 % de temps en septièmes, 18 % de dominantes et 3 % de dominantes secondaires, **WJazzD 90 %, 73 % et 22 %** : un blues est en accords de septième de dominante (Open Music Theory : « in a standard 12-bar blues, all chords are dominant seventh chords »), les MIDI d'amateurs les lisent en triades. Les écarts à LMD sur ces trois mesures étaient un défaut de la **mesure**, pas du profil.

| mesure | WJazzD blues | moteur |
|---|---:|---:|
| changements d'accord par mesure (médiane) | 0.83 | 0.66 |
| accords distincts sur 16 mesures (médiane) | 5 | 4.17 |
| accords distincts sur 32 mesures (médiane) | 5 | 4 |
| part de fenêtres de 8 mesures en vamp (≤ 2 accords) | 0.19 | 0.25 |
| part de temps en accords de septième | 0.90 | 1.00 |
| part d'accords de dominante | 0.73 | 0.83 |
| part de dominantes secondaires | 0.22 | 0.19 |
| part de temps sur des racines hors gamme | 0.03 | 0.00 |
| part de pièces en mode mineur | 0.09 | 0.19 |
| répétition de l'accord à 8 mesures | 0.34 | 0.43 |
| répétition de l'accord à 16 mesures | 0.37 | 0.45 |

Formes de douze mesures (51 compositions, 389 choruses ; unité = la composition ; fiabilité `assez`) : part des compositions pour chaque trait.

| trait | part |
|---|---:|
| l'accord de la mesure 1 est mineur | 0.08 |
| mesure 2 sur le IV (changement rapide) | 0.73 |
| la mesure 4 quitte la tonique ou change d'accord à mi-mesure (ii-V du IV, V7 du IV) | 0.11 |
| la mesure 8 quitte la tonique ou change d'accord à mi-mesure (III-VI7, VI7, ii-V) | 0.65 |
| un VI7 (dominante du ii) à la mesure 8 | 0.45 |
| mesure 9 sur le IIm (ii-V jazz) | 0.56 |
| mesure 9 sur le V puis mesure 10 sur le IV (forme de base) | 0.10 |
| un V ou un II sur la mesure 12 (retournement) | 0.71 |
| mesure 12 en deux accords dont un V ou un II (ii-V de retournement) | 0.32 |

Accord le plus joué à chaque mesure (part des compositions ; `a / b` = deux moitiés de mesure) :

| mesure | accords |
|---|---|
| 1 | I7 (0.78), Im (0.08), I (0.07), V7 (0.03) |
| 2 | IV7 (0.66), I7 (0.13), Im (0.06) |
| 3 | I7 (0.78), Im (0.08), V7 (0.03) |
| 4 | I7 (0.78), Im (0.07), Vm / I7 (0.04), V7 (0.03) |
| 5 | IV7 (0.80), IVm (0.06), I7 (0.03) |
| 6 | IV7 (0.73), IVm (0.06), I7 (0.03) |
| 7 | I7 (0.75), Im (0.08), I (0.05), V7 (0.03) |
| 8 | IIIm / VI7 (0.28), I7 (0.24), VI7 (0.15), Im (0.06), bVIIm / bIII7 (0.04) |
| 9 | IIm (0.54), II7 (0.13), V7 (0.13), bVI7 (0.07), Vsus (0.04), VIm (0.03) |
| 10 | V7 (0.77), IV7 (0.07), II7 (0.03) |
| 11 | I7 (0.59), Im (0.08), I7 / VI7 (0.07), I7 / VIm (0.04), I7 / IV7 (0.04), V7 (0.03) |
| 12 | V7 (0.37), IIm / V7 (0.24), I7 (0.18) |

Limites : blues de jazz ; WJazzD est une base de solos, un blues joué par seize solistes compte pour une composition ; le mineur y est rare (8 %) contre 14 à 28 % des chansons étiquetées blues de Chordonomicon (événements, § 2) : la part de blues mineurs de la banque du profil est un arbitrage de métier entre les deux.

### Funk : la part de vamp

Le vamp (≤ 2 accords sur une fenêtre de huit mesures) est une **forme du funk** : il n'est pas retiré, il est pesé. Mesuré par source :

| source | accords | pièces | fenêtres en vamp | pièces au moins à moitié en vamp | changements/mesure |
|---|---|---:|---:|---:|---:|
| `lmd` | inférés | 66 | 0.37 | 0.36 | 1.45 |
| `pdmx` | inférés | 6 | 0.21 | 0.17 | 1.51 |
| `rwc` | inférés | 3 | 0.49 | 0.67 | 1.58 |
| `wjazzd:funk_jazz` | annotés | 16 | 0.68 | 0.81 | 1 |
| **moteur** | écrits | 16 graines | 0.50 | 0.56 | 0.83 |

Les sources se contredisent (0,21 à 0,68) : WJazzD FUNK est du jazz-funk (Miles Davis électrique, vamps longs), LMD, PDMX et RWC des MIDI d'amateurs à accords inférés (le rythme harmonique y est surestimé d'environ 13 % : § 4), Chordonomicon donne des événements sans durée (les répétitions y sont fusionnées : le vamp s'y voit à peine, 0,10). Un vamp à deux accords peut alterner à la mesure : WJazzD FUNK a 68 % de fenêtres en vamp **et** 1,0 changement d'accord par mesure ; la part de vamp ne dit donc pas que l'harmonie reste immobile.

### Sources cherchées pour le funk et le blues (021/G1)

| source | verdict |
|---|---|
| WJazzD, gabarit « Blues » et `rhythmfeel` FUNK | retenue : accords annotés au temps (ODbL + DbCL) ; blues de jazz et jazz-funk, donc forme et accords, pas le shuffle |
| Chordonomicon, tags `blues`, `chicago blues`, `texas blues`, `electric blues`, `jazz blues`, `funk` | déjà là (§ 2) : événements sans durée ; les accords répétés y sont fusionnés, le vamp et la durée d'un accord ne s'y lisent pas ; étiquette = genre de l'**artiste** (la part de sections à ≤ 2 accords distincts est de 14,5 % pour `funk`, 11 % pour soul et rock : l'étiquette ne sépare presque rien) |
| McGill Billboard 2.0 (CC0, 890 titres, accords au temps) | **écartée** : aucune étiquette de genre ; l'artiste ne dit pas le style d'une chanson et `musicbrainz.org/robots.txt` interdit `/ws` aux robots : pas d'étiquetage par cette voie |
| Katz, « Harmonic Syntax of the Twelve-Bar Blues Form » (Music Perception 35, 2017 ; 12 mesures du Real Book) | **inaccessible** (HTTP 403 du dépôt de l'université, pas de contournement) ; la forme du blues est lue dans WJazzD et dans la documentation ci-dessous |
| Open Music Theory, « Blues Harmony » (CC BY-SA 4.0) | règle de métier citée : forme de base I (4) IV (2) I (2) V IV I (2), changement rapide, retournement, blues de seize mesures, blues mineur (i et iv mineurs, ii-V ou bVI-V au lieu de V-IV-I), blues de jazz (ii-V, III-VI-II-V) |
| forum iReal Pro | interdit aux robots (`robots.txt`), non utilisé |
