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

## Circulation et stratosphère avant l'init
- **Données ajoutées :** ERA5 `z50` (géopotentiel à 50 hPa, 00 UTC) et `u10hpa` (vent zonal à 10 hPa, 00 UTC), 1979-2018, dans `DATA/ERA5_daily/` (job 31789352).
- **Littérature :** le lien vortex polaire → t2m eurasienne est connu (Baldwin & Dunkerton 2001 ; Thompson et al. 2002 ; Kolstad et al. 2010 ; Kretschmer et al. 2018). Le plus proche de nous : Domeisen et al. 2020 (JGR, partie 2), qui trouve dans les modèles S2S un gain de skill de surface après un vortex faible sur la Russie, mais pas sur l'Europe. À lire aussi : une étude de 2026 (Science China Earth Sciences) sur les fenêtres de skill des vagues de froid en Asie de l'Est, précédées d'un dipôle de SST dans le Pacifique Nord. Ici, on ne redémontre pas ce lien : on teste s'il explique nos deux questions.

### Cartes décalées z500 et msl (ERA5 1979-2018), `$PERM/TEST_CIRC/lag_circ.py`
- Pendant le plateau, l'anomalie chaude de t2m sur l'Eurasie en semaines 3+4 va avec une structure de type AO+ : z500 haut sur l'Eurasie des latitudes moyennes, bas sur l'Arctique. **Elle se forme à partir de J+7** (même résultat sur les années indépendantes). À l'init, on ne voit que des traces faibles (r ≈ 0,2-0,3 sur l'Europe et l'Atlantique Nord, et sur la calotte polaire). Même chose pour msl. Au printemps, la structure se réduit à un dipôle régional.
- Remarque : le seuil par point (2/√N) est trop strict pour un échantillon poolé, et le nul par permutation vaut presque toujours 0. Les p-valeurs de champ de ce script sont donc peu informatives.

