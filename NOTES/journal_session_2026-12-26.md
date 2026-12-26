# Journal du 26/12/2026

- **Article :** conclusion 2 et résumé (248 mots) précisent que retirer la Sibérie ne baisse pas significativement le skill d'ecmf ; section 2.6 : ERA5 à 3 degrés dans ce test (0,36 au lieu de 0,35 pour rums).
- **Archives :** `PLOTS/figures_article_2026-12-26.zip` (figures) et `ARTICLE/overleaf_article_2026-12-26_v2.zip` (LaTeX, avec les ajouts sur la neige).

## Neige initiale sur toute l'Asie extratropicale (ERA5 et CDR NOAA, 1980-2024) : pas de lien robuste
- **Question de l'utilisateur :** la neige n'avait été testée que sur East Asia (et la Sibérie occidentale au printemps). Script rangé dans `SCRIPTS/ARTICLE/ANALYSE/neige_initiale.py`, sortie `DATA/ARTICLE/RESULTATS/neige_initiale.txt` (essais dans `/perm/tow/TEST_NEIGE_ASIE/`).
- **Printemps :** rien (surface significative au niveau du hasard, 7 régions non significatives).
- **Hiver :** rien pour la couverture. SWE : 17 % de la surface significative (p = 0,001), surtout Sibérie centrale (55-70N, 90-130E), r = +0,31 [0,12 0,47], mais +0,13 en 1980-2001 et +0,49 en 2002-2024. Signe positif (plus de neige, plus chaud), en partie trace de l'AO+ et de la douceur antérieure (reste +0,21 [0,06 0,35]).
- **Ajouté** en 4.3 et dans le texte S3. Non testé : neige prévue hors d'East Asia.
