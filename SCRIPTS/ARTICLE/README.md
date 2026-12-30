# Article scripts

Everything starts from the 2025 versions of the S2S re-forecasts (ecmf, lfpw, rums; 11 members) and from ERA5.
Python: `/perm/tow/conda/window/bin/python`.

| Step | Folder | Command |
|---|---|---|
| 1. MARS extraction (long; files already present are skipped, except by `s2s_t2m_recent.py`) | `EXTRACTION/` | `sbatch extraire.sh <script.py>`, `champs_fixes.sh` |
| 2. Regional series, 3° fields, observed snow | `ANALYSE/` | `sbatch preparer.sh` |
| 3. All analyses | `ANALYSE/` | `sbatch --dependency=afterok:<job of step 2> analyser.sh` |
| 4. Data for the figures | `FIGURES/` | `sbatch donnees_figures.sh` (after step 3) |
| 5. PDF of the six figures with captions | `FIGURES/` | `figures_article.py` |
| 6. PDF of the eight supplementary figures | `FIGURES/` | `figures_supplement.py` (after step 3) |

**Shared code:** `article_tools.py` (paths, seasons, regions, statistics, 850 hPa budget) and
`EXTRACTION/s2s_tools.py` (start dates and MARS requests).

**Input not made here:** daily ERA5 (`SCRIPTS/PREPARE_DATA/download_era5_mars.sh`) and the NOAA/Rutgers snow cover
record, downloaded by hand to `/hpcperm/tow/OBS_NEIGE/NOAA_CDR/`.

**Data:** members in `/hpcperm/tow/S2S_MEMBRES/`, ERA5 at 850 hPa in `/hpcperm/tow/ERA5_850/`, intermediate files in
`DATA/ARTICLE/`, text results in `DATA/ARTICLE/RESULTATS/`, figures in `PLOTS/ARTICLE/`.

| Figure | Content | Related analysis scripts |
|---|---|---|
| 1 | Skill maps | `continents.py`, `regions_meme_taille.py` |
| 2 | Skill and potential predictability, January to May | `skill_profils.py`, `previsibilite_potentielle.py` |
| 3 | Observed precursors of East Asian temperature (ERA5) | computed in `donnees_figures.py`; control tests: `precurseur_controles.py`; earlier windows (choice of days 12-18): `fenetres_precurseur.py`; boxes shifted in longitude (position of western Siberia): `boites_decalees.py` |
| 4 | Path of the Siberian anomaly in ERA5 | `bilan_era5.py`, `echange_vents.py`, `vitesse_anomalie.py` |
| 5 | Temperature budget, ERA5 and re-forecasts | `bilan_era5.py`, `bilan_modeles.py` |
| 6 | Link from Siberia to East Asia | `lien_siberie_boite.py`, `bilan_modeles.py` |
| S5 | Initial mode (maps) and share of the skill linked to it | `mode_initial.py` |
| S6 | Spring: 500 hPa circulation and snow | `circulation_boite.py`, `neige_boite.py` (observed snow: `neige_obs.py`) |
| S8 | Other definitions of winter and spring | `decoupage_saisons.py` |

`enso.py` (no figure) checks that ENSO does not explain the skill over East Asia, and
`stratosphere.py` (no figure) does the same for the polar vortex (50 hPa), `mjo.py` (no figure) for the MJO (OMI index, downloaded from
NOAA PSL to `DATA/RAW/NOAA_INDICES/`). `previsibilite_siberie.py` (no figure) compares
the skill over western Siberia at days 12-18 with persistence and potential predictability. `neige_initiale.py` (Sect. S3) tests
the link between initial snow over extratropical Asia and later East Asian temperature, and `neige_retrait.py` (Sect. S3)
removes initial snow cover (NOAA; regions, modes, map index) from the skill, as `enso.py` does for ENSO.
The ERA5 snow results of `neige_initiale.py` are not used in the article.

All supplementary figures are drawn from the text results; S1 to S4 and S7 use the analyses of the main figures.

**Conventions:** forecast `day` d is valid at start date + d - 1; winter = start dates 10 January to 10 March, spring =
1 April to 20 May; days are counted from the start date (day 1); weeks 3+4 = days 19 to 32, precursor = days 12 to 18; 95 % confidence intervals from a bootstrap over years; linear
trends removed.

**Names in the text results (in French):** boite = East Asia box, SO or SibOcc = western Siberia, hiver = winter,
printemps = spring, maille = grid cell, ecart = difference.

`skill_profils.py` also uses the former model versions: their `s2s_t2m_<model>.nc` files were copied, and their extraction is
not included here. If a region changes, delete `mem_<model>.nc` before step 3 so that it is computed again.
