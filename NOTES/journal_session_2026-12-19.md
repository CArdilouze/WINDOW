# Journal de session — 19 décembre 2026

Portage du projet WINDOW de l'environnement CNRM vers ECMWF (`ac6`), avec Claude Code.

## Ce qui a été fait

### Dépôt et chemins (commits `7b427a1`, `31049ab`)
- `CLAUDE.md` créé : contexte scientifique, chaîne de traitement, convention `(year, init_in_year)`, environnement.
- Chemins des scripts : `pathin` et `dirout` → `/home/tow/WINDOW/DATA/RAW/` (`DATA` est un lien vers `$SCRATCH/DATA`), `pathplot` → `/home/tow/WINDOW/PLOTS/`.
- Modules d'aide déplacés dans `SCRIPTS/tools/` (`readnc_tools`, `readnc2_tools`, `plot_tools`, `myfunc`). Chaque script les trouve grâce à `sys.path.insert(0, "/home/tow/WINDOW/SCRIPTS/tools")`.
- Indices NOAA (AO, NAO, ENSO) rangés dans `$SCRATCH/DATA/RAW/NOAA_INDICES/`.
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
| `corr_analysis_maps_early_march.py` | hachures de significativité absentes avec matplotlib ≥ 3.10 ; corrigé |
| `compute_weekly_corr_by_gridpoint.py` | `*_corr_lfpw.nc` identiques ; le calcul de `statsig` manque de mémoire → **en cours**, voir plus bas |

### Corrections des scripts (commit `9d7d442`)
- `AO_t2m_regression.py` : `xr.concat` de deux DataArray renvoie un DataArray, donc `dd['t2m']` échouait. Le script corrèle maintenant directement `anom_t2m` (obs) avec `ao_da`.
- `corr_analysis_maps_early_march.py` : `alpha=0` retiré de `contourf`, car depuis matplotlib 3.10 il masque aussi les hachures.

## En cours au moment de partir

Les jobs Slurm **30916793** (t2m) et **30916794** (z500) font tourner `compute_weekly_corr_by_gridpoint.py` sur les 4 modèles (QOS `nf`, 8 CPU, 64 Go, 12 h maximum).
- **Pourquoi :** les premiers essais (jobs 30915487 et 30915488, avec 48 Go) ont été tués par manque de mémoire (MEMKILL vers 55 Go). Le script laisse dask calculer les 48 bootstraps d'un coup au moment d'écrire `*_statsig_*.nc`.
- **Ce qui a changé, seulement dans la copie de test :** `sig.append(rr.where((q2>0)|(q97<0)).load())`, qui calcule chaque date tout de suite.
- **Suivi des jobs :** `squeue -u $USER`, puis `sacct -j 30916793,30916794 -X --format=JobID,JobName%15,State,Elapsed,MaxRSS`.
- **Journaux :** `$SCRATCH/TEST_ENV/logs/gridpoint_{t2m,z500}.<jobid>.log`. **Sorties :** `$SCRATCH/TEST_ENV/data/{t2m,z500}_{corr,statsig}_<mod>.nc`.

### Résultat (ajouté après ton départ)
Les deux jobs ont fini sans erreur : 17 min 38 s pour t2m, 20 min 28 s pour z500. Avec le `.load()`, la mémoire tient dans 64 Go. La comparaison a été faite avec `$SCRATCH/TEST_ENV/scripts/compare_gridpoint.py`.
- **`*_corr_*.nc` :** les 8 fichiers sont identiques. L'écart est nul pour t2m, et inférieur à 1e-15 pour z500.
- **`t2m_statsig_*.nc` :** la part de points significatifs est la même qu'avant, à 0,1 % près (lfpw 43,0 %, ecmf 44,4 %, ammc 35,5 %, rums 33,6 %). Le verdict « significatif ou non » est le même sur 96,4 à 96,8 % des points. Les écarts restants viennent du tirage aléatoire du bootstrap, aux points proches du seuil.
- **`z500_statsig_*.nc` :** il n'y a pas de référence. Ces fichiers sont nouveaux, avec 23 à 34 % de points significatifs selon le modèle.

## Prochaines étapes
1. Appliquer le `.load()` à `SCRIPTS/PREPARE_DATA/compute_weekly_corr_by_gridpoint.py`, puis commit. Ce n'est **pas encore fait**, il faut ton accord.
   - Les fichiers `z500_statsig_*.nc` produits pendant le test peuvent être copiés dans `DATA/RAW` si tu veux les garder.
3. Reprendre le travail scientifique, en suivant `le_pointSept2026.txt` : sélection des initialisations dans `compute_CCA_analysis.py`, qui donne de mauvais résultats pour lfpw, et recherche d'un driver du pic de prévisibilité de début mars sur la boîte Chine.
