# Journal de session du 20/12/2026

## CCA (t2m prévue / t2m ERA5) : pas la bonne voie pour trouver le driver
- `n_pca_modes=0.95` garde 18 à 30 PC pour 126 échantillons : surapprentissage. Corrélation du mode 1 (inits 4-10) : 0,89 à 0,94 sur les données d'ajustement, mais 0,07 à 0,28 en validation croisée (une année retirée), non significatif.
- Avec 5 PC, en validation croisée : ecmf 0,56 et lfpw 0,53 (p = 0,005), ammc 0,31 (p = 0,075), rums 0,27 (p = 0,13). Les mauvais résultats de lfpw viennent surtout du nombre de PC.
- Le signal n'est pas propre à début mars (valeurs proches en janvier et avril), et une CCA t2m/t2m ne dit pas pourquoi c'est prévisible.
- `compute_CCA_analysis.py` n'a pas été modifié. Diagnostic : `$PERM/TEST_NEIGE/cca_diag.py`, résultats `d_<modèle>.txt`.

## Test de la neige comme driver : terminé, pas de lien démontré
- **Données :** ERA5 `sd` (équivalent en eau, m, 00 UTC) 1996-2013, 18 années sur 18, dans `DATA/ERA5_daily/sd/` (job 31109575). Entrée `sd` ajoutée à `download_era5_mars.py`.
- **Analyse :** job 31109869. Scripts et sorties `res_<modèle>.txt` dans `$PERM/TEST_NEIGE/` (hors dépôt).
- **Méthode :** prédicteurs initiaux moyennés sur la boîte (neige à la date d'init ; t2m, z500 et AO sur les 7 jours précédents) corrélés à t2m de la boîte en semaines 3+4. Début mars = inits 8-10. Tendance linéaire retirée, p par permutation des années. Les "obs" des 4 modèles sont les mêmes 18 années à quelques jours près : ce ne sont pas 4 tests indépendants.

| Début mars, r (p) | ecmf | lfpw | ammc | rums |
|---|---|---|---|---|
| Neige (eau), ERA5 | -0,30 (0,19) | -0,22 (0,34) | -0,33 (0,15) | -0,30 (0,19) |
| Couverture neigeuse, ERA5 | -0,26 (0,26) | -0,34 (0,12) | -0,24 (0,29) | -0,26 (0,26) |
| Couverture neigeuse, prévision | -0,49 (0,02) | -0,34 (0,11) | -0,44 (0,03) | -0,38 (0,03) |
| t2m initiale, ERA5 | +0,37 (0,03) | +0,52 (0,002) | +0,34 (0,07) | +0,38 (0,03) |
| AO initiale, ERA5 | +0,28 (0,18) | +0,33 (0,09) | +0,31 (0,13) | +0,30 (0,15) |
| AO initiale, prévision | +0,40 (0,04) | +0,50 (0,004) | +0,34 (0,08) | +0,46 (0,006) |
| Skill brut | 0,66 | 0,61 | 0,53 | 0,65 |
| Skill sans la neige (eau) | 0,61 | 0,61 | 0,47 | 0,61 |
| Skill sans la t2m initiale | 0,60 | 0,50 | 0,51 | 0,63 |

- **Neige locale :** signe attendu (plus de neige, plus froid), mais non significatif dans ERA5, et quasi nul pour la couverture une fois t2m, z500 et AO initiaux retirés.
- **Modèles :** ils relient davantage la neige à t2m qu'ERA5, mais pas spécialement début mars.
- **Persistance de t2m :** lien le plus net dans ERA5, mais aussi fort en janvier. Elle n'explique qu'une petite partie du skill.
- **Aucun prédicteur, retiré seul, ne fait disparaître le skill.** Le retrait conjoint n'a pas été testé.
- **Piste exploratoire :** la neige à l'ouest (54-58N, 26-42E) est corrélée à environ -0,7 avec t2m de la boîte dans ERA5. Signification globale de la carte limite (p de 0,03 à 0,06), point choisi a posteriori. Peut n'être qu'une trace de l'AO.
- **Limite :** 18 années, donc seul un lien fort est détectable. L'absence de signification n'exclut pas un effet modéré.
- Ne pas relancer l'extraction sans `--array=96-113`, sinon la neige est extraite pour 1979-2018.
