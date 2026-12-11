# Distance du généré à la banque de référence — lecture et recommandations (021, L3)

Résultats détaillés : [`README.md`](README.md) (un chapitre par style et par sous-style) et un `<profil>.json` / `<profil>__<variante>.json` par profil (statistiques seulement). Moteur `0d52986` (`main`, `TUNING_VERSION` 41), 16 graines × 48 mesures par profil, grille du profil puis grille utilisateur de training, hors ligne, sans audio. Rejouable : `make styles-distance ENGINE_DIR=../harmonium STYLES_REFS=<dossier>`.

Cette version porte sur la **banque agrandie par L2** (Lakh, Groove2Groove, PDMX, MidiCaps, XMIDI, McKenzie en plus des sources de S1 ; 24 JSON par style, dont les 13 styles d'E1 et `country_bluegrass` comparés ici ; les 10 autres n'ont pas de profil moteur et sont ignorés), **remesurée avec le correctif de la grosse caisse GM 35 et du tom GM 41** (dernière section), avec la mesure corrigée (accord du pas quantifié, accord de puissance : sections plus bas) et une **échelle de normalisation corrigée** (voir « Échelle »). Le classement est refait sur ce moteur et cette banque. **Les « Constats transversaux » et les chapitres « Sources de faible étiquette » et « Priorités » ont été écrits sur le moteur `18764f4` et la banque d'avant le correctif : les valeurs de batterie par source y sont celles d'avant** (tableau avant / après et cibles qui changent : dernière section). Les chiffres des versions précédentes de ce document (banque S1) ne sont plus comparables tels quels.

## Comment lire les nombres

- Un écart de **1,0** vaut la distance typique entre deux styles de la banque. Tous les styles sont entre 1,14 et 1,64 (harmonie comprise) : le généré est partout plus loin de sa référence que deux styles ne le sont entre eux (références MIDI séquencés, amateurs, motifs synthétiques ou batteur humain unique, moteur volontairement plus propre).
- **Chaque source compte pour une**, quel que soit son effectif : XMIDI (3 975 pièces de basse en swing) pèse comme GuitarSet (36 pièces) dans la moyenne d'une couche. Les « cibles » citées sont celles de la source la plus proche du généré ; toutes les valeurs par source sont dans le rapport.
- Le classement dit **où regarder**, pas « quel style est le plus mauvais ». Les petits échantillons (baiao : 4 pièces, une seule source ; jazz_waltz : 40) le rendent instable.
- Des cibles viennent de sources **synthétiques ou séquencées** : Groove2Groove (rendu Band-in-a-Box, micro-timing à 0 ms par construction), PDMX (partitions exportées), McKenzie (piano jazz séquencé). Un écart de micro-timing contre l'une d'elles n'est pas un défaut du moteur (ex. comping de `pop` −13 ms contre 0 ms de Groove2Groove ; kick de `ballad` −35 ms contre +30 ms McKenzie).

## Échelle (correction de L3)

Avec la banque agrandie, l'échelle des distributions et vecteurs (distance médiane entre styles) était calculée sur la **première source de chaque style** (ordre alphabétique : Groove2Groove presque partout, dont les motifs sont quasi identiques d'un style à l'autre). L'échelle de `comp.repetition_pitch` s'était effondrée de 0,084 à 0,008 et fabriquait des « écarts » de 12 à 25 fois pour des différences de 0,01–0,08. Désormais chaque paire de styles vaut la **médiane des distances entre leurs sources** (échelle 0,091 ; `engine_distance.compute_scales`).

## Classement des 14 styles (grille par défaut, moyenne des couches mesurées)

Les 13 styles d'E1 et `country_bluegrass` (`gmd_country`), les cinq couches (basse, comping, batterie, mise en place, harmonie). Trois colonnes, **même code, même moteur (`0d52986`), mêmes graines** : la banque agrandie d'avant le correctif GM 35 / 41, la banque agrandie remesurée (celle de ce rapport), la banque remesurée restreinte aux étiquettes fines (confiance de classement ≥ 0,90, voir ci-dessous). Entre parenthèses : la distance moyenne. La colonne « banque S1 » des versions précédentes n'est pas rejouée ici.

