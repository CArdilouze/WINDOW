#!/bin/bash
# Data for the figures, one task per figure. Usage: sbatch donnees_figures.sh, then figures_article.py
#SBATCH --job-name=figdat
#SBATCH --qos=nf
#SBATCH --array=1-3,5
#SBATCH --cpus-per-task=2
#SBATCH --mem=32G
#SBATCH --time=00:40:00
#SBATCH --output=/home/tow/WINDOW/DATA/ARTICLE/RESULTATS/fig_%a.log
/perm/tow/conda/window/bin/python -W ignore /home/tow/WINDOW/SCRIPTS/ARTICLE/FIGURES/donnees_figures.py $SLURM_ARRAY_TASK_ID
