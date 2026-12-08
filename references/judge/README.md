# Juge externe : ce qu'un modèle entraîné sur de la musique réelle entend dans le moteur (021, L4)

Tâche **L4** de `harmonium/specs/021-sous-styles/plan.md`. Les mesures de L1–L3 comparent le moteur à notre banque (nos propres
mesures, nos propres seuils). Ici la source est **externe** : un classifieur de style entraîné sur des disques réels (Discogs),
qui n'a jamais vu un profil ni une mesure du dépôt. Pour chaque (profil, sous-style) il dit si le moteur « passe » pour le
style visé, ce qu'il entend à la place, et la couche (basse, accords, batterie, percussions latines) qui pèse.

Moteur `34cd3a6` (TUNING 37), classifieur `mtg-upf/discogs-maest-30s-pw-129e` (révision `e5d670316c`), 16 graines × 32 mesures par (profil, sous-style),
hors ligne, **sans jamais jouer de son** (MIDI et WAV temporaires ; seuls les plongements et les probabilités sont conservés).
Mesures détaillées : un `<cible>.json` par style dans ce dossier ; interprétation et recommandations : [`LECTURE.md`](LECTURE.md).
Fournisseur et licences : [`manifest.json`](manifest.json).

**Comment lire le tableau.** `P(cible)` est la probabilité (sigmoïde, le modèle est multi-étiquette) du style visé, moyenne des
fenêtres de 30 s puis des graines ; elle est **basse partout** parce que le modèle ne voit que de la basse, des accords et de la
batterie rendus par une SoundFont : il n'a ni voix, ni mélodie, ni prise de son. La colonne qui compte est le **ratio
calibré** : la même mesure sur des pièces de **notre banque rendues avec la même chaîne** (mêmes programmes, mêmes contrôleurs, même
SoundFont) donne la barre à atteindre à timbre égal. Le verdict compare le moteur à cette barre, pas à 1.


## Synthèse

| style | P(cible) moteur | rang médian /400 | P(cible) références (médiane) | ratio calibré [IC90] | ratio famille | verdict | le modèle entend (P moyenne) | couche en cause | champ de profil |
|---|---:|---:|---:|---:|---:|---|---|---|---|
| `gmd_afrocuban` / **son** | 0.08 % ± 0.2 % | 248 | 17.7 % (n = 10) | 0.005 [0.001 ; 0.025] | 0.04 | **échoue** | Downtempo 0.36, Future Jazz 0.24, Acid Jazz 0.20 | percussions latines (canal 9 hors kit) (sous-contributrice) | `dynamics.toml → percussion_intensity`, `percussion.toml → patterns`, `percussion.toml → phrases` |
| `gmd_afrocuban` / **cha_cha** | 10.7 % ± 14.8 % | 20 | 0.6 % (n = 16) | 18.181 [3.247 ; 59.571] | 16.61 | **non concluant** | Easy Listening 0.17, Latin Jazz 0.13, Soundtrack 0.11 | — | — |
| `gmd_afrocuban` / **bolero** | 0.4 % ± 0.8 % | 156 | 0.10 % (n = 14) | 3.810 [1.011 ; 10.564] | 1.99 | **non concluant** | Experimental 0.19, Ambient 0.14, Easy Listening 0.13 | — | — |
| `gmd_afrocuban` / **mambo** | 0.1 % ± 0.10 % | 166 | 0.08 % (n = 16) | 1.641 [0.677 ; 6.462] | 0.83 | **non concluant** | Experimental 0.17, House 0.13, Downtempo 0.10 | — | — |
| `gmd_afrocuban` / **songo** | 0.5 % ± 0.7 % | 102 | 4.2 % (n = 9) | 0.122 [0.051 ; 0.676] | 0.26 | **échoue** | Future Jazz 0.28, Downtempo 0.23, Deep House 0.21 | percussions latines (canal 9 hors kit) (sous-contributrice) | `dynamics.toml → percussion_intensity`, `percussion.toml → patterns`, `percussion.toml → phrases` |
| `gmd_latin_brazilian_bossa` | 1.1 % ± 0.9 % | 54 | 1.7 % (n = 16) | 0.648 [0.409 ; 1.213] | 0.35 | **limite** | Downtempo 0.46, Future Jazz 0.36, Acid Jazz 0.14 | indéterminée | — |
| `gmd_latin_brazilian_samba` | 0.7 % ± 0.6 % | 100 | 0.2 % (n = 16) | 3.781 [0.899 ; 9.092] | 1.53 | **non concluant** | Soundtrack 0.16, Downtempo 0.13, Experimental 0.12 | — | — |
| `gmd_latin_brazilian_baiao` | 0.02 % ± 0.02 % | 318 | 0.8 % (n = 4) | 0.024 [0.013 ; 0.038] | 0.02 | **échoue** | Downtempo 0.30, Experimental 0.23, Leftfield 0.19 | accords (sous-contributrice) | `profile.toml → accompaniment.chords.comping`, `profile.toml → accompaniment.chords.default_pattern`, `profile.toml → accompaniment.chords.patterns` |
| `gmd_reggae` | 2.3 % ± 1.8 % | 29 | 0.6 % (n = 16) | 3.595 [1.223 ; 10.504] | 2.80 | **non concluant** | Experimental 0.13, Alternative Rock 0.11, Ambient 0.10 | — | — |

Décompte : 1 limite, 3 échoue, 5 non concluant.

## Méthode

**Classifieur.** MAEST (Alonso-Jiménez et al., ISMIR 2023, arXiv:2309.16418), `discogs-maest-30s-pw-129e`, 400 styles Discogs
(`genre_discogs400`, la même taxonomie que Discogs-EffNet). Choisi plutôt qu'Essentia/EffNet-ONNX : aucune roue Essentia avec
TensorFlow pour macOS arm64, et le prétraitement ONNX d'EffNet se réécrit à la main (risque de décalage silencieux) ; MAEST
s'installe avec `transformers` et `torch` et son prétraitement est celui du dépôt du modèle. Licence CC BY-NC-SA 4.0 : usage de
recherche interne, aucun poids redistribué. Fenêtres de 30 s, pas de 15 s ; un clip plus court est bouclé. Probabilité = sigmoïde
des logits, moyennée sur les fenêtres ; rang = rang parmi les 400 styles (1 = premier).

**Chaîne de rendu (identique pour le moteur et les références).** MIDI → `fluidsynth` 16 kHz, `GeneralUser-GS.sf2` (la banque du
moteur) → mono → gain pour un RMS fixe (−26 dBFS) → classifieur. Le MIDI du moteur est celui de `harmonium-cli --export
--record-midi --force-variant sous_style=<x>` (16 graines, 32 mesures) ; ses canaux sont accords = 1, basse = 2, percussion = 9.
Le **rendu natif** du moteur (`--record-wav`, OxiSynth) est classé aussi, comme contrôle de la chaîne : il ne sert pas au verdict.

