# Journal du 26/12/2026

- **Article :** conclusion 2 et résumé (248 mots) précisent que retirer la Sibérie ne baisse pas significativement le skill d'ecmf ; section 2.6 : ERA5 à 3 degrés dans ce test (0,36 au lieu de 0,35 pour rums).
- **Archives :** `PLOTS/figures_article_2026-12-26.zip` (figures) et `ARTICLE/overleaf_article_2026-12-26_v2.zip` (LaTeX, avec les ajouts sur la neige).

## Neige initiale sur toute l'Asie extratropicale (ERA5 et CDR NOAA, 1980-2024) : pas de lien robuste
- **Question de l'utilisateur :** la neige n'avait été testée que sur East Asia (et la Sibérie occidentale au printemps). Script rangé dans `SCRIPTS/ARTICLE/ANALYSE/neige_initiale.py`, sortie `DATA/ARTICLE/RESULTATS/neige_initiale.txt` (essais dans `/perm/tow/TEST_NEIGE_ASIE/`).
- **Printemps :** rien (surface significative au niveau du hasard, 7 régions non significatives).
- **Hiver :** rien pour la couverture. SWE : 17 % de la surface significative (p = 0,001), surtout Sibérie centrale (55-70N, 90-130E), r = +0,31 [0,12 0,47], mais +0,13 en 1980-2001 et +0,49 en 2002-2024. Signe positif (plus de neige, plus chaud), en partie trace de l'AO+ et de la douceur antérieure (reste +0,21 [0,06 0,35]).
- **Ajouté** en 4.3 et dans le texte S3. Non testé : neige prévue hors d'East Asia.

## Mode initial (texte S1) : cible East Asia et validation croisée
- Premier paragraphe de S1 réécrit (prédicteur, cible, mode = paire de structures).
- `/perm/tow/TEST_MCA_EST/mca_est.py` (`res.txt`). MCA avec East Asia comme cible : presque le même mode (structures 0,92, scores 0,95). Lien avec East Asia J+19-31 : 0,36 au lieu de 0,32 ; 0,26 pour les deux en validation croisée.
- Skill d'East Asia sans ce mode : ecmf 0,59 -> 0,52, lfpw 0,46 -> 0,33 (tout juste significatif, plus en validation croisée), rums 0,35 -> 0,29.
- **Attention :** avec la structure en validation croisée, la baisse du skill d'Asie extratropicale n'est plus significative pour ecmf (-0,09 [-0,17 0,01]), et l'est tout juste pour lfpw. La section 4.2 dit « significant » pour les trois : à décider.
- **Décidé et fait :** `mode_initial.py` passe en validation croisée (structure et coefficients) et teste aussi la cible East Asia ; figure S5 avec les cartes du mode (a, b) ; 4.2 : baisse sur l'Asie extratropicale significative pour rums, à la limite pour lfpw, non significative pour ecmf ; Sibérie occidentale -0,03 à -0,04, non significatif.
- « Spring trough » : introduit dans l'article en 4.3 et expliqué au début du texte S2.
- Archives à jour : `overleaf_article_2026-12-26_v3.zip`, `figures_article_2026-12-26_v2.zip`.

## Glaciers et seuil de 600 kg/m2 (remarque de l'utilisateur)
- La maille d'East Asia retirée pour ecmf (54,4N 134,9E, max 632) n'est **pas** un glacier : sa neige fond entièrement. Masque supprimé dans `neige_boite.py` ; effet de 0,01 au plus sur les corrélations d'ecmf, nul pour les autres.
- `neige_initiale.py` : seuil gardé, décrit comme empirique. Il retire 5 points ERA5 (Pamir, Karakoram ; jusqu'à 10 000 kg/m2). Résultats quasi identiques à 300, 1000 ou sans seuil.
- **Texte S2 :** test du creux de printemps réécrit en trois étapes, avec l'équation et le rôle du domaine 30-80N, 40-180E.
- **Légendes S1 et S7 :** pourquoi les valeurs observées diffèrent d'un système à l'autre (années surtout ; dates de départ pour rums seulement).
- **Légende de la figure 6 :** même précision (années différentes selon les systèmes).
- **Figures 1 à 6 en PDF** (cartes rastérisées à 300 dpi) et insérées dans le texte (`[t]` au lieu de `[p]`, qui repoussait tout à la fin), comme WCD le demande. Archives : `overleaf_article_2026-12-26_v5.zip`, `figures_article_2026-12-26_v3.zip`.
- **Supplément :** figures insérées aussi dans le texte (S1 à S4 en tête, S5 avec S1, S7 avec S2), numérotation inchangée.
- **Lien Sibérie -> z500 au printemps (-0,17, 3 % de la variance) :** jugé trop faible pour être un argument ; ramené à une remarque secondaire en 4.3, « trough » remplacé par « lower heights » (S2, S7), « weak » ajouté en 4.1.
- **Coauteur :** Stefano Materia (BSC) ; affiliations ajoutées (CNRM, BSC). Affiliation CNRM vérifiée : « Météo-France, CNRS, Univ. Toulouse, CNRM ». Correspondance, contributions, intérêts et remerciements (LEFE, projet SOAP 2025-2027) ajoutés.
- **Conclusion 3 :** surconfiance « possible » et non plus « likely ». Archive à jour : `overleaf_article_2026-12-26_v6.zip` (figures : `_v3`).
- **Résumé :** nouvelle accroche (contraste hiver / printemps), quelques coupes.
