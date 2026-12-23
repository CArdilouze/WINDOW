#!/bin/bash
# Extraction MARS, une tache par modele. Fichiers deja presents sautes (sauf s2s_t2m_recent.py, qui refait sa sortie). Usage : sbatch extraire.sh <script.py>
#   ordre : s2s_t2m_recent.py, puis s2s_t2m_membres.py ; era5_850.py (sbatch --array=0-5) avant s2s_uvt850_membres.py ; champs_3deg.py (ANALYSE) avant s2s_t2m_ouest.py
#SBATCH --job-name=extraire
#SBATCH --qos=nf
#SBATCH --array=0-2
#SBATCH --cpus-per-task=2
#SBATCH --mem=24G
#SBATCH --time=12:00:00
#SBATCH --output=/home/tow/WINDOW/DATA/ARTICLE/RESULTATS/extraire.%A_%a.log
M=(ecmf lfpw rums); i=$SLURM_ARRAY_TASK_ID; A=${M[$i]}
[ "$1" = era5_850.py ] && A=$(seq $((1979+i)) 6 2024)
/perm/tow/conda/window/bin/python -u -W ignore /home/tow/WINDOW/SCRIPTS/ARTICLE/EXTRACTION/$1 $A
