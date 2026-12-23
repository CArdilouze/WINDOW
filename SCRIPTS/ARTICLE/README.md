# Scripts de l'article

Tout part des re-prévisions S2S versions 2025 (ecmf, lfpw, rums, 11 membres) et d'ERA5. Python : `/perm/tow/conda/window/bin/python`.

| Étape | Dossier | Lancer |
|---|---|---|
| 1. Extraction MARS (longue, fichiers présents sautés) | `EXTRACTION/` | `sbatch extraire.sh <script.py>`, `champs_fixes.sh` |
| 2. Séries régionales et champs t2m | `ANALYSE/` | `sbatch preparer.sh` |
| 3. Toutes les analyses | `ANALYSE/` | `sbatch --dependency=afterok:<ID étape 2> analyser.sh` |
| 4. Données des figures | `FIGURES/` | `sbatch donnees_figures.sh` (après l'étape 3) |
| 5. PDF des 5 figures légendées | `FIGURES/` | `figures_article.py` |

**Données :** membres dans `/hpcperm/tow/S2S_MEMBRES/`, ERA5 850 hPa dans `/hpcperm/tow/ERA5_850/`, intermédiaires dans `DATA/ARTICLE/`, résultats en texte dans `DATA/ARTICLE/RESULTATS/`, figures dans `PLOTS/ARTICLE/`.

| Figure | Sujet | Scripts d'analyse liés |
|---|---|---|
| 1 | Cartes de skill | `continents.py` |
| 2 | Skill et prévisibilité potentielle, janvier à mai | `skill_profils.py`, `previsibilite_potentielle.py` |
| 3 | Trajet de l'anomalie sibérienne, ERA5 | `bilan_era5.py`, `echange_vents.py` |
| 4 | Bilan de température, ERA5 et modèles | `bilan_era5.py`, `bilan_modeles.py` |
| 5 | Lien Sibérie → Asie du Nord-Est | `lien_siberie_boite.py`, `bilan_modeles.py` |

**Conventions :** `day` = d correspond à la date J+d-1 ; hiver = inits du 10/01 au 10/03, printemps = 01/04 au 20/05 ; semaines 3+4 = J+19 à J+31 ; IC à 95 % par bootstrap des années ; tendance linéaire retirée.

`skill_profils.py` compare aussi aux anciennes versions : ses fichiers `reg_<modèle>.nc` ont été copiés, leur extraction n'est pas reprise ici.
