"""Texte fixe de `references/judge/README.md` (les tableaux et chapitres par style sont calculés par `report.py`)."""

HEAD = """# Juge externe : ce qu'un modèle entraîné sur de la musique réelle entend dans le moteur (021, L4)

Tâche **L4** de `harmonium/specs/021-sous-styles/plan.md`. Les mesures de L1–L3 comparent le moteur à notre banque (nos propres
mesures, nos propres seuils). Ici la source est **externe** : un classifieur de style entraîné sur des disques réels (Discogs),
qui n'a jamais vu un profil ni une mesure du dépôt. Pour chaque (profil, sous-style) il dit si le moteur « passe » pour le
style visé, ce qu'il entend à la place, et la couche (basse, accords, batterie, percussions latines) qui pèse.

Moteur `{commit}` (TUNING {tuning}), classifieur `{model}` (révision `{revision}`), 16 graines × 32 mesures par (profil, sous-style),
hors ligne, **sans jamais jouer de son** (MIDI et WAV temporaires ; seuls les plongements et les probabilités sont conservés).
Mesures détaillées : un `<cible>.json` par style dans ce dossier ; interprétation et recommandations : [`LECTURE.md`](LECTURE.md).
Fournisseur et licences : [`manifest.json`](manifest.json).

**Comment lire le tableau.** `P(cible)` est la probabilité (sigmoïde, le modèle est multi-étiquette) du style visé, moyenne des
fenêtres de 30 s puis des graines ; elle est **basse partout** parce que le modèle ne voit que de la basse, des accords et de la
batterie rendus par une SoundFont : il n'a ni voix, ni mélodie, ni prise de son. La colonne qui compte est le **ratio
calibré** : la même mesure sur des pièces de **notre banque rendues avec la même chaîne** (mêmes programmes, mêmes contrôleurs, même
SoundFont) donne la barre à atteindre à timbre égal. Le verdict compare le moteur à cette barre, pas à 1.
"""

METHOD = """## Méthode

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
| passe | ratio ≥ {pass} | le moteur reçoit au moins les trois quarts de ce qu'une pièce de la banque reçoit au même timbre ; marge plus étroite que la dispersion naturelle des références (rapport « une référence / médiane des autres », quartile bas indiqué par style) |
| limite | {limit} ≤ ratio < {pass} | entre un tiers et trois quarts : audible dans la zone du style mais nettement en dessous des références |
| échoue | ratio < {limit} | moins d'un tiers : l'écart est plus grand que l'écart entre deux références ; le modèle entend autre chose |
| non concluant | rang médian de la cible sur les références > {minrank}/400, ou AUC références du style contre références des autres styles < {minauc}, ou < 4 références | la chaîne de rendu ne permet pas de juger ce style : le modèle ne reconnaît pas ses propres références. Ce n'est ni un succès ni un échec du moteur |

Les seuils sont posés *a priori* (trois quarts, un tiers), puis contrôlés sur la dispersion des références (colonne « quartile bas
du rapport » de chaque chapitre) ; ils ne sont pas ajustés pour obtenir un résultat. **AUC** : probabilité qu'une référence du style
reçoive un P(cible) supérieur à une référence d'un autre style (mêmes rendu et modèle) ; elle dit si la mesure *discrimine* avant de
dire si le moteur la remplit. « Le moteur dépasse x % des références d'autres styles » place le moteur parmi les négatifs.

**Diagnostic par couche.** Pour 8 graines (et les 8 premières références), une couche à la fois est retirée **du MIDI**
(notes seulement ; tempos, programmes, durée et gain inchangés) : basse (canal 2), accords (1), batterie (canal 9, numéros de note
du kit GM : grosse caisse, caisses claires, toms, charlestons, cymbales), percussions latines (canal 9, autres notes : congas,
claves, cloches, güiro, maracas…). Delta = coupée − complète, appariés par graine, en probabilité et en **logit** (le test porte sur
le logit : une probabilité de 0,0002 ne bouge presque plus). **Couche suspecte** : la coupure augmente le logit de la cible
(intervalle à 90 % > 0, ≥ {share} % des graines) **et** plus que sur les références rendues pareillement. À défaut, **couche
sous-contributrice** : celle dont le retrait coûte le moins au moteur par rapport aux références (écart ≥ 0,5 logit). Les champs de
profil viennent de l'index de L3 (`top_gaps` de la couche, profil entier : L3 n'a pas mesuré les sous-styles).

**FAD.** Plongement = moyenne des jetons de la dernière couche de MAEST (768 dimensions). Avec 10 à 16 clips par style, une FAD à
768 dimensions n'est pas estimable : les plongements sont projetés sur les 6 premiers axes d'une ACP ajustée sur tout le style, tirages
**par clip** ; plancher = deux moitiés de références ; le moteur est tiré à effectif égal. Rapport = FAD(moteur, références) / FAD(références,
références) : 1 = aussi près des références que celles-ci le sont entre elles. Valeur relative, jamais absolue.
"""

TAIL = """## Critique par un modèle audio-langage (non exécutée : protocole et recommandation)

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
"""