| rang (après correctif) | style | avant correctif | après correctif | après, confiance ≥ 0,90 |
|---|---|---|---|---|
| 1 | `jazz_waltz` | 1 (1,64) | 1 (1,64) | 1 (1,68) |
| 2 | `baiao` | 2 (1,56) | 2 (1,50) | 3 (1,49) |
| 3 | `samba` | 3 (1,49) | 3 (1,48) | 4 (1,48) |
| 4 | `funk` | 4 (1,47) | 4 (1,46) | 5 (1,40) |
| 5 | `reggae` | 5 (1,44) | 5 (1,43) | 6 (1,37) |
| 6 | `ballad` | 6 (1,40) | 6 (1,39) | 9 (1,29) |
| 7 | `afrocuban` | 7 (1,40) | 7 (1,39) | 2 (1,51) |
| 8 | `bossa` | 8 (1,38) | 8 (1,34) | 7 (1,34) |
| 9 | `blues_shuffle` | 9 (1,36) | 9 (1,32) | 8 (1,33) |
| 10 | `pop` | 10 (1,26) | 10 (1,25) | 11 (1,21) |
| 11 | `swing` | 11 (1,22) | 11 (1,23) | 10 (1,25) |
| 12 | `country_bluegrass` | 12 (1,21) | 12 (1,20) | 12 (1,16) |
| 13 | `rock` | 13 (1,17) | 13 (1,15) | 13 (1,11) |
| 14 | `soul` | 14 (1,17) | 14 (1,14) | 14 (1,10) |

Corrélation de rang (Spearman) : avant ↔ après correctif **1,00** ; après correctif ↔ confiance ≥ 0,90 **0,91**. `afrocuban` est le seul déplacement important de la variante fine (7 → 2) ; `ballad` descend de 6 à 9. `baiao` et `jazz_waltz` restent en tête sur de petits échantillons (4 et 40 pièces).

Distance moyenne par couche sur les 14 styles (banque remesurée) : basse 1,27 ; comping 1,40 ; batterie 1,52 (1,59 avant le correctif) ; mise en place 0,85 ; harmonie 1,77. En confiance ≥ 0,90 : basse 1,20 ; comping 1,34 ; batterie 1,38 ; mise en place 1,04 ; harmonie 1,77.

**Le classement tient quand on retire les étiquettes faibles** : le haut (`jazz_waltz`, `baiao`, `samba`) et le bas (`rock`, `soul`, `country_bluegrass`) sont identiques ; `ballad` (6 → 9) et `afrocuban` (7 → 2) sont les seuls à bouger de plus de deux rangs. Les déplacements de la banque S1 vers la banque agrandie (`samba`, `soul`, `funk` plus bas) documentés dans la version précédente venaient des sources ajoutées (Groove2Groove surtout), pas des étiquettes faibles ; ce constat n'est pas rejoué ici.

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

## Correctif de mesure : grosse caisse GM 35 et tom GM 41 (021/R1)

