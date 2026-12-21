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
