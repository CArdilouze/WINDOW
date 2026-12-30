# Journal du 30/12/2026

## Neige initiale : effet sur le skill (question de l'utilisateur : pourquoi seulement au printemps ?)
- **Script :** `SCRIPTS/ARTICLE/ANALYSE/neige_retrait.py <modele>` (même retrait que `enso.py`), sorties `DATA/ARTICLE/RESULTATS/neige_retrait_<modele>.txt`. Ajouté à `analyser.sh` (tâches 59 à 61).
- **Neige d'East Asia, hiver :** aucun effet (écarts de -0,02 à +0,03 ; SWE ERA5 et couverture CDR).
- **SWE de Sibérie centrale (zone choisie a posteriori), hiver, skill d'East Asia :** ecmf 0,60 -> 0,51 (-0,10 [-0,19 -0,00]), lfpw 0,48 -> 0,35 (-0,13 [-0,24 0,00]), rums 0,37 -> 0,32 (-0,05 [-0,13 0,02]).
- **Contrôle (jusqu'à 2022) :** une fois retirées l'AO et t2m d'Asie des 30 jours précédents, la neige n'enlève plus que 0,05, 0,07 et 0,02, non significatif. Surtout une trace de l'état initial ; contribution propre non exclue.
- **Printemps :** retirer la couverture CDR d'East Asia fait passer ecmf de 0,07 à -0,01 (-0,08 [-0,13 -0,03]) ; rien de significatif pour lfpw et rums.
- Résultats ci-dessus : première version du script, avec le SWE d'ERA5 (sorties écrasées). **Décision de l'utilisateur :** dans l'article, neige NOAA seulement et pas de chiffres sur le contrôle.
- **Version retenue, couverture NOAA (dates = fin de semaine) :** moyennes sur 7 régions, 3 premiers modes (EOF) sur l'Asie extratropicale, indice de carte en validation croisée. `carte` trace `PLOTS/ARTICLE/neige_initiale_noaa.png`.
  - **Hiver :** aucune baisse significative du skill d'East Asia, écarts de 0,04 au plus. Mode 1 (9 % de la variance, Caspienne) : r = 0,01 avec t2m d'East Asia. Mode 3 (5 %, nord du Tibet contre nord-est de la Chine) : r = +0,20 [0,02 0,35], mais écarts de -0,02 à -0,04 non significatifs.
  - **Printemps :** seulement ecmf avec la neige d'East Asia (0,07 -> -0,01).
  - **Limite :** au nord d'environ 50N le sol est presque toujours couvert en hiver ; la couverture ne dit rien de la quantité de neige en Sibérie.
- **Article :** neige NOAA en 2.4, court paragraphe en 4.2, 4.3 limité au printemps. Textes S2 (neige, réécrit sans SWE ERA5) et S3 (circulation) échangés.
- **Même test avec le SWE d'ERA5** (hors article, scripts et sorties `/perm/tow/TEST_NEIGE_SWE/`, blocs de 3 degrés). Hiver :
  - Seule la Sibérie centrale baisse le skill à la limite du significatif : ecmf -0,10 [-0,19 -0,00], lfpw -0,14 [-0,25 -0,01], rums -0,05 [-0,13 0,03] ; après retrait de l'AO et de t2m d'Asie sur 30 j : -0,05, -0,08, -0,02, non significatif.
  - Mode 1 (19 % de la variance) : r = -0,27 [-0,44 -0,08] avec t2m d'East Asia (1980-2024) ; écarts -0,06, -0,07, -0,05, non significatifs, et -0,03 à -0,01 après le contrôle. Indice de carte : -0,04, -0,06, -0,03, non significatif.
  - Printemps : rien de significatif.
- **Article, texte S2 :** court paragraphe sans chiffres sur le SWE d'ERA5 en Sibérie (accord de l'utilisateur).
- **Supplément réorganisé :** sections numérotées S1 à S5 (« Sect. S1 » au lieu de « Text S1 ») : S1 skill (figures S1 à S4), S2 état initial, S3 neige, S4 circulation, S5 autres régions et saisons (figures S7, S8). Les anciens textes S1, S2, S3 deviennent S2, S3, S4 ; figures non renumérotées. Chaque figure est placée là où elle est appelée ([H], paquet float).
