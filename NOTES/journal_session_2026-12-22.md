# Journal de session — 22/12/2026

## Retrait conjoint de tous les prédicteurs : le plateau reste (sauf rums), la chute aussi
- **Script :** `$PERM/TEST_JOINT/joint_all.py <modèle>`, sorties `joint_all_<modèle>.txt`. Il reprend la préparation de `sh_models.py` (1996-2013, inits janvier-mai, fenêtres de 3 inits, tendance retirée). Prédicteurs à l'init : composante lente de t2m de la boîte (7 j ; 60 j sauf les 7 derniers), ONI, neige de la boîte (SWE à l'init). Prédicteurs simultanés en semaines 3+4 : AO500 et anticyclone de Sibérie (observés pour les obs, prévus pour les prévisions). Régression en validation croisée (une année retirée). Nul : mêmes prédicteurs permutés entre années (300 tirages), pour contrôler la perte de skill due au seul nombre de régresseurs.

| Début mars (fenêtre centrée sur le 3-7/03) | ecmf | lfpw | ammc | rums |
|---|---|---|---|---|
| Skill t2m brut | 0,66 | 0,61 | 0,53 | 0,65 |
| Sans prédicteurs initiaux (7 j, 60 j, ENSO, neige) | 0,62 | 0,68 | 0,46 | 0,62 |
| Sans circulation (AO, SH) | 0,49 | 0,61 | 0,33 | 0,27 |
| Sans tout | 0,50 | 0,69 | 0,48 | 0,24 |
| Nul (médiane, prédicteurs permutés) | 0,64 | 0,58 | 0,52 | 0,64 |
| Sans tout, février - mi-mars | 0,50-0,70 | 0,50-0,78 | 0,21-0,57 | 0,11-0,43 |
| Sans tout, mi-avril → mai | 0,03-0,23 | 0,41-0,59 | -0,27 à -0,09 | -0,19 à 0,48 |

- **Les prédicteurs initiaux n'ont aucun pouvoir prédictif en validation croisée sur t2m observée** de février à mai (R² en VC négatif, de -0,1 à -0,5). Seul janvier fait exception (R² ≈ 0,1). Les retirer ajoute surtout du bruit, et le skill monte parfois (lfpw en février : 0,54 → 0,70).
- **Le nul est proche du skill brut** (à 0,03 près) : la perte de skill vient bien des prédicteurs, pas du nombre de régresseurs.
- **ecmf, lfpw, ammc : le plateau survit au retrait conjoint.** Après retrait, le skill reste à 0,5-0,7 (ecmf, lfpw) ou 0,2-0,6 (ammc) de février à mi-mars, avec une chute au printemps pour ecmf et ammc. lfpw garde environ 0,5 en avril-mai (son skill brut chute moins sur ces fenêtres).
- **rums : le pic de début mars disparaît** (0,65 → 0,24, très en dessous du nul, p < 0,01). Il passe par la circulation (AO, SH), comme déjà vu.
- **En janvier,** le retrait conjoint fait baisser le skill d'ecmf et de lfpw (ecmf 0,57 → 0,30 ; lfpw 0,56 → 0,19, p ≤ 0,01). Le skill de janvier vient en partie de la persistance et de la circulation. Ce n'est pas le cas du plateau de février-mars.
- **Conclusion :** pour 3 modèles sur 4, la part prévisible de t2m pendant le plateau n'est résumée par aucun des indices testés, ni seuls ni ensemble (persistance 7-60 j, AO, SH, ENSO, neige locale). Il faut la chercher dans la structure spatiale : cartes de t2m et advection, autres modes de circulation, SST (étapes 2 et 3 du plan).

