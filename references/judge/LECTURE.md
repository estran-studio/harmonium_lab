# Juge externe — lecture et recommandations (021, L4)

Mesures : [`README.md`](README.md) (tableau de synthèse, un chapitre par style) et un `<cible>.json` par (profil, sous-style). Moteur `34cd3a6` (`TUNING_VERSION` 37), classifieur MAEST `discogs-maest-30s-pw-129e`, 16 graines × 32 mesures, rendu fichier seulement. Rejouable : `make judge ENGINE_DIR=../harmonium [ENGINE_BIN=…]` (voir le README).

## Ce que la mesure permet de dire

Le classifieur ne reconnaît pas la plupart des styles latins quand ils sont **rendus par une SoundFont GM, sans mélodie** : même les pièces de la banque, rendues avec la même chaîne, ne placent leur style dans les 50 premiers rangs (sur 400) que pour `son`, `songo`, `bossa` et (4 pièces seulement) `baião`. Pour `cha_cha`, `bolero`, `mambo`, `samba` et `reggae`, le verdict est donc **non concluant** : ce n'est ni une réussite ni un échec du moteur, c'est la chaîne (timbre GM, absence de mélodie) qui ne permet pas de juger. Les enregistrements libres du « repère absolu » montrent que le modèle sait reconnaître un samba (61 % et 84 % pour deux enregistrements, mais 3,9 % et 0,03 % pour deux autres) et un reggae produit (29 %, rang 3) : la limite est la chaîne de rendu, pas le modèle.

Aucune couche n'est **suspecte** (aucune coupure n'augmente de façon stable la probabilité de la cible). Les couches « en cause » ci-dessous sont des **sous-contributrices** : le modèle s'appuie sur elles dans les références, beaucoup moins dans le moteur.

## Résultats exploitables

| style | verdict | lecture | où regarder |
|---|---|---|---|
| `afrocuban` / **son** | échoue (ratio 0,005 ; références 17,7 %, Salsa 0,54 ; moteur 0,08 %, rang 248) | le moteur est entendu *Downtempo / Future Jazz / Acid Jazz* : il manque ce que le modèle associe à un son. Retirer les percussions latines fait baisser le logit des références de 3,3, celui du moteur de 0,5 : les références s'appuient sur elles, le moteur peu. Écart L3 sur la couche : coups par mesure de `ride_bell` (3,26 contre 1,55, profil entier, pas le sous-style) | `percussion.toml` (`patterns`, `phrases`, `voices`), `dynamics.toml → percussion_intensity` |
| `afrocuban` / **songo** | échoue (ratio 0,12 ; famille 0,26) | même couche, même signe (−0,3 contre −1,9) ; le moteur est entendu *Future Jazz / Deep House* | idem |
| `latin_brazilian_baiao` | échoue (ratio 0,024) mais **4 pièces, une source, un tempo (95)** : médiane de référence peu fiable, FAD sans portée | couche en cause : accords (−0,01 logit pour le moteur contre −3,1 pour les références) ; L3 signale des notes fantômes, des anticipations et la tierce | `profile.toml → accompaniment.chords.*`, `chords.toml` ; d'abord enrichir la banque baião (L2) |
| `latin_brazilian_bossa` | limite (ratio 0,65 [0,41 ; 1,21]) | le moteur reçoit les deux tiers de ce que reçoit une pièce de la banque ; le modèle entend surtout *Downtempo / Future Jazz* (0,46 / 0,36) là où les références sont *Easy Listening / Smooth Jazz* ; les trois couches portent la cible (aucune ne la gêne) ; couche en cause indéterminée | écoute avant toute modification |

Non concluants, à lire quand même : `cha_cha` (moteur 10,7 %, rang médian 20, **au-dessus** des références à 0,6 % : le moteur sonne au moins aussi cha-cha que la banque, mais le modèle ne reconnaît pas le cha-cha des références, d'où l'absence de verdict) ; `reggae` (2,3 % contre 0,6 %, rang 29) ; `samba` (0,7 % contre 0,2 %) ; `bolero` et `mambo` (le moteur est à égalité avec des références elles-mêmes mal reconnues). Au niveau de la famille (cible + proches), `mambo` est à 0,83 des références, `cha_cha` à 16,6.

## Recommandations

1. **Ne pas régler le moteur sur la probabilité absolue.** La probabilité est basse pour tout le monde ; le seul nombre qui compte est le ratio calibré, et seulement quand le verdict n'est pas « non concluant ».
2. **`son` et `songo` en premier** : mesure claire (le modèle reconnaît les références, pas le moteur) et couche désignée. Piste : la part des percussions latines (voix hors kit, motifs, intensité). L3 n'a pas mesuré les sous-styles : mesurer d'abord l'écart des sous-styles `son` et `songo` à la banque sur les percussions, puis écouter (propriétaire) avant de toucher au profil.
3. **`baião`** : élargir la banque (une source, 4 pièces) avant d'interpréter ; la piste « accords » est une hypothèse, pas une mesure solide.
4. **`bossa`** : verdict « limite » ; contrôle par l'écoute, pas de correction sur ce seul chiffre.
5. **Améliorer la mesure plutôt que le moteur** pour les 5 non concluants : audio réel de Extended Ballroom (cha-cha, samba ; le téléchargement répond 404), une SoundFont plus proche du timbre de la banque, ou un juge audio-langage (protocole dans le README, non exécuté faute de mémoire sur cette machine).
6. Rejouer `make judge` après chaque changement de `TUNING_VERSION` touchant la percussion ou les accords des profils ci-dessus ; les clips de références sont repris du cache.
