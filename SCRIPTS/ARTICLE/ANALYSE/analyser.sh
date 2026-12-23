#!/bin/bash
# Etape 2 : toutes les analyses, resultats dans DATA/ARTICLE/RESULTATS/<script>[_arguments].txt. Usage : sbatch [--dependency=afterok:ID_etape_1] analyser.sh
#SBATCH --job-name=ana_art
#SBATCH --qos=nf
#SBATCH --array=0-24
#SBATCH --cpus-per-task=2
#SBATCH --mem=40G
#SBATCH --time=01:00:00
#SBATCH --output=/home/tow/WINDOW/DATA/ARTICLE/RESULTATS/ana_%a.log
C=(skill_profils "bilan_era5 hiver" "bilan_era5 printemps" echange_vents)
for m in ecmf lfpw rums; do C+=("previsibilite_potentielle $m" "bilan_modeles $m hiver" "bilan_modeles $m printemps" "lien_siberie_boite $m" "lien_siberie_boite $m 2005-2020" "continents $m" "continents $m 2005-2020"); done
set -- ${C[$SLURM_ARRAY_TASK_ID]}; s=$1; shift; f=$s${*:+_$*}
/perm/tow/conda/window/bin/python -W ignore /home/tow/WINDOW/SCRIPTS/ARTICLE/ANALYSE/$s.py "$@" > /home/tow/WINDOW/DATA/ARTICLE/RESULTATS/${f// /_}.txt
