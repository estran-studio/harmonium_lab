# Distance du généré à la banque de référence — lecture et recommandations (021, L3)

Résultats détaillés : [`README.md`](README.md) (un chapitre par style et par sous-style) et un `<profil>.json` / `<profil>__<variante>.json` par profil (statistiques seulement). Moteur `0d52986` (`main`, `TUNING_VERSION` 41), 16 graines × 48 mesures par profil, grille du profil puis grille utilisateur de training, hors ligne, sans audio. Rejouable : `make styles-distance ENGINE_DIR=../harmonium STYLES_REFS=<dossier>`.

Cette version porte sur la **banque agrandie par L2** (Lakh, Groove2Groove, PDMX, MidiCaps, XMIDI, McKenzie en plus des sources de S1 ; 24 JSON par style, dont les 13 styles d'E1 et `country_bluegrass` comparés ici ; les 10 autres n'ont pas de profil moteur et sont ignorés), **remesurée avec le correctif de la grosse caisse GM 35 et du tom GM 41** (dernière section), avec la mesure corrigée (accord du pas quantifié, accord de puissance : sections plus bas) et une **échelle de normalisation corrigée** (voir « Échelle »). Le classement est refait sur ce moteur et cette banque. **Les « Constats transversaux » et les chapitres « Sources de faible étiquette » et « Priorités » ont été écrits sur le moteur `18764f4` et la banque d'avant le correctif : les valeurs de batterie par source y sont celles d'avant** (tableau avant / après et cibles qui changent : dernière section). Les chiffres des versions précédentes de ce document (banque S1) ne sont plus comparables tels quels.

## Comment lire les nombres

- Un écart de **1,0** vaut la distance typique entre deux styles de la banque. Tous les styles sont entre 1,14 et 1,64 (harmonie comprise) : le généré est partout plus loin de sa référence que deux styles ne le sont entre eux (références MIDI séquencés, amateurs, motifs synthétiques ou batteur humain unique, moteur volontairement plus propre).
- **Chaque source compte pour une**, quel que soit son effectif : XMIDI (3 975 pièces de basse en swing) pèse comme GuitarSet (36 pièces) dans la moyenne d'une couche. Les « cibles » citées sont celles de la source la plus proche du généré ; toutes les valeurs par source sont dans le rapport.
- Le classement dit **où regarder**, pas « quel style est le plus mauvais ». Les petits échantillons (baiao : 4 pièces, une seule source ; jazz_waltz : 40) le rendent instable.
- Des cibles viennent de sources **synthétiques ou séquencées** : Groove2Groove (rendu Band-in-a-Box, micro-timing à 0 ms par construction), PDMX (partitions exportées), McKenzie (piano jazz séquencé). Un écart de micro-timing contre l'une d'elles n'est pas un défaut du moteur (ex. comping de `pop` −13 ms contre 0 ms de Groove2Groove ; kick de `ballad` −35 ms contre +30 ms McKenzie).

## Échelle (correction de L3)

Avec la banque agrandie, l'échelle des distributions et vecteurs (distance médiane entre styles) était calculée sur la **première source de chaque style** (ordre alphabétique : Groove2Groove presque partout, dont les motifs sont quasi identiques d'un style à l'autre). L'échelle de `comp.repetition_pitch` s'était effondrée de 0,084 à 0,008 et fabriquait des « écarts » de 12 à 25 fois pour des différences de 0,01–0,08. Désormais chaque paire de styles vaut la **médiane des distances entre leurs sources** (échelle 0,091 ; `engine_distance.compute_scales`). Ce correctif s'applique aussi au classement S1 recalculé plus bas.

## Classement des 13 styles (grille par défaut, moyenne des couches mesurées)

Trois colonnes, **même code, même moteur, mêmes graines** : la banque S1 remesurée avec la correction, la banque agrandie, la banque agrandie restreinte aux étiquettes fines (confiance de classement ≥ 0,90, voir ci-dessous). Entre parenthèses : la distance moyenne.

