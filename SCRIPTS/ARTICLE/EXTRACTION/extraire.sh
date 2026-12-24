#!/bin/bash
# MARS extraction, one task per model.
#
# Usage: sbatch extraire.sh <script.py>
#
# Files already present are skipped, except by s2s_t2m_recent.py, which rewrites its output.
# Order:
#   1. s2s_t2m_recent.py, then s2s_t2m_membres.py
#   2. era5_850.py (sbatch --array=0-5), then s2s_uvt850_membres.py
#   3. ANALYSE/champs_3deg.py t2m, then s2s_t2m_ouest.py
#   4. ANALYSE/champs_3deg.py z500, then s2s_z500_membres.py; s2s_sd_membres.py
#SBATCH --job-name=extraire
#SBATCH --qos=nf
#SBATCH --array=0-2
#SBATCH --cpus-per-task=2
#SBATCH --mem=24G
#SBATCH --time=12:00:00
#SBATCH --output=/home/tow/WINDOW/DATA/ARTICLE/RESULTATS/extraire.%A_%a.log
MODELS=(ecmf lfpw rums)
i=$SLURM_ARRAY_TASK_ID
if [ "$1" = era5_850.py ]; then
    args=$(seq $((1979 + i)) 6 2024)      # each task takes one year out of six
else
    args=${MODELS[$i]}
fi
/perm/tow/conda/window/bin/python -u -W ignore /home/tow/WINDOW/SCRIPTS/ARTICLE/EXTRACTION/$1 $args
