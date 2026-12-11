# G2 — Références de bossa par sous-style (phase 021)

Compte rendu de la tâche **G2** de `harmonium/specs/021-sous-styles/plan.md` (profil `gmd_latin_brazilian_bossa`). Fichiers : `references/styles/bossa_medium.json`
(sous-style `bossa`), `bossa_slow.json` (`slow_bossa`) — même schéma que `bossa.json` (`sources.<id>.{bass,comp,drums,sync}`), plus `sub_style`, `engine_variants`
(`{"sous_style": <nom>}` : le banc compare la référence à des graines rendues avec `--force-variant`), `vendor_styles` et `tempo_bpm_pieces` par source ;
`bossa-classification.jsonl` (un verdict par pièce : source, identifiant, sous-style, tempo, style d'éditeur ; **ni titre ni note**), `bossa-sous-styles.json`
(effectifs, tempos, règle), `harmonie/bossa_{medium,slow}.json` (harmonie des mêmes pièces). Reproduire : `make bossa-measures` (caches de L2, 5 à 10 minutes ;
code : `src/harmonium_lab/styles/bossa_build.py`, test : `tests/test_bossa_build.py`). `bossa.json` (banque de L2, tous tempos) n'est pas modifié.

**Convention des mentions.** « mesuré » = lu dans un JSON de ce dossier. `[INFERENCE]` = lecture du labo. « règle de métier » = aucune source ne le mesure.

## 1. Résumé

- **Deux sous-styles mesurables** : `bossa` (médium et vif, 28 styles d'éditeur Band-in-a-Box, 112 pièces) et `slow_bossa` (lent, ballade ; 6 styles, 36 pièces).
  `bossa_electrique` **n'est pas créé** (§ 4).
- **Une seule source a une étiquette de sous-style solide : Groove2Groove** (les styles Band-in-a-Box portent « Slow », « Med-Slow », « Jazz Ballad », un tempo nominal,
  des genres secondaires). Toutes les autres (MIDI d'amateurs LMD, partitions PDMX, McKenzie, GMD, GuitarSet, RWC, WJazzD) n'ont que le **tempo** pour distinguer les deux.
  Aucune n'atteint « assez » sauf GuitarSet (comping) et WJazzD LATIN (basse, proxy) : tous les sous-styles sont « juste » au mieux.
- **Le tempo est celui des styles d'éditeur** (« nominal ») : tous les fichiers de Groove2Groove sont rendus à 120 BPM, le tempo du style est un attribut de conception.
  Il recoupe GuitarSet (guitaristes, tempo joué), LMD, RWC et WJazzD pour la bossa (médiane 125–153) mais les sources du lent sont minces (LMD 4 pièces, McKenzie 1).

**Grosse caisse GM 35 et tom GM 41 (reprise de G2, après `c59d2c4`).** Les mesures de ce dossier ont été refaites sur le `main` du labo corrigé (`make bossa-measures`, résultat
identique : aucune différence dans `bossa_medium.json`, `bossa_slow.json`, `harmonie/`) ; la grosse caisse de Groove2Groove passe de 0,61 à 2,90 par mesure (médium 2,93,
lent 2,87, motif `x.....x.x.....x.` aux pas 0, 6, 8, 14), LMD 3,13 / 3,71, PDMX 3,06, RWC 3,30. Les chiffres de batterie de ce compte rendu sont ceux d'après la correction.

## 2. Règle de classement (explicite)

Une pièce de `bossa` — acceptée par la règle de vote de L2 (`corpus/<source>/classification.jsonl`), mètre 4/4 droit — entre dans un sous-style si et seulement si :

1. *style d'éditeur Band-in-a-Box* (Groove2Groove) : `slow_bossa` si le nom long du style contient « slow » (`SlowLatn` « Slow Brazilian Bossa », `BosaLite` et `Latina1`
   « Med-Slow ») **ou** si son tempo nominal est ≤ 112 BPM (`BOSANEW` 110, `L_VOCE` 110, `L_CANCAO` 85, « Jazz Ballad ») ; sinon `bossa` ;
2. *toute autre source* : le tempo de la pièce décide (≤ 112 : `slow_bossa`) ; un tempo absent classe en `bossa` ;
3. Groove2Groove : un style qui n'a pas de fichier `train` (60 fichiers de 16 mesures pour `BosaLite`) est ramené à 16 fichiers, à pas régulier dans l'ordre des
   identifiants (même règle que L1) : `BosaLite` passe de 60 à 16 fichiers (44 écartés), les autres styles ont leurs 4 fichiers.

Le seuil de 112 BPM est celui du profil de 019 (« lent » 104–112) ; les sources ne donnent pas de coupure franche (Groove2Groove : 85, 105, 110 ×3, 120 pour le lent ; 120 et
plus pour le médium). Le tempo, le titre ou le style d'éditeur **ne servent pas** à autre chose qu'à ce classement ; les mesures ne l'utilisent pas.
Dédoublonnage LMD : une même partition MIDI (SHA identique) sous plusieurs identifiants de piste MSD compte une fois (une partition apparaissait sous 4 identifiants).

| Source | `bossa` : pièces (fiabilité basse / comping / batterie) | `slow_bossa` | Tempo `bossa` (p10 / p50 / p90) | Tempo `slow_bossa` |
|---|---|---|---|---|
| Groove2Groove (Band-in-a-Box, tempo nominal ; CC BY-NC 4.0) | 112 (juste / juste / juste) | 36 (juste / juste / juste) | 120 / 140 / 180 | 105 / 110 / 120 |
| GuitarSet (guitaristes, 36 `comp` BN) | 36 (— / **assez** / —) | — | 119 / 147 / 166 | — |
| LMD-matched (MIDI d'amateurs) | 7 (juste) | 4 (juste) | 120 / 129 / 178 | 75 / 92 / 100 |
| PDMX (partitions) | 5 (juste / peu / juste) | 1 (comping peu) | 120 / 140 / 160 | 111 |
| RWC-MDB (3 morceaux « bossa nova ») | 3 (juste / juste / peu) | — | 116 / 125 / 164 | — |
| McKenzie (1 recueil jazz) | 1 (peu) | 1 (peu) | 175 | 110 |
| GMD (`latin/brazilian-bossa`, 1 batteur) | 2 (batterie peu) | — | 127 | — |
| WJazzD LATIN (proxy ; basse) | 22 (**assez**, proxy) | 1 (peu, proxy) | 132 / 154 / 233 | 60 |

Le banc de distance (`engine_distance`) ne retient que les sources directes « assez » ou « juste » ; il écarte donc les lignes « peu » et, tant qu'une source directe existe,
WJazzD (proxy). La référence du `slow_bossa` repose ainsi sur **Groove2Groove et LMD** pour la basse, le comping et la batterie ; celle du `bossa` sur Groove2Groove, LMD, PDMX
(basse, batterie), GuitarSet, LMD, RWC (comping).

### Styles d'éditeur (Groove2Groove, tempo nominal)

`slow_bossa` : `SlowLatn` 105, `BosaLite` 110 (16 fichiers retenus), `BOSANEW` 110, `L_VOCE` 110, `L_CANCAO` 85, `Latina1` 120. `bossa` : 28 styles, tempo nominal 120 (`L_Bos_ez`, `R_BOSSA1`) à
190 (`GuitBosa`), médiane 140. Deux styles lents du même éditeur (`Bosa_45`, `Bosa_60` : « Bossa at T=45 / 60 », tempo nominal 45 et 60 à la croche) ne font pas partie des pièces acceptées par
la règle de vote de L2 (confiance 0,6) et restent hors banque.

## 3. Ce que les sous-styles mesurent (voir les JSON pour le détail)

| | `bossa` | `slow_bossa` |
|---|---|---|
| Basse, motifs x/. (G2G) | `x.....x.x.....x.` **41 %**, `x.......x.......` 10 %, `x.......x.....x.` 8,4 %, `x.....x.x.......` 5,8 %, `x...............` 5,6 % ; vélocité 78 ; le un joué 93 % | `x.....x.x.....x.` **34 %**, `x.....x.....x...` 8,7 %, `......x...x.x.x.` 8,3 %, `x.....x.x...x.x.` 7,3 %, `......x.x...x.x.` 5,9 % ; vélocité 73 ; le un joué 72 % (arrivée tardive 28 %) |
| Comping, motifs x/. (G2G ; GuitarSet) | G2G `x...x...x.x...x.` 9,2 %, `x.x...x.x.x...x.` 8 %, `x...x...x.x.....` 5,7 % ; GuitarSet `x...x.x.x.x...x.` 6,6 %, `..x...x.x...x...` 4,7 % ; vélocité G2G 55 | `x...x...x.x...x.` **15,5 %**, `x.x...x.x.x...x.` 14,5 %, `x.x...x...x...x.` 7,7 % ; vélocité 58 |
| Batterie, pulsation (G2G) | charleston 70 %, ride 28 % ; cross-stick 1,9 par mesure, caisse claire 2,1 ; grosse caisse pas 0 (.79), 8 (.79), 14 (.58), 6 (.57) | ride **57 %**, charleston 43 % ; caisse claire pas 4 (.69) et 12 (.45), pédale pas 4 (.31) et 12 (.29) ; grosse caisse pas 0 (.76), 6 (.64), 8 (.66) |
| Tempo | médiane 140 (GuitarSet 147, LMD 129, RWC 125) | médiane 110 (LMD 92) |
| Harmonie (inférée, MIDI d'amateurs) | LMD 7 pièces, RWC 3, PDMX 2, GuitarSet témoin, WJazzD LATIN 22 (proxy) | LMD 4 pièces, McKenzie 1, WJazzD 1 (très mince : l'écart d'harmonie du `slow_bossa` est une indication) |

**Le kit des sources est hétérogène** : le GMD (un batteur humain, « peu ») joue le ride en croches à 88 % ; Groove2Groove, LMD, PDMX le charleston (70, 81, 91 %), RWC le ride (60 %).
Aucune des deux n'est « la » bossa : le profil garde le kit du GMD (019) et y **ajoute** les motifs mesurés dans les autres sources.

## 4. `bossa_electrique` : non créé

Question du plan : les sources distinguent-elles un sous-style « électrique » (iReal Pro : « Bossa Electric ») ? **Non** :

- aucun style d'éditeur, titre ou étiquette ne dit « électrique » ; ce qui s'en approche est le **timbre** des pistes d'éditeur (Band-in-a-Box : piano 4 ou 5 (Rhodes), ou 1, dans 13 styles,
  guitare 24, 25 ou 26), qui ne figure pas dans les `Piece` du labo (basse, comping, batterie en notes) et n'a de sens qu'au juge audio (L4) ;
- **test de séparation** (G2G, 148 fichiers, motifs de basse, de comping et de kit : écart absolu moyen entre vecteurs de probabilité par pas de deux sous-ensembles) :
  styles à piano électrique (13 styles, 52 fichiers) contre les autres : **0,060**, alors que 12 découpes au hasard de même taille donnent **0,044** en moyenne et **0,055** au plus ;
  la différence est à peine au-dessus du bruit et vient de familles de styles de l'éditeur, pas d'un motif ;
- le groupe « pop rock » de Band-in-a-Box (genre secondaire « Lite Pop » : `L_BOSROK`, `R_BOSSA1`, `SergioM`, `L_VOCE`, `L_CANCAO`) se sépare (**0,084** contre 0,054 en moyenne, 0,069 au plus,
  surtout le comping 0,139 et la caisse claire), mais il n'a que trois styles à tempo médium (12 fichiers), ce n'est pas « l'électrique » et rien ne le relie à une étiquette d'iReal Pro ;
- à titre de contrôle, le lent se sépare nettement (**0,082** contre 0,048 en moyenne, 0,065 au plus).

[INFERENCE] « Bossa Electric » d'iReal Pro est la bossa à timbres électriques (piano électrique, guitare claire) ; le profil le joue avec le groupe de session `comping` (`piano_electrique`
programme 4, ou `acier`), qu'un hôte peut imposer par nom sans que ce soit un sous-style. Décision conservatrice : ne pas créer de sous-style sans mesure.

## 5. Sources vues et rejetées

| Source | Décision |
|---|---|
| Groove2Groove, GuitarSet, LMD, PDMX, McKenzie, RWC, GMD, WJazzD | **utilisées** (banque L2, mêmes archives vérifiées) |
| forum iReal Pro | **non utilisé** : `robots.txt` interdit les robots d'IA (consigne du chantier) |
| Chordonomicon | harmonie seulement : 419 chansons de l'étiquette « bossa nova » (artiste), **événements d'accord sans durée**, mêmes valeurs pour les deux sous-styles (aucun tempo) ; sert aux « événements » du banc d'harmonie |
| Full Partituras, livres de méthode, Band-in-a-Box MIDI Styles, Real Drums | rejetés (droits, `robots.txt` : voir `afrocuban-sous-styles.md` § 4) |

## 6. Limites

- **Groove2Groove est synthétique et d'un seul éditeur** : motifs d'arrangeur, vélocités de style, tempo nominal. CC BY-NC 4.0 : seuls des agrégats (probabilités par pas, motifs x/.) sont versionnés ; statut à confirmer par le propriétaire.
- **Le lent est mince hors Groove2Groove** (LMD 4 pièces, McKenzie 1, PDMX 1, WJazzD 1) : la référence d'harmonie du `slow_bossa` (LMD) est une indication, pas une cible ; les accords inférés surestiment les changements (harmonie/README.md § 4).
- **Mise en place** : Groove2Groove, LMD, PDMX sont séquencés ; seul GuitarSet (comping) est joué (+7,9 ms médiane).
- Le classement par le tempo seul dépend du comptage (noires par minute) ; WJazzD LATIN donne des tempos de solo (132–233), plus rapides que les styles d'éditeur.
