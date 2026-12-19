#!/bin/bash
# Extraction ERA5 journalier depuis MARS, un job par annee, 4 a la fois au maximum.
# Les indices sont les annees moins 1900 (Slurm refuse les indices trop grands): 79 = 1979, 118 = 2018.
# Usage: sbatch download_era5_mars.sh            (1979-2018)
#        sbatch --array=110 download_era5_mars.sh   (une seule annee: 2010)
# Relancable: les annees deja extraites sont ignorees.
#SBATCH --job-name=era5_mars
#SBATCH --qos=nf
#SBATCH --array=79-118%4
#SBATCH --cpus-per-task=2
#SBATCH --mem=16G
#SBATCH --time=06:00:00
#SBATCH --output=/ec/res4/scratch/tow/era5_mars_%a.%A.log
set -e
/perm/tow/conda/window/bin/python -u -W ignore /home/tow/WINDOW/SCRIPTS/PREPARE_DATA/download_era5_mars.py $((1900+SLURM_ARRAY_TASK_ID))
