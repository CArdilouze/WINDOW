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
