#!/bin/bash
# Zip of the LaTeX sources for Overleaf: overleaf_article_<date>[_suffix].zip
# On Overleaf the figures are in figures/, so \graphicspath is changed in the zipped copy only.
# Figures are not included (PLOTS/ARTICLE/figure*.pdf).
#
# Usage: zip_overleaf.sh [suffix]
set -e
cd "$(dirname "$0")"
zip_file=$PWD/overleaf_article_$(date +%F)${1:+_$1}.zip
[ -e "$zip_file" ] && { echo "$zip_file already exists: give another suffix"; exit 1; }
copy=$(mktemp -d)
cp article.tex supplement.tex supplement_captions.tex references.bib copernicus.bst copernicus.cfg copernicus.cls "$copy"
sed -i 's|^\\graphicspath{.*}$|\\graphicspath{{figures/}}|' "$copy"/article.tex "$copy"/supplement.tex
[ "$(cat "$copy"/article.tex "$copy"/supplement.tex | grep -cxF '\graphicspath{{figures/}}')" = 2 ]
(cd "$copy" && zip -q "$zip_file" ./*)
rm -r "$copy"
echo "$zip_file"