## MJO : pas de lien avec t2m de la boîte en semaines 3+4, piste écartée
- **Script :** `$PERM/TEST_ADVECTION/mjo.py <modèle|era5>`, sorties `mjo_<modèle>.txt`. Indice : OMI (NOAA PSL, `omi.1x.txt`, à partir de 1991 ; le site du BoM bloque le téléchargement de l'indice RMM). PC1 et PC2 moyennées de J-7 à J-1 ; une régression sur les deux PC rend compte d'une dépendance à la phase.
- **ERA5 1992-2018 :** R² en validation croisée nul ou négatif de janvier à fin mars (-0,08 à +0,04), sur les trois échantillons. Seul petit signal : début-mi-avril (R² de 0,13 à 0,19 sur 1992-2018), qui ne se retrouve pas sur les 9 années indépendantes.
- **Modèles 1996-2013 :** retirer la MJO ne fait pas baisser le skill (début mars : ecmf 0,66 → 0,67, lfpw 0,61 → 0,60, ammc 0,53 → 0,50, rums 0,65 → 0,68).

## Corrélations décalées de t2m (ERA5) : le précurseur amont apparaît après l'init, pas avant
- **Script :** `$PERM/TEST_ADVECTION/lag_maps.py <t2m|t850>`. Anomalie journalière de t2m (climatologie lissée), moyennée sur 7 jours à partir de J+L, corrélée avec t2m de la boîte en semaines 3+4 (J+19 à J+31). Échantillon poolé années × inits hebdomadaires : plateau = 14/01-11/03, printemps = 01/04-06/05. Figures `lag_t2m_<échantillon>.png`, valeurs dans `lag_t2m.npy`.

| Plateau, r moyen par région (1979-2018 ; années indépendantes) | J-7..J-1 | J0..J+6 | J+7..J+13 | J+14..J+20 | sem. 3+4 |
|---|---|---|---|---|---|
| Boîte | 0,20 ; 0,13 | 0,21 ; 0,12 | 0,24 ; 0,17 | 0,37 ; 0,33 | 0,71 ; 0,70 |
| Sibérie occidentale (50-65N, 60-100E) | 0,15 ; -0,01 | 0,20 ; 0,11 | 0,29 ; 0,22 | **0,45 ; 0,42** | 0,38 ; 0,36 |
| Europe / Russie (45-65N, 20-60E) | 0,18 ; 0,12 | 0,23 ; 0,20 | 0,27 ; 0,25 | 0,27 ; 0,27 | 0,26 ; 0,28 |
| Mongolie (40-55N, 85-105E) | 0,15 ; 0,10 | 0,15 ; 0,11 | 0,21 ; 0,19 | 0,44 ; 0,44 | 0,60 ; 0,58 |

- **Pendant le plateau, il y a bien un précurseur en amont,** mais il **se forme après l'init** : une bande zonale d'anomalie de même signe entre 45 et 65N, de l'Europe à la boîte, dès J+7..J+13. Elle se renforce sur la Sibérie occidentale et la Mongolie à J+14..J+20 (r ≈ 0,45, plus que sur la boîte elle-même à ce moment-là). La boîte en semaines 3+4 suit alors. Cette structure est **robuste sur les années indépendantes**, contrairement à la neige de Russie occidentale.
- **L'état initial de t2m ne porte presque rien** (r ≤ 0,2 partout de J-7 à J+6). Le skill ne vient donc pas d'une anomalie déjà en place et advectée : il faut que les modèles *prévoient* la mise en place de cette anomalie de grande échelle en semaines 2-3.
- **Au printemps, il n'y a pas de précurseur :** r ≈ 0-0,15 en amont à tous les décalages, et en semaines 3+4 la Sibérie occidentale est de signe opposé à la boîte (dipôle, déjà vu sur les cartes z500). Le lien avec l'amont disparaît, en même temps que le skill.
- **Vitesse :** le signal met environ 1 à 2 semaines pour passer de l'Europe et la Sibérie occidentale à la boîte. C'est bien plus lent que l'advection par le vent (3 à 8 jours) : ça évoque plutôt une anomalie de grande échelle qui dérive lentement vers l'est (onde planétaire, masse d'air arctique qui se forme puis se vide).
- **Suite :** (1) T850 (extraction ERA5 en cours, job 31769749) pour confirmer avec une variable moins liée à la surface ; (2) côté modèles, il faut t2m prévue en semaines 1-3 sur l'Eurasie (MARS `class=s2`, comme pour msl) : les modèles prévoient-ils le précurseur de Sibérie occidentale en semaines 2-3, et leur skill sur la boîte passe-t-il par là ?
