# L1 — Références afro-cubaines par sous-style (phase 021)

> **021/R1 : valeurs de batterie remesurées.** Les JSON `afrocuban_<sous_style>.json` sont remesurés avec la grosse caisse GM 35 et le tom GM 41 comptés (`c59d2c4`). Les chiffres de **batterie** de ce compte rendu qui concernent la grosse caisse, les toms et les mesures sans grosse caisse des sources General MIDI (Groove2Groove, LMD, archives MIDI) sont ceux d'**avant** : par exemple Groove2Groove, grosse caisse par mesure `son` 0,56 → 0,57, `cha_cha` 1,10 → 2,11, `bolero` 1,75 → 2,26, `mambo` 0,00 → 1,36 (mesures sans grosse caisse 100 % → 53 %), `songo` 1,17 → 2,42, `guajira` 0,03 → 3,10 ; archives MIDI `mambo` 2,91 → 4,01, `cha_cha` 1,07 → 3,04. Les chiffres du GMD, de la basse, du comping, de la clave et des tempos ne changent pas. Tableau complet : [`correctif-batterie-gm.md`](correctif-batterie-gm.md).

Compte rendu de la tâche **L1** de `harmonium/specs/021-sous-styles/plan.md`. Pilote : profil `gmd_afrocuban`. Fichiers de mesure : `references/styles/afrocuban_<sous_style>.json` (même schéma que `afrocuban.json` de S1 : `sources.<id>.{bass,comp,drums,sync}`, `profile`, `limits`, `reliability_rule` ; **en plus** `sub_style`, `tempo_sources`, et par source `clave`, `latin_percussion`, `tumbao`, `selection`, `tempo_bpm_pieces`, `vendor_styles`). `afrocuban.json` (S1) n'est pas modifié. Verdicts de classement : `afrocuban-l1-classification.jsonl` (un verdict par pièce : identifiant, règle, tempo, clave ; **ni titre ni note**) et `afrocuban-l1-selection.json` (décomptes). Reproduire : `make afrocuban-measures` (cache vérifié ; `FETCH=1` pour télécharger) ; code : `src/harmonium_lab/styles/afrocuban.py` (règle), `afrocuban_build.py`, `sources/{iemp,latin_pool,tempo_only}.py` ; tests : `tests/test_styles.py` (4 tests L1).

**Convention des mentions.** « mesuré » = lu dans un JSON de ce dossier (chiffre sourcé). `[INFERENCE]` = lecture du labo, pas une mesure. « règle de métier » = aucune source ne le mesure.

## 1. Résumé en dix lignes