**Références (timbre égal).** Pièces de la banque : sous-styles afro-cubains de L1 (`afrocuban-l1-classification.jsonl`),
styles de L2 pour bossa, samba, baião, reggae (confiance ≥ 0,90 ; 0,80 si la banque est trop étroite), 4/4, ≥ 16 mesures, avec
basse et batterie ; au plus 16 par style, au plus 2 par style d'éditeur Band-in-a-Box (4 si la banque en a moins de 8),
tourniquet entre sources. Chaque pièce devient un MIDI de 32 mesures (la fenêtre la plus dense ; bouclée si plus courte) avec
**ses seules trois couches** (basse, accords, batterie et percussions : la banque n'extrait pas la mélodie, qui est donc absente
des références, comme d'un backing sans mélodie) et **les programmes et contrôleurs du moteur pour ce profil**. Ce que la
référence garde de son origine, c'est le contenu musical (notes, rythme, vélocités, tempo), pas l'instrumentation. Une
grande part des références sont des sorties de Band-in-a-Box (Groove2Groove) : un éditeur, des motifs écrits, quantifiés (voir « Limites »).

**Score principal et verdict.** `ratio = P(cible) moyenne du moteur / P(cible) médiane des références rendues`. Intervalle à 90 % par
bootstrap (graines et références rééchantillonnées). Seuils, écrits dans `judge/score.py` :

| verdict | condition | pourquoi |
|---|---|---|
| passe | ratio ≥ 0.75 | le moteur reçoit au moins les trois quarts de ce qu'une pièce de la banque reçoit au même timbre ; marge plus étroite que la dispersion naturelle des références (rapport « une référence / médiane des autres », quartile bas indiqué par style) |
| limite | 0.35 ≤ ratio < 0.75 | entre un tiers et trois quarts : audible dans la zone du style mais nettement en dessous des références |
| échoue | ratio < 0.35 | moins d'un tiers : l'écart est plus grand que l'écart entre deux références ; le modèle entend autre chose |
| non concluant | rang médian de la cible sur les références > 50/400, ou AUC références du style contre références des autres styles < 0.65, ou < 4 références | la chaîne de rendu ne permet pas de juger ce style : le modèle ne reconnaît pas ses propres références. Ce n'est ni un succès ni un échec du moteur |

Les seuils sont posés *a priori* (trois quarts, un tiers), puis contrôlés sur la dispersion des références (colonne « quartile bas
du rapport » de chaque chapitre) ; ils ne sont pas ajustés pour obtenir un résultat. **AUC** : probabilité qu'une référence du style
reçoive un P(cible) supérieur à une référence d'un autre style (mêmes rendu et modèle) ; elle dit si la mesure *discrimine* avant de
dire si le moteur la remplit. « Le moteur dépasse x % des références d'autres styles » place le moteur parmi les négatifs.

**Diagnostic par couche.** Pour 8 graines (et les 8 premières références), une couche à la fois est retirée **du MIDI**
(notes seulement ; tempos, programmes, durée et gain inchangés) : basse (canal 2), accords (1), batterie (canal 9, numéros de note
du kit GM : grosse caisse, caisses claires, toms, charlestons, cymbales), percussions latines (canal 9, autres notes : congas,
claves, cloches, güiro, maracas…). Delta = coupée − complète, appariés par graine, en probabilité et en **logit** (le test porte sur
le logit : une probabilité de 0,0002 ne bouge presque plus). **Couche suspecte** : la coupure augmente le logit de la cible
(intervalle à 90 % > 0, ≥ 75 % des graines) **et** plus que sur les références rendues pareillement. À défaut, **couche
sous-contributrice** : celle dont le retrait coûte le moins au moteur par rapport aux références (écart ≥ 0,5 logit). Les champs de
profil viennent de l'index de L3 (`top_gaps` de la couche, profil entier : L3 n'a pas mesuré les sous-styles).

**FAD.** Plongement = moyenne des jetons de la dernière couche de MAEST (768 dimensions). Avec 10 à 16 clips par style, une FAD à
768 dimensions n'est pas estimable : les plongements sont projetés sur les 6 premiers axes d'une ACP ajustée sur tout le style, tirages
**par clip** ; plancher = deux moitiés de références ; le moteur est tiré à effectif égal. Rapport = FAD(moteur, références) / FAD(références,
références) : 1 = aussi près des références que celles-ci le sont entre elles. Valeur relative, jamais absolue.


## Résultats par style

### `gmd_afrocuban` · sous-style `son`

Cible : Latin---Son / Latin---Son Montuno ; proches acceptés : Cubano, Afro-Cuban, Salsa, Guajira, Guaracha. Verdict : **échoue** — ratio 0.00 < 0.35.

- **Moteur** (16 graines × 64 s, tempos [109, 111, 115, 123, 126, 140, 142, 144, 147, 151, 155, 159, 162, 163, 170] BPM) : P(cible) 0.08 % ± 0.2 % (min 0.00 %, max 0.6 %) ; rang de la cible médian 248/400 (meilleur 86, pire 370) ; avec les proches : P 2.1 %, rang médian 52.
- **Le modèle entend** (moyenne des graines) : Downtempo 0.36, Future Jazz 0.24, Acid Jazz 0.20, Experimental 0.18, Leftfield 0.17. Part des graines où le style est premier : Downtempo 62 %, Future Jazz 12 %, Acid Jazz 12 %.
- **Références rendues à timbre égal** (n = 10 ; sources {'groove2groove': 10} ; tempos [125, 140, 145, 165, 170] BPM) : P(cible) médiane 17.7 % (quartiles 3.9 %–21.2 %) ; rang médian 5 ; elles sont entendues : Salsa 0.54, Cha-Cha 0.28, Latin Jazz 0.28, Son 0.14, Bolero 0.12.
- **Calibration** : ratio 0.005 (IC90 0.001–0.025) ; le moteur dépasse 0 % des références ; AUC références du style contre références des autres styles 0.95 ; le moteur dépasse 58 % des références **des autres styles** (P(cible) médiane des négatifs 0.05 %) ; dispersion naturelle : quartile bas du rapport « une référence / médiane des autres » = 0.20.
- **Famille** (cible + proches, P = maximum) : moteur 2.1 %, références 59.6 % (médiane), ratio 0.04 ; AUC des références contre celles des autres familles 0.95 ; le moteur dépasse 77 % d'entre elles (n = 52).
- **Rendu natif du moteur** (OxiSynth, tel que le studio le joue) : P(cible) 0.2 %, rang médian 216, entendu : Downtempo 0.27, Experimental 0.18, Future Jazz 0.15 ; corrélation par graine avec la chaîne fluidsynth 0.96.
- **FAD** (ACP à 6 axes, 69 % de variance ; moteur 16 clips, références 10) : moteur contre références 1544 ± 142 ; plancher référence contre référence 365 ± 190 ; **rapport 4.2×** le plancher.

