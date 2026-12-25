# Journal du 25/12/2026

- **Article :** conclusions, résumé (249 mots) et disponibilité des données rédigés dans `ARTICLE/article.tex`. Toutes les sections existent maintenant. Un résumé court en langage simple (429 caractères) est en commentaire sous le résumé.
- **Contrôles :** les 66 intervalles cités sont dans les fichiers de résultats ; les trois DOI de données existent ; compilation sans erreur ni référence manquante.
- **Compilation :** `module load texlive/2026`, puis pdflatex + bibtex + deux fois pdflatex. Plus besoin de tectonic.
- **Reste :** coauteurs, affiliations et contributions, remerciements, archivage du code avec un DOI (Zenodo : en attente, décision du 25/12), relecture complète par l'utilisateur.

## Supplément et remarques de lecture
- **Supplément :** `ARTICLE/supplement.tex` (textes S1 à S3 : méthodes du mode initial, de la circulation et de la neige ; figures S1 à S7). Les légendes viennent de `figures_supplement.py` (`ARTICLE/supplement_captions.tex`, ne pas modifier à la main).
- **Section 2.7 :** « multiple testing » expliqué en clair.
- **Neige :** le lien observé est maintenant décrit dans la discussion. Printemps : -0,28 et -0,23 (années ecmf et lfpw, significatif), mais -0,13 [-0,31 0,07] sur les années rums. Observations de rums ajoutées à la figure S7b, données de neige citées en section 2.
- **71 intervalles contrôlés**, aucun absent.
- **Titre approuvé** par l'utilisateur le 25/12.
- **Nouvelle section 2.6 « Contribution of a source to the skill »** : méthode du retrait d'un signal par régression (Sibérie, Asie de l'Est elle-même, mode initial, ENSO), absente jusque-là. Le budget passe en 2.7, les tests en 2.8.
- **Retrait de la Sibérie harmonisé :** retirée des prévisions **et** des observations, comme les autres sources. Skill d'hiver 0,59 -> 0,49 (ecmf), 0,46 -> 0,30 (lfpw), 0,36 -> 0,13 (rums). **Baisse non significative pour ecmf** : -0,09 [-0,22 0,05]. Intervalles ajoutés dans `precurseur_controles.py`.
- **Prévisibilité de la Sibérie occidentale à J+12-18** (`previsibilite_siberie.py`, `mode_initial.py`) : skill d'hiver 0,64 / 0,54 / 0,50 (ecmf / lfpw / rums). Pas de la persistance (r = 0,18 à 0,23 ; la retirer change le skill de 0,02 au plus), peu le mode initial (-0,04 à -0,06). Vient donc surtout de l'évolution prévue après le départ ; circulation en amont plausible (Guan & Wang 2023), non testée. ecmf atteint son potentiel, lfpw et rums sont environ 0,2 en dessous. Ajouté en 2.6, 3.4 et 4.2.
- Ajouté en 4.3 : l'Asie de l'Est elle-même est déjà moins bien prévue au printemps à J+12-18 (0,71 -> 0,45 ; 0,60 -> 0,28 ; 0,60 -> 0,17).
