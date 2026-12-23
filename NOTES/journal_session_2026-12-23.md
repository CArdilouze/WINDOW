# Journal de session — 23/12/2026

## Recouvrement précurseur / cible (remarque du PDF `Comparaison_MCA_CCA_Claude.pdf`) : la conclusion tient
- Le précurseur « semaine 3 » était pris à J+14..J+20, alors que la cible commence à J+19 : 2 jours communs (`lag_maps.py`, `precurseur_models.py`, `recal.py`). Refait avec **J+12..J+18**, sans jour commun.
- **ERA5, plateau, r moyen par région (1979-2018 ; années indépendantes) :** Sibérie occidentale 0,44 → 0,41 ; 0,42 → 0,37. Mongolie 0,44 → 0,34 ; 0,43 → 0,33. Printemps : toujours faible (≤ 0,16).
- **Modèles, skill de début mars sans les 3 précurseurs :** ecmf 0,30 → 0,36 ; lfpw 0,19 → 0,23 ; ammc 0,24 → 0,16 ; rums 0,21 → 0,26.
- **À faire :** utiliser J+12..J+18 partout ; `recal.py` n'est pas encore refait.

## Re-prévisions récentes : skill sur la boîte et l'Eurasie
- **Scripts :** `$PERM/TEST_RECENT/` : `prep.py` (séries régionales), `skill.py` (`skill.txt`), `versions.py` (ancienne contre nouvelle version, mêmes années, `versions.txt`), `controle.py` (`controle.txt`).
- **Méthode :** ACC de la moyenne régionale en semaines 3+4, tendance retirée, inits poolées (plateau 10/01-10/03, printemps 01/04-20/05). IC à 95 % par bootstrap sur les années (5000 tirages). Limites : anomalies et tendance ne sont pas recalculées à chaque tirage ; pas de correction pour tests multiples.
- **Contrôle :** les 3 extractions v2025 sont complètes, avec un ACC de 0,89 à 0,97-0,99 en semaine 1 et pas de décalage de dates.

| | Années | Boîte plateau | Boîte printemps | Eurasie plateau | Eurasie printemps | Chute boîte − chute Eurasie |
|---|---|---|---|---|---|---|
| ecmf v2025 | 2005-2024 | 0,59 [0,42 0,72] | 0,03 [-0,12 0,18] | 0,58 [0,35 0,72] | 0,44 [0,19 0,62] | **+0,42 [0,11 0,69]** |
| lfpw v2025 | 1999-2024 | 0,46 [0,26 0,62] | 0,18 [0,03 0,33] | 0,50 [0,30 0,67] | 0,18 [-0,02 0,38] | -0,04 [-0,32 0,23] |
| rums v2025 | 1991-2020 | 0,35 [0,19 0,50] | 0,22 [0,10 0,33] | 0,40 [0,23 0,55] | 0,26 [0,14 0,36] | -0,02 [-0,23 0,20] |
| ecmf + lfpw | 2005-2024 | 0,58 [0,39 0,71] | 0,11 [-0,05 0,26] | 0,61 [0,41 0,74] | 0,38 [0,12 0,57] | +0,24 [-0,06 0,50] |
| ammc (ancien) | 1996-2013 | 0,48 [0,24 0,66] | -0,05 [-0,26 0,12] | 0,46 [0,20 0,63] | 0,35 [0,12 0,52] | **+0,42 [0,15 0,66]** |

- **Q1, le plateau d'hiver est confirmé :** skill significatif sur la boîte et sur l'Eurasie pour les 3 nouvelles versions. rums a désormais lui aussi un skill eurasien (0,40).
- **Années nouvelles seules, boîte :** ecmf 0,41 [0,28 0,53] (2014-2024), lfpw 0,28 [0,11 0,47] (2014-2024), rums 0,15 [-0,09 0,43] (12 ans). Plus bas que sur les années communes (0,71, 0,46, 0,36) : l'échantillon d'origine était sans doute favorable.
- **La chute de printemps sur la boîte est confirmée** pour ecmf (+0,57 [0,33 0,76]), lfpw (+0,28 [0,06 0,46]) et le multimodèle (+0,47 [0,25 0,66]) ; pas pour rums (+0,13 [-0,06 0,30]).
- **Q2, la chute « propre à la boîte » n'est PAS générale :** significative pour ecmf v2025 et ammc seulement. Chez lfpw v2025, l'Eurasie chute autant que la boîte.
- **lfpw a perdu son skill eurasien de printemps en changeant de version :** 0,61 → 0,21 sur les mêmes années (1999-2013), différence -0,39 [-0,70 -0,12]. Ce n'est pas un effet d'échantillon. À l'inverse, rums en gagne : -0,13 → 0,29, +0,41 [0,14 0,61]. Les autres différences entre versions ne sont pas significatives.
- **Le pic de début mars de rums ne tient pas :** écart entre début mars et le reste du plateau +0,34 [0,10 0,55] pour l'ancienne version, +0,04 [-0,22 0,30] pour la nouvelle sur 30 ans. Sur les mêmes années : +0,12 [-0,20 0,45]. Aucun modèle récent n'a de pic significatif : **la « fenêtre de début mars » est à abandonner.**
- **Tendance :** sans la retirer, le skill monte (ecmf boîte plateau 0,59 → 0,67 ; rums printemps 0,22 → 0,38, et sa chute disparaît). À préciser dans l'article.
- **À vérifier :** l'ancienne version de rums est très faible au printemps dès la semaine 1 (0,72, contre 0,90 pour la nouvelle), et en hiver son jour 1 colle un peu mieux aux obs du lendemain. Problème possible de version ou de dates dans les anciennes données ; se fier à la nouvelle.

## Suite du plan
1. Diagnostics clés sur les versions récentes (précurseur J+12..J+18, z50, persistance / recalibration).
2. MCA décalée dans ERA5 1979-2024 (z500, z50, t2m avant l'init → t2m eurasienne en semaines 3+4) : permutations et validation croisée par années entières, projection des prévisions, CCA à 5 PC en contrôle.
3. Storyline de l'article. Q2 est à reformuler : pourquoi le skill chute au printemps sur la boîte, et pourquoi les modèles divergent sur le reste de l'Eurasie.
