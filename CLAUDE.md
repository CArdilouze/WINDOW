# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What this is

A research analysis project, not a software package. It studies a "window of opportunity" in sub-seasonal (S2S) forecasts: high skill for 2 m temperature (t2m) at weeks 3+4 for forecasts started in **early March** (init_in_year ≈ 9) over an **East Asia / China box (lon 105–146°E, lat 35–58°N)**. The goal is to find a likely physical driver of this skill peak (AO, z500 persistence, snow, …). The original plan was to use Liang-Kleeman causality metrics, but that has been dropped (see `NOTES/Contexte_scientifique.txt`, which holds the article draft). Progress notes are in `NOTES/le_point*.txt`. Comments and notes are in French.

Models are S2S re-forecast centres, named by ECMWF/S2S origin code: `ecmf` (ECMWF), `lfpw` (Météo-France/CNRM), `ammc` (BoM), `rums` (HMCR). ERA5 is the verification reference.

## Running

- There is no build, test suite, linter, or CLI. Each script is a standalone top-level Python script, run as `python SCRIPTS/<script>.py` or interactively in ipython. Parameters (variable `t2m`/`z500`, model list, init selection, box) are changed by editing the assignments at the top of each script. Often a variable is assigned twice in a row and the second assignment wins.
- Python environment: conda env at `$PERM/conda/window` (`/perm/tow/conda/window`), defined in `environment.yml`. Activate with `module load conda && conda activate $PERM/conda/window`, or call `$PERM/conda/window/bin/python` directly. `python` is not on PATH otherwise.
  - It is a trimmed version of the user's CNRM env (`env_python_DEFAULT.txt`), with the versions that matter for results kept the same: Python 3.11, numpy 1.26, pandas 2.3, xarray 2025.9.0, xesmf 0.8.10, xarray-regrid 0.4.1, xeofs 3.0.4, xskillscore 0.0.24. The Météo-France pip packages (epygram…) are left out.
  - Keep `setuptools<81`: xskillscore 0.0.24 imports `pkg_resources`.
  - Don't put conda envs on `$HPCPERM`. It's Lustre, and from login nodes imports there are very slow (xskillscore took more than 400 s, against 5 s on `$PERM`).
  - The package cache can stay there: set `CONDA_PKGS_DIRS=$HPCPERM/conda/pkgs` before installing, to keep it out of `$HOME`. A fully pinned solve hangs; pin only what affects results.
- The helper modules are in `SCRIPTS/tools/`. Each script adds that folder to its import path with `sys.path.insert(0, "/home/tow/WINDOW/SCRIPTS/tools")` just before importing them. Any new script needs that line too.
  - `readnc_tools` (`rd`): only `rd.read_ref(idir, [var], 'era5')` is used. It loads the daily ERA5 files from `idir/<var>/`, joins 1979–1992 with 1993–2018, renames lat/lon, converts `z` → `z500` in metres (÷ 9.81), and regrids everything onto a global 1° grid with xesmf.
  - `plot_tools` (`pt`): only `pt.polarCentral_set_latlim` is used, for circular polar maps.
  - `readnc2_tools` (`rd2`) is imported everywhere but never used.
  - The tools modules have their own hardcoded `/cnrm/...` paths (MERRA2 and JRA55 snow), but this project doesn't use them.
  - `myfunc`: only `bootstrap1(ds, var, Niter)` is used, by `compute_weekly_corr_by_gridpoint.py` and `compute_CCA_analysis.py`. It expects a dataset with a `real` dim (`'previ'`/`'obs'`) and a `year` dim. It resamples years with replacement using xskillscore, and returns the 2.5% and 97.5% quantiles of the Pearson r. A correlation counts as significant when that interval excludes 0.
- The scripts also need the third-party packages xarray, xarray_regrid, xesmf, xeofs, xskillscore and cartopy.
- Paths are hardcoded absolute strings at the top of each script. `pathin` (also `pathin2` and `dirout`) points to `/home/tow/WINDOW/DATA/RAW/`. `DATA` is a symlink to `/perm/tow/DATA` (`$PERM/DATA`), and `/home/tow/WINDOW` is the same directory as this repo. `pathplot` points to `/home/tow/WINDOW/PLOTS/`. `DATA/` and `PLOTS/` are git-ignored.
- The daily NOAA indices are in `DATA/RAW/NOAA_INDICES/`: AO (1950–2023-03) and NAO (1950–2020-11) as `date value` text files, and ENSO as seasonal values (`SEASYEAR TEMP ANOM`, through 2025).
- Daily ERA5 is in `DATA/ERA5_daily/{t2m,z500}/` (`pathobs`, read through `rd.read_ref`): one file per year, 1979–2018, global 1°. It is extracted from MARS by `PREPARE_DATA/download_era5_mars.sh` (Slurm array, safe to re-run: existing years are skipped). The definitions match the user's CNRM files, so keep them: **t2m is a daily mean, z500 is the 00 UTC value** (stored as geopotential `z`; `read_ref` divides by 9.81).
  - `rd.read_ref` loads the whole globe and exceeds the 8 GB limit of an interactive session. Run the `decorrelation_time_*` scripts through `sbatch` (48 GB worked), or read only the box directly from the yearly files. These scripts overwrite `PLOTS/`, and `decorrelation_time_over_box.py` saves its `.npy` in the current directory.
  - For other variables (snow, soil moisture, …), MARS works directly from this machine: ERA5 is `class=ea`.
  - The raw S2S GRIB files are not on this machine, so `prepare_data_model_era5.py` can't run. Work from the processed files in `DATA/RAW/`, and don't redo that processing unless asked.

## Data pipeline

1. `SCRIPTS/PREPARE_DATA/prepare_data_model_era5.py`: reads the raw S2S GRIB files (`<mod>_pf|cf<sfc|pl>_<date>.grb`). It averages lead days 19–32 (weeks 3+4) and the ensemble members, keeps at most 4 inits per month, and regrids `ammc` to `target_grid.nc`. It then builds the matching ERA5 week-3+4 means. Output per calendar month `MM`: `<var>_<MM>_<mod>.nc` (forecast) and `<var>_<MM>_<mod>_era5.nc` (obs).
2. `PREPARE_DATA/prepare_data_obs_AO.py`: computes a 14-day rolling-mean NOAA AO index and writes `14daymean_rolling_AO.nc`.
3. `PREPARE_DATA/compute_weekly_corr_by_gridpoint.py` → `<var>_corr_<mod>.nc` and `<var>_statsig_<mod>.nc` (bootstrap significance), one value per gridpoint. `compute_weekly_corr_regional.py` → `<var>_corr_<mod>_regional.nc` (box-averaged first, then correlated).
4. Analysis/plot scripts in `SCRIPTS/` read these files: skill maps, year-round skill over the box, decorrelation times (cached as `*.npy` in `SCRIPTS/`), AO–t2m regression, and CCA (`PREPARE_DATA/compute_CCA_analysis.py`, currently being tuned on the init selection; it gives poor results for `lfpw`).

### The key indexing convention

The monthly files are concatenated along `init` and reshaped into `(year, init_in_year)`. There are 4 inits per month × 12 months = 48 `init_in_year` values (1-based), and 18 years (1996–2013 overlap). Anomalies are taken per `init_in_year` across years, and correlations (ACC) are computed over the `year` dimension. Forecast and obs are stacked on a `real` dim (`'previ'`, `'obs'`). This reshape relies on the exact 4-inits-per-month layout written by step 1, so changing the init selection upstream breaks every downstream script.
