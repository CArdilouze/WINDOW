#!/bin/bash
# Step 2: all analyses, one task each.
#
# Usage: sbatch [--dependency=afterok:<job of step 1>] analyser.sh
# Output: DATA/ARTICLE/RESULTATS/<script>[_arguments].txt
#SBATCH --job-name=ana_art
#SBATCH --qos=nf
#SBATCH --array=0-62
#SBATCH --cpus-per-task=2
#SBATCH --mem=40G
#SBATCH --time=01:00:00
#SBATCH --output=/home/tow/WINDOW/DATA/ARTICLE/RESULTATS/ana_%a.log
OUT=${OUT:-/home/tow/WINDOW/DATA/ARTICLE/RESULTATS}      # can be changed, e.g. to test a new version

commands=(skill_profils "bilan_era5 hiver" "bilan_era5 printemps" echange_vents mode_initial)
for model in ecmf lfpw rums; do
    commands+=(
        "previsibilite_potentielle $model"
        "bilan_modeles $model hiver"
        "bilan_modeles $model printemps"
        "bilan_modeles $model hiver 2005-2020"
        "bilan_modeles $model printemps 2005-2020"
        "lien_siberie_boite $model"
        "lien_siberie_boite $model 2005-2020"
        "continents $model"
        "continents $model 2005-2020"
        "circulation_boite $model"
        "neige_boite $model"
    )
done
commands+=(vitesse_anomalie "precurseur_controles era5")
for model in ecmf lfpw rums; do
    commands+=("precurseur_controles $model" "regions_meme_taille $model")
done
commands+=(enso previsibilite_siberie neige_initiale stratosphere fenetres_precurseur)
for source in era5 ecmf lfpw rums; do
    commands+=("boites_decalees $source")
done
for model in ecmf lfpw rums; do
    commands+=("decoupage_saisons $model")
done
commands+=(mjo)
for model in ecmf lfpw rums carte; do
    commands+=("neige_retrait $model")
done

command=${commands[$SLURM_ARRAY_TASK_ID]}
set -- $command
script=$1
shift
/perm/tow/conda/window/bin/python -W ignore /home/tow/WINDOW/SCRIPTS/ARTICLE/ANALYSE/$script.py "$@" > $OUT/${command// /_}.txt