- **Les corpus symboliques réels de cha-cha, bolero, mambo, songo, guajira… n'existent pas en accès ouvert** avec étiquette fiable. Ce qui existe : (a) des **styles d'éditeur nommés** (Band-in-a-Box, via Groove2Groove : 1 476 styles dont Songo, Timba, Mozambique, Guaguancó, SonMn32…), seule source avec une étiquette de sous-style solide et assez de volume ; (b) une **poignée de MIDI d'amateurs** étiquetés par leur titre (LMD, LMD clean, deux collections d'Internet Archive) ; (c) **cinq morceaux de studio** d'un septette cubain avec **onsets par instrument** (IEMP Cuban Son & Salsa) : la seule mesure de basse, de clave, de cloche et de congas **jouées par des humains** ; (d) le GMD (batterie seule : songo 5 fichiers, afrocuban 3, rhumba 1) ; (e) des **tempos** seuls (Extended Ballroom, Salsa beat dataset).
- **Aucune source n'atteint « assez »** pour un sous-style au sens de S1 (≥ 8 pièces, ≥ 3 interprètes, ≥ 300 mesures) : Band-in-a-Box = un seul éditeur (« juste » au mieux), les MIDI d'amateurs sont plafonnés à « juste » (comme LMD en S1), IEMP = un seul groupe. Tous les sous-styles sont donc « juste » ou « peu » par source ; la confiance vient du **recoupement** entre sources indépendantes, noté partout où il existe.
- **Le tempo est la grande surprise** : le `son` (plan 95–125) est mesuré **plus rapide** (IEMP 136–212, Band-in-a-Box 131–168), le `bolero` (plan 68–92) **moins lent** (Band-in-a-Box 91–105, MIDI d'amateurs 72–117), le `mambo` est bimodal (≈ 90–145 et 175–235) ; `cha_cha` (plan 108–128) et `songo` (100–130) s'accordent aux mesures. Le comptage (noire contre blanche) change tout ; je le documente (§ 3) plutôt que de trancher.
- **Le tumbao « anticipé » du profil actuel est partiellement contredit** : IEMP (jeu réel) joue le **« et » de 2 (pas 6) et le 4 (pas 12)**, l'anticipation du pas 14 n'y est que de 12–17 % ; Band-in-a-Box (son, guaracha, songo) la joue à 64–72 % et supprime alors le temps 1 suivant (85–96 % des cas).
- **Clave** : mesurée sur les 192 fichiers Band-in-a-Box acceptés (détecteur validé par le nom du style : `SonMn32` → 3-2, `Guara32` → 3-2, `SonMn23` et `L_MONTUN` → 2-3). Deux lectures : cycle de **deux mesures** (son, guajira, guaracha : 32 fichiers) et cycle d'**une mesure** (guaguancó 8 fichiers rumba 3-2, `L_TITO` et `L_MAMBOJ` 8 fichiers 2-3, `MozCuba` 2 fichiers 2-3 : ces styles comptent la clave au double du tempo). Le cha-cha, le bolero, le songo et le timba n'ont **pas de clave** dans leurs styles d'éditeur (0 sur 92 fichiers) ; IEMP : 2 morceaux 2-3, 2 morceaux 3-2, 1 rumba 3-2.

## 2. Règle de classement (explicite)

Fonction `afrocuban.decide(titres, tags, mesure, tempo)` ; **une pièce entre dans un sous-style si et seulement si** :

1. aucun **mot exclu** n'apparaît (Boléro de Ravel, musique de jeu vidéo, hymne : `ravel|chocobo|pokemon|final fantasy|ff<n>|anthem`) ;
2. le **titre** (ou le nom long du style d'éditeur) désigne **un seul** sous-style (`cha cha`/`chacha`, `bolero(s)`, `mambo`, `songo`, `guajira`, `guaracha`, `timba`, `mozambique`, `son montuno`/`son cubano`/`montuno`, `guaguancó`) **ou** un tag Last.fm de score ≥ 50 (`TAG_MIN`) en désigne un seul ; titre et tag en désaccord, ou deux sous-styles (« Bolero Cha Cha Cha »), ou `rumba` **seul** avec un sous-style (« Rumba w/ Bolero Flavor ») : **conflit, rejet** ;
3. le mètre est **4/4 ou 2/4 droit** (6/8, 12/8, 3/4 : rejet « metre ») ;
4. le **tempo** est dans une fenêtre large qui ne sert qu'à écarter une contradiction grossière (`TEMPO_WINDOW` : bolero 50–125, cha-cha 90–150, son 70–200, mambo 100–260, songo 80–220…), **sauf** pour les styles d'éditeur (le tempo y est un attribut de conception, pas une preuve d'étiquette).

Rangés à part, **jamais pris pour un sous-style** : `salsa` (proxy du son : mesuré sous `proxy: "salsa"`, et seulement pour les MIDI d'amateurs ; le mot « (Salsa) » des styles Band-in-a-Box est une **famille d'éditeur** — conga, cumbia, merengue, bomba, plena… — donc non retenue), `rumba` seul (flamenca, congolaise, de salon : rejet), « latin » ou « cuban » seuls, dossier `MidiStudio/Latin` (indice rapporté, jamais suffisant). La **clave détectée** (`detect_clave`) et la figure de percussion **ne servent pas à classer** : elles sont mesurées sur les pièces déjà classées (sinon le classement serait circulaire). `rumba` (guaguancó) n'est étiqueté que par `guaguanc…`.

**Verdicts** (`afrocuban-l1-selection.json`) :

| Source | Candidats désignés | Acceptés | Rejets |
|---|---:|---:|---|
| LMD-matched (21 326 `TR…` appariés ≥ 0,70) | 30 | 11 + 6 salsa | 8 extraction refusée (mètre, < 16 mesures, notes), 3 doublons exacts, 2 `rumba` ambigu |
| LMD clean (19 458 fichiers) | 13 | 5 + 2 salsa | 5 extraction, 1 doublon |
| Archives MIDI (121 394 fichiers listés ; 292 MIDI extraits par mot du nom) | 282 | 46 + 12 salsa | 109 extraction, 84 aucune désignation (dossier Latin sans mot), 14 mot exclu (Ravel, jeux), 9 doublons, 4 mètre, 2 tempo, 2 `rumba` |
| Groove2Groove (276 fichiers sur 42 styles retenus) | 276 | 192 | 80 « (Salsa) » non retenus, 4 conflit (`RumbaBol`) |
| GMD | — | 9 (`beat`) | `bembe` (1, 6/8 usuel), `calypso` (2, Trinité) non retenus |

Dédoublonnage par SHA256 du fichier (une œuvre en plusieurs arrangements reste plusieurs pièces). **Équilibre Groove2Groove** : `train` donne les mêmes 4 fichiers de 252 mesures à chaque style ; `val`/`test`/`itest` en donnent 60 de 16 mesures à trois styles (`CHACHA_G`, `Guajir2`, `ChaGuiro`), qui dominerait les motifs « vus dans ≥ 2 pièces » : un fichier de ces splits n'est pris que pour un style **absent de `train`**, au plus 16.

## 3. Convention de tempo et de grille (à lire avant tout chiffre)

Le moteur joue en 4/4 à 16 pas (doubles croches) et la clave est un cycle de **deux mesures**. Tous les tempos ci-dessous sont en **noires par minute dans cette convention** (cycle de clave = 8 noires, donc BPM = 480 / durée du cycle en secondes). Les sources comptent autrement :

- **IEMP** (mesuré) : cycles de clave de 2,26 / 2,80 / 3,52 s (p10 / p50 / p90, 513 cycles de 4 morceaux de son) → **212 / 171 / 136 BPM** en noires (p10 / p50 / p90 de durée = du plus rapide au plus lent) ; en comptant à la blanche (4 temps par cycle) 106 / 86 / 68. Par morceau : 166, 136, 173, 210 (son) et 231 (rumba/salsa).
- **Salsa beat dataset** (mesuré) : pulsation annotée p10/p50/p90 = **65 / 90 / 104** (124 morceaux) : c'est le **comptage à la blanche** ; ×2 → 130 / 180 / 208 en noires, cohérent avec IEMP et Extended Ballroom (salsa : 99 / 184 / 200, 47 pistes).
- **Band-in-a-Box** (mesuré) : le tempo du style de l'éditeur est déjà en noires avec clave sur deux mesures (`SonMn32` 170, `Songo4` 210, `Timba` 200, `MambSal` 235…).
- **GMD** : le batteur compte le kit en noires à 105–128 (afrocuban 105 ×2, 128 ; songo 112–120 ; rhumba 110) : **sous** les tempos réels des mêmes musiques. [INFERENCE] le GMD afro-cubain est joué « lent » parce qu'il s'agit d'exercices de batterie au métronome, pas de musique de danse.

Conséquence mesurée pour le plan : `son` 95–125 ne couvre que le bas des mesures (IEMP 136–212, Band-in-a-Box 131–168, MIDI d'amateurs « salsa » p50 152) et `bolero` 68–92 est **sous** toutes les mesures (Band-in-a-Box 91–105, MIDI d'amateurs p10/p50/p90 72 / 101 / 117, rumba de salon 88 / 100 / 100). Voir § 6 pour des plages proposées.

## 4. Sources (URL, licence, taille, ce qu'elle mesure, fiabilité de l'étiquette)

| Source | URL | Licence | Taille | Mesure | Étiquette de sous-style | Statut |
|---|---|---|---|---|---|---|
| **Groove2Groove** (Cífka et al. 2020, sorties Band-in-a-Box) | [zenodo 3958000](https://zenodo.org/records/3958000) | CC BY-NC 4.0 (README) | 236 Mo | basse, comping (piano, guitare), batterie **et percussions latines** (clave, cloche, güiro, maracas, bongo, conga, timbales), par style nommé | **très bonne** (nom de style de l'éditeur PG Music) ; **synthétique** : grille d'accords écrite pour la tâche, séquencé, quantifié, vélocités de style | **utilisée** (son 5 styles, cha-cha 12, bolero 4, mambo 8, songo 3, guajira 2, guaracha 3, timba 1, mozambique 2, guaguancó 2) ; manifeste : celui de L2 (`corpus/groove2groove/`) |
| **IEMP Cuban Son & Salsa** (Poole, Tarsitani, Clayton 2019) | [osf.io/sfxa2](https://osf.io/sfxa2/) | CC BY-NC-ND 4.0 (statistiques seules) | 2,2 Mo (annotations ; audio/vidéo non téléchargés) | onsets par instrument d'un septette réel : clave, basse, guitare, tres, bongo, cloche, cajón, conga, trompette ; section son / montuno ; position de clave | genre et clave déclarés par les curateurs (son 4, rumba/salsa 1) | **utilisée** (rythmes d'humains ; pas de hauteur ni de vélocité) |
| **GMD** (Google Magenta) | [magenta.withgoogle.com/datasets/groove](https://magenta.withgoogle.com/datasets/groove) | CC BY 4.0 | 3,3 Mo | batterie seule, kit Roland TD-11 | `latin/brazilian-songo` 5 `beat` (2 batteurs), `afrocuban` 3, `afrocuban/rhumba` 1 | **utilisée** (batterie) ; aucune percussion latine |
| **LMD-matched** + Last.fm + MSD metadata | [colinraffel.com/projects/lmd](https://colinraffel.com/projects/lmd/) ; `lastfm_tags.db`, `track_metadata.db` | CC BY 4.0 (compilation) ; droits des œuvres incertains | 1,4 Go ; 594 Mo ; 746 Mo | basse, comping, batterie de MIDI d'amateurs | titre et artiste (MSD) + tags sociaux ≥ 50 : **moyenne** | **utilisée** (30 candidats, 11 retenus) |
| **LMD clean** | [colinraffel.com/projects/lmd](https://colinraffel.com/projects/lmd/) | CC BY 4.0 (compilation) | 234 Mo | idem ; `Artiste/Titre.mid` | titre : moyenne | **utilisée** (13 candidats, 5 retenus) |
| **MIDIMAN Melody Kit** et **MIDI Collection** (Internet Archive) | [archive.org/details/midiman_melody_kit_1.0_2015-06](https://archive.org/details/midiman_melody_kit_1.0_2015-06), [midi-collection_202407](https://archive.org/details/midi-collection_202407) | inconnue (statistiques seules) | 1,06 Go + 365 Mo ; **292 membres extraits** par lecture d'intervalles | idem ; nom de fichier = titre | titre : moyenne (arrangements d'amateurs, séquenceurs variés) | **utilisée** (282 candidats, 46 retenus) |
| **Extended Ballroom** v1.1 (Ircam) | [anasynth.ircam.fr](http://anasynth.ircam.fr/home/english/media/ExtendedBallroom) | non publiée (recherche) ; XML lu, audio non | 0,2 Mo | **tempo seul** : Chacha 455 pistes, Rumba 470, Salsa 47 | genre de salle de danse | **utilisée** (tempo) |
| **Salsa beat dataset** (TISMIR 2024) | [zenodo 13120822](https://zenodo.org/records/13120822) | CC BY 4.0 | 0,18 Mo (temps) | **tempo seul** (pulsation annotée) | salsa | **utilisée** (tempo, proxy du son) |
| E-GMD | magenta.tensorflow.org/datasets/e-gmd | CC BY 4.0 | — | mêmes 1 059 séquences que le GMD | — | non utilisée : aucun nouveau fichier (S1) |
| Full Partituras (salsa, boleros, mambo : 46 555 MIDI) | fullpartituras.com | droits d'auteur | — | MIDI de morceaux latins, catégories humaines | bonne (catégories de site) | **rejetée** : `robots.txt` interdit `/files/` et `/midis/sonido/` (403 hors navigateur), téléchargement par compte ; pas de contournement |
| MetaMIDI (436 631 MIDI, genres) ; GigaMIDI | zenodo 5142664 ; huggingface amaai-lab/GigaMIDI | accès restreint ; CC BY-NC | — | idem + genres | moyenne | **non obtenue** : accès sur demande / restreint |
| Discover MIDI Dataset (6,74 M MIDI, genres) | [zenodo 18073512](https://zenodo.org/records/18073512) | CC BY-NC-SA 4.0 | **29,4 Go** | idem + genres | moyenne | **non téléchargée** : métadonnées de genre dans le tar de 29 Go, pas d'accès partiel ; hors budget de la tâche |
| BRID, Latin Music Database (Silla), Ballroom, SambaSet, Candombe | voir `corpus/sources-styles.md` | variées | — | audio, temps | genre | audio non transcrit : rien de plus que les tempos ci-dessus |
| Benadon/McGraw (guaguancó, onsets de percussion) | doi 10.1177/2059204318782642 | — | — | onsets de tambours de rumba | bonne | **aucune donnée publique trouvée** (article seul) |
| Livres de méthode (Campos Music *Montunos for Piano*, Playmontuno), Toontrack *Latin Cuban EZkeys MIDI*, Band-in-a-Box MIDI Styles Sets, Real Drums | camposmusic.com, playmontuno.com, toontrack.com, pgmusic.com | commerciaux, droits réservés | — | montunos, tumbaos, styles | excellente | **rejetés** : produits payants, pas de version libre ; seul Band-in-a-Box est atteint, via Groove2Groove |

## 5. Par sous-style

Légende : « pas » = doubles croches d'une mesure de 4/4 (0 = temps 1, 4 = temps 2, 6 = « et » de 2, 8 = temps 3, 12 = temps 4, 14 = « et » de 4). `x`/`.` : motif d'une mesure vu dans ≥ 2 pièces, `%` = part des mesures non vides, `p` = pièces. **G2G** = Groove2Groove (Band-in-a-Box). **Arch.** = archives MIDI d'amateurs. Vélocités : moyennes mesurées ; celles des MIDI d'amateurs (basse 97–109, kit 90–120) sont celles de séquenceurs saturés, non comparables aux vélocités de G2G ni du GMD.

### 5.1 `son` (montuno, clave 2-3 et 3-2)

| Source | Pièces | Mesures | Fiabilité | Ce que la source mesure |
|---|---:|---:|---|---|
| IEMP (humain, 4 morceaux de son) | 4 | 513 cycles = 1 026 mesures | **juste** (1 groupe) | basse, clave, cloche, bongo, conga, guitare, tres, cajón, trompette |
| G2G (5 styles : `SonMn23`, `SonMn32`, `L_MONTUN`, `SonMed`, `SonSlow`) | 20 | basse 4 988 | juste | basse, piano/guitare, batterie, percussions, clave |
| Arch. « salsa » (proxy) | 12 | basse 975 | juste (proxy) | idem, hors clave |
| LMD « salsa » (proxy) | 6 | 418–701 | juste (proxy) | idem |
| GMD `afrocuban` (proxy : étiquette générique) | 3 | batterie 278 | juste | kit |
| Tempo : Extended Ballroom salsa, Salsa beat dataset | 47 / 124 | — | tempo seul | — |

- **Tempo** (mesuré, noires) : IEMP 136 / 171 / 212 (cycles de 4 morceaux de son ; le morceau de rumba : 231) ; G2G par style 131 / 145 / 168 (n = 5 : 125, 140, 145, 165, 170) ; Arch. salsa 96 / 152 / 183 ; Extended Ballroom salsa 99 / 184 / 200 ; GMD 105 / 105 / 123. Salsa beat dataset 65 / 90 / 104 (blanche).
- **Clave** : IEMP 2-3 sur les morceaux 1 et 5, 3-2 sur les morceaux 2 et 4 (annotation : le morceau 4 est **3-2** dans les positions annotées alors que la fiche de l'archive dit 2:3 ; je suis les positions), rumba 3-2 (morceau 3) ; G2G : 14 fichiers 2-3 et 4 fichiers 3-2 sur 20 (`SonMn32` → 3-2, `SonMn23` → 2-3 ; `L_MONTUN`, `SonMed`, `SonSlow` livrés en 2-3), 2 fichiers (section B) sans clave. **Forme** : son partout sauf le morceau 3 d'IEMP (rumba : 3ᵉ coup décalé).
- **Basse** (IEMP, cycle de 16 croches aligné 3-2, pos. 0-7 = mesure 1, 8-15 = mesure 2 ; pas moteur = 2 × pos mod 8) : probabilité par croche `[.19 .15 .25 .64 .44 .07 .87 .12 | .17 .05 .15 .65 .46 .06 .86 .17]` ⇒ **« et » de 2 (pas 6) 0,64–0,65 ; temps 4 (pas 12) 0,86–0,87 ; temps 3 (pas 8) 0,44–0,46 ; temps 1 (pas 0) 0,17–0,19 ; « et » de 4 (pas 14) 0,12–0,17**. Motifs : `...x..x....x..x.` (cycle, pas 6 et 12 par mesure) 13,7 % ; `....x.x.....x.x.` 10,3 %. G2G : pas 6 0,78, 12 0,74, **14 0,64**, 4 0,49, 0 0,28 ; motifs `..x.x.x.....x.x.` 6 %, `......x.....x.x.` 5 % ; **anticipation** (pas 14 sans pas 0 à la mesure suivante) 85 % ; registre p50 37 ; vélocité 88.
- **Comping** : G2G piano/guitare, motif **`..x.x.x...x.x.x.` 23 % (20 p sur 20)** puis `..x.x.x...x.x...` 9 %, `x.x.x.x...x.x.x.` 9 % : croches syncopées sur 2-4-6, 10-12-14 (le « guajeo » en croches du montuno), 0,60 d'attaques hors temps, 0,13 d'anticipation (dernière croche), vélocité 71. IEMP (non hauteur) : guitare espagnole attaque presque toutes les croches (`xxxxxxxxxxxxxxxx` 8 % des cycles, 0,40–0,91 par croche), tres plus clairsemé (9 attaques par cycle, pics sur les croches 3, 7, 11, 15 = « et » de 2 et de 4, 0,74–0,85).
- **Percussions** : IEMP **conga** `[.15 .75 .84 .50 .47 .84 .86 .78 | .21 .61 .93 .42 .31 .88 .86 .82]` (≈ 10 coups par cycle ; creux sur les temps 1 et 3, plein sur les contretemps) ; **cloche** en montuno `[.89 .14 .46 .44 .78 .12 .40 .48 | .72 .03 .46 .14 .84 .09 .33 .52]` (temps 1 et 3 de chaque mesure + croches variables : aucun motif ne dépasse 1,7 % des cycles) ; **bongo** 10 coups par cycle, sans motif fixe. G2G : conga `....x.......x.x.` 42 % (pas 4, 12, 14) ; cloche `x.......x.......` 88 % (pas 0, 8) ; clave `....x...x.......` / `x.....x.....x...` (2-3) ; bongo `x.x...x.x.x.....` 33 % ; güiro `x...x.x.x...x.x.` 96 %.
- **Batterie** : G2G kit quasi absent (grosse caisse 0,56 par mesure, 65 % de mesures sans ; charleston fermé/pédale 3,1 + 3,6 par mesure) ; GMD afrocuban (3 fichiers, 2 batteurs) : ride 3,4 + cloche de ride 2,3 par mesure, grosse caisse `...x..x....x..x.` 9 % (pas 3, 6, 11, 14), caisse claire 5,7 par mesure (pas 3-5-7-9-13), vélocités humaines kick 38, snare 47, ride 71, cloche de ride 91.
- **Valeurs clés pour le profil** (voir § 6) : tumbao pas **6 + 12** (cœur ; 0,65 / 0,86), pas 14 **rare** pour le son traditionnel (0,15) et courant pour le style d'éditeur (0,64) ; clave 2-3 ≈ 3-2 (poids égaux chez les humains).

### 5.2 `cha_cha`

| Source | Pièces | Mesures | Fiabilité |
|---|---:|---:|---|
| G2G (12 styles : `ZZCHACHA`, `ChaGuiro`, `ChaFor2`, `GuitCha`, `Cha_Mod1`, `L_50CHA`, `L_CHANEW`, `LJ_Cha`, `L_JAZCHA`, `ChaSals`, `L_SONCHA`, `CHACHA_G`) | 60 | basse 11 146 | juste |
| Arch. (titres « cha cha », « chacha ») | 16 | basse 946, comping 1 000, batterie 1 257 | juste |
| LMD (1), LMD clean (1) | 1 + 1 | 128 / 121 | peu |
| Extended Ballroom Chacha (tempo) | 455 | — | tempo seul |

- **Tempo** : G2G par style 116 / 128 / 140 (n = 12) ; Arch. 121 / 126 / 134 (n = 16) ; Extended Ballroom **120 / 124 / 124** (n = 455, doublons exclus). Plan 108–128 : le bas (108–115) n'est mesuré nulle part, le haut (128–140) l'est.
- **Clave** : **aucune** (0 détection sur 60 G2G, 16 Arch., 2 LMD).
- **Basse** (G2G) : motif **`x.....x.x.....x.` 18 %** (pas 0, 6, 8, 14 ; 38 p), `x...x.x.....x.x.` 12 %, `x.....x.x...x...` 8 % (pas 0, 6, 8, 12) ; Arch. : `x.....x.x...x...` **25 %** (7 p), `x.....x.x.....x.` 17 % : **temps 1, « et » de 2, temps 3, puis 12 ou 14**. Pas 0 : 0,85–0,93 (le un est joué, contrairement au tumbao du son), pas 6 : 0,80–0,88, pas 8 : 0,54–0,77, pas 12 : 0,56–0,67 ; anticipation (14 sans 0 suivant) 21 % (G2G), 2 % (Arch.) ; vélocité G2G 80.
- **Comping** : G2G `x...x...x.x.x...` 11 %, `x.x...x.x.x...x.` 10 %, `x...x...x...x...` 8 % ; « montuno à croches régulières » **non confirmé** : l'accent est plutôt sur les temps (pas 0, 8 à 0,9 ; 0,49 d'attaques hors temps) ; Arch. : 16 % de mesures à un seul accord sur le temps 1 ; vélocité G2G 65.
- **Percussions** (G2G) : **güiro** `x...x.x.x...x.x.` **79 %** (pas 0, 4, 6, 8, 12, 14 ; 14 p ; 89 % de figures en croches) ; **cloche** `x...x...x...x...` 26 % (quarts ; 29 % des mesures en noires ; autres mesures `x...x...x.x.x...`) ; conga `....x.......x.x.` 28 % (pas 4, 12, 14) ; bongo `x.x...x.x.x.....` 21 % ; maracas `..xx..xx..xx..xx` 96 % ; cabasa `x...x...x...x...`. Arch. : cloche `x...x...x...x...` 38 % (quarts 38 %), güiro 52 % `x...x.x.x...x.x.`, bongo/maracas/conga en croches pleines `x.x.x.x.x.x.x.x.` (58 / 33 / 32 %).
- **Batterie** (G2G) : ride/charleston en croches 68 %, en noires 31 % ; grosse caisse `x.....x.x.....x.` 15 % des mesures **non vides** (pas 0, 6, 8, 14, comme la basse) mais 54 % des mesures sans grosse caisse ; cross-stick 1,4 par mesure (`x...x...x...x...` 47 % des mesures à cross-stick) ; vélocités G2G : charleston 69, kick 68, snare 71, cross-stick 85, cloche de ride 100.

### 5.3 `bolero`

| Source | Pièces | Mesures | Fiabilité |
|---|---:|---:|---|
| G2G (4 styles : `BOLERO1`, `Bolero2`, `Bolero3`, `L_Bolero`) | 16 | basse 3 939 | juste |
| Arch. | 8 | basse 507, comping 444, batterie 436 | juste |
| LMD (4 : 3 titre, 1 tag) / LMD clean (2) | 4 / 2 | 374–380 / 87–159 | juste / peu |
| Extended Ballroom Rumba (proxy « rumba de salon », tempo seul) | 470 | — | proxy |

- **Tempo** : G2G par style 91 / 105 / 105 (85, 105, 105, 105) ; Arch. 72 / 101 / 117 ; LMD 81 / 102 / 118 ; Extended Ballroom rumba 88 / 100 / 100. **Plan 68–92 : sous les mesures** (seul le bas des Arch. et une pièce G2G à 85 y entrent).
- **Clave** : **aucune** (0 sur 16 G2G ; 1 pièce LMD en 2-3 sur 4, titre « Lia (Bolero) » [INFERENCE] arrangement salsa).
- **Basse** : G2G **`x.....x.x...x...` 38 %** (16 p sur 16 : pas 0, 6, 8, 12), `x.....x.x.....x.` 17 %, `x.....x.x...x.x.` 9 % ; pas 0 0,95, 6 0,82, **8 0,83**, 12 0,67 : **ce n'est pas « 1 et 3 »** (plan) : le « et » de 2 est aussi joué à 0,82 (bolero cubain). Arch. : `x.....x.x...x...` 18 % (2 p) ; LMD : `x.x.x.x.x.x.x.x.` 25 % (croches pleines, 2 p). Anticipation 9 % (G2G), 2 % (LMD). Vélocité G2G 73.
- **Comping** : G2G **arpégé** : probabilité d'**attaques > 1 par pas** sur 0, 2, 6, 10, 12, 14 (1,12–1,31 : plusieurs attaques par croche = notes décalées d'un accord arpégé), motif `x.x.x.x.x.x.x.x.` 15 % (14 p), vélocité **56** (la plus basse des sous-styles : comping doux) ; Arch. 1,39 attaque au temps 1 (même signe).
- **Percussions** (G2G) : **bongo martillo** : `x.x...x.x.......` 47 % (4 p) ; maracas `..x.x..xx...x..x` 60 % (vélocité 36) ; cloche clairsemée `....x.....x.....` 77 % (pas 4 et 10) ; conga `....x.....x.x.x.` 32 % ; güiro 3,2 coups par mesure. Arch. : bongo en noires (`quarters` 93 %), güiro `x...x.x.x...x.x.` croches, maracas.
- **Batterie** : G2G ride 3,2 + cloche de ride 0,6 par mesure, charleston fermé 2,2 + pédale 2,5 ; grosse caisse `x.....x.x.......` 57 % des mesures non vides (pas 0, 6, 8) ; caisse claire 0,17 par mesure (quasi absente ; balais **non distincts** dans le MIDI : ni balais ni baguettes ne sont mesurables) ; vélocités G2G kick 65, charleston 61, ride 72.

### 5.4 `mambo`

| Source | Pièces | Mesures | Fiabilité |
|---|---:|---:|---|
| G2G (8 styles : `MAMBO`, `Mambo7`, `MamboSal`, `MambSal`, `L_MAMBO6`, `L_TITO`, `L_HAVANA`, `L_MAMBOJ`) | 32 | basse 7 941 | juste |
| Arch. | 19 | basse 1 129, comping 1 077, batterie 1 418 | juste |
| LMD (6 : 5 titre, 1 titre + tag) / LMD clean (2) | 6 / 2 | 350–576 / 92–153 | juste / peu |

- **Tempo** : G2G par style 108 / 160 / 218 (n = 8 : 90, 115, 120, 145, 175, 185, 210, 235) ; Arch. 106 / 120 / 174 ; LMD 118 / 151 / 175. Plan 160–200 : le plan retient la moitié haute ; **le mambo mesuré est bimodal** (≈ 90–145 « mambo lent/jazz », 175–235 « mambo salsa »). Voir § 3 pour le comptage.
- **Clave** : aucune dans 24 fichiers G2G sur 32, 19 Arch., 6 LMD ; **8 fichiers G2G** (`L_TITO`, `L_MAMBOJ`) jouent la clave **2-3 sur une seule mesure de 16 pas** (forme son pour 4 fichiers, forme rumba pour 4 : ces styles comptent la clave au double du tempo, comme le guaguancó). Les 24 autres fichiers (`MAMBO`, `Mambo7`, `MamboSal`, `MambSal`, `L_MAMBO6`, `L_HAVANA`) n'ont pas de clave détectée. Le rôle « claves » (GM 75) est présent dans 11 fichiers (`..x.x...x..x..x.` 31 %, `..x.x...x..x...x` 28 % des mesures à claves) : les 8 ci-dessus et 3 autres dont la clave n'atteint pas le seuil du détecteur [INFERENCE : non vérifié fichier par fichier].
- **Basse** (G2G) : `x.......x...x...` **15 %** (pas 0, 8, 12 ; 21 p), `...x..x....x..x.` 10 % (pas 3, 6, 11, 14 : le tumbao « syncopé » du mambo), `x.....x.x...x...` 10 % ; anticipation 57 % ; Arch. : `x..x..x.x..x..x.` 15 % (4 p) ; pas 14 0,41 (G2G) / 0,82 (Arch.). Vélocité 89.
- **Comping** (G2G) : attaques hors temps **0,68** (la plus haute après songo) ; motifs `x...x...x.x.x.x.` 8 %, `..x...x.x...x...` 5 %, `.xxx.x.x.xxx.x.x` 4 % ; vélocité 61 ; « montuno dense » : 7 % de mesures à 16 attaques (`xxxxxxxxxxxxxxxx` 3 %).
- **Percussions** (G2G) : **conga** `x.x.x.x.x.x.x.x.` 36 % (16 p) ; **cloche** variable : `..xx..xx..xx..xx` 21 %, `x...x...x.x...x.` 14 %, noires seulement 10,6 % des mesures (**la « cloche de mambo sur les temps » du plan n'est pas la figure dominante**) ; güiro `x..xx..xx..xx..x` 84 % (7 p) ; maracas `xxxxxxxxxxxxxxxx` 24 % ; **timbale** : 2 coups par mesure, pas 10 et 14 ; bongo `x.x.....x.x.....` 17 %. Arch. : cloche `x...x...x...x...` 31 %, maracas `xxxxxxxxxxxxxxxx` 56 %.
- **Batterie** : G2G sans grosse caisse (kick 0,0), charleston en noires 72 %, toms 0,7 par mesure ; Arch. : kick 2,7 + snare 1,2 + ride 2,0 + crash 1,1 par mesure (batterie de pop, non « latine »).

### 5.5 `songo`

| Source | Pièces | Mesures | Fiabilité |
|---|---:|---:|---|
| GMD `latin/brazilian-songo` (batteurs 5 et 8, kit TD-11) | 5 | batterie 449 | juste |
| G2G (3 styles : `Songo3`, `Songo4`, `L_SONGO`) | 12 | basse 2 988 | juste |

- **Tempo** : GMD **115 / 120 / 120** (112, 120, 120, 120, 120) ; G2G par style 118 / 170 / 202 (n = 3 : 105, 170, 210). Plan 100–130 : accord avec le GMD et `L_SONGO`.
- **Batterie (GMD, la meilleure donnée de ce rapport : humaine, non quantifiée, mais kit électronique sans percussion latine)** : probabilité par pas sur 449 mesures : **grosse caisse sur les pas 3, 6, 11, 14 à 0,95–1,02**, plus 0 (0,44) et 8 (0,28) ; **caisse claire en cascara : pas 1 (0,52), 2 (0,47), 3 (1,03), 5 (0,98), 7 (0,87), 9 (0,86), 11 (0,80), 13 (0,93), 15 (0,69)** (≈ 9,6 coups par mesure : « caisse claire en cascara » confirmée) ; **charleston à la pédale sur les noires (pas 0, 4, 8, 12 : 0,82–0,92)** et sur 2, 6, 10, 14 (0,27–0,38) ; ride 2,7 + cloche de ride 1,4 par mesure (cloche sur 0, 4, 8, 12 à 0,28–0,41) ; toms 1,7. Motif de grosse caisse `...x..x....x..x.` 26,5 % (3 p) et `x..x..x.x..x..x.` 23 %. Vélocités (TD-11) : kick 55, snare 61, ride 75, cloche de ride **111**, charleston pédale 73, cross-stick 46. Rapport de swing 0,49 (droit) sur 4 fichiers sur 5.
- **Basse** (G2G) : `......x...x.x.x.` 19 % (pas 6, 10, 12, 14 ; 8 p), `x.....x...x.x.x.` 13 % ; temps 1 rare (0,28), pas 14 0,72 ; anticipation 78 % ; vélocité 86 : « basse plus libre » du plan **confirmée** (motifs variables, temps 1 non joué).
- **Percussions** (G2G) : conga `x.x.x.x.x.x.x.x.` 32 % ; cloche `x.......x.......` 38 % ; güiro `x..xx..xx..xx..x` 88 % ; timbale `......x...x.x.x.` 20 % ; cross-stick `x...x...x...x...` 94 %.

### 5.6 Autres sous-styles (sources minces, un seul éditeur sauf mention)

| Sous-style | Source | Pièces / mesures | Fiabilité | Valeurs mesurées |
|---|---|---|---|---|
| `guajira` | G2G `Guajira1`, `Guajir2` ; Arch. 2 | 20 / 1 241 ; 2 / 78 | juste ; peu | tempo 121 / 125 / 129 (styles) ; basse `x.....x.x.....x.` 30 % ; comping `x.x.x.x.x.x.x.x.` 39 % (vélocité 54) ; **clave 2-3** sur 8 fichiers (`Guajir2`), cloche `x...x...x...x...` 81 % |
| `guaracha` | G2G `Guara23`, `Guara32`, `L_GUARCH` | 12 / 2 980 | juste | tempo 182 / 190 / 198 ; basse pas 6 0,86, 12 0,54, 14 0,59, **temps 1 0,15** ; anticipation 96 % ; clave **3-2** sur 6 fichiers ; cloche `x.......x.......` 95 % ; güiro `x.....x.x.....x.` 97 % |
| `timba` | G2G `Timba` | 4 / 993 | juste (un style) | tempo 200 ; basse `x...x.....x.....` 26 % ; comping `..x.x.x...x...x.` 17 % ; pas de clave détectée |
| `mozambique` | G2G `MozCuba`, `MozNYC` | 8 / 1 996 | juste (2 styles) | tempo 118 ; basse `...xx..x.x.x..x.` **47 %** (pas 3, 4, 7, 9, 11, 14), **pas 6 : 0,02** ; cloche `x...x...x...x...` 42 % ; clave **2-3 sur une mesure** (forme rumba) pour `MozCuba` (2 fichiers), aucune pour `MozNYC` |
| `rumba` (guaguancó) | G2G `GuagFok`, `GuagMod` ; IEMP morceau 3 ; GMD `rhumba` | 8 / 1 993 ; 1 morceau (220 cycles) ; 1 / 104 | juste ; peu ; peu | tempo 102 (G2G), cycle IEMP 2,08 s = 231 BPM ; **clave rumba 3-2 jouée sur une seule mesure de 16 pas dans 8 fichiers sur 8** (`x..x...x..x.x...`, 96 % des mesures ; F1 mesuré dans le JSON) ; basse `x..x..x.....x..x` 15 % ; GMD rhumba : kick pas 3, 6, 11 (0,65, 0,57, 0,43), cross-stick sur les temps (0,40) |

## 6. Valeurs exploitables par P1 (mesuré ; `[INFERENCE]` = proposition)

Tempos (noires, § 3) — plage mesurée par source, puis plage proposée pour `meter.min_bpm..max_bpm` du sous-style :

| Sous-style | IEMP / réel | G2G (par style) | Arch. / LMD (p10-p90) | Tempo seul | Plan 021 | Proposition [INFERENCE] |
|---|---|---|---|---|---|---|
| son | 136–212 (cycles) | 131–168 | 96–183 | salsa 99–200 (ballroom) | 95–125 | 105–170, centre 135 : **le plan couvre à peine le bas** ; GMD kit à 105–128 reste le plancher |
| cha_cha | — | 116–140 | 121–134 | 120–124 | 108–128 | 112–135, centre 125 |
| bolero | — | 91–105 | 72–117 | rumba de salon 88–100 | 68–92 | **80–110**, centre 100 : plan trop lent |
| mambo | — | 108–218 | 106–174 | — | 160–200 | 120–200, deux modes (≈ 120–145 et 175–200) |
| songo | — | 118–202 | — (GMD 115–120) | — | 100–130 | 105–130 (GMD) ; au-delà seulement pour un « songo rapide » de style d'éditeur |
| guaracha / timba | — | 182–198 / 200 | — | — | — | 180–200 |

Motifs (pas d'une mesure de 16 ; fréquence mesurée) :

| Sous-style | Basse | Comping | Percussion et batterie | Clave |
|---|---|---|---|---|
| son | **6 + 12** (humain 0,65 / 0,86), 14 rare (0,15) ; éditeur : `..x.x.x.....x.x.` | `..x.x.x...x.x.x.` 23 % (éditeur) ; guitare espagnole en croches pleines (humain) | conga 4, 12, 14 ; cloche 0 et 8 ; güiro `x...x.x.x...x.x.` ; **kit GMD** : kick 3, 6, 11, 14 | 2-3 ou 3-2, **poids égaux** (humain 2/2 ; éditeur 14/4 en 2-3 par défaut) |
| cha_cha | `x.....x.x.....x.` 18 % ; `x.....x.x...x...` 8–25 % ; **temps 1 joué (0,85–0,93)** | `x...x...x.x.x...` 11 % ; accent sur les temps | **güiro `x...x.x.x...x.x.` 79 %** ; cloche en noires `x...x...x...x...` ; conga 4, 12, 14 ; maracas `..xx..xx..xx..xx` ; cross-stick | aucune |
| bolero | `x.....x.x...x...` 38 % (pas 0, 6, 8, 12) | arpégé (> 1 attaque par pas), vélocité 56 | bongo martillo `x.x...x.x.......` ; maracas `..x.x..xx...x..x` ; ride 3,2 par mesure ; kick `x.....x.x.......` | aucune |
| mambo | `x.......x...x...` 15 % ; `...x..x....x..x.` 10 % | dense, 0,68 hors temps | conga `x.x.x.x.x.x.x.x.` ; güiro `x..xx..xx..xx..x` ; cloche **variable** (noires 11 % des mesures) | aucune pour 6 styles sur 8 ; 2-3 sur une mesure pour `L_TITO` et `L_MAMBOJ` |
| songo | `......x...x.x.x.` 19 %, temps 1 rare | `..x.x.x...x...x.` | **GMD : kick 3, 6, 11, 14 ; snare 3, 5, 7, 9, 11, 13 ; pédale 0, 4, 8, 12** ; cloche de ride 111 | aucune |

Vélocités mesurées (moyenne ; G2G sauf mention) : basse son 88, cha-cha 80, bolero 73, mambo 89, songo 86 ; comping son 71, cha-cha 65, bolero **56**, mambo 61, songo 67 ; conga 96 / 76 / 68 / 83 / 77 ; cloche 99 / 62 / 77 / 75 / 70 ; GMD songo : kick 55, snare 61, ride 75, cloche de ride 111. Peak d'enveloppe IEMP (échelle propre à chaque instrument, pas MIDI) : basse 0,53, cajón 0,51, trompette 0,36, guitare 0,35, cloche 0,31, conga 0,31, bongo 0,22, tres 0,20, clave 0,09.

**Tumbao anticipé (part des mesures de basse, grille de 16)** — pas 0 / 6 / 12 / 14 ; anticipation = pas 14 joué et pas 0 absent à la mesure suivante :

| Source | Pas 0 | Pas 6 | Pas 12 | Pas 14 | Anticipation |
|---|---:|---:|---:|---:|---:|
| IEMP son (humain, croches de 2 mesures) | 0,17–0,19 | 0,64–0,65 | 0,86–0,87 | 0,12–0,17 | — |
| G2G son | 0,28 | 0,78 | 0,74 | 0,64 | 0,85 |
| G2G songo / guaracha | 0,28 / 0,15 | 0,60 / 0,86 | 0,55 / 0,54 | 0,72 / 0,59 | 0,78 / 0,96 |
| G2G cha-cha / bolero | 0,85 / 0,95 | 0,80 / 0,82 | 0,56 / 0,67 | 0,71 / 0,40 | 0,21 / 0,09 |
| Arch. cha-cha / mambo | 0,92 / 0,95 | 0,88 / 0,81 | 0,67 / 0,55 | 0,42 / 0,82 | 0,02 / 0,03 |

## 7. Ce qui reste règle de métier faute de source

- **Cloche (campana / cencerro)** : ni IEMP (une seule cloche par morceau, motif variable) ni G2G (un style éditeur) ne donnent une figure unique par sous-style ; la figure « cloche de mambo sur les temps » du plan n'est pas la dominante mesurée (§ 5.4).
- **Balais** pour le bolero : aucun MIDI ne distingue balais et baguettes ; le GMD n'a aucun balai.
- **Montuno de piano** : les voicings (hauteurs) ne viennent d'aucune source ouverte ; seuls les rythmes (G2G, IEMP) sont mesurés. Pas de **cuivres** mesurés (trompette IEMP : 5 attaques par cycle, sans hauteur).
- **Mambo** : la batterie de mambo n'est mesurée par aucune source (G2G : kit presque vide ; Arch. : batteries de pop).
- **Sens de clave par air** : le sens (3-2 / 2-3) d'un fichier est une convention (§ 2) ; le poids égal 2-3 / 3-2 est celui d'IEMP (n = 4), pas d'un corpus.
- **Guajira, guaracha, timba, mozambique, guaguancó** : un ou deux styles d'éditeur seulement ; pas de source humaine hors IEMP.
- **Tempo « idéal »** : les plages du § 6 sont des propositions ; le comptage (noire / blanche) relève du propriétaire.

## 8. Décisions et limites (pour le propriétaire)

- **Pas de téléchargement bloqué contourné** : Full Partituras (robots.txt) n'est pas aspiré ; MetaMIDI et GigaMIDI sont restreints ; Discover MIDI (29,4 Go, métadonnées dans le tar) non téléchargé.
- **Groove2Groove est la source dominante** (voir § 4) ; ses styles sont des **conceptions d'éditeur** : bonnes pour les motifs, **inutilisables pour le micro-timing** (quantifié) et pour des vélocités « humaines ». Cela confirme que les motifs de P1 doivent venir d'**au moins deux** sources : accord G2G × IEMP (son), G2G × Arch. (cha-cha, bolero, mambo), GMD × G2G (songo).
- **L2 lit la même archive** (`styles/sources/groove2groove.py` sur `wquintal/021-l2-banque`) : mes lecteurs (`latin_pool.groove2groove`) n'y touchent pas ; à la fusion, le manifeste `corpus/groove2groove/` est celui de L2.
- `afrocuban.json` (S1) et les manifestes S1 (`lmd`, `msd-genres`, `gmd`) ne sont **pas** réécrits. Nouveaux manifestes : `corpus/{lmd-clean,msd-metadata,iemp-css,extballroom,salsa-beats,midi-archives}/{manifest.jsonl,VERSION}` ; SHA256 des fichiers simples **épinglés au premier téléchargement** (2026-12-06), confrontés au MD5 publié pour `salsa-beats`.
- Distance sous-style ↔ référence (critère d'acceptation du plan, § « Observable ») : hors de L1, à mesurer par L3 / P1 contre ces JSON.

## 9. Corrections de la référence (021/P3, mambo)

Trois défauts trouvés en diagnostiquant le mambo ; les références afro-cubaines ont été remesurées (`make afrocuban-measures`, reproductible octet pour octet avant correction).

1. **Titres de variété** : sur 27 pièces non Band-in-a-Box du mambo, 9 portaient le mot « mambo » sans être un mambo : « Mambo No. 5 » de Lou Bega et ses reprises (cinq fichiers : trois de LMD, un de LMD clean, un des archives ; une seule œuvre pop), « (Mucho Mambo) Sway » de Shaft (remix dance), « Mambo » d'Helena Paparizou (pop), « mambo_house » (house), « Mambo Chillum » (nom d'artiste, titre « Intro »). Elles sont exclues par `EXCLUDED_TOKENS` (titres précis, pas un genre). **LMD disparaît du mambo** (ses six pièces étaient de la variété) ; restent Groove2Groove (32 pièces, 8 styles), les archives (17, dont un tiers de MIDIMAN `MAMBO-n` et des medleys ; « Hey Mambo », « Mardi Gras Mambo », « Mambo Italiano » restent, titre seul, non vérifié) et LMD clean (1, « peu »).
2. **Tempo** : les styles Band-in-a-Box dont la clave tient en **une** mesure (`L_TITO`, `L_MAMBOJ`, et guaguancó, mozambique) comptent la clave au double du tempo (§ 3) ; leur tempo d'éditeur (90, 115) n'avait pas été converti. Il l'est (×2 : 180, 230 ; rumba 102 → 204, IEMP 231). Le mambo Groove2Groove sort à 122 / 182 / 235 (p10 / p50 / p90), bimodal : 120–145 (MAMBO, L_HAVANA, archives) et 175–235. Appliqué aux seules pièces Groove2Groove (un « 1 mesure » détecté sur des MIDI d'amateurs est un artefact : 366 BPM).
3. **Accords de Groove2Groove** : les accords étaient **inférés** des notes (gabarits) alors que l'archive livre les grilles ABC (`charts/<split>/abc`). Sur une pièce vérifiée, la basse joue la fondamentale de la grille au premier temps dans 226 mesures sur 226 ; l'inférence ne la retrouvait que dans 60 % des fenêtres, et la mesure « degrés de la basse au premier temps » donnait « fondamentale 12 % » **pour tous les styles Band-in-a-Box à l'identique** (bruit de l'inférence). Les accords viennent désormais de la grille (0 symbole non analysé sur 300 grilles) : fondamentale au premier temps 100 %, tierce présente dans le comping 17 → 47 % (mambo). Toutes les références afro-cubaines à source G2G changent (basse et comping seulement), les autres profils de la banque (`afrocuban.json`, L2) ne sont pas remesurés.