**Artefact corrigé.** `measure.drum_role` ne reconnaissait que la table Roland du GMD : la grosse caisse **GM 35** et le tom **GM 41** étaient écartés, donc toute pièce GM qui joue sa grosse caisse en 35 (648 des 1 156 styles Band-in-a-Box n'en ont aucune en 36 ; Lakh, XMIDI, PDMX, Dubroom, RWC en mélangent) semblait « sans grosse caisse ». Corrigé en `c59d2c4` (021/G4) ; la banque entière est remesurée (`references/styles/*.json`, `afrocuban_*.json`, `country_*.json`) : les seuls blocs qui changent sont `drums` et `sync` ; le GMD, WJazzD, JTD, GuitarSet, FiloBass, POP909 ne changent pas. Avant / après par style × source, cause, cache, conséquences pour le moteur (N1, P4, P1–P3, Q1) : [`../styles/correctif-batterie-gm.md`](../styles/correctif-batterie-gm.md).

**Méthode de cette comparaison.** Même moteur (`0d52986`, `TUNING_VERSION` 41, binaire release construit à ce commit), mêmes graines, même code de distance (couche « harmonie » comprise) ; seule la banque change : « avant » = `references/styles` tel qu'avant le correctif (JSON de `c59d2c4`), « après » = la banque remesurée. L'échelle de normalisation est recalculée sur chaque banque. Les tableaux d'avant (moteur `18764f4`, 4 couches) ne sont plus comparables. Reproduire le tableau : `make styles-distance … STYLES_REFS=<banque avant> STYLES_DIST_OUT=<dossier>` puis `python scripts/distance_before_after.py <dossier avant> references/styles-distance`.

**Classement** : identique avant et après (Spearman 1,00 ; tableau en tête de ce document, colonnes « avant correctif » et « après correctif ») : la correction ne déplace aucun des 14 styles. Les couches basse, comping, mise en place et harmonie ne bougent pas (elles ne lisent pas la grosse caisse, sauf la mise en place des profils dont la basse est appariée à la grosse caisse) ; la moyenne de la couche batterie baisse de 1,59 à 1,52.

**Distance par couche, avant → après** (sous-styles imposés par `--force-variant` inclus ; la dernière colonne détaille la couche batterie par source) :

| profil (variante) | style de référence | basse | comping | batterie | mise en place | moyenne (défaut) | grille utilisateur | batterie par source (défaut) |
|---|---|---|---|---|---|---|---|---|
| `gmd_afrocuban` | `afrocuban` | 1,42 | 1,19 | 2,13 → **2,10** | 0,85 | 1,40 → **1,39** | 1,38 → **1,37** | gmd 1,61 → **1,57**, groove2groove 2,22 → **2,16**, lmd 2,56 |
| `gmd_afrocuban [bolero]` | `afrocuban_bolero` | 1,43 | 1,42 | 2,13 → **2,06** | 0,84 → **0,74** | 1,55 → **1,52** | 1,47 → **1,43** | groove2groove 2,33 → **2,24**, lmd 2,16 → **2,07**, midi_archives 1,90 → **1,87** |
| `gmd_afrocuban [cha_cha]` | `afrocuban_cha_cha` | 1,18 | 1,13 | 2,11 → **2,09** | 0,63 → **0,61** | 1,31 → **1,30** | 1,29 → **1,28** | groove2groove 1,88 → **1,84**, midi_archives 2,33 |
| `gmd_afrocuban [mambo]` | `afrocuban_mambo` | 0,96 | 1,21 | 2,04 → **1,92** | 1,46 | 1,37 → **1,35** | 1,41 → **1,38** | groove2groove 1,81 → **1,52**, midi_archives 2,27 → **2,31** |
| `gmd_afrocuban [son]` | `afrocuban_son` | 0,84 | 1,25 | 2,56 | 1,45 → **1,43** | 1,60 | 1,50 | groove2groove 2,56 |
| `gmd_afrocuban [songo]` | `afrocuban_songo` | 0,78 | 1,05 | 2,06 → **1,98** | 1,13 | 1,26 → **1,24** | 1,24 → **1,22** | gmd 1,62 → **1,60**, groove2groove 2,51 → **2,36** |
| `gmd_blues_shuffle` | `blues_shuffle` | 1,31 | 1,24 | 1,65 → **1,49** | 0,48 → **0,45** | 1,36 → **1,32** | 1,14 → **1,10** | gmd 1,32 → **1,31**, groove2groove 1,68 → **1,56**, lmd 1,95 → **1,60** |
| `gmd_country` | `country_bluegrass` | 1,30 | 1,22 | 1,21 → **1,17** | 0,84 | 1,21 → **1,20** | 1,18 | groove2groove 0,91 → **0,88**, lmd 1,28 → **1,23**, pdmx 1,51, xmidi 1,12 → **1,07** |
| `gmd_country [ballad]` | `country_ballad_straight` | 0,76 | 1,41 | 1,05 → **0,99** | 0,58 → **0,53** | 0,95 → **0,92** | 0,93 → **0,91** | groove2groove 1,05 → **0,99** |
| `gmd_country [bluegrass]` | `country_bluegrass_straight` | 0,66 | 1,10 | 1,00 → **1,07** | 1,00 → **0,98** | 0,94 → **0,95** | 0,98 → **0,99** | groove2groove 1,00 → **1,07** |
| `gmd_country [contemporary]` | `country_contemporary_straight` | 0,75 | 1,34 | 0,85 → **0,82** | 0,63 → **0,43** | 0,89 → **0,83** | 0,90 → **0,85** | groove2groove 0,85 → **0,82** |
| `gmd_country [train_beat]` | `country_boom_chick_straight` | 0,50 | 1,51 | 0,80 → **1,17** | 0,60 → **0,48** | 0,85 → **0,92** | 0,90 → **0,95** | groove2groove 0,80 → **1,17** |
| `gmd_country [two_step]` | `country_classic_straight` | 0,71 | 1,35 | 1,24 → **1,31** | 0,89 → **1,06** | 1,05 → **1,11** | 1,06 → **1,12** | groove2groove 1,24 → **1,31** |
| `gmd_funk` | `funk` | 1,45 | 1,27 | 1,45 → **1,38** | 0,75 → **0,78** | 1,47 → **1,46** | 1,25 → **1,24** | gmd 0,75 → **0,74**, groove2groove 1,33 → **1,16**, lmd 1,76, pdmx 1,70 → **1,58**, rwc 1,74 → **1,68** |
| `gmd_jazz_waltz` | `jazz_waltz` | 1,04 | 1,62 | 1,91 → **1,89** | 0,91 → **0,93** | 1,64 | 1,31 | lmd 2,55, mckenzie 1,19 → **1,10**, pdmx 1,98 → **2,03** |
| `gmd_latin_brazilian_baiao` | `baiao` | 1,71 | 1,89 | 1,74 → **1,63** | 0,89 → **0,76** | 1,56 → **1,50** | 1,58 → **1,52** | gmd 1,37 → **1,36**, groove2groove 2,12 → **1,90** |
| `gmd_latin_brazilian_bossa` | `bossa` | 0,92 | 1,05 | 2,17 → **2,01** | 0,80 → **0,79** | 1,38 → **1,34** | 1,22 → **1,18** | groove2groove 1,91 → **1,70**, lmd 2,54 → **2,33**, pdmx 2,04 → **2,00** |
| `gmd_latin_brazilian_samba` | `samba` | 1,22 | 1,68 | 1,43 → **1,34** | 1,12 → **1,18** | 1,49 → **1,48** | 1,36 | gmd 1,56 → **1,54**, groove2groove 1,25 → **1,04**, pdmx 1,84 → **1,72**, rwc 1,07 → **1,06** |
| `gmd_pop` | `pop` | 1,16 | 1,34 | 1,49 → **1,42** | 0,83 → **0,86** | 1,26 → **1,25** | 1,25 | gmd 0,82, groove2groove 1,46 → **1,31**, lmd 1,69 → **1,62**, pdmx 1,66 → **1,52**, rwc 1,66 → **1,62**, xmidi 1,68 → **1,60** |
| `gmd_reggae` | `reggae` | 1,52 | 1,68 | 1,43 → **1,39** | 1,03 → **1,02** | 1,44 → **1,43** | 1,42 | dubroom 1,37 → **1,27**, gmd 1,35, groove2groove 1,37 → **1,24**, lmd 1,53 → **1,56**, midicaps 1,52 → **1,49**, rwc 1,41 |
| `gmd_rock` | `rock` | 1,12 | 1,01 | 1,45 → **1,36** | 0,78 → **0,79** | 1,17 → **1,15** | 1,13 → **1,12** | gmd 0,81 → **0,80**, groove2groove 1,33 → **1,24**, lmd 1,67 → **1,59**, pdmx 1,84 → **1,75**, rwc 1,53 → **1,32**, xmidi 1,54 → **1,45** |
| `gmd_soul` | `soul` | 1,32 | 1,19 | 1,24 → **1,09** | 0,46 → **0,47** | 1,17 → **1,14** | 1,04 → **1,02** | gmd 1,35 → **1,34**, groove2groove 1,17 → **0,81**, lmd 1,20 → **1,12** |
| `wjazzd_ballad` | `ballad` | 1,48 | 1,53 | 1,65 → **1,62** | 1,21 → **1,18** | 1,40 → **1,39** | 1,48 → **1,46** | groove2groove 1,46 → **1,44**, lmd 2,14 → **2,03**, mckenzie 1,14 → **1,17**, xmidi 1,86 → **1,83** |
| `wjazzd_swing` | `swing` | 0,88 | 1,72 | 1,30 → **1,36** | 1,01 → **0,99** | 1,22 → **1,23** | 1,14 → **1,13** | gmd 1,77, groove2groove 0,95 → **1,05**, lmd 1,34 → **1,40**, mckenzie 1,27 → **1,38**, pdmx 1,32 → **1,35**, rwc 1,17 → **1,18**, xmidi 1,28 → **1,39** |

Lecture :

- **Les profils `gmd_*` de variété s'approchent** : le moteur joue de la grosse caisse que la banque disait absente. Batterie : soul 1,24 → 1,09, blues 1,65 → 1,49, bossa 2,17 → 2,01, rock 1,45 → 1,36, pop 1,49 → 1,42, funk 1,45 → 1,38, samba 1,43 → 1,34 ; Groove2Groove, la source la plus touchée : soul 1,17 → 0,81, samba 1,25 → 1,04, bossa 1,91 → 1,70, pop 1,46 → 1,31.
- **Les profils qui jouent peu de grosse caisse s'éloignent** : `wjazzd_swing` 1,30 → 1,36 (Groove2Groove 0,95 → 1,05, McKenzie 1,27 → 1,38, XMIDI 1,28 → 1,39), `wjazzd_ballad` : McKenzie 1,14 → 1,17 ; `gmd_country` `two_step` 1,24 → 1,31 et `bluegrass` 1,00 → 1,07 ; `gmd_country` `train_beat` 0,80 → **1,17** contre `country_boom_chick` (la référence que N1 donnait pour ce sous-style ; P4 l'a remplacée par un groupe « Train Beat » dont la prémisse « sans grosse caisse » était elle-même l'artefact : voir le document du correctif).
- Les constats 1 à 4, 6 et 7 ne reposent pas sur la grosse caisse (le constat 4 compare la batterie au seul GMD). Le constat **5** (vélocités par voix : la médiane des toms de `wjazzd_swing` passe de 80 à 76) et le constat **8** (répétition kick / caisse claire : la grosse caisse en 35 est comptée désormais ; couverture des motifs de grosse caisse de Groove2Groove pour le rock 0,78 → 0,52) sont à relire sur la banque corrigée ; leur sens ne change pas.
- Les sous-styles `afrocuban` : mambo batterie 2,04 → 1,92 (Groove2Groove 1,81 → 1,52, archives 2,27 → 2,31), `son` 2,56 inchangé (Groove2Groove, 0,57 grosse caisse par mesure : vraie rareté).
- **Cibles de profil qui changent, corrections du moteur qui en dépendaient** (N1 « mesures sans grosse caisse », P4 `train_beat`, P1–P3 kit afro-cubain, P2 `KIT_DELTA` du `son`, Q1 vélocités) : tableau et décisions proposées dans [`../styles/correctif-batterie-gm.md`](../styles/correctif-batterie-gm.md) § « Conséquences pour le moteur ».
