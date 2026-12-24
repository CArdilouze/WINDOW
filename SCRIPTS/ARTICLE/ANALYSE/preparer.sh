#!/bin/bash
# Step 1: regional series, 3 degree fields and observed snow. Usage: sbatch preparer.sh
#SBATCH --job-name=prep_art
#SBATCH --qos=nf
#SBATCH --array=0-11
#SBATCH --cpus-per-task=6
#SBATCH --mem=48G
#SBATCH --time=01:00:00
#SBATCH --output=/home/tow/WINDOW/DATA/ARTICLE/RESULTATS/prep_%a.log
COMMANDS=(
    "series_regionales.py era5"
    "series_regionales.py ecmf_v2025"
    "series_regionales.py lfpw_v2025"
    "series_regionales.py rums_v2025"
    "champs_3deg.py t2m"
    "champs_3deg.py z500"
    "champs_3deg.py z50"
    "neige_obs.py"
    "series_regionales.py ecmf"
    "series_regionales.py lfpw"
    "series_regionales.py rums"
    "series_regionales.py ammc"
)
/perm/tow/conda/window/bin/python -W ignore /home/tow/WINDOW/SCRIPTS/ARTICLE/ANALYSE/${COMMANDS[$SLURM_ARRAY_TASK_ID]}