| rang (banque agrandie) | style | banque agrandie | banque S1 | agrandie, confiance ≥ 0,90 |
|---|---|---|---|---|
| 1 | `baiao` | 1 (1,55) | 13 (0,80) | 1 (1,53) |
| 2 | `afrocuban` | 2 (1,53) | 3 (1,45) | 2 (1,52) |
| 3 | `ballad` | 3 (1,50) | 2 (1,50) | 4 (1,38) |
| 4 | `reggae` | 4 (1,42) | 5 (1,29) | 6 (1,34) |
| 5 | `samba` | 5 (1,36) | 1 (1,60) | 5 (1,35) |
| 6 | `jazz_waltz` | 6 (1,36) | 7 (1,28) | 3 (1,43) |
| 7 | `bossa` | 7 (1,31) | 6 (1,28) | 7 (1,31) |
| 8 | `funk` | 8 (1,31) | 4 (1,29) | 9 (1,23) |
| 9 | `swing` | 9 (1,26) | 8 (1,25) | 8 (1,28) |
| 10 | `pop` | 10 (1,19) | 10 (1,10) | 11 (1,12) |
| 11 | `blues_shuffle` | 11 (1,18) | 11 (1,09) | 10 (1,22) |
| 12 | `rock` | 12 (1,12) | 12 (1,03) | 12 (1,05) |
| 13 | `soul` | 13 (1,09) | 9 (1,15) | 13 (1,03) |

Corrélation de rang (Spearman) : banque agrandie ↔ confiance ≥ 0,90 **0,95** ; banque agrandie ↔ S1 **0,46** ; S1 ↔ confiance ≥ 0,90 0,38. `baiao` est classé 13e sur S1 parce qu'il n'avait que 2 couches mesurées sur 4 (batterie, mise en place) : sa moyenne n'était pas comparable ; avec Groove2Groove (4 pièces) il a maintenant 4 couches et passe en tête, sur une seule source.

Distance moyenne par couche sur les 13 styles (banque agrandie) : basse 1,29 ; comping 1,51 ; batterie 1,63 ; mise en place 0,86. En confiance ≥ 0,90 : basse 1,21 ; comping 1,44 ; batterie 1,46 ; mise en place 1,05.

**Le classement tient quand on retire les étiquettes faibles** : le haut (`baiao`, `afrocuban`) et le bas (`rock`, `soul`) sont identiques, `bossa`, `swing`, `samba`, `rock` ne bougent pas ou d'un rang ; les écarts de rang viennent de `jazz_waltz` (6 → 3, 40 pièces) et `funk` (8 → 9), dans le bruit d'échantillonnage. Le changement important est celui de **la banque** (S1 → agrandie, ρ = 0,46) : `samba` (1 → 5), `soul` (9 → 13) et `funk` (4 → 8) descendent ; ce déplacement vient des sources ajoutées (Groove2Groove surtout), pas des étiquettes faibles.

## Sources de faible étiquette

