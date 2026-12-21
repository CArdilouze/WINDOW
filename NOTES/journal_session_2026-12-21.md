# Journal de session du 21/12/2026

## Retrait conjoint des prédicteurs initiaux : le skill reste en grande partie
- **Script :** `$PERM/TEST_NEIGE/joint.py <modèle>` (hors dépôt). Sorties dans `joint_<modèle>.txt`. Il reprend la préparation de `snow.py` : moyennes sur la boîte, tendance retirée, normalisation par init, début mars = inits 8-10, soit 54 échantillons (18 années × 3 inits).
- **Méthode :** régression linéaire multiple de t2m semaines 3+4 sur les prédicteurs, ajustée séparément pour les obs et pour la prévision, en validation croisée (une année retirée). Le skill est recalculé sur les résidus. Nul : mêmes prédicteurs permutés entre années (1000 tirages), pour mesurer la baisse due au seul fait d'ajouter des régresseurs.

| Début mars | ecmf | lfpw | ammc | rums |
|---|---|---|---|---|
| Skill brut | 0,66 | 0,61 | 0,53 | 0,65 |
| Sans t2m, z500 et AO initiaux | 0,56 (p = 0,015) | 0,44 (p = 0,003) | 0,48 (p = 0,08) | 0,60 (p = 0,05) |
| Sans t2m, z500, AO et neige (eau) | 0,51 (p = 0,01) | 0,47 (p = 0,02) | 0,44 (p = 0,06) | 0,55 (p = 0,03) |
| Modèle statistique (4 prédicteurs) → t2m ERA5, VC | 0,34 | 0,45 | 0,30 | 0,36 |

p : probabilité qu'un retrait de prédicteurs au hasard fasse baisser le skill autant.

- **La baisse est réelle mais limitée.** Elle est significative pour ecmf, lfpw et rums, à la limite pour ammc. Après retrait, il reste 70 à 90 % du skill brut, soit 0,44 à 0,60.
- **Le pic de début mars survit au retrait** pour ecmf, rums et ammc : il reste le maximum local du profil sur l'année. Pour lfpw, le retrait le creuse : il vaut 0,28 à la fenêtre suivante, contre 0,58 brut.
- **Les prédicteurs locaux n'expliquent pas le skill des modèles.** Leur modèle statistique prévoit la t2m ERA5 avec r = 0,30 à 0,45, moins bien que les modèles dynamiques. Les modèles et ERA5 répondent de la même façon à ces prédicteurs : les parties expliquées sont corrélées à 0,8-0,9.
- **Le jeu à 5 prédicteurs (avec la couverture neigeuse) n'est pas fiable** : les deux variables de neige sont colinéaires, et pour ammc le skill remonte à 0,56. Garder le jeu à 4.
- **Conclusion :** l'état initial local (t2m, z500, AO sur 7 jours, neige sur la boîte) explique une partie du skill de début mars, surtout pour lfpw, mais pas l'essentiel. La source principale est à chercher hors de la boîte ou dans d'autres compartiments : neige à l'ouest de la Russie, circulation à grande échelle, stratosphère, océan.
- **Limites :** relations linéaires et moyennes sur la boîte seulement, 18 années, et les 3 inits d'une même année ne sont pas indépendantes.

## Neige sur l'ouest de la Russie : forte en 1996-2013, pas retrouvée sur des années indépendantes
- **Données :** neige ERA5 `sd` étendue à 1979-2018 (job 31468017, années 1979-1995 et 2014-2018), dans `DATA/ERA5_daily/sd/`.
- **Scripts :** `$PERM/TEST_NEIGE/wrus_models.py <modèle>` (partie A, 1996-2013 avec les modèles), sorties dans `wrus_<modèle>.txt`. `wrus_era5.py` (partie B, ERA5 seul, 1979-2018), sortie dans `wrus_era5.txt`. Zone WR : 54-58N, 26-42E, choisie le 20/12 sur la carte 1996-2013. Variantes : zone large 50-62N, 20-50E ; témoin Oural 54-62N, 50-65E.

