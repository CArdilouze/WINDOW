# Journal de session — 19 décembre 2026

Portage du projet WINDOW de l'environnement CNRM vers ECMWF (`ac6`), avec Claude Code.

## Ce qui a été fait

### Dépôt et chemins (commits `7b427a1`, `31049ab`)
- `CLAUDE.md` créé : contexte scientifique, chaîne de traitement, convention `(year, init_in_year)`, environnement.
- Chemins des scripts : `pathin` et `dirout` → `/home/tow/WINDOW/DATA/RAW/` (`DATA` est un lien vers `$PERM/DATA`, déplacé depuis `$SCRATCH` le 19/12/2026), `pathplot` → `/home/tow/WINDOW/PLOTS/`.
- Modules d'aide déplacés dans `SCRIPTS/tools/` (`readnc_tools`, `readnc2_tools`, `plot_tools`, `myfunc`). Chaque script les trouve grâce à `sys.path.insert(0, "/home/tow/WINDOW/SCRIPTS/tools")`.
- Indices NOAA (AO, NAO, ENSO) rangés dans `DATA/RAW/NOAA_INDICES/`.
- **Toujours absents** : l'ERA5 journalier (`pathobs`, encore sur `/cnrm/...`) et les GRIB S2S bruts. Ils ne servent qu'à refaire le prétraitement et aux scripts `decorrelation_time_*`, dont les résultats sont déjà en cache dans `SCRIPTS/*.npy`. On travaille sur l'ERA5 prétraité de `DATA/RAW`.

### Environnement Python (commit `3d0c446`)
- Environnement conda dans **`$PERM/conda/window`**, défini par `environment.yml`. C'est une version allégée de `env_python_DEFAULT.txt`.
  ```
  module load conda
  conda activate $PERM/conda/window
  ```
- Les versions qui comptent sont les mêmes qu'au CNRM : Python 3.11, numpy 1.26.4, pandas 2.3.3, xarray 2025.9.0, xesmf 0.8.10, xarray-regrid 0.4.1, xeofs 3.0.4, xskillscore 0.0.24.
- `setuptools<81` est obligatoire, parce que xskillscore 0.0.24 utilise `pkg_resources`.
- **Ne pas installer d'environnement sur `$HPCPERM`** (Lustre) : depuis un nœud de connexion, importer xskillscore y prenait plus de 400 s, contre 5 s sur `$PERM`. Le cache des paquets reste dans `$HPCPERM/conda/pkgs`. Fixer toutes les versions fait tourner le solveur conda sans fin.

### Vérification des scripts avec le nouvel environnement
Les tests ont tourné sur des copies des scripts, qui écrivent dans `$SCRATCH/TEST_ENV/` (`data/`, `plots/`, `logs/`, `scripts/`). `DATA/RAW` et `PLOTS` n'ont pas été modifiés.

| Script | Résultat |
|---|---|
| `prepare_data_obs_AO.py` | `14daymean_rolling_AO.nc` identique |
| `compute_weekly_corr_regional.py` (t2m, z500) | 8 fichiers identiques (écarts de l'ordre de 1e-16) |
| `AO_t2m_regression.py` | plantait (`KeyError: 't2m'`, bug du script) ; une fois corrigé, `t2mlfpw_corr_obs_AO.nc` est identique |
| `corr_analysis_maps.py`, `year_round_skill_over_box.py`, `compute_CCA_analysis.py` | 38 figures quasi identiques (0,2 à 2,4 % de pixels différents, à cause du rendu) |
| `corr_analysis_maps_early_march.py` | hachures de significativité absentes avec matplotlib 3.11 (présentes au CNRM, en 3.10.3) ; corrigé |
| `compute_weekly_corr_by_gridpoint.py` | `*_corr_*.nc` identiques, `t2m_statsig_*.nc` très proches (bootstrap aléatoire) ; problème de mémoire corrigé, voir plus bas |

### Corrections des scripts (commit `9d7d442`)
- `AO_t2m_regression.py` : `xr.concat` de deux DataArray renvoie un DataArray, donc `dd['t2m']` échouait. Le script corrèle maintenant directement `anom_t2m` (obs) avec `ao_da`.
- `corr_analysis_maps_early_march.py` : `alpha=0` retiré de `contourf`, car avec matplotlib 3.11 il masque aussi les hachures.

## Calcul point par point : validé

`compute_weekly_corr_by_gridpoint.py` a tourné en batch sur les 4 modèles (QOS `nf`, 8 CPU, 64 Go demandés) : jobs 30916793 (t2m, 18 min) et 30916794 (z500, 20 min).
- **Mémoire :** les premiers essais (jobs 30915487 et 30915488, 48 Go) ont été tués vers 55 Go, parce que dask calculait les 48 bootstraps d'un coup à l'écriture de `*_statsig_*.nc`. Avec `.load()` à chaque date, le pic mesuré est de 3 à 6 Go. Correction appliquée au script d'origine.
- **`*_corr_*.nc` :** les 8 fichiers sont identiques aux références (écart nul pour t2m, < 1e-15 pour z500).
- **`t2m_statsig_*.nc` :** même proportion de points significatifs (à 0,03 point près), et 96,4 à 96,8 % des points classés pareil. Le reste vient du bootstrap, tiré sans graine fixe.
- **`z500_statsig_*.nc` :** pas de référence. Les nouveaux fichiers, produits le 19/12/2026, ont été copiés dans `DATA/RAW`.

## Prochaines étapes
1. Reprendre le travail scientifique, en suivant `le_pointSept2026.txt` : sélection des initialisations dans `compute_CCA_analysis.py`, qui donne de mauvais résultats pour lfpw, et recherche d'un driver du pic de prévisibilité de début mars sur la boîte Chine.
