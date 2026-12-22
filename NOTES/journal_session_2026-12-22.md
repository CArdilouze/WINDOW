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

## La cible : le skill d'hiver est de grande échelle, la chute du printemps est propre à la boîte
- **Scripts :** `$PERM/TEST_CIBLE/cartes_skill.py` (cartes de skill point par point à partir de `t2m_corr_<mod>.nc`, figure `cartes_skill.png`) et `profil_regions.py <modèle>` (ACC de la moyenne régionale de t2m en semaines 3+4, à partir des prévisions journalières extraites de MARS ; ecmf et lfpw pour l'instant).
- **Point par point,** le skill du plateau forme une large bande sur l'Eurasie des latitudes moyennes, avec un maximum sur le nord de la Chine et la Mongolie (moyenne des 4 modèles : 0,40 dans la boîte, 0,27 sur la Sibérie 50-70N, 60-140E).
- **En moyenne régionale, une grande cible fait aussi bien que la boîte en hiver :** ecmf début mars, 0,67 sur l'Eurasie (40-70N, 40-150E) contre 0,66 sur la boîte ; lfpw, 0,64 contre 0,62.
- **Mais elle ne chute pas au printemps :** sur l'Eurasie, le skill remonte à 0,31-0,46 en mai (ecmf), et reste à environ 0,6 tout le printemps (lfpw). Sur la boîte, il tombe à 0,12-0,21 (ecmf). La chute est propre à la boîte et à ses environs (ainsi qu'à l'Asie centrale).

## Reformulation de l'étude (décidée avec l'utilisateur le 22/12/2026)
L'étude porte désormais sur deux questions :
1. **Pourquoi t2m est-elle prévisible à grande échelle sur l'Eurasie en hiver ?** Cible large, sans choix de zone a posteriori. Point de départ : le précurseur eurasien de t2m en semaines 2-3, que les modèles prévoient, et par lequel passe une bonne part de leur skill sur la boîte.
2. **Pourquoi ce skill disparaît-il au printemps sur la Chine du Nord et la Mongolie, mais pas ailleurs ?** Éléments déjà réunis : fin de l'empreinte AO + anticyclone de Sibérie, persistance excessive des modèles, couplage amont → boîte que les modèles gardent au printemps alors que les obs le perdent.
- Le « pic » de début mars sur la boîte n'est plus l'objet principal : il n'est significatif que pour rums.

## SST à l'init : aucun lien robuste avec t2m en semaines 3+4 (boîte ou Eurasie), piste écartée côté obs
- **Données :** ERA5 `sst` 1979-2018, valeur de 00 UTC, dans `DATA/ERA5_daily/sst` (ajoutée à `download_era5_mars.py`, job 31784733 ; NaN sur les continents, masque contrôlé).
- **Scripts :** `$PERM/TEST_SST/sst_maps.py` (cartes `sst_boite.png`, `sst_Eurasie.png`) et `sst_signif.py`. SST moyennée de J-7 à J-1 (2°), corrélée avec t2m en semaines 3+4 de la boîte et de l'Eurasie (40-70N, 40-150E) ; échantillon poolé années × inits hebdomadaires, plateau (14/01-11/03) et printemps (01/04-06/05) ; 1979-2018, 1996-2013, années indépendantes.
- **Significativité de champ** (fraction de l'océan où |r| > 2/√N, comparée à des années permutées) : 0 à 1 % de l'océan, rien au-dessus du hasard, sauf Eurasie / plateau / 1979-2018 (1 %, p = 0,04).
- **Zones :** tout reste sous |r| = 0,25 et change de signe d'un échantillon à l'autre (Niño 3.4, Pacifique Nord, Méditerranée). Seul signal un peu cohérent : **Atlantique nord-ouest (Gulf Stream) → Eurasie pendant le plateau**, r = +0,21 sur 1979-2018, +0,10 sur 1996-2013 et +0,21 sur les années indépendantes. Ça ne fait qu'environ 4 % de variance, trop peu pour expliquer un skill de 0,6.
- **Conclusion :** les SST à l'init n'ont pas de lien linéaire utile avec t2m en semaines 3+4, ni sur la boîte ni sur l'Eurasie, en hiver comme au printemps. Pas de test côté modèles, faute de signal dans les obs. Limite : ce test est linéaire, sur l'état initial des SST ; il ne dit rien d'un effet de l'évolution des SST pendant la prévision.

## rums : précurseur et profils régionaux
- Contrôle de l'extraction MARS : corrélation des anomalies 0,9997 avec `DATA/RAW`.
- **rums n'a presque pas de skill de grande échelle :** sur l'Eurasie, 0,06-0,37 en hiver, puis négatif au printemps ; sur la Sibérie, ≤ 0,34. Son skill est concentré sur la boîte (0,63 début mars) et passe par l'AO et l'anticyclone de Sibérie (session du 21/12).
- Il prévoit mal le précurseur de semaine 3 (Sibérie occidentale 0,1-0,5, Mongolie 0,2-0,3). Retirer les 3 précurseurs fait baisser son skill début mars (0,65 → 0,21) et en janvier (≈ 0), moins en février.
- **Pour la question 1 :** la prévisibilité de grande échelle sur l'Eurasie en hiver concerne ecmf et lfpw (ammc à vérifier), pas rums.

## ammc : même comportement qu'ecmf et lfpw
- Contrôle de l'extraction MARS (33 membres) : corrélation des anomalies 0,9985 avec `DATA/RAW`.
- **Skill de grande échelle :** sur l'Eurasie, 0,40-0,58 de février à début mars, puis il reste à 0,24-0,43 au printemps. Sur la boîte, il tombe de 0,62 à -0,25.
- **Précurseur :** retirer la Sibérie occidentale en semaine 3 fait passer le skill de début mars de 0,61 à 0,30 (0,24 sans les 3 précurseurs).
- **Couplage de printemps excessif,** encore plus net que chez ecmf : r(Mongolie en semaine 3 → boîte) reste à 0,75-0,86 dans les prévisions d'avril-mai, contre 0,18-0,27 dans les obs. Ça explique sans doute en partie son skill négatif en mai.
- **Bilan sur les 4 modèles :**
  - Q1 (prévisibilité eurasienne d'hiver) : ecmf, lfpw et ammc l'ont, rums ne l'a pas.
  - Q2 (chute propre à la boîte) : la boîte chute pour tous les modèles alors que l'Eurasie tient (sauf rums). Les modèles gardent au printemps un couplage amont → boîte que les obs perdent.