### Partie A : 1996-2013, début mars
| | ecmf | lfpw | ammc | rums |
|---|---|---|---|---|
| Neige WR → t2m ERA5, r | -0,63 | -0,65 | -0,64 | -0,63 |
| Idem, sachant AO 7 j et 30 j | -0,64 | -0,62 | -0,68 | -0,63 |
| Neige WR → t2m prévue, r | -0,68 | -0,43 | -0,60 | -0,58 |
| Skill brut | 0,66 | 0,61 | 0,53 | 0,65 |
| Skill sans la neige WR (VC) | 0,41 | 0,51 | 0,26 | 0,46 |
| Skill sans neige WR, AO 30 j et 4 locaux (VC) | 0,25 | 0,37 | 0,23 | 0,40 |

- Toutes les p sont inférieures ou égales à 0,03, sauf pour la prévision lfpw sachant l'AO (r = -0,26, p = 0,19).
- La relation n'est pas une trace de l'AO : la corrélation avec l'AO des 7 jours précédents vaut environ -0,45, mais la corrélation partielle ne change pas.
- Elle est propre à début mars : le profil passe de 0 en janvier à -0,63 aux inits 8-10, puis devient positif en avril.
- Le témoin Oural est nul.
- Retirer la neige WR fait chuter le skill beaucoup plus que les prédicteurs locaux.

### Partie B : ERA5 seul, inits du 25/02, 03/03 et 10/03
| Neige WR → t2m sem. 3+4 | r (p) | sachant AO 7 j et 30 j |
|---|---|---|
| 1996-2013 (années du choix de la zone) | -0,63 (0,002) | -0,64 |
| **Années indépendantes, 1979-95 et 2014-18 (22 ans)** | **-0,17 (0,37)** | -0,09 |
| Zone large, années indépendantes | -0,28 (0,15) | -0,21 |
| 1979-2018 (40 ans, inclut les années du choix) | -0,44 (0,002) | -0,33 |