Le vote de L2 plafonne à 0,60 la confiance des pièces à étiquette unique grossière : **XMIDI** (genre inscrit dans un nom de fichier), **PDMX** (genre déclaré par l'auteur), **MidiCaps** (genre prédit par un classifieur audio). Elles ne passent jamais le seuil 0,90. Poids dans la banque (pièces de basse, sources directes) :

| style | pièces de basse | dont XMIDI + PDMX + MidiCaps | sources par couche (basse / comping / batterie) dont faibles |
|---|---|---|---|
| `swing` | 5 016 | 4 005 (80 %) | 8 / 7 / 7 dont 2 / 2 / 2 |
| `pop` | 5 721 | 3 526 (62 %) | 5 / 6 / 6 dont 2 / 2 / 2 |
| `rock` | 6 909 | 3 479 (50 %) | 5 / 6 / 6 dont 2 / 2 / 2 |
| `ballad` | 249 | 113 (45 %) | 5 / 4 / 4 dont 1 / 1 / 1 |
| `jazz_waltz` | 40 | 2 (5 %) | 3 / 3 / 3 dont 0 / 1 / 1 |
| `funk` | 319 | 8 (3 %) | 4 / 5 / 5 dont 1 / 1 / 1 |
| `bossa` | 211 | 5 (2 %) | 4 / 5 / 3 dont 1 / 1 / 1 |
| `reggae` | 478 | 4 (1 %) | 5 / 5 / 6 dont 1 / 1 / 1 |
| autres (`afrocuban`, `baiao`, `blues_shuffle`, `samba`, `soul`) | — | 0 % | 1–3 / 1–3 / 2–4 dont 0 (blues : 1 en comping ; samba : 1 en batterie) |

Comme chaque source compte pour une dans la distance, le poids réel des sources faibles est de 1 à 2 sources sur 3 à 8, et non de 50–80 % comme dans les effectifs. Les écarts les plus grands de chaque style viennent en général de Groove2Groove, McKenzie, LMD, RWC ou GMD, rarement des sources faibles ; quand ils en viennent (`pop`, `jazz_waltz`, `bossa`, `swing` : PDMX comme « source la plus proche »), la valeur d'un autre style de source va dans le même sens (ex. tierce + septième de `bossa` : 0,36 PDMX, 0,26 Groove2Groove et LMD). La variante restreinte est dans [`confiance-0.90/README.md`](confiance-0.90/README.md) (références non versionnées, ≈ 20 min : `build --min-confidence 0.90 --out <dossier>`, puis `make styles-distance STYLES_REFS=<dossier> STYLES_DIST_OUT=<sortie>`).

## Constats transversaux (banque agrandie)

1. **Voicings du comping trop riches en tierce + septième.** Premier écart de 7 styles (ballad, samba, jazz_waltz, funk, bossa, blues_shuffle, soul), dans les 5 premiers de afrocuban et swing. Généré : 0,59–0,92 ; cibles : 0,04–0,52 selon la source (Groove2Groove 0,22–0,38, LMD 0,11–0,26, McKenzie 0,13, PDMX 0,36–0,42, RWC jusqu'à 0,52, GuitarSet 0,04). Les sources divergent entre elles, mais **toutes sont au-dessous du généré**. Réglage : `accompaniment.chords.voicing`, `color`, `spread.{up_note_count,max_spread_ratio}` de `profiles/<id>/profile.toml`.
2. **Tensions diatoniques trop fréquentes dans le comping** (nouveau, confirmé par toutes les sources) : swing 0,55 contre 0,12–0,29, soul 0,56 contre 0,12, ballad 0,57 contre 0,12–0,34, jazz_waltz 0,50 contre 0,07–0,28 (le 0,32 de `rock` lu auparavant était l'artefact de l'accord de puissance, voir plus bas). Même réglage (`accompaniment.chords.color`).
3. **Notes fantômes du comping trop fréquentes** : pop 0,16 contre 0,01–0,07, reggae 0,19 contre 0,02–0,16 (Dubroom, le plus proche), swing 0,15 contre 0,00–0,09, baiao 0,12 contre 0,03 ; anticipations de la dernière croche : reggae 0,29 contre 0,13–0,24, swing 0,21 contre 0,06–0,12, jazz_waltz 0,20 contre 0,05–0,13. Réglage : `accompaniment.chords.comping` / `patterns` / `phrases`, `spread.velocity_jitter`.
4. **Micro-timing.** Batterie trop régulière contre le seul batteur humain de référence (GMD) : blues 6,9 ms contre 41,7, rock, soul, pop, reggae, samba (2,6–9,7 ms contre 24,9–41,7) ; **décision produit** (combien d'imperfection garder). Comping généré en avance de 11 à 21 ms (afrocuban, pop, reggae, bossa) contre 0 ms (Groove2Groove, synthétique) ou +4 à +8 ms (GuitarSet, humain, bossa) : `performance.tracks.Chords.{offsets,jitter}` ; le seul écart d'origine humaine est GuitarSet.
5. **Vélocités de batterie par voix** : funk hat_open 34 contre 75–99 (toutes sources) et tom 37 contre 63–105 ; swing, baiao tom aussi bas. L'ancien écart de `ballad`/`jazz_waltz` (tom, hat_pedal) a disparu ou s'est inversé selon la source (jazz_waltz hat_pedal 54 contre McKenzie 50 et LMD 115) : les sources ne s'accordent pas, ne pas corriger. `percussion.toml` → `voices`, `dynamics.toml` → `percussion_velocity`.
6. **Batterie rock sans crash ni charleston ouvert** : crash 0 contre 0,15–0,74 par mesure (toutes sources), hat_open 0 contre 0,53–1,25 ; afrocuban ride_bell 3,3 contre 1,55 (GMD) mais 0,47 (G2G) et 0,11 (LMD). `percussion.toml` → `patterns`, `phrases`.
7. **Basse.** Durée médiane de `ballad` 2,0 temps contre 0,31–0,73 (Groove2Groove, LMD, McKenzie, XMIDI : quatre sources concordent) ; registre trop étroit (étendue p5–p95 : 10 demi-tons en afrocuban et rock contre 14–46) ; approche de l'accord suivant en bossa (d = 0,78 contre PDMX, `accompaniment.bass.passing.none_weight` = 599) et afrocuban ; soul : notes détachées 0,01 contre 0,23–0,24. La fondamentale du premier temps de pop/rock/blues n'est plus un écart (artefact corrigé, voir plus bas).
8. **Batterie jazz : répétition kick/caisse claire** quasi nulle en jazz_waltz et bossa contre LMD/McKenzie/Groove2Groove (d = 0,23–0,56) : les phrases du moteur varient plus que des boucles séquencées ; la cible est un plafond, pas un objectif.

## Limites

- **Banque** : Groove2Groove = un éditeur, 120 BPM, quantifié ; XMIDI, PDMX, MidiCaps = étiquette faible ; contrôle manuel de L2 limité à Lakh (≈ 20 % d'erreurs à la confiance minimale, `references/styles/banque.md`). Les sources de sous-style de L1 sont « juste » ou « peu ».
- **Percussion non mesurée** : shaker, triangle, agogô, tambourin, güiro sans rôle dans le GMD : samba 62 %, afrocuban 51 %, baiao 24 % des coups.
- **Échantillons minuscules** : baiao (Groove2Groove, 4 pièces), jazz_waltz (40), samba (91).
- Les distances dépendent de l'échelle tirée de la banque : n'en comparer que deux rapports sur la même banque.

## Priorités proposées pour 021

1. Corriger voicings et tensions du comping (constats 1–2) : toutes les sources, y compris humaines, vont dans le même sens.
2. Ramener fantômes et anticipations du comping vers les cibles humaines (constat 3) ; régler le décalage du comping (constat 4) avec les données GuitarSet.
3. Vélocités de batterie par voix (constat 5) ; crash et charleston ouvert du rock (constat 6).
4. Basse : durée médiane de la ballade, registre, approche bossa/afrocuban (constat 7).
5. Décision produit sur l'imperfection de timing de la batterie (constat 4) : ne pas aligner mécaniquement sur le GMD ni sur Groove2Groove.

## Sous-styles (021, ajout)

Les références `references/styles/afrocuban_<sous_style>.json` (L1) ne sont **pas** comparées au profil sans variante : `afrocuban.json` reste la seule référence de `gmd_afrocuban` dans le classement et dans les échelles. Un sous-style est comparé à des graines rendues avec `harmonium-cli --export --force-variant sous_style=<nom>` ; `son`, `cha_cha`, `bolero`, `mambo` et `songo` ont une variante moteur (table `SUB_STYLE_GROUPS` de `engine_report.py`, ou clé `engine_variants` dans le JSON), `guajira`, `guaracha`, `timba`, `mozambique` et `rumba` sont ignorés et listés dans le rapport. La section « Sous-styles » du `README.md` (et `sous_styles.json`) donne la matrice sous-style généré × référence, par couche, et le critère du plan 021 (chaque sous-style généré plus proche de sa référence que de celle du `son`) ; elle n'existe qu'après une passe avec un moteur qui connaît `--force-variant`.

## Correctif de mesure : accord du pas quantifié (021)

**Artefact corrigé.** Les degrés de la basse (par position) et les voicings du comping étaient jugés contre l'accord à l'instant exact de l'attaque ; une attaque 13–19 ms avant la barre (micro-timing voulu du moteur, jeu humain) tombait dans l'accord de la mesure précédente. Règle appliquée maintenant, aux corpus comme au généré (mêmes accumulateurs, `measure.chord_at_step`) : chaque note est jugée contre l'accord de son **pas de grille quantifié** (pas le plus proche, comme les motifs x/.). Test : `tests/test_styles.py::test_anticipated_attacks_are_judged_against_the_chord_of_their_quantised_step` (échoue avec l'ancien code).

**Généré, avant → après** (banque S1 de l'époque ; chiffres historiques) (grille par défaut ; fondamentale de la basse au premier temps, tierce + septième ensemble du comping) :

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

(Pop et blues : les valeurs 0,08/0,09 et 0,32 de Q1 sont retrouvées avant le correctif, 1,00 après. Pour rock, 0,71 après ce premier correctif : ce reliquat était un second artefact, l'accord de puissance, corrigé ensuite — voir la dernière section.)

**Ce que ça change dans les conclusions.** Le constat « fondamentale du premier temps trop rare en pop, rock, blues » (ancien constat 5) disparaît ; la basse du premier temps joue désormais la fondamentale presque toujours, là où les corpus la jouent à 0,5–0,7 : l'écart restant est donc *au-dessus* de la cible (la basse du moteur est plus « de fondamentale » que les corpus), cet écart n'entre plus dans les 5 premiers écarts de pop ni de blues. Les distances par couche bougent de moins de 0,03 ; le classement des 13 styles est identique. Les écarts de comping (tierce + septième) **augmentent** un peu (le moteur joue l'accord de sa mesure, et le jugement est plus juste) : le premier constat sort renforcé.

**Références.** Le correctif a d'abord été éprouvé sur la banque S1 (13 JSON remesurés dans une copie jetable) : 89 couples style × source × couche sur 96 comparés changeaient de moins de 0,02, le plus grand écart étant 0,094 (blues, RWC, une pièce). Il est maintenant appliqué à la banque agrandie : `references/styles/*.json` et `afrocuban_*.json` sont **remesurés avec ce code** (194 couples comparés avant/après, 22 au-delà de 0,02 ; maxima 0,094 blues/RWC, 0,085 bossa/McKenzie et ballad/LMD). Les sélections de L1 (`afrocuban-l1-selection.json`) et les journaux de classement de L2 sont inchangés.

## Correctif de mesure : accord de puissance (021)

**Artefact.** `backing/chords.py::from_engine` levait `ChordParseError` sur la qualité du moteur `"5"` (`ChordType::Power`, fondamentale + quinte, environ la moitié des mesures de `gmd_rock`). `engine_compare._chord_spans` sautait l'accord en comptant `chords_unparsed`, jamais publié, et `chord_at` gardait l'accord précédent : comping et degrés de basse du rock étaient jugés contre le mauvais accord.

**Correction.** `"5"` est lu comme `{fondamentale, quinte}`, qualité `power`, gamme neutre mixolydienne (comme `sus` ; le moteur traite aussi la dyade comme neutre, `lydian_chromatic`). Les autres qualités du moteur n'étaient pas sautées : le vocabulaire de `harmonium_core::theory::quality` (48 suffixes), les suffixes de `ChordType` et les formes canoniques d'altérations multiples passent tous (test `test_every_engine_quality_is_parsed`). `chords_unparsed` (nombre et qualités) est publié par grille dans chaque JSON et dans le README (« Accords du moteur non analysés : 0 »), et `engine_report` **échoue sans écrire le rapport** si un accord n'est pas lu. Les 13 profils, sous les deux grilles : 0 accord non lu.

**Effet (généré, grille par défaut).** Seul `gmd_rock` change ; les 12 autres profils sont identiques au chiffre près.

| `gmd_rock` | avant | après |
|---|---|---|
| fondamentale de la basse au 1er temps | 0,71 | **1,00** |
| tension diatonique du comping | 0,32 | **0,04** |
| distance basse | 1,19 | 1,26 |
| distance comping | 1,04 | 1,00 |
| distance moyenne | 1,115 | 1,125 (rang 12, inchangé) |

La « tension diatonique du comping » de `rock`, que le constat 2 de la version précédente citait (0,32 contre 0,07–0,12), était l'artefact : le moteur joue des dyades fondamentale-quinte et la mesure les jugeait contre l'accord précédent. Elle est retirée des constats. Restent pour `rock` (écarts d'après) : fondamentale présente dans le comping 0,98 contre 0,75, crash et charleston ouvert absents de la batterie, registre de basse étroit (10 demi-tons contre 14). Le classement des 13 styles est inchangé ; les distances S1 et confiance ≥ 0,90 de `rock` passent à 1,03 et 1,05.