### Indices à l'init (ERA5 1980-2018), `indices_init.py`, sortie `indices_init.txt`
- **Cible Eurasie :** la **calotte polaire à 50 hPa (moyenne sur 30 j avant l'init) est le meilleur prédicteur à l'init trouvé jusqu'ici.** Un vortex fort (calotte basse) va avec une Eurasie chaude en semaines 3+4 : r = -0,2 à -0,42 de février à début avril sur 1980-2018, et -0,4 à -0,52 en janvier-février sur les années indépendantes. Le lien disparaît à partir de mi-avril (réchauffement final). L'AO sur 7 j : +0,25 à +0,36 de janvier à début avril. u10 à 60N sur 30 j : +0,2 à +0,4, surtout en mars.
- **Cible boîte :** liens plus faibles (|r| ≤ 0,3) qui changent de signe d'un échantillon à l'autre.

### Côté modèles (1996-2013), `strat_models.py <modèle>`, sorties `strat_<modèle>.txt`
- **Sur 1996-2013, le lien observé stratosphère → Eurasie se trouve en mi-mars - début avril** (r = -0,4 à -0,57). En janvier, il est même de signe opposé (+0,2 à +0,4). C'est encore une particularité de l'échantillon.
- **Les modèles ont un lien stratosphère → t2m eurasienne fort et durable :** r(z50 → prévision) = -0,4 à -0,67 de février à mi-avril pour ecmf, et pareil pour ammc et lfpw en mars-avril. Ce lien dure jusqu'à mi-avril, alors qu'il disparaît dans les obs (ecmf, inits du 07 au 14/04 : -0,67 dans le modèle contre -0,07 à -0,30 dans les obs). C'est encore un **couplage excessif au printemps**.
- **Retirer z50 fait baisser le skill sur l'Eurasie de mi-mars à début avril** : ecmf 0,52 → 0,34 (24/03) ; lfpw 0,48 → 0,30 (28/03) ; ammc 0,46 → 0,26 (01/04). **En janvier-février, rien ne baisse** (le skill monte même). rums : rien.
- **Cible boîte :** retirer la stratosphère ne change rien, quel que soit le modèle.
- **Conclusion :** la stratosphère explique une partie du skill eurasien de fin d'hiver (mi-mars - début avril) chez ecmf, lfpw et ammc, ce qui est cohérent avec la littérature. Elle n'explique ni le plateau de janvier-février sur l'Eurasie, ni le skill de la boîte. Un modèle statistique z50 + AO, en validation croisée, atteint 0,2 à 0,57 sur l'Eurasie de janvier à mars : c'est comparable au skill de rums, mais en dessous de celui d'ecmf, lfpw et ammc.

## Contribution de chaque année au skill : 2002 et 2008 dominent, mais c'est la concentration attendue avec 18 ans
- **Scripts :** `$PERM/TEST_ANNEES/contrib.py` (contribution c_y = Σ_inits o·p / √(Σo² Σp²), dont la somme donne l'ACC ; inits poolées plateau 10/01-10/03 et printemps 01/04-20/05), `annees_init.py` (état à l'init par année), `nul_concentration.py` (nul gaussien).
- **Plateau :** les mêmes années dominent pour les 4 modèles et les deux cibles : **2008** (+0,10 à +0,17 d'ACC), **2002** (+0,07 à +0,13), puis 1999, 2007 et 2010. Ce sont surtout de grosses anomalies chaudes bien prévues (obs +1,4 et +1,6 écart-type en 2002 et 2008 ; 2010 est froid, -1,2). Sans les 3 meilleures années, l'ACC tombe de 0,46-0,55 à 0,20-0,35 (rums Eurasie : 0,20 → 0,03).
- **Mais c'est normal :** avec un nul gaussien (18 ans, r = 0,52), les 3 meilleures années portent typiquement 76 % de l'ACC (médiane) et l'ACC sans elles vaut 0,22. Nos valeurs (57-70 %, ACC sans elles 0,20-0,35) sont même un peu moins concentrées. **Le skill du plateau n'est donc pas anormalement porté par des événements isolés.** En revanche, l'estimation de l'ACC repose fatalement sur une poignée d'hivers : l'incertitude d'échantillonnage est grande.
- **Printemps :** lfpw sur l'Eurasie est robuste (0,64 → 0,57 sans les 3 meilleures années). Pour ecmf et ammc, le skill est faible et dispersé.
- **État à l'init des années dominantes :** en 2002, 2008 et 2010, l'AO à l'init était déjà marquée et du même signe que l'anomalie qui a suivi (+1,1, +0,7, -1,6 écart-type). La stratosphère et ENSO ne sont pas cohérents d'une année à l'autre (2008 : vortex fort et La Niña ; 2002 : vortex faible et ENSO neutre). Avec 3 cas, c'est anecdotique, et la régression linéaire sur l'AO à l'init n'emportait que peu de skill.
- **Pour l'article :** donner un intervalle de confiance sur l'ACC (bootstrap par années, `myfunc.bootstrap1`), et montrer que les mêmes hivers portent le skill de tous les modèles.

## Test de recalibration (Q2) : la persistance excessive coûte du skill au printemps, mais n'explique qu'une petite partie de la chute
- **Script :** `$PERM/TEST_RECAL/recal.py`, sortie `recal.txt`. Cible : t2m de la boîte en semaines 3+4, 1996-2013, inits poolées (plateau 10/01-10/03, printemps 01/04-20/05) et profil par fenêtres de 3 inits.
  - **Découplage :** on retire de la prévision seule la part liée à un prédicteur, avec le coefficient du modèle (`p' = p − b_mod·X`, en validation croisée), puis on compare corr(o, p') à corr(o, p). Si le modèle sur-couple, le skill doit monter.
  - **MOS en validation croisée :** o ~ a·p + Σ c·X.
  - Prédicteurs : t2m Mongolie et Sibérie occidentale prévues en semaine 3, persistance (anomalie de t2m de la boîte sur 30 j avant l'init), z50 calotte sur 30 j.
- **Contrôle sur le plateau :** découpler fait *baisser* le skill (Mongolie : ecmf 0,54 → 0,39 ; tout : → 0,32). En hiver, les couplages sont réels et utiles.
- **Printemps :**

| | ecmf | lfpw | ammc | rums |
|---|---|---|---|---|
| Skill brut | 0,19 | 0,42 | -0,05 | 0,15 |
| Persistance 30 j découplée | **0,30** | **0,47** | **-0,01** | **0,25** |
| Mongolie S3 découplée | 0,24 | 0,27 | -0,16 | 0,19 |
| Tout découplé | 0,32 | 0,36 | -0,12 | 0,27 |
| MOS p + 4 prédicteurs | 0,28 | 0,45 | -0,01 | 0,16 |
| r(persistance → prévision / → obs) | 0,46 / -0,17 | 0,27 / -0,10 | 0,38 / -0,11 | 0,42 / -0,17 |

- **La persistance excessive est un défaut démontré et commun aux 4 modèles :** au printemps, la t2m prévue reste liée à l'anomalie des 30 jours précédents (r = 0,27 à 0,46), alors que la t2m observée lui est légèrement anti-corrélée (-0,10 à -0,17). La découpler fait monter le skill pour les 4 modèles (+0,04 à +0,11). Chaque gain pris seul n'est pas significatif avec 18 ans, mais le signe est le même partout.
- **Le couplage amont (Mongolie) n'est pas un défaut net :** le découpler aide un peu ecmf et rums, mais dégrade lfpw et ammc (chez lfpw, le lien observé reste à 0,37 au printemps).
- **Ordre de grandeur :** le skill récupéré (ecmf 0,19 → 0,30) reste loin du niveau d'hiver (≈ 0,55). **La chute du printemps vient donc surtout d'une perte de prévisibilité dans la réalité** (la part de la variance de t2m expliquée par la circulation passe de 55 % à 20 %, session du 21/12). La persistance excessive des modèles n'en est qu'une cause secondaire.

## Re-prévisions S2S plus récentes : ce qui existe dans MARS (class=s2)
- **Correction :** un premier inventaire, limité aux dates de version 2024 et au seul membre de contrôle, avait manqué la nouvelle version de lfpw (signalée par l'utilisateur). Inventaire refait sur les dates de version 2019-2026.

| Centre | Version la plus récente | Années de re-prévision | Membres (cf + pf) | Inits |
|---|---|---|---|---|
| **ecmf** | 2025-2026, calculées à la volée | **2005-2024** pour les dates de version 2025 (20 ans) | 11 | lundi et jeudi |
| **lfpw** | **2025-06-01 (fixe)** | **1999-2024 (26 ans)** | **11** | 1, 9, 17, 25 de chaque mois |
| rums | 2025-2026, à la volée | 1991-2020 (30 ans) | 11 | jeudi |
| rjtd | 2026-01-31 (fixe) | 1991-2020 (30 ans) | 14 (13 pf) | 721 dates |
| rksl | 2025-2026, à la volée | 1993-2022 (30 ans) | 8 | |
| egrr | 2025-2026, à la volée | 1993-2016 | 7 | |
| cwao | 2025-2026 | 2001-2020 | 4 | |
| babj | 2025 | 2008-2024 | 4 | |
| ammc, kwbc, isac | rien de récent | | | |

- **Cycles ECMWF :** l'IFS 50r1 est opérationnel depuis le 12/05/2026, et ses premières re-prévisions sous-saisonnières correspondent à la date de version du 21/05/2026. Les dates de version de janvier à mai 2025 relèvent donc toutes du cycle précédent (49r1, à confirmer) : c'est un ensemble homogène sur 2005-2024.
- **Multimodèle récent possible : ecmf + lfpw sur 2005-2024** (20 ans, 11 membres chacun, une seule version chacun). rums, rjtd ou rksl pourraient s'ajouter sur 2005-2020 ou 2005-2022, ce qui réduit la période commune.
- **Prolongement d'ERA5 à 2019-2024 lancé** (toutes les variables ; `download_era5_mars.sh`, indices de tableau 119-124).

## Re-prévisions récentes : extraction lancée
- **Script :** `$PERM/TEST_ADVECTION/s2s_t2m_recent.py <modèle>`, job 31805254 (`run_recent.sh`, tableau ecmf/lfpw/rums). Sorties `s2s_t2m_<modèle>_v2025.nc` (init, day 1-32, lat, lon ; moyenne d'ensemble sur 11 membres, contrôle compris ; domaine 20-80N, 0-200E, 1,5°). Inits de janvier à mai, 4 par mois :
  - ecmf : dates de version 2025 (49r1), années 2005-2024. En 2025, les dates de version reviennent tous les deux jours (01, 03, 05…), pas le lundi : le premier essai (lundis) a échoué. Relancé (job 31805765) avec les dates les plus proches des 1, 9, 17 et 25 de chaque mois (`dates_ecmf_2025.txt`), comme lfpw ;
  - lfpw : version 2025-06-01, inits les 1, 9, 17 et 25, années 1999-2024 ;
  - rums : dates de version 2025, 4 premiers jeudis de chaque mois, années 1991-2020.
- Le script vérifie qu'il y a 11 membres, aucune valeur manquante et toutes les inits attendues. Il n'y a pas de fichier `DATA/RAW` de référence pour ces versions : vérifier les ordres de grandeur dans les logs `job_rec.31805254_*.log`.
- **ERA5 prolongé à 2019-2024** pour toutes les variables (job 31804340) : vérifier que `DATA/ERA5_daily/*/` contient bien 1979-2024 et qu'aucun log `era5_mars_*.31804340.log` ne signale d'erreur.

## Bilan de la session
- **Retrait conjoint de tous les prédicteurs :** le plateau reste pour ecmf, lfpw et ammc. Seul le pic de rums disparaît.
- **Écartés :** MJO et SST à l'init (pas de lien robuste dans les obs).
- **Précurseur :** une anomalie de t2m eurasienne se forme après l'init (de J+7 à J+20). Les modèles la prévoient, et une bonne part de leur skill sur la boîte passe par elle (résultat en partie circulaire).
- **Cible :** en hiver, le skill d'une grande cible eurasienne égale celui de la boîte, mais seule la boîte chute au printemps. **L'étude est reformulée en deux questions** (Q1 : prévisibilité eurasienne d'hiver ; Q2 : chute de la boîte au printemps).
- **Stratosphère :** z50 sur la calotte polaire (30 j avant l'init) est le meilleur prédicteur à l'init pour l'Eurasie. Elle explique une partie du skill eurasien de mi-mars à début avril, pas celui de janvier-février ni celui de la boîte.
- **Contributions par année :** 2002 et 2008 dominent, mais avec la concentration attendue pour 18 ans.
- **Recalibration :** la persistance excessive des modèles au printemps est démontrée (+0,04 à +0,11 de skill pour les 4 modèles une fois retirée), mais la chute vient surtout d'une perte de prévisibilité dans la réalité.
- Membre de contrôle et nombre de membres : à harmoniser au moment de finaliser (11 membres visés).

## Pour la prochaine session (décidé avec l'utilisateur le 22/12/2026)
1. **Analyser les re-prévisions récentes** (ecmf 2005-2024, lfpw 1999-2024, rums 1991-2020) avec ERA5 jusqu'en 2024 :
   - profils de skill sur la boîte et sur l'Eurasie : le plateau et la chute propre à la boîte se retrouvent-ils ? Comparer les années communes (2005-2013) avec les anciennes versions, puis les années nouvelles ;
   - rums sur 30 ans : son pic de début mars tient-il ?
   - multimodèle ecmf + lfpw sur 2005-2024 (20 ans) ;
   - diagnostics clés : précurseur de semaine 3, stratosphère (z50), persistance et recalibration de printemps ; intervalles de confiance par bootstrap sur les années.
   - Adapter `precurseur_models.py`, `profil_regions.py`, `strat_models.py` et `recal.py` : ils supposent 18 ans et lisent `s2s_t2m_<mod>.nc` ; les nouvelles versions ont un autre nombre d'années (20, 26 ou 30) et d'autres dates d'init.
2. **Faire le point sur une storyline d'article :** identifier les questions non résolues, et dire pour chacune si elle est critique pour un article ou non.