- **Hors échantillon, la relation n'est pas retrouvée** : même signe, mais faible et non significative. Sur les années indépendantes, le profil saisonnier n'a pas de pic début mars (il est positif en janvier). Le -0,44 sur 40 ans est surtout porté par 1996-2013.
- **Interprétation la plus probable :** une relation d'échantillon sur 18 ans, gonflée par le choix a posteriori de la zone. Les modèles la « reproduisent » parce que leurs prévisions suivent les obs pendant ces mêmes années. Le retrait du skill montre seulement que les années où les modèles sont bons sont, en 1996-2013, des années de forte anomalie de neige à l'ouest.
- **Explication alternative, non testable ici :** une relation non stationnaire, présente seulement sur 1996-2013, ou une neige ERA5 moins fiable avant les années 2000 (moins d'observations assimilées). On ne peut pas vérifier le skill des modèles hors 1996-2013.
- **Lien avec l'AO, robuste :** l'AO pendant les semaines 3+4 est liée à t2m de la boîte (r = +0,47 sur 40 ans, +0,31 sur les années indépendantes). La neige WR ne prévoit pas cette AO future (r = -0,20 sur 40 ans, +0,03 sur les années indépendantes).
- **Piste suivante :** le skill de début mars passe-t-il par la prévision de la circulation de type AO en semaines 3+4 (indice AO/NAM sur z500 prévu, dans `DATA/RAW`) ?

## Le skill passe-t-il par la prévision de l'AO en semaines 3+4 ? En partie, mais ça n'explique pas le pic de début mars
- **Scripts :** dans `$PERM/TEST_AO/` (hors dépôt).
  - `ao500.py motif` : indice AO500 = EOF1 de z500 ERA5 journalier (moyennes 14 j, janvier-avril 1979-2018, au nord de 20N). 13 % de variance, r = 0,81 avec l'AO NOAA.
  - `ao500.py <modèle>` : projette les z500 semaines 3+4 prévus et ERA5 sur ce motif (fichiers `DATA/RAW`), plus z500 moyen sur la boîte. Sorties `ao500_<modèle>.txt` et `prof_<modèle>.npy`.
  - `couplage_era5.py` : couplage AO-t2m sur 40 ans, sortie `couplage_era5.txt`.
- **Méthode :** retrait de la t2m expliquée par la circulation des semaines 3+4 (AO500 et/ou z500 boîte), chacun dans son propre jeu (obs ou prévision), en VC. Nul : mêmes régresseurs permutés entre années.

| Début mars (inits 8-10) | ecmf | lfpw | ammc | rums |
|---|---|---|---|---|
| Skill t2m brut | 0,66 | 0,61 | 0,53 | 0,65 |
| Skill de l'AO500 en sem. 3+4 | 0,46 | 0,28 | 0,16 | 0,24 |
| AO500 obs ↔ t2m obs | 0,61 | 0,56 | 0,62 | 0,59 |
| Skill t2m sans l'AO500 | 0,48 (p = 0,008) | 0,64 (p = 0,95) | 0,31 (p = 0,001) | 0,43 (p = 0,001) |
| Skill t2m sans le z500 boîte | 0,58 (p = 0,11) | 0,25 (p = 0,001) | 0,33 (p = 0,01) | 0,42 (p = 0,002) |
| Skill de la seule part « AO » de la prévision | 0,43 | 0,19 | 0,25 | 0,44 |

- **Une partie du skill passe par l'AO** pour ecmf, rums et ammc (baisse de 0,2 environ, significative). Pour lfpw, elle passe par le z500 régional (boîte), pas par l'AO.
- **Le skill de l'AO en semaines 3+4 ne culmine pas début mars** (0,16 à 0,46, comparable à janvier). Ce n'est donc pas une meilleure prévision de l'AO qui crée le pic.
- **Le couplage AO-t2m observé paraît maximal début mars en 1996-2013** (0,6 contre 0,2 en janvier), **mais pas sur 40 ans.** Dans ERA5 1979-2018 (AO NOAA, inits hebdomadaires), r vaut 0,37 en janvier, 0,44 de fin février à mi-mars et 0,26 en avril. Sur les 22 années indépendantes, il vaut 0,44 en janvier et 0,33 début mars. La différence mars - janvier n'est significative dans aucun des cas. Le « pic » de 1996-2013 vient surtout d'un couplage faible en janvier sur ces années-là.
- **Conclusion :** l'AO est un canal du skill pour 3 modèles sur 4, mais ni sa prévisibilité ni son couplage avec t2m ne sont propres à début mars. Elle n'explique pas la fenêtre.
- **Limite :** le z500 moyen sur la boîte n'est pas une mesure propre de la circulation. Il contient aussi le signal thermique de la colonne (épaisseur), donc le retrait « z500 boîte » enlève aussi une partie de la température.
- **Observation à creuser :** pour ecmf, une fois AO500 et z500 boîte retirés, il reste un skill de 0,59 début mars, contre 0,2 à 0,4 aux autres dates. Une source non dynamique (surface, rayonnement) ? Ou un artefact du petit échantillon ?

## Bilan de la journée
Aucun driver propre à début mars n'est trouvé. On écarte l'état initial local (t2m, z500, AO, neige sur la boîte), la neige sur l'ouest de la Russie (non robuste hors échantillon) et l'AO en semaines 3+4 (canal partiel, mais pas spécifique à mars). Une question est à trancher avant d'aller plus loin : **le pic de début mars est-il lui-même robuste**, ou est-ce une fluctuation d'échantillonnage sur 18 ans ? Par exemple, son intervalle de confiance par bootstrap sur les années comparé aux fenêtres voisines, ou sa présence dans d'autres jeux de re-prévisions plus longs.

## Le pic de début mars est-il robuste ? Le skill élevé l'est, le « pic » beaucoup moins
- **Script :** `$PERM/TEST_PIC/pic.py` (hors dépôt). Sorties `pic.txt` et `profil_annuel.txt`. Bootstrap sur les 18 années (5000 tirages, mêmes tirages pour toutes les fenêtres et tous les modèles). Multimodèle (MM) : moyenne des 4 prévisions normalisées, contre la moyenne des 4 obs. Fenêtres de 3 inits, tendance retirée.

| Début mars (inits 8-10), IC 95 % | Skill | Écart à la moyenne janv-avr | Écart aux fenêtres voisines (3 à 5 inits) | Max janv-mai en inits 8-10 |
|---|---|---|---|---|
| ecmf | 0,66 [0,38 ; 0,82] | +0,31 [+0,05 ; +0,50] | +0,25 [0,00 ; +0,45] | 54 % des tirages |
| lfpw | 0,61 [0,32 ; 0,79] | +0,13 [-0,11 ; +0,31] | +0,11 [-0,11 ; +0,29] | 35 % |
| ammc | 0,53 [0,18 ; 0,75] | +0,32 [-0,05 ; +0,60] | +0,14 [-0,19 ; +0,40] | 68 % |
| rums | 0,65 [0,39 ; 0,82] | +0,42 [+0,14 ; +0,65] | +0,44 [+0,15 ; +0,69] | 91 % |
| MM | 0,71 [0,41 ; 0,86] | +0,30 [+0,02 ; +0,50] | +0,22 [-0,03 ; +0,42] | 48 % |

- **Le skill de début mars est robuste** : il est nettement positif pour tous les modèles (borne basse de 0,18 à 0,41), et aucune année ne le porte à elle seule. Retirer une année le change de 0,10 au plus ; 2008 et 1999 sont celles qui le soutiennent le plus.
- **Le pic, au-dessus des dates voisines, ne l'est que pour rums**, de justesse pour ecmf. Pour MM, lfpw et ammc, l'écart aux fenêtres voisines n'est pas significatif.
- **Le profil MM est plutôt un plateau qu'un pic** : environ 0,6 de début janvier à mi-mars (0,71 début mars), puis une chute fin mars (0,46 ; 0,37 ; 0,24…), et presque 0 en mai-juin. L'écart « début mars - moyenne janv-avr » vient surtout de cette chute d'avril.
- **Sur l'année entière**, le skill MM vaut aussi 0,6-0,7 en juillet (fenêtres centrées sur les inits 28-29) et 0,4-0,6 d'octobre à décembre. Début mars n'est pas un maximum unique de l'année.
- **Les 4 modèles sont vérifiés sur les mêmes 18 années d'obs.** Leur accord ne vaut donc pas 4 confirmations indépendantes : une particularité de l'échantillon d'obs se retrouverait chez les 4.
- **Cohérence avec le couplage AO-t2m** (couplage_era5, 40 ans) : il vaut environ 0,4-0,5 de janvier à mi-mars, puis tombe à 0,05-0,20 fin mars. La chute du skill fin mars coïncide avec cette chute du couplage. C'est une coïncidence de calendrier, pas une preuve.

### Conséquence pour la question scientifique
« Pourquoi un pic début mars ? » est probablement mal posé, sauf pour rums (et ecmf). La question robuste est : **pourquoi le skill de t2m en semaines 3+4 sur la boîte est-il élevé jusqu'à mi-mars, et pourquoi s'effondre-t-il fin mars ?** Les pistes qui suivent de là : la fin du régime hivernal du couplage AO-t2m, et la fonte des neiges (transition du printemps).
- **Pour confirmer avec des années indépendantes :** les re-prévisions S2S d'ECMWF d'autres cycles (environ 20 ans, jusqu'aux années 2020) sont dans MARS (`class=s2`). Elles permettraient de vérifier le plateau et la chute fin mars sur d'autres années.

## Plateau de skill (janvier - mi-mars) et chute : premier diagnostic
- **Question recentrée** (décidée avec l'utilisateur le 21/12/2026) : pourquoi le skill de t2m en semaines 3+4 sur la boîte est-il élevé jusqu'à mi-mars, et pourquoi chute-t-il ensuite ? On travaille d'abord avec les re-prévisions disponibles. La vérification sur des re-prévisions plus récentes sera décidée ensuite.
- **Script :** `$PERM/TEST_PLATEAU/plateau.py` (hors dépôt), sortie `plateau.txt`. Partie 1 : modèles 1996-2013, fenêtres de 3 inits. Partie 2 : ERA5 1979-2018, inits hebdomadaires, semaines 3+4 = init+19..31.
- **Attention au calendrier :** une init du 24/03 est vérifiée du 12 au 24/04 environ. La chute du skill concerne des périodes vérifiées de mi-avril à mai.

### Quand le skill chute-t-il ?
| Init centrale (environ) | 03/03 | 17/03 | 24/03 | 07/04 | 14/04 | 21/04 |
|---|---|---|---|---|---|---|
| ecmf | 0,66 | 0,51 | 0,45 | 0,35 | 0,20 | 0,07 |
| lfpw | 0,61 | 0,59 | 0,62 | 0,59 | 0,46 | 0,45 |
| ammc | 0,53 | 0,54 | 0,44 | 0,35 | 0,22 | -0,04 |
| rums | 0,65 | 0,40 | 0,13 | -0,02 | 0,06 | 0,15 |

La chute commence vers le 17/03 pour rums, vers le 24/03-07/04 pour ecmf et ammc, et vers le 11/04 pour lfpw. Pour rums et ammc, elle commence au nord de la boîte (au-dessus de 47N), là où la neige fond. Pour ecmf et lfpw, le nord et le sud baissent ensemble.

### ERA5 1979-2018 : ce qui change au même moment (robuste, 40 ans)
| Init centrale | 15/01 | 12/02 | 05/03 | 19/03 | 26/03 | 02/04 | 16/04 |
|---|---|---|---|---|---|---|---|
| Écart-type t2m sem. 3+4 (K) | 2,0 | 1,7 | 1,65 | 1,34 | 1,14 | 0,90 | 0,73 |
| Écart-type AO sem. 3+4 | 1,54 | 1,59 | 1,36 | 1,09 | 0,98 | 0,97 | 0,96 |
| Effet de l'AO sur t2m (K par unité d'AO) | 0,47 | 0,41 | 0,59 | 0,30 | 0,08 | 0,07 | 0,19 |
| Part de variance de t2m due à l'AO | 13 % | 15 % | 24 % | 6 % | 0 % | 1 % | 6 % |
| Persistance t2m (7 j avant → sem. 3+4) | 0,31 | 0,37 | 0,24 | 0,37 | 0,36 | 0,30 | 0,26 |
| Couverture neigeuse nord, sem. 3+4 | 0,81 | 0,75 | 0,61 | 0,50 | 0,44 | 0,38 | 0,24 |
| Variabilité interannuelle de cette couverture | 0,03 | 0,06 | 0,08 | 0,08 | 0,07 | 0,06 | 0,05 |

- **L'empreinte de l'AO sur la boîte disparaît pour les inits de fin mars** (vérifiées de mi- à fin avril). La variabilité de l'AO baisse d'un tiers, et son effet sur t2m (K par unité d'AO) tombe presque à zéro. C'est le même calendrier que la chute du skill.
- **La variance de t2m en semaines 3+4 est divisée par 4 environ entre janvier et mi-avril.** L'amplitude du signal prévu (écart-type de la moyenne d'ensemble) baisse comme elle : ecmf 1,0 → 0,4 K, rums 1,2 → 0,4 K. Le signal prévisible diminue plus vite que le bruit.
- **La persistance de t2m ne change pas jusqu'à fin avril.** Elle n'explique pas la chute.
- **La neige :** fonte au nord de la boîte en avril, et la variabilité interannuelle de la couverture culmine pour les inits de début à mi-mars (vérifiées début-mi avril). Elle coïncide avec la chute, mais aucun test causal n'a été fait.
- **Interprétation provisoire :** le plateau correspond au régime hivernal, où la circulation à grande échelle (AO, et probablement l'anticyclone de Sibérie) produit de fortes anomalies de t2m sur la boîte, en partie prévisibles. Au printemps, cette empreinte dynamique disparaît, et la variabilité qui reste (fonte, processus locaux) est moins prévisible.
- **Mais l'AO ne rend pas compte de toute la chute :** pour ecmf et rums, le skill « sans AO » chute aussi (ecmf 0,58 → 0,10 de mi-mars à mi-avril ; rums 0,30 → 0,04 dès fin mars). Une autre composante de circulation, non mesurée par l'AO, est candidate : l'anticyclone de Sibérie ou le thalweg d'Asie de l'Est (pression au niveau de la mer non encore extraite).
- **Re-prévisions plus récentes :** les diagnostics ERA5 ci-dessus portent sur 40 ans, mais le plateau et la chute du skill eux-mêmes ne sont mesurés que sur 1996-2013.
