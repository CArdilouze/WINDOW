# Article scripts

Everything starts from the 2025 versions of the S2S re-forecasts (ecmf, lfpw, rums; 11 members) and from ERA5.
Python: `/perm/tow/conda/window/bin/python`.

| Step | Folder | Command |
|---|---|---|
| 1. MARS extraction (long; files already present are skipped, except by `s2s_t2m_recent.py`) | `EXTRACTION/` | `sbatch extraire.sh <script.py>`, `champs_fixes.sh` |
| 2. Regional series and 3° 2 m temperature | `ANALYSE/` | `sbatch preparer.sh` |
| 3. All analyses | `ANALYSE/` | `sbatch --dependency=afterok:<job of step 2> analyser.sh` |
| 4. Data for the figures | `FIGURES/` | `sbatch donnees_figures.sh` (after step 3) |
| 5. PDF of the six figures with captions | `FIGURES/` | `figures_article.py` |
| 6. PDF of the seven supplementary figures | `FIGURES/` | `figures_supplement.py` (after step 3) |

**Shared code:** `article_tools.py` (paths, seasons, regions, statistics, 850 hPa budget) and
`EXTRACTION/s2s_tools.py` (start dates and MARS requests).

**Data:** members in `/hpcperm/tow/S2S_MEMBRES/`, ERA5 at 850 hPa in `/hpcperm/tow/ERA5_850/`, intermediate files in
`DATA/ARTICLE/`, text results in `DATA/ARTICLE/RESULTATS/`, figures in `PLOTS/ARTICLE/`.

| Figure | Content | Related analysis scripts |
|---|---|---|
| 1 | Skill maps | `continents.py` |
| 2 | Skill and potential predictability, January to May | `skill_profils.py`, `previsibilite_potentielle.py` |
| 3 | Observed precursors of Northeast Asian temperature (ERA5) | computed in `donnees_figures.py` |
| 4 | Path of the Siberian anomaly in ERA5 | `bilan_era5.py`, `echange_vents.py` |
| 5 | Temperature budget, ERA5 and re-forecasts | `bilan_era5.py`, `bilan_modeles.py` |
| 6 | Link from Siberia to Northeast Asia | `lien_siberie_boite.py`, `bilan_modeles.py` |

Supplementary figures S1 to S4 and S6 are drawn from the text results. S5 (initial mode) and S7 (spring circulation
and snow) use results copied to `RESULTATS/SUPPLEMENT/`; their scripts are not included here yet.

**Conventions:** forecast `day` d is valid at start date + d - 1; winter = start dates 10 January to 10 March, spring =
1 April to 20 May; weeks 3+4 = start date +19 to +31; 95 % confidence intervals from a bootstrap over years; linear
trends removed.

**Names in the text results (in French):** boite = Northeast Asia box, SO or SibOcc = western Siberia, hiver = winter,
printemps = spring, maille = grid cell, ecart = difference.

`skill_profils.py` also uses the former model versions: their `reg_<model>.nc` files were copied, and their extraction is
not included here.