Diagnostic par couche (coupure d'une voix, mêmes graines ; Δ = coupée − complète) :

| couche | notes (graine 1) | Δ P(cible) moteur | Δ logit moteur [IC90] | graines où couper aide | Δ logit références (médiane, n) | verdict | entendu sans la couche |
|---|---:|---:|---:|---:|---:|---|---|
| basse | 148 | -0.0001 | +0.28 [-0.12 ; +0.70] | 50 % | -1.33 (n = 8) | — | Downtempo 0.29, Deep House 0.25 |
| accords | 520 | -0.0003 | +0.32 [-0.33 ; +0.94] | 62 % | -2.21 (n = 8) | — | Downtempo 0.44, Experimental 0.24 |
| batterie (kit GM) | 390 | +0.0003 | -0.30 [-0.80 ; +0.22] | 38 % | +1.01 (n = 8) | — | Experimental 0.19, Downtempo 0.13 |
| percussions latines (canal 9 hors kit) | 368 | -0.0003 | -0.53 [-1.23 ; +0.15] | 25 % | -3.29 (n = 8) | — | Downtempo 0.40, Future Jazz 0.32 |

**Couche en cause : percussions latines (canal 9 hors kit)** (sous-contributrice). Champs du profil : percussion.toml (`patterns`, `phrases`, `voices` : voix hors kit).
Écarts de L3 sur cette couche (profil entier, sans sous-style) : coups par mesure : ride_bell (3.26 contre 1.55 (gmd), écart 20.8).
Champs concernés : `dynamics.toml → percussion_intensity`, `percussion.toml → patterns`, `percussion.toml → phrases`, `percussion.toml → voices`.

### `gmd_afrocuban` · sous-style `cha_cha`

Cible : Latin---Cha-Cha ; proches acceptés : Mambo, Charanga, Pachanga, Boogaloo, Salsa, Cubano. Verdict : **non concluant** — le rang médian de la cible sur les références rendues est 66/400 (> 50) : le modèle ne reconnaît pas ce style sous ce timbre ; au niveau de la famille (cible + proches) : ratio 16.61, AUC contre les autres familles 0.66.

- **Moteur** (16 graines × 74 s, tempos [115, 116, 118, 119, 122, 127, 129, 130, 131, 133, 135] BPM) : P(cible) 10.7 % ± 14.8 % (min 0.3 %, max 54.1 %) ; rang de la cible médian 20/400 (meilleur 1, pire 99) ; avec les proches : P 11.1 %, rang médian 14.
- **Le modèle entend** (moyenne des graines) : Easy Listening 0.17, Latin Jazz 0.13, Soundtrack 0.11, Cha-Cha 0.11, Experimental 0.11. Part des graines où le style est premier : Easy Listening 31 %, Latin Jazz 6 %, Soundtrack 12 %.
- **Références rendues à timbre égal** (n = 16 ; sources {'lmd': 1, 'midi_archives': 8, 'groove2groove': 7} ; tempos [110, 114, 115, 122, 125, 126, 130, 132, 135] BPM) : P(cible) médiane 0.6 % (quartiles 0.1 %–3.5 %) ; rang médian 66 ; elles sont entendues : House 0.12, Latin 0.07, Dub 0.07, Experimental 0.07, Synth-pop 0.05.
- **Calibration** : ratio 18.181 (IC90 3.247–59.571) ; le moteur dépasse 88 % des références ; AUC références du style contre références des autres styles 0.66 ; le moteur dépasse 94 % des références **des autres styles** (P(cible) médiane des négatifs 0.2 %) ; dispersion naturelle : quartile bas du rapport « une référence / médiane des autres » = 0.18.
- **Famille** (cible + proches, P = maximum) : moteur 11.1 %, références 0.7 % (médiane), ratio 16.61 ; AUC des références contre celles des autres familles 0.66 ; le moteur dépasse 98 % d'entre elles (n = 52).
- **Rendu natif du moteur** (OxiSynth, tel que le studio le joue) : P(cible) 7.8 %, rang médian 30, entendu : Soundtrack 0.14, Easy Listening 0.14, Experimental 0.14 ; corrélation par graine avec la chaîne fluidsynth 0.96.
- **FAD** (ACP à 6 axes, 55 % de variance ; moteur 16 clips, références 16) : moteur contre références 667 ± 87 ; plancher référence contre référence 228 ± 100 ; **rapport 2.9×** le plancher.

Diagnostic par couche (coupure d'une voix, mêmes graines ; Δ = coupée − complète) :

| couche | notes (graine 1) | Δ P(cible) moteur | Δ logit moteur [IC90] | graines où couper aide | Δ logit références (médiane, n) | verdict | entendu sans la couche |
|---|---:|---:|---:|---:|---:|---|---|
| basse | 145 | -0.0453 | -1.10 [-1.72 ; -0.53] | 12 % | -0.03 (n = 8) | — | Experimental 0.15, Downtempo 0.11 |
| accords | 552 | -0.0398 | -0.65 [-1.52 ; +0.26] | 25 % | -1.59 (n = 7) | — | African 0.09, Instrumental 0.09 |
| batterie (kit GM) | 200 | +0.0499 | -0.16 [-1.28 ; +0.90] | 50 % | -0.80 (n = 8) | — | Experimental 0.16, Cha-Cha 0.12 |
| percussions latines (canal 9 hors kit) | 622 | -0.0696 | -3.24 [-3.85 ; -2.59] | 0 % | -1.21 (n = 7) | — | Easy Listening 0.26, Downtempo 0.17 |

Couche en cause : non évaluée (verdict « non concluant » : le modèle ne reconnaît pas le style sur les références, la coupure d'une couche ne dit rien de plus ; les deltas ci-dessus restent indicatifs).

### `gmd_afrocuban` · sous-style `bolero`

Cible : Latin---Bolero ; proches acceptés : Beguine, Cubano, Son, Nueva Cancion. Verdict : **non concluant** — le rang médian de la cible sur les références rendues est 174/400 (> 50) : le modèle ne reconnaît pas ce style sous ce timbre ; au niveau de la famille (cible + proches) : ratio 1.99, AUC contre les autres familles 0.50.

- **Moteur** (16 graines × 92 s, tempos [88, 89, 93, 95, 96, 99, 103, 105, 107, 110] BPM) : P(cible) 0.4 % ± 0.8 % (min 0.01 %, max 3.2 %) ; rang de la cible médian 156/400 (meilleur 22, pire 317) ; avec les proches : P 0.4 %, rang médian 156.
- **Le modèle entend** (moyenne des graines) : Experimental 0.19, Ambient 0.14, Easy Listening 0.13, Downtempo 0.13, Synth-pop 0.10. Part des graines où le style est premier : Experimental 31 %, Ambient 6 %, Easy Listening 19 %.
- **Références rendues à timbre égal** (n = 14 ; sources {'lmd': 4, 'lmd_clean': 1, 'midi_archives': 5, 'groove2groove': 4} ; tempos [73, 77, 85, 90, 98, 105, 110, 113, 114, 115, 120] BPM) : P(cible) médiane 0.10 % (quartiles 0.05 %–0.2 %) ; rang médian 174 ; elles sont entendues : Experimental 0.12, Downtempo 0.08, Ambient 0.06, Minimal 0.05, Abstract 0.05.
- **Calibration** : ratio 3.810 (IC90 1.011–10.564) ; le moteur dépasse 79 % des références ; AUC références du style contre références des autres styles 0.40 ; le moteur dépasse 63 % des références **des autres styles** (P(cible) médiane des négatifs 0.2 %) ; dispersion naturelle : quartile bas du rapport « une référence / médiane des autres » = 0.44.
- **Famille** (cible + proches, P = maximum) : moteur 0.4 %, références 0.2 % (médiane), ratio 1.99 ; AUC des références contre celles des autres familles 0.50 ; le moteur dépasse 75 % d'entre elles (n = 52).
- **Rendu natif du moteur** (OxiSynth, tel que le studio le joue) : P(cible) 0.3 %, rang médian 157, entendu : Experimental 0.22, Ambient 0.15, Soundtrack 0.11 ; corrélation par graine avec la chaîne fluidsynth 0.88.
- **FAD** (ACP à 6 axes, 56 % de variance ; moteur 16 clips, références 14) : moteur contre références 677 ± 162 ; plancher référence contre référence 575 ± 85 ; **rapport 1.2×** le plancher.

Diagnostic par couche (coupure d'une voix, mêmes graines ; Δ = coupée − complète) :

| couche | notes (graine 1) | Δ P(cible) moteur | Δ logit moteur [IC90] | graines où couper aide | Δ logit références (médiane, n) | verdict | entendu sans la couche |
|---|---:|---:|---:|---:|---:|---|---|
| basse | 134 | -0.0011 | -0.88 [-1.27 ; -0.53] | 12 % | -0.52 (n = 8) | — | Experimental 0.27, Ambient 0.14 |
| accords | 547 | -0.0013 | -0.29 [-1.15 ; +0.49] | 62 % | -0.64 (n = 7) | — | Experimental 0.18, Instrumental 0.07 |
| batterie (kit GM) | 96 | +0.0029 | +0.10 [-0.58 ; +0.80] | 50 % | -2.05 (n = 7) | — | Experimental 0.23, Synth-pop 0.15 |
| percussions latines (canal 9 hors kit) | 414 | -0.0017 | -1.07 [-1.69 ; -0.40] | 25 % | -0.19 (n = 6) | — | Experimental 0.24, Contemporary Jazz 0.21 |

Couche en cause : non évaluée (verdict « non concluant » : le modèle ne reconnaît pas le style sur les références, la coupure d'une couche ne dit rien de plus ; les deltas ci-dessus restent indicatifs).

### `gmd_afrocuban` · sous-style `mambo`

Cible : Latin---Mambo ; proches acceptés : Afro-Cuban, Cubano, Descarga, Pachanga, Salsa, Cha-Cha, Guaracha. Verdict : **non concluant** — le rang médian de la cible sur les références rendues est 124/400 (> 50) : le modèle ne reconnaît pas ce style sous ce timbre ; au niveau de la famille (cible + proches) : ratio 0.83, AUC contre les autres familles 0.64.

- **Moteur** (16 graines × 60 s, tempos [123, 126, 131, 137, 139, 143, 178, 183, 184, 186, 189, 191, 195, 196, 200] BPM) : P(cible) 0.1 % ± 0.10 % (min 0.01 %, max 0.3 %) ; rang de la cible médian 166/400 (meilleur 107, pire 287) ; avec les proches : P 4.4 %, rang médian 41.
- **Le modèle entend** (moyenne des graines) : Experimental 0.17, House 0.13, Downtempo 0.10, Leftfield 0.10, Future Jazz 0.10. Part des graines où le style est premier : Experimental 31 %, House 6 %, Downtempo 0 %.
- **Références rendues à timbre égal** (n = 16 ; sources {'lmd': 3, 'midi_archives': 7, 'groove2groove': 6} ; tempos [90, 101, 107, 111, 115, 116, 120, 173, 174, 180, 185, 235] BPM) : P(cible) médiane 0.08 % (quartiles 0.02 %–0.2 %) ; rang médian 124 ; elles sont entendues : House 0.18, Salsa 0.11, Deep House 0.11, Latin Jazz 0.08, Zouk 0.07.
- **Calibration** : ratio 1.641 (IC90 0.677–6.462) ; le moteur dépasse 56 % des références ; AUC références du style contre références des autres styles 0.48 ; le moteur dépasse 62 % des références **des autres styles** (P(cible) médiane des négatifs 0.08 %) ; dispersion naturelle : quartile bas du rapport « une référence / médiane des autres » = 0.21.
- **Famille** (cible + proches, P = maximum) : moteur 4.4 %, références 5.2 % (médiane), ratio 0.83 ; AUC des références contre celles des autres familles 0.64 ; le moteur dépasse 77 % d'entre elles (n = 52).
- **Rendu natif du moteur** (OxiSynth, tel que le studio le joue) : P(cible) 0.1 %, rang médian 174, entendu : Experimental 0.20, House 0.15, Downtempo 0.11 ; corrélation par graine avec la chaîne fluidsynth 0.55.
- **FAD** (ACP à 6 axes, 56 % de variance ; moteur 16 clips, références 16) : moteur contre références 973 ± 133 ; plancher référence contre référence 198 ± 113 ; **rapport 4.9×** le plancher.

Diagnostic par couche (coupure d'une voix, mêmes graines ; Δ = coupée − complète) :

| couche | notes (graine 1) | Δ P(cible) moteur | Δ logit moteur [IC90] | graines où couper aide | Δ logit références (médiane, n) | verdict | entendu sans la couche |
|---|---:|---:|---:|---:|---:|---|---|
| basse | 149 | -0.0008 | -0.49 [-0.97 ; -0.02] | 25 % | -0.39 (n = 8) | — | Experimental 0.22, House 0.17 |
| accords | 572 | -0.0009 | -0.71 [-1.42 ; -0.05] | 25 % | -0.30 (n = 7) | — | Experimental 0.23, House 0.16 |
| batterie (kit GM) | 155 | -0.0014 | -1.76 [-2.23 ; -1.27] | 0 % | -0.34 (n = 6) | — | Experimental 0.19, Minimal 0.18 |
| percussions latines (canal 9 hors kit) | 672 | -0.0012 | -1.12 [-1.71 ; -0.38] | 12 % | +0.51 (n = 8) | — | Easy Listening 0.17, Downtempo 0.11 |

Couche en cause : non évaluée (verdict « non concluant » : le modèle ne reconnaît pas le style sur les références, la coupure d'une couche ne dit rien de plus ; les deltas ci-dessus restent indicatifs).

### `gmd_afrocuban` · sous-style `songo`

Cible : Latin---Afro-Cuban / Latin---Cubano / Latin---Salsa ; proches acceptés : Son, Son Montuno, Descarga, Guaguancó, Rumba, Mambo, Latin Jazz. Verdict : **échoue** — ratio 0.12 < 0.35.

- **Moteur** (16 graines × 82 s, tempos [108, 111, 113, 114, 116, 119, 121, 122, 124, 125, 126, 128, 130] BPM) : P(cible) 0.5 % ± 0.7 % (min 0.06 %, max 2.9 %) ; rang de la cible médian 102/400 (meilleur 23, pire 172) ; avec les proches : P 5.9 %, rang médian 18.
- **Le modèle entend** (moyenne des graines) : Future Jazz 0.28, Downtempo 0.23, Deep House 0.21, House 0.11, Broken Beat 0.11. Part des graines où le style est premier : Future Jazz 50 %, Downtempo 31 %, Deep House 12 %.
- **Références rendues à timbre égal** (n = 9 ; sources {'groove2groove': 9} ; tempos [105, 170, 210] BPM) : P(cible) médiane 4.2 % (quartiles 0.8 %–6.9 %) ; rang médian 10 ; elles sont entendues : Latin Jazz 0.22, Zouk 0.10, Fusion 0.08, African 0.07, Salsa 0.05.
- **Calibration** : ratio 0.122 (IC90 0.051–0.676) ; le moteur dépasse 0 % des références ; AUC références du style contre références des autres styles 0.69 ; le moteur dépasse 47 % des références **des autres styles** (P(cible) médiane des négatifs 0.7 %) ; dispersion naturelle : quartile bas du rapport « une référence / médiane des autres » = 0.17.
- **Famille** (cible + proches, P = maximum) : moteur 5.9 %, références 22.6 % (médiane), ratio 0.26 ; AUC des références contre celles des autres familles 0.77 ; le moteur dépasse 67 % d'entre elles (n = 52).
- **Rendu natif du moteur** (OxiSynth, tel que le studio le joue) : P(cible) 0.3 %, rang médian 106, entendu : Deep House 0.23, Future Jazz 0.23, Downtempo 0.23 ; corrélation par graine avec la chaîne fluidsynth 0.57.
- **FAD** (ACP à 6 axes, 67 % de variance ; moteur 16 clips, références 9) : moteur contre références 1399 ± 184 ; plancher référence contre référence 226 ± 244 ; **rapport 6.2×** le plancher.

Diagnostic par couche (coupure d'une voix, mêmes graines ; Δ = coupée − complète) :

| couche | notes (graine 1) | Δ P(cible) moteur | Δ logit moteur [IC90] | graines où couper aide | Δ logit références (médiane, n) | verdict | entendu sans la couche |
|---|---:|---:|---:|---:|---:|---|---|
| basse | 140 | -0.0026 | -0.21 [-0.48 ; +0.10] | 25 % | -0.97 (n = 8) | — | Deep House 0.28, Future Jazz 0.26 |
| accords | 552 | -0.0043 | -0.76 [-1.48 ; -0.01] | 25 % | -1.33 (n = 8) | — | Downtempo 0.22, Experimental 0.21 |
| batterie (kit GM) | 487 | +0.0004 | -0.03 [-0.67 ; +0.85] | 25 % | +0.56 (n = 8) | — | Experimental 0.22, Minimal 0.22 |
| percussions latines (canal 9 hors kit) | 482 | -0.0027 | -0.28 [-0.67 ; +0.11] | 38 % | -1.91 (n = 8) | — | Downtempo 0.31, Future Jazz 0.30 |

**Couche en cause : percussions latines (canal 9 hors kit)** (sous-contributrice). Champs du profil : percussion.toml (`patterns`, `phrases`, `voices` : voix hors kit).
Écarts de L3 sur cette couche (profil entier, sans sous-style) : coups par mesure : ride_bell (3.26 contre 1.55 (gmd), écart 20.8).
Champs concernés : `dynamics.toml → percussion_intensity`, `percussion.toml → patterns`, `percussion.toml → phrases`, `percussion.toml → voices`.

### `gmd_latin_brazilian_bossa`

Cible : Latin---Bossanova / Jazz---Bossa Nova ; proches acceptés : MPB, Samba, Latin Jazz. Verdict : **limite** — ratio 0.65 dans [0.35 ; 0.75[.

- **Moteur** (16 graines × 73 s, tempos [104, 107, 108, 110, 112, 122, 125, 126, 131, 132, 160, 169, 175, 176] BPM) : P(cible) 1.1 % ± 0.9 % (min 0.3 %, max 2.6 %) ; rang de la cible médian 54/400 (meilleur 23, pire 99) ; avec les proches : P 1.6 %, rang médian 43.
- **Le modèle entend** (moyenne des graines) : Downtempo 0.46, Future Jazz 0.36, Acid Jazz 0.14, Trip Hop 0.11, Contemporary Jazz 0.10. Part des graines où le style est premier : Downtempo 69 %, Future Jazz 12 %, Acid Jazz 0 %.
- **Références rendues à timbre égal** (n = 16 ; sources {'lmd': 5, 'groove2groove': 11} ; tempos [110, 126, 130, 135, 140, 150, 155] BPM) : P(cible) médiane 1.7 % (quartiles 0.8 %–2.5 %) ; rang médian 24 ; elles sont entendues : Easy Listening 0.09, Smooth Jazz 0.07, Soul-Jazz 0.07, Experimental 0.07, Soundtrack 0.06.
- **Calibration** : ratio 0.648 (IC90 0.409–1.213) ; le moteur dépasse 38 % des références ; AUC références du style contre références des autres styles 0.77 ; le moteur dépasse 76 % des références **des autres styles** (P(cible) médiane des négatifs 0.3 %) ; dispersion naturelle : quartile bas du rapport « une référence / médiane des autres » = 0.44.
- **Famille** (cible + proches, P = maximum) : moteur 1.6 %, références 4.7 % (médiane), ratio 0.35 ; AUC des références contre celles des autres familles 0.66 ; le moteur dépasse 57 % d'entre elles (n = 81).
- **Rendu natif du moteur** (OxiSynth, tel que le studio le joue) : P(cible) 0.8 %, rang médian 57, entendu : Downtempo 0.46, Future Jazz 0.34, Acid Jazz 0.11 ; corrélation par graine avec la chaîne fluidsynth 0.78.
- **FAD** (ACP à 6 axes, 54 % de variance ; moteur 16 clips, références 16) : moteur contre références 794 ± 94 ; plancher référence contre référence 161 ± 90 ; **rapport 4.9×** le plancher.

Diagnostic par couche (coupure d'une voix, mêmes graines ; Δ = coupée − complète) :

| couche | notes (graine 1) | Δ P(cible) moteur | Δ logit moteur [IC90] | graines où couper aide | Δ logit références (médiane, n) | verdict | entendu sans la couche |
|---|---:|---:|---:|---:|---:|---|---|
| basse | 137 | -0.0068 | -0.92 [-1.27 ; -0.59] | 0 % | -0.68 (n = 6) | — | Downtempo 0.42, Future Jazz 0.29 |
| accords | 358 | -0.0086 | -1.14 [-1.44 ; -0.82] | 0 % | -0.81 (n = 8) | — | Downtempo 0.37, Breaks 0.24 |
| batterie (kit GM) | 513 | -0.0097 | -1.81 [-2.25 ; -1.34] | 0 % | -0.72 (n = 6) | — | Contemporary 0.27, Ambient 0.17 |

Couche en cause : indéterminée.

### `gmd_latin_brazilian_samba`

Cible : Latin---Samba / Latin---Batucada ; proches acceptés : MPB, Bossanova, Forró, Baião. Verdict : **non concluant** — le rang médian de la cible sur les références rendues est 111/400 (> 50) : le modèle ne reconnaît pas ce style sous ce timbre ; au niveau de la famille (cible + proches) : ratio 1.53, AUC contre les autres familles 0.76.

- **Moteur** (16 graines × 103 s, tempos [89, 90, 91, 92, 103, 104, 114, 115, 116] BPM) : P(cible) 0.7 % ± 0.6 % (min 0.06 %, max 2.2 %) ; rang de la cible médian 100/400 (meilleur 24, pire 230) ; avec les proches : P 1.1 %, rang médian 62.
- **Le modèle entend** (moyenne des graines) : Soundtrack 0.16, Downtempo 0.13, Experimental 0.12, Easy Listening 0.09, Ambient 0.09. Part des graines où le style est premier : Soundtrack 31 %, Downtempo 6 %, Experimental 12 %.
- **Références rendues à timbre égal** (n = 16 ; sources {'pdmx': 1, 'groove2groove': 15} ; tempos [100, 102, 120, 165, 170, 185, 210, 220, 225] BPM) : P(cible) médiane 0.2 % (quartiles 0.07 %–1.0 %) ; rang médian 111 ; elles sont entendues : Latin Jazz 0.14, Deep House 0.11, Future Jazz 0.11, Fusion 0.08, Contemporary Jazz 0.07.
- **Calibration** : ratio 3.781 (IC90 0.899–9.092) ; le moteur dépasse 69 % des références ; AUC références du style contre références des autres styles 0.55 ; le moteur dépasse 79 % des références **des autres styles** (P(cible) médiane des négatifs 0.1 %) ; dispersion naturelle : quartile bas du rapport « une référence / médiane des autres » = 0.38.
- **Famille** (cible + proches, P = maximum) : moteur 1.1 %, références 0.7 % (médiane), ratio 1.53 ; AUC des références contre celles des autres familles 0.76 ; le moteur dépasse 93 % d'entre elles (n = 81).
- **Rendu natif du moteur** (OxiSynth, tel que le studio le joue) : P(cible) 0.1 %, rang médian 188, entendu : Soundtrack 0.13, Downtempo 0.10, Experimental 0.10 ; corrélation par graine avec la chaîne fluidsynth -0.16.
- **FAD** (ACP à 6 axes, 62 % de variance ; moteur 16 clips, références 16) : moteur contre références 931 ± 101 ; plancher référence contre référence 266 ± 45 ; **rapport 3.5×** le plancher.

Diagnostic par couche (coupure d'une voix, mêmes graines ; Δ = coupée − complète) :

| couche | notes (graine 1) | Δ P(cible) moteur | Δ logit moteur [IC90] | graines où couper aide | Δ logit références (médiane, n) | verdict | entendu sans la couche |
|---|---:|---:|---:|---:|---:|---|---|
| basse | 167 | -0.0056 | -1.05 [-1.27 ; -0.83] | 0 % | -0.46 (n = 4) | — | Downtempo 0.19, Future Jazz 0.14 |
| accords | 396 | -0.0034 | -0.38 [-1.10 ; +0.34] | 25 % | -0.22 (n = 7) | — | Experimental 0.26, Soundtrack 0.18 |
| batterie (kit GM) | 274 | -0.0061 | -1.08 [-1.41 ; -0.75] | 0 % | +0.12 (n = 8) | — | Soundtrack 0.22, Experimental 0.19 |
| percussions latines (canal 9 hors kit) | 547 | -0.0065 | -1.09 [-1.34 ; -0.83] | 0 % | -0.93 (n = 8) | — | Contemporary Jazz 0.12, Chiptune 0.11 |

Couche en cause : non évaluée (verdict « non concluant » : le modèle ne reconnaît pas le style sur les références, la coupure d'une couche ne dit rien de plus ; les deltas ci-dessus restent indicatifs).

### `gmd_latin_brazilian_baiao`

Cible : Latin---Baião / Latin---Forró ; proches acceptés : MPB, Samba, Batucada. Verdict : **échoue** — ratio 0.02 < 0.35.

- **Moteur** (16 graines × 96 s, tempos [95, 96, 97, 98, 101, 103, 104, 107, 108, 109, 110] BPM) : P(cible) 0.02 % ± 0.02 % (min 0.00 %, max 0.08 %) ; rang de la cible médian 318/400 (meilleur 187, pire 357) ; avec les proches : P 0.2 %, rang médian 156.
- **Le modèle entend** (moyenne des graines) : Downtempo 0.30, Experimental 0.23, Leftfield 0.19, Future Jazz 0.19, Ambient 0.17. Part des graines où le style est premier : Downtempo 62 %, Experimental 31 %, Leftfield 0 %.
- **Références rendues à timbre égal** (n = 4 ; sources {'groove2groove': 4} ; tempos [95] BPM) : P(cible) médiane 0.8 % (quartiles 0.7 %–0.9 %) ; rang médian 44 ; elles sont entendues : Easy Listening 0.21, Samba 0.12, Synth-pop 0.07, Latin Jazz 0.07, Bossanova 0.06.
- **Calibration** : ratio 0.024 (IC90 0.013–0.038) ; le moteur dépasse 0 % des références ; AUC références du style contre références des autres styles 1.00 ; le moteur dépasse 64 % des références **des autres styles** (P(cible) médiane des négatifs 0.01 %) ; dispersion naturelle : quartile bas du rapport « une référence / médiane des autres » = 0.86.
- **Famille** (cible + proches, P = maximum) : moteur 0.2 %, références 11.5 % (médiane), ratio 0.02 ; AUC des références contre celles des autres familles 0.99 ; le moteur dépasse 57 % d'entre elles (n = 81).
- **Rendu natif du moteur** (OxiSynth, tel que le studio le joue) : P(cible) 0.02 %, rang médian 290, entendu : Downtempo 0.32, Experimental 0.26, Future Jazz 0.21 ; corrélation par graine avec la chaîne fluidsynth 0.95.
- **FAD** (ACP à 6 axes, 71 % de variance ; moteur 16 clips, références 4) : moteur contre références 1622 ± 184 ; plancher référence contre référence 6 ± 6 ; **rapport 268.9×** le plancher.

Diagnostic par couche (coupure d'une voix, mêmes graines ; Δ = coupée − complète) :

| couche | notes (graine 1) | Δ P(cible) moteur | Δ logit moteur [IC90] | graines où couper aide | Δ logit références (médiane, n) | verdict | entendu sans la couche |
|---|---:|---:|---:|---:|---:|---|---|
| basse | 168 | -0.0000 | -0.32 [-0.47 ; -0.14] | 12 % | -0.58 (n = 4) | — | Downtempo 0.35, Ambient 0.19 |
| accords | 216 | -0.0001 | -0.01 [-0.65 ; +0.56] | 75 % | -3.08 (n = 4) | — | Downtempo 0.21, Experimental 0.16 |
| batterie (kit GM) | 596 | -0.0001 | -0.27 [-0.71 ; +0.12] | 38 % | -1.01 (n = 4) | — | Experimental 0.26, Contemporary 0.25 |
| percussions latines (canal 9 hors kit) | 209 | -0.0001 | -0.97 [-1.22 ; -0.75] | 0 % | -1.43 (n = 4) | — | Downtempo 0.34, Future Jazz 0.27 |

**Couche en cause : accords** (sous-contributrice). Champs du profil : profile.toml (`accompaniment.chords.*`), chords.toml.
Écarts de L3 sur cette couche (profil entier, sans sous-style) : notes fantômes (< 60 % de la médiane) (0.123 contre 0.0257 (groove2groove), écart 5.7) ; part d'anticipations (dernière croche) (0.169 contre 0.0549 (groove2groove), écart 5.4) ; tierce présente (0.96 contre 0.565 (groove2groove), écart 5.3).
Champs concernés : `profile.toml → accompaniment.chords.comping`, `profile.toml → accompaniment.chords.default_pattern`, `profile.toml → accompaniment.chords.patterns`, `profile.toml → accompaniment.chords.phrases`, `profile.toml → accompaniment.chords.voicing`.

### `gmd_reggae`

Cible : Reggae---Reggae / Reggae---Roots Reggae ; proches acceptés : Dub, Lovers Rock, Ska, Rocksteady, Dancehall, Reggae-Pop. Verdict : **non concluant** — le rang médian de la cible sur les références rendues est 66/400 (> 50) : le modèle ne reconnaît pas ce style sous ce timbre ; au niveau de la famille (cible + proches) : ratio 2.80, AUC contre les autres familles 0.57.

- **Moteur** (16 graines × 105 s, tempos [83, 87, 89, 90, 93, 94, 97, 99, 103, 104, 105, 108, 113, 117, 119, 121] BPM) : P(cible) 2.3 % ± 1.8 % (min 0.3 %, max 7.2 %) ; rang de la cible médian 29/400 (meilleur 8, pire 100) ; avec les proches : P 3.3 %, rang médian 28.
- **Le modèle entend** (moyenne des graines) : Experimental 0.13, Alternative Rock 0.11, Ambient 0.10, Synth-pop 0.10, Pop Rock 0.07. Part des graines où le style est premier : Experimental 19 %, Alternative Rock 31 %, Ambient 12 %.
- **Références rendues à timbre égal** (n = 16 ; sources {'lmd': 8, 'groove2groove': 8} ; tempos [60, 87, 94, 103, 110, 114, 115, 120, 125, 128, 130, 133, 155] BPM) : P(cible) médiane 0.6 % (quartiles 0.2 %–2.3 %) ; rang médian 66 ; elles sont entendues : House 0.11, Experimental 0.10, Ambient 0.09, Soundtrack 0.08, Synth-pop 0.08.
- **Calibration** : ratio 3.595 (IC90 1.223–10.504) ; le moteur dépasse 75 % des références ; AUC références du style contre références des autres styles 0.52 ; le moteur dépasse 81 % des références **des autres styles** (P(cible) médiane des négatifs 0.5 %) ; dispersion naturelle : quartile bas du rapport « une référence / médiane des autres » = 0.26.
- **Famille** (cible + proches, P = maximum) : moteur 3.3 %, références 1.2 % (médiane), ratio 2.80 ; AUC des références contre celles des autres familles 0.57 ; le moteur dépasse 82 % d'entre elles (n = 101).
- **Rendu natif du moteur** (OxiSynth, tel que le studio le joue) : P(cible) 2.7 %, rang médian 32, entendu : Experimental 0.20, Synth-pop 0.18, Ambient 0.14 ; corrélation par graine avec la chaîne fluidsynth 0.73.
- **FAD** (ACP à 6 axes, 57 % de variance ; moteur 16 clips, références 16) : moteur contre références 587 ± 92 ; plancher référence contre référence 266 ± 55 ; **rapport 2.2×** le plancher.

Diagnostic par couche (coupure d'une voix, mêmes graines ; Δ = coupée − complète) :

| couche | notes (graine 1) | Δ P(cible) moteur | Δ logit moteur [IC90] | graines où couper aide | Δ logit références (médiane, n) | verdict | entendu sans la couche |
|---|---:|---:|---:|---:|---:|---|---|
| basse | 128 | +0.0032 | -0.12 [-0.65 ; +0.39] | 38 % | -1.57 (n = 5) | — | Experimental 0.13, Ambient 0.10 |
| accords | 287 | -0.0084 | -1.18 [-1.69 ; -0.72] | 0 % | -0.86 (n = 6) | — | Alternative Rock 0.30, Experimental 0.13 |
| batterie (kit GM) | 338 | -0.0089 | -1.06 [-1.34 ; -0.81] | 0 % | -0.17 (n = 7) | — | Experimental 0.27, Contemporary 0.24 |

Couche en cause : non évaluée (verdict « non concluant » : le modèle ne reconnaît pas le style sur les références, la coupure d'une couche ne dit rien de plus ; les deltas ci-dessus restent indicatifs).

## Repère absolu : enregistrements libres de Commons

Quelques fichiers libres (licences dans `anchors.py`), même niveau RMS, mêmes fenêtres, **sans rendu SoundFont** : ce que le modèle entend quand le style est joué pour de vrai (ou produit en studio). Aucun jeu complet n'a pu être obtenu (Extended Ballroom : l'audio n'est plus servi à l'adresse du script, 404 ; IEMP : annotations seules). Quelques fichiers par style ne font pas une statistique ; c'est une borne haute de ce que le modèle sait reconnaître, pas un étalon.

| fichier | nature | cible | P(cible) | rang | P(cible) moteur | P(cible) références rendues (médiane) | le modèle entend |
|---|---|---|---:|---:|---:|---:|---|
| Samba de fato 1932.ogg (domaine public) | enregistrement | gmd_latin_brazilian_samba | 61.3 % | 1 | 0.7 % | 0.2 % | Samba 0.61, Baião 0.34, Calypso 0.07 |
| Extrait d'une Samba Funk jouée par une batucada.ogg (CC BY 3.0) | enregistrement | gmd_latin_brazilian_samba | 3.9 % | 13 | 0.7 % | 0.2 % | Space-Age 0.31, Big Band 0.26, Easy Listening 0.23 |
| Vilage no Samba 2012 - Filhos do Faz de Conta.ogg (CC BY-SA 3.0) | enregistrement | gmd_latin_brazilian_samba | 84.4 % | 1 | 0.7 % | 0.2 % | Samba 0.84, MPB 0.53, Bossanova 0.21 |
| Nylza - Samba de Salão.wav (CC BY-SA 4.0) | enregistrement | gmd_latin_brazilian_samba | 0.03 % | 238 | 0.7 % | 0.2 % | Modern 0.12, Synth-pop 0.09, Chiptune 0.06 |
| Casa Bossa Nova (ISRC USUAN1600012).mp3 (CC BY 3.0) | produit | gmd_latin_brazilian_bossa | 7.1 % | 6 | 1.1 % | 1.7 % | Latin Jazz 0.29, Cha-Cha 0.12, Easy Listening 0.12 |
| Nova Bossa Jazz Something (Antti Luode).mp3 (CC BY 3.0) | produit | gmd_latin_brazilian_bossa | 0.3 % | 110 | 1.1 % | 1.7 % | Downtempo 0.22, Ambient 0.21, Modern Classical 0.15 |
| Tea Roots (MacLeod, Kevin) (ISRC USUAN1100472).oga (CC BY 3.0) | produit | gmd_reggae | 29.0 % | 3 | 2.3 % | 0.6 % | Reggae / Ska 0.59, Rock / Ska 0.54, Reggae 0.29 |
| No Frills Salsa (ISRC USUAN1100133).mp3 (CC BY 3.0) | produit | gmd_afrocuban:son | 14.0 % | 4 | 0.08 % | 17.7 % | Salsa 0.43, Descarga 0.25, Latin Jazz 0.23 |
| PRINCE BARRETO - LA CUENTA.wav (CC BY-SA 4.0) | enregistrement | gmd_afrocuban:son | 1.3 % | 16 | 0.08 % | 17.7 % | Salsa 0.88, Cubano 0.11, Guaguancó 0.11 |

## Critique par un modèle audio-langage (non exécutée : protocole et recommandation)

**Pas exécutée.** Machine de mesure : Apple M1 Pro, 16 Go de mémoire unifiée, ≈ 38 Go de disque libre. Poids en bf16 mesurés sur Hugging Face :
Qwen2.5-Omni-3B 12,0 Go (seul modèle audio-langage ouvert qui tient, sans marge : macOS, MAEST et le cache de clips partagent la mémoire ; le
rendu sur MPS des tours « audio » de ce modèle n'est pas éprouvé), Qwen2.5-Omni-7B 22,4 Go, Music Flamingo 16,5 Go (supérieur à la mémoire),
Audio Flamingo 3 33,4 Go, Qwen3-Omni-30B-A3B 70,5 Go. Aucune API payante n'a été appelée (accord du propriétaire requis).

**Recommandation.** Music Flamingo (`nvidia/music-flamingo-hf`, spécialisé musique, licence non commerciale) sur une machine à ≥ 24 Go de
mémoire ou un GPU de 24 Go ; à défaut Qwen2.5-Omni-7B (≥ 32 Go). Prévoir environ 900 générations (9 styles × 32 clips × 3 formulations,
30 à 60 s d'audio chacune), soit quelques heures sur GPU.

**Protocole** (contrôles de arXiv:2610.13247 — Modrzejewski et Radzikowski, *What Do Audio-Language Judges of Generated Music Listen For?*) :
1. **Aveugle** : mêler à chaque lot, dans un ordre tiré au hasard, les clips du moteur, les références rendues à timbre égal et les
   enregistrements du repère absolu ; le juge ne sait pas lesquels sont du moteur. Les références jouent le rôle de **groupe témoin** :
   un défaut que le juge signale aussi sur les références n'est pas un défaut du moteur.
2. **Sonde sans audio** : la même question avec le même texte, mais sans clip. Tout ce que le juge « entend » dans cette condition vient de
   la question, pas de la musique ; ces réponses se soustraient.
3. **Trois formulations** de la question (consigne reformulée, ordre des critères inversé, question ouverte contre liste fermée) :
   l'article montre que la reformulation déplace autant le résultat que le changement de juge ; ne retenir qu'un constat qui survit
   aux trois.
4. **Lecture par probabilités de jetons** : demander une étiquette parmi un ensemble fermé (« bossa nova », « samba », « easy listening »…,
   plus « autre ») et lire la distribution des premiers jetons, pas le texte généré.
5. **Filtre final** : ne retenir qu'un problème (rythme, basse, percussion, timbre) **stable** sur les trois formulations, **absent** des
   références rendues, et **absent** de la condition sans audio.

Sans ce filtre la critique LLM ne devrait pas servir de verdict ; avec ce filtre elle ne remplace pas le classifieur, elle nomme ce
que le classifieur entend de travers.

## Limites

- **Biais de timbre.** Tout est rendu par une SoundFont GM (GeneralUser GS). Le modèle a appris sur des prises de son ; un rendu GM « sonne
  MIDI » (et le modèle entend souvent *Electronic*, *Easy Listening*, *Stage & Screen* à la place). Le **ratio calibré** retire la part commune
  aux références rendues pareillement ; il ne retire pas ce que le moteur et la banque ont de **différent en nature** (voir ci-dessous).
- **Pas de mélodie.** Le moteur n'a pas de mélodie dans ces profils de backing, et la banque n'extrait ni mélodie ni voix : ce que le
  modèle entend est une section rythmique. Des styles que la mélodie ou le chant définissent (bolero, bossa) y perdent des indices : la
  probabilité absolue de la cible est basse pour tout le monde, et le verdict ne vaut que relativement aux références.
- **Modèle entraîné sur des morceaux entiers.** MAEST a vu des extraits de 30 s à 5 min de disques complets ; 32 mesures d'une boucle de
  4 à 8 accords sont plus répétitives et plus courtes que ce qu'il a vu (le moteur répète une grille). Les fenêtres de 30 s se chevauchent
  de moitié : leurs probabilités ne sont pas indépendantes (les écarts types par graine sont corrects, les intervalles de confiance supposent des graines indépendantes).
- **Références.** Une majorité de pièces de référence viennent de Groove2Groove (sorties de Band-in-a-Box : un éditeur, des motifs écrits,
  quantifiés), plus quelques MIDI d'amateurs (LMD, archives MIDI). Le ratio est donc « moteur contre un éditeur de backing », pas « contre une
  salle de bal ». Pour baião (4 pièces, 1 source) la médiane de référence est peu fiable.
- **Étiquettes Discogs.** Les « proches » sont un choix de métier : Discogs étiquette par disque et par éditeur, pas par motif ; un
  songo, un son et une salsa de la même époque ne se distinguent pas par leurs étiquettes.
- **Mesure sur la couche** : retirer une voix change aussi la densité et le spectre ; un delta mesure le rôle de la couche *pour le
  modèle*, pas une erreur de la couche. La recommandation de champ de profil croise ce delta avec L3 (le moteur s'écarte-t-il de la banque
  sur cette couche ?) ; elle ne les confond pas.
- **FAD** : 6 axes d'ACP, 10 à 16 clips : une valeur relative (au plancher), pas la FAD de la littérature.

## Décisions prises sans William

- **MAEST plutôt qu'Essentia/EffNet** : installation sans TensorFlow ni Essentia (non disponible pour macOS arm64) ; même taxonomie.
- **Repère absolu limité** : les jeux étiquetés présents en cache n'ont pas d'audio ; les téléchargements d'audio de Extended Ballroom
  répondent 404. Quelques fichiers libres de Wikimedia Commons (licences listées) servent de borne haute, sans statistique.
- **Pas de critique LLM** (mémoire de la machine) : protocole et modèle recommandé ci-dessus.
- **Seuils** posés avant de voir les résultats (3/4 et 1/3) et un verdict « non concluant » plutôt qu'un échec quand le modèle ne reconnaît
  pas le style sur les références elles-mêmes.
- **Références** : seuil de confiance L2 ≥ 0,90 (0,80 si la banque est trop étroite) ; pièces de mètre non 4/4 écartées.
- **Aucun changement du moteur ni de la banque** : mesures seulement ; les recommandations de profil sont dans `LECTURE.md`.

## Rejouer sur un autre binaire moteur

```bash
brew install fluid-synth
cd harmonium_lab && uv venv --python 3.12 .venv && uv pip install --python .venv/bin/python -e ".[dev,judge]"
# corpus/<source>/raw : liens vers ~/orca/harmonium-cache/<source> (groove2groove, lmd, lmd-clean, midi-archives)
cd ../harmonium && cargo build --release -p harmonium-cli          # un binaire qui connaît --force-variant (021)
cd ../harmonium_lab
make judge ENGINE_DIR=../harmonium ENGINE_BIN=<autre>/harmonium-cli # ≈ 40 min ; reprenable ; clips en cache dans target/judge/<commit>-<binaire>/
make judge-report                                                   # relit le cache, réécrit references/judge/
.venv/bin/python -m harmonium_lab.judge anchors                     # repère absolu (Commons), puis `make judge-report`
```

`JUDGE_ONLY="gmd_afrocuban:mambo gmd_reggae"` limite aux cibles données ; `make judge JUDGE_SEEDS=8` réduit les graines. Un autre binaire écrit
dans son propre sous-dossier de `target/judge/` (commit + empreinte du binaire) : les références, rendues avec la même chaîne, sont reprises du
cache et ne sont pas refaites. Pour comparer deux moteurs, relancer `report` avec `--engine-id <commit>-<empreinte>` et comparer les `ratio`.
