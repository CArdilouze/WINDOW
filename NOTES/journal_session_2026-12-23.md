# Journal de session — 23/12/2026

## Recouvrement précurseur / cible (remarque du PDF `Comparaison_MCA_CCA_Claude.pdf`) : la conclusion tient
- Le précurseur « semaine 3 » était pris à J+14..J+20, alors que la cible commence à J+19 : 2 jours communs (`lag_maps.py`, `precurseur_models.py`, `recal.py`). Refait avec **J+12..J+18**, sans jour commun.
- **ERA5, plateau, r moyen par région (1979-2018 ; années indépendantes) :** Sibérie occidentale 0,44 → 0,41 ; 0,42 → 0,37. Mongolie 0,44 → 0,34 ; 0,43 → 0,33. Printemps : toujours faible (≤ 0,16).
- **Modèles, skill de début mars sans les 3 précurseurs :** ecmf 0,30 → 0,36 ; lfpw 0,19 → 0,23 ; ammc 0,24 → 0,16 ; rums 0,21 → 0,26.
- **À faire :** utiliser J+12..J+18 partout ; `recal.py` n'est pas encore refait.

## Re-prévisions récentes : skill sur la boîte et l'Eurasie
- **Scripts :** `$PERM/TEST_RECENT/` : `prep.py` (séries régionales), `skill.py` (`skill.txt`), `versions.py` (ancienne contre nouvelle version, mêmes années, `versions.txt`), `controle.py` (`controle.txt`).
- **Méthode :** ACC de la moyenne régionale en semaines 3+4, tendance retirée, inits poolées (plateau 10/01-10/03, printemps 01/04-20/05). IC à 95 % par bootstrap sur les années (5000 tirages). Limites : anomalies et tendance ne sont pas recalculées à chaque tirage ; pas de correction pour tests multiples.
- **Contrôle :** les 3 extractions v2025 sont complètes, avec un ACC de 0,89 à 0,97-0,99 en semaine 1 et pas de décalage de dates.

| | Années | Boîte plateau | Boîte printemps | Eurasie plateau | Eurasie printemps | Chute boîte − chute Eurasie |
|---|---|---|---|---|---|---|
| ecmf v2025 | 2005-2024 | 0,59 [0,42 0,72] | 0,03 [-0,12 0,18] | 0,58 [0,35 0,72] | 0,44 [0,19 0,62] | **+0,42 [0,11 0,69]** |
| lfpw v2025 | 1999-2024 | 0,46 [0,26 0,62] | 0,18 [0,03 0,33] | 0,50 [0,30 0,67] | 0,18 [-0,02 0,38] | -0,04 [-0,32 0,23] |
| rums v2025 | 1991-2020 | 0,35 [0,19 0,50] | 0,22 [0,10 0,33] | 0,40 [0,23 0,55] | 0,26 [0,14 0,36] | -0,02 [-0,23 0,20] |
| ecmf + lfpw | 2005-2024 | 0,58 [0,39 0,71] | 0,11 [-0,05 0,26] | 0,61 [0,41 0,74] | 0,38 [0,12 0,57] | +0,24 [-0,06 0,50] |
| ammc (ancien) | 1996-2013 | 0,48 [0,24 0,66] | -0,05 [-0,26 0,12] | 0,46 [0,20 0,63] | 0,35 [0,12 0,52] | **+0,42 [0,15 0,66]** |

- **Q1, le plateau d'hiver est confirmé :** skill significatif sur la boîte et sur l'Eurasie pour les 3 nouvelles versions. rums a désormais lui aussi un skill eurasien (0,40).
- **Années nouvelles seules, boîte :** ecmf 0,41 [0,28 0,53] (2014-2024), lfpw 0,28 [0,11 0,47] (2014-2024), rums 0,15 [-0,09 0,43] (12 ans). Plus bas que sur les années communes (0,71, 0,46, 0,36) : l'échantillon d'origine était sans doute favorable.
- **La chute de printemps sur la boîte est confirmée** pour ecmf (+0,57 [0,33 0,76]), lfpw (+0,28 [0,06 0,46]) et le multimodèle (+0,47 [0,25 0,66]) ; pas pour rums (+0,13 [-0,06 0,30]).
- **Q2, la chute « propre à la boîte » n'est PAS générale :** significative pour ecmf v2025 et ammc seulement. Chez lfpw v2025, l'Eurasie chute autant que la boîte.
- **lfpw a perdu son skill eurasien de printemps en changeant de version :** 0,61 → 0,21 sur les mêmes années (1999-2013), différence -0,39 [-0,70 -0,12]. Ce n'est pas un effet d'échantillon. À l'inverse, rums en gagne : -0,13 → 0,29, +0,41 [0,14 0,61]. Les autres différences entre versions ne sont pas significatives.
- **Le pic de début mars de rums ne tient pas :** écart entre début mars et le reste du plateau +0,34 [0,10 0,55] pour l'ancienne version, +0,04 [-0,22 0,30] pour la nouvelle sur 30 ans. Sur les mêmes années : +0,12 [-0,20 0,45]. Aucun modèle récent n'a de pic significatif : **la « fenêtre de début mars » est à abandonner.**
- **Tendance :** sans la retirer, le skill monte (ecmf boîte plateau 0,59 → 0,67 ; rums printemps 0,22 → 0,38, et sa chute disparaît). À préciser dans l'article.
- **À vérifier :** l'ancienne version de rums est très faible au printemps dès la semaine 1 (0,72, contre 0,90 pour la nouvelle), et en hiver son jour 1 colle un peu mieux aux obs du lendemain. Problème possible de version ou de dates dans les anciennes données ; se fier à la nouvelle.

## Diagnostics clés sur les versions récentes (précurseur, z50, persistance)
- **Scripts :** `$PERM/TEST_RECENT/diag.py` (`diag.txt`, plateau et printemps) et `diag_transition.py` (`diag_transition.txt`, inits 15/03-15/04, période où l'effet de z50 avait été trouvé le 22/12). Mêmes choix que `skill.py` ; IC à 95 % par bootstrap apparié sur les années. Régressions en validation croisée (une année retirée), non refaites à chaque tirage. Beaucoup de tests, sans correction.

### Précurseur (J+12..J+18, sans recouvrement)
| | ecmf v2025 | lfpw v2025 | rums v2025 |
|---|---|---|---|
| r obs, Sibérie occ. → boîte, plateau | 0,52 [0,37 0,64] | 0,56 [0,42 0,67] | 0,57 [0,45 0,66] |
| r obs, Sibérie occ. → boîte, printemps | -0,08 [-0,25 0,09] | -0,01 [-0,16 0,14] | 0,09 [-0,07 0,25] |
| r previ, Sibérie occ. → boîte, printemps | 0,26 | 0,30 | 0,43 |
| Skill sur la Sibérie occ., plateau / printemps | 0,62 / 0,58 | 0,55 / 0,34 | 0,51 / 0,27 |
| Skill boîte, plateau : brut → sans les 3 précurseurs | 0,59 → 0,47 | 0,46 → 0,26 | 0,35 → 0,05 |
| Skill Eurasie, plateau : brut → sans les 3 précurseurs | 0,58 → 0,30 | 0,50 → 0,26 | 0,40 → 0,21 |

- **Q1 :** le skill d'hiver passe en bonne partie par ce précurseur, pour les 3 modèles (baisses significatives). ecmf en garde beaucoup sur la boîte (0,47). Pour l'Eurasie, c'est en partie circulaire : la Sibérie occidentale est dans la cible.
- **Q2 :** dans les obs, le lien Sibérie occidentale → boîte **disparaît au printemps**, sur 3 périodes (qui se chevauchent). ecmf prévoit pourtant encore bien la Sibérie occidentale (0,58) : le maillon perdu est le lien vers la boîte, pas la prévision du précurseur.
- **Eurasie au printemps :** le lien Sibérie occidentale → Eurasie demeure dans les obs (0,38 à 0,43). Les modèles se classent à peu près selon leur skill sur la Sibérie occidentale (ecmf 0,58 ; lfpw 0,34 ; rums 0,27, contre un skill eurasien de 0,44 ; 0,18 ; 0,26). Piste pour expliquer leur divergence, sur 3 modèles seulement.

### Persistance : la correction trouvée le 22/12 ne se reproduit pas
- **Printemps, boîte :** découpler la persistance ne change plus rien (ecmf 0,03 → 0,02 ; lfpw 0,18 → 0,18 ; rums 0,22 → 0,23). Dans les obs, r(persistance → boîte) passe de -0,16 (1996-2013) à 0,02 / 0,04 / 0,00 sur les nouvelles périodes. Le gain de +0,04 à +0,11 tenait donc sans doute à l'échantillon.
- **Réserve de méthode :** r(X → prévision) est calculé sur la moyenne d'ensemble, moins bruitée que les obs. Il est donc naturellement plus élevé, et l'« excès » ne prouve pas un sur-couplage (persistance, précurseur ou z50). Il faudrait comparer avec des membres individuels. **La conclusion du 22/12 (« persistance excessive démontrée ») est à retirer en l'état.**
- **Plateau :** la persistance de la boîte a un petit rôle réel : r obs = 0,30 à 0,38, et la retirer de la prévision coûte 0,07 à 0,11 de skill sur la boîte.
- **Transition, Eurasie :** retirer la persistance de la boîte fait monter le skill (ecmf 0,41 → 0,52, multimodèle 0,44 → 0,57, significatif). À confirmer, vu le nombre de tests.

### Stratosphère (z50, 30 j avant l'init)
- **Transition (15/03-15/04), Eurasie :** le lien observé est confirmé sur les périodes récentes (r = -0,42, -0,36, -0,41, significatif). Retirer z50 fait baisser le skill pour les 3 modèles (ecmf 0,41 → 0,27 ; lfpw 0,38 → 0,28 ; rums 0,47 → 0,35), mais chaque baisse est à la limite de la significativité.
- **Boîte, plateau et printemps :** aucun effet sur le skill.

### Bilan
La chute de printemps sur la boîte vient surtout d'une **perte de prévisibilité réelle** : le lien amont → boîte disparaît dans les obs, et aucune correction testée ne rend de skill.

## MCA décalée (ERA5 1980-2024) : un signal AO + t2m présent avant l'init, réel mais modeste
- **Scripts :** `$PERM/TEST_MCA/` : `prep.py`, `mca.py` (`mca_*.txt`), `mca_v2.py` (`v2_*.txt`), `modes.py` (`modes.txt`, `modes1.png`).
- **Méthode :** champ X (20-90N, 3°) avant l'init → t2m eurasienne (40-70N, 40-150E) en semaines 3+4. Validation croisée (VC) par année entière : climatologie, tendance, EOF (40 PC) et modes refaits à chaque pli. Nul : permutation des années en bloc (500 tirages). CCA à 5 PC en contrôle. 15 cas (5 champs × 3 périodes), sans correction pour tests multiples ; plus petite p-valeur possible : 0,002.
- **Témoin** (t2m J+12..J+18) : ACC de 0,65 sur l'Eurasie en hiver. La méthode retrouve bien le précurseur connu.

| ACC en VC, 1 mode (p) | Eurasie, plateau | Boîte, plateau | Eurasie, transition | Eurasie, printemps | Boîte, printemps |
|---|---|---|---|---|---|
| z500 J-7..J-1 | **0,30** (0,002) | **0,25** (0,002) | 0,15 (0,06) | -0,03 | -0,23 |
| t2m J-7..J-1 | **0,32** (0,002) | **0,25** (0,002) | 0,13 (0,13) | 0,08 (0,14) | 0,10 (0,06) |
| t2m J-30..J-1 | **0,34** (0,002) | **0,28** (0,002) | 0,19 (0,06) | -0,33 | 0,08 (0,11) |
| z50 J-30..J-1 | 0,22 (0,03) | 0,07 (0,20) | **0,36** (0,002) | 0,16 (0,05) | -0,18 |

- **Correction du test sur années séparées :** la première version (`mca.py`) extrapolait la tendance apprise sur 1996-2013, d'où un faux signal commun (ACC jusqu'à 0,58). **Ne pas utiliser ces lignes de `mca_*.txt`.** Dans `mca_v2.py`, tendance calculée dans chaque sous-échantillon. Pour l'Eurasie en hiver, 1 mode :
  - t2m 30 j : 0,31 et 0,37 (p = 0,017 et 0,002) ; t2m 7 j : 0,30 et 0,28 (0,011 et 0,003). Robuste dans les deux sens.
  - z500 : 0,29 et 0,15 (0,002 et 0,09). Moins net.
  - z50, plateau : -0,01 et 0,34. Non robuste. z50, transition : 0,40 et 0,40 (0,015 et 0,009). Robuste.
- **Tendance quadratique :** mêmes résultats en VC à 0,03 près pour le plateau et z50 en transition.
- **Nature du mode d'hiver :** les modes de z500 et de t2m décrivent le même signal (r entre scores 0,56 à 0,79). Celui de z500 est quasiment l'AO de la semaine avant l'init (r = 0,87), associée à une Eurasie déjà chaude. Le mode de z50 est la calotte polaire (|r| = 0,99) : la MCA n'apporte rien de plus que l'indice.
- **Lien avec le précurseur :** faible (r = 0,23 à 0,29 avec la Sibérie occidentale à J+12..J+18, 0,31 à 0,39 avec Europe/Russie à J+7..J+13). Le signal initial n'explique donc qu'une petite part de sa mise en place.
- **Skill des modèles sans le mode t2m 30 j, Eurasie, plateau :** ecmf 0,58 → 0,42 ; lfpw 0,50 → 0,36 ; ecmf + lfpw 0,61 → 0,45 ; rums 0,40 → 0,25 (baisses significatives). Sur la boîte, baisse plus faible, significative pour rums seulement. Limite : le mode est appris sur toutes les années, y compris celles des prévisions.
- **Conclusion Q1 :** l'état initial (AO+ et Eurasie chaude) porte une part réelle du skill d'hiver, plus que ne le disait le journal du 22/12 (« presque rien »). Mais la prévision statistique plafonne vers 0,3, contre 0,4 à 0,6 pour les modèles, et environ 60 à 75 % de leur skill eurasien reste sans ce mode.
- **Conclusion Q2 :** au printemps, aucun champ initial testé ne prévoit nettement la boîte. C'est cohérent avec une perte de prévisibilité réelle.

## Suite du plan
1. Fait : diagnostics clés. Reste, si la question du sur-couplage compte pour l'article : refaire r(X → prévision) avec des membres individuels (à réextraire, seules les moyennes d'ensemble sont stockées).
2. Fait : MCA décalée.
3. Storyline de l'article. Q2 est à reformuler : pourquoi le skill chute au printemps sur la boîte, et pourquoi les modèles divergent sur le reste de l'Eurasie.

## Storyline
- Proposition rédigée dans `NOTES/storyline_article_2026-12-23.md`, avec les questions ouvertes classées. Critiques : C1 prévisibilité potentielle au printemps (membres individuels), C2 circularité du précurseur, C3 mécanisme de la rupture de printemps, C4 harmonisation. Ordre conseillé : C2, C1, C3, C4.

## Périodes retenues (validé avec l'utilisateur)
- Résultats principaux sur la période complète de chaque modèle ; contrôle sur les années communes aux trois, **2005-2020 (16 ans)** ; multimodèle ecmf + lfpw sur 2005-2024.

## C2 : le précurseur est-il autre chose que de la persistance de grande échelle ?
- **Scripts :** `$PERM/TEST_C2/c2.py` (`c2_0.txt` ERA5 1980-2024, `c2_1..3.txt` ecmf, lfpw, rums). SO = Sibérie occidentale (50-65N, 60-100E). « Propre » = t2m de la cible elle-même, dans la même fenêtre que SO.

| ERA5 1980-2024, r avec la cible en semaines 3+4 | Boîte, hiver | Boîte, printemps | Eurasie sans SO, hiver |
|---|---|---|---|
| SO à J+12-18 | 0,55 [0,45 0,63] | 0,14 [0,02 0,25] | 0,61 [0,53 0,67] |
| Propre à J+12-18 | 0,41 | 0,17 | 0,64 |
| SO à J+12-18, sachant propre | **0,48 [0,38 0,56]** | 0,19 [0,08 0,30] | 0,23 [0,11 0,34] |
| SO à J+7-13 (5 jours d'écart), sachant propre | **0,30 [0,20 0,39]** | 0,12 [0,01 0,23] | 0,11 [0,01 0,21] |

- **Boîte, hiver, obs : le précurseur est réel et spécifique.** Il prévoit mieux la boîte que la boîte elle-même, résiste à un écart de 5 jours, et dépasse 99 % des 114 zones témoins hors de la boîte. Le lien va d'ouest en est : dans l'autre sens (boîte → SO, sachant SO), 0,05 [-0,05 0,14].
- **Eurasie : c'est surtout la persistance d'une anomalie de grande échelle.** Pour l'Eurasie entière, SO n'ajoute rien à la moyenne du domaine (0,06 [-0,06 0,17]). Sans SO dans la cible, l'apport est réel mais petit.
- **Modèles : SO n'a pas de rôle propre dans leur skill.** En hiver, retirer SO coûte 0,10 à 0,25 de skill, mais retirer l'anomalie propre à J+12-18 coûte autant ou plus. Une fois celle-ci retirée, SO n'apporte presque plus rien : boîte -0,02 [-0,12 0,07] (ecmf), -0,01 [-0,11 0,09] (lfpw), -0,09 [-0,20 0,01] (rums) ; Eurasie -0,01 partout.
- **Printemps :** sur 45 ans, le lien SO → boîte n'est pas nul (0,14, significatif) : il **s'affaiblit fortement**, il ne disparaît pas. Les meilleures zones sont alors plus à l'est (50-65N, 90-130E ; r = 0,30).
- **2005-2020 :** mêmes conclusions pour les trois modèles.
- **Conclusion :** ne plus écrire que le skill « passe par le précurseur sibérien ». Le skill de semaines 3+4 prolonge une anomalie eurasienne de grande échelle, déjà prévue en semaines 2-3. Le rôle particulier de la Sibérie occidentale est un résultat d'observation, pour la boîte en hiver.

## C1 : extraction des membres individuels lancée
- Job 32047232 (`$PERM/TEST_ADVECTION/s2s_t2m_membres.py`, `run_membres.sh`). Sorties `/hpcperm/tow/S2S_MEMBRES/t2m_<modèle>_v2025_NN.nc` (11 membres, 0 = contrôle, journalier). Chaque fichier est comparé à la moyenne d'ensemble déjà extraite. Relançable.

## Choix de la revue (décision reportée après C1 et C3)
Critères de l'utilisateur : éditeur non américain si possible, bon compromis facteur d'impact / coût ; éviter *Climate Dynamics* (déjà beaucoup publié dedans).
1. **Weather and Climate Dynamics** (Copernicus / EGU, Allemagne) : premier choix. FI 4,4 (2023) ; 1 350 € au catalogue 2026 (une page Copernicus, sans doute ancienne, indique des frais offerts) ; 10 % de remise pour les membres de l'EGU. Évaluation publique. Un mécanisme dynamique (C3) y serait presque indispensable.
2. **QJRMS** (RMetS, britannique, mais publié par Wiley, américain) : repli sans frais de page ; accès ouvert en option.
3. **npj Climate and Atmospheric Science** (Springer Nature) : jusqu'à 2 890 € ; seulement si le message final est très fort.
- **Américains, pour mémoire :** *Journal of Climate* (AMS ; 120 $ par page en 2019, + 1 300 $ pour l'accès ouvert) ; *GRL* (AGU / Wiley ; 2 900 à 3 190 $, format court).
- **À vérifier avant de soumettre :** tarif WCD en vigueur, facteurs d'impact officiels (Clarivate), accords de publication de l'établissement.

## Note pour plus tard (utilisateur) : le skill eurasien est-il vraiment maximal en hiver ?
- **Données :** `DATA/RAW/t2m_<MM>_<modèle>.nc` et `_era5.nc` couvrent les 12 mois (4 inits par mois, 1996-2013, global, 4 modèles, sans valeur manquante). Anciennes versions seulement : les versions 2025 ne sont extraites que de janvier à mai.
- **Premier calcul :** `$PERM/TEST_ANNUEL/annuel.py <modèle>`. ACC de la moyenne régionale en semaines 3+4, tendance retirée, par saison d'init, IC par bootstrap sur les années.

| Eurasie | DJF | MAM | JJA | SON |
|---|---|---|---|---|
| ecmf | 0,45 | 0,39 | 0,37 | 0,30 |
| lfpw | 0,54 | 0,56 | 0,41 | 0,37 |
| ammc | 0,41 | 0,40 | 0,29 | 0,15 |
| rums | 0,21 | -0,05 | 0,16 | 0,23 |

- **Le maximum d'hiver n'est pas démontré.** DJF est plus haut que JJA pour les 4 modèles et que SON pour 3 sur 4, mais une seule de ces différences est significative (ammc, DJF - SON, +0,26 [0,01 0,50]). Avec le printemps, l'écart est nul pour ecmf, lfpw et ammc.
- **Boîte :** DJF est au-dessus des autres saisons pour les 4 modèles, mais seuls lfpw (DJF - JJA, +0,29) et ammc (DJF - MAM, +0,25) ont un écart significatif.
- **Conséquence :** écrire « skill élevé en hiver », pas « maximal en hiver », tant que ce n'est pas établi. À refaire sur les versions 2025, ce qui demande d'extraire juin à décembre.

## C1 : la chute de printemps sur la boîte n'est PAS surtout une perte de prévisibilité, selon les modèles
- **Script :** `$PERM/TEST_C1/c1.py` (`c1_0..2.txt` : ecmf, lfpw, rums). 11 membres, versions 2025. Potentiel = chaque membre prévu par la moyenne des 10 autres. Réel = les mêmes moyennes de 10 membres contre ERA5 (comparaison à taille égale).

| ACC, période complète | Plateau réel | Plateau potentiel | Printemps réel | Printemps potentiel | Printemps, réel - potentiel |
|---|---|---|---|---|---|
| Boîte, ecmf | 0,59 | 0,49 | 0,05 | 0,36 | **-0,31 [-0,51 -0,09]** |
| Boîte, lfpw | 0,46 | 0,60 | 0,17 | 0,48 | **-0,31 [-0,47 -0,14]** |
| Boîte, rums | 0,35 | 0,56 | 0,22 | 0,44 | **-0,22 [-0,33 -0,11]** |
| Eurasie, ecmf | 0,57 | 0,49 | 0,42 | 0,39 | +0,03 [-0,15 0,17] |
| Eurasie, lfpw | 0,50 | 0,63 | 0,20 | 0,48 | **-0,28 [-0,46 -0,13]** |
| Eurasie, rums | 0,40 | 0,52 | 0,26 | 0,52 | **-0,26 [-0,35 -0,18]** |

- **Boîte :** la prévisibilité potentielle ne baisse que de 0,12-0,13 entre hiver et printemps (significatif), alors que le skill réel d'ecmf chute de 0,53 et celui de lfpw de 0,29. Chute réelle plus forte que la potentielle : significatif pour ecmf (+0,19 à +0,60), pas pour lfpw sur la période complète ([-0,03 0,33] ; oui sur 2005-2020), ni pour rums.
- **Conclusion à corriger :** « la chute vient surtout d'une perte de prévisibilité réelle » (22/12, et bilans du 23/12) n'est pas confirmée. Au printemps, sur la boîte, les trois modèles se croient bien plus prévisibles qu'ils ne le sont. Soit il leur manque un skill accessible, soit leur prévisibilité est exagérée ; **C1 ne permet pas de trancher**, car le potentiel est celui du modèle, pas celui de la nature.
- **Indice :** au printemps, sur la boîte, les membres varient plus que les obs (écart-type 0,79-0,82 K contre 0,71-0,74 K).
- **Sur-couplage, testé cette fois avec des membres individuels :**
  - Sibérie occidentale → boîte au printemps : membres 0,18 / 0,20 / 0,27, obs -0,08 / -0,01 / 0,09, écart significatif pour les trois. Mais sur 45 ans (1980-2024), les obs donnent 0,14 [0,02 0,25], proche d'ecmf et de lfpw. L'écart tient donc peut-être aux années récentes : **sur-couplage non établi**.
  - Persistance 30 j → boîte au printemps : pas d'écart significatif. La « persistance excessive » reste écartée.
  - En hiver, les couplages amont des membres sont compatibles avec les obs, pour la boîte comme pour l'Eurasie.
- **Eurasie :** ecmf atteint son potentiel en toute saison. lfpw et rums ne l'atteignent pas au printemps : leur retard sur ecmf ressemble à une marge de progrès des modèles.
- **2005-2020 :** mêmes conclusions.
- **Conséquence pour C3 :** chercher aussi ce que les modèles ratent au printemps sur la Chine du Nord (neige et fonte, humidité du sol, rayonnement, circulation locale), pas seulement pourquoi le lien amont s'affaiblit.

## C3 (1) : neige. ERA5 contre observations, et rôle dans la chute de printemps
- **Observations de neige accessibles sans compte :**
  - **CDR NOAA/Rutgers** (base de NSIDC-0046) : couverture oui/non, hebdomadaire, ~190 km, 1966 à novembre 2026. Téléchargé dans `/hpcperm/tow/OBS_NEIGE/NOAA_CDR/`. Changement de méthode en juin 1999 (cartes IMS).
  - **IMS** (NSIDC G02156) : quotidien, 24 km puis 4 km et 1 km. Pas indépendant d'ERA5, qui l'assimile depuis 2004.
  - **ESA Snow CCI** (CEDA) : fraction de couverture AVHRR, quotidienne, ~5 km, 1979-2023 ; équivalent en eau (SWE) 1979-2023. Le meilleur candidat pour un contrôle indépendant.
- **Scripts :** `$PERM/TEST_C3/neige_prep.py`, `neige.py` (`neige.txt`).
- **ERA5 contre CDR sur la boîte :** variations d'une année à l'autre bien reproduites de mi-mars à mi-mai (r = 0,62-0,88 sur 1980-2003, 0,83-0,94 sur 2004-2024). Mais le biais saute entre les deux périodes (seuil SWE > 5 mm : de -2 à -15 points mi-mars, de +5 à -4 début mai). **ERA5 convient pour l'interannuel, surtout après 2004 ; pas pour les tendances ni pour comparer avant et après 2004.** L'accord après 2004 est en partie acquis d'avance (IMS des deux côtés).
- **Neige avant l'init → t2m de la boîte en semaines 3+4 (CDR) :** lien faible, r = -0,23 [-0,42 -0,01] pour les inits 15/03-15/04, -0,05 [-0,16 0,06] au printemps (1980-2024).
- **Modèles :** la neige à l'init n'est pas liée à leur erreur (|r| ≤ 0,14, jamais significatif, CDR comme ERA5), et la retirer ne rend pas de skill. **L'état initial de la neige n'explique pas l'échec de printemps.** Non testé : la fonte pendant la prévision.

## C3 (2) : circulation. Au printemps, deux effets opposés s'annulent
- **Script :** `$PERM/TEST_C3/circ.py` (`circ.txt`, `circ.png`). ERA5 1980-2024. SO = Sibérie occidentale, moyenne sur 7 j. « Part z500 » : t2m de la boîte en semaines 3+4 reconstruite à partir de z500 simultané (10 PC, validation croisée) ; « résidu » : le reste.

| | Hiver | Printemps |
|---|---|---|
| SO → t2m de la boîte, semaines 3+4 | 0,55 [0,46 0,63] | 0,14 [0,03 0,26] |
| SO → part z500 | **+0,29 [0,17 0,39]** | **-0,16 [-0,26 -0,05]** |
| SO → résidu | +0,53 [0,42 0,61] | +0,38 [0,31 0,46] |
| Autocorrélation à 7 j, boîte / SO | 0,50 / 0,54 | 0,19 / 0,40 |
| Écart-type de t2m de la boîte, semaines 3+4 | 1,73 K | 0,72 K |
| Variance de t2m expliquée par z500 simultané | 63 % | 53 % |

- **Hiver :** une Sibérie occidentale chaude va avec du z500 haut jusque vers la boîte. L'anomalie de t2m gagne l'est en 5 à 10 jours (r = 0,58 à 100-115E, 35-50N, à J+5). Les deux voies s'ajoutent.
- **Printemps :** la même anomalie va avec une crête sur la Sibérie et un creux en aval, sur la boîte (z500 -0,32 vers 115-130E, 35-50N, dès J0). Ce creux refroidit la boîte et compense l'effet restant de l'air venu de l'ouest. S'y ajoute une mémoire bien plus courte sur la boîte.
- **t2m de la boîte reste liée à la circulation au printemps** (53 % contre 63 %). Le « 55 % → 20 % » du 21/12 ne valait que pour l'AO et l'anticyclone de Sibérie : c'est le *type* de circulation qui change.
- **Limites :** liens statistiques. Le résidu est compatible avec l'advection d'air dans les basses couches, sans la démontrer. Saison de printemps définie par la date du précurseur (16/04-04/06).
- **Suite :** voir si les modèles prévoient ce régime de printemps (crête en Sibérie, creux sur la boîte). Il faut z500 des versions 2025, non extrait.

## C3 (3) : les modèles au printemps. Un creux manquant commun, mais qui n'explique pas la perte de skill
- **Données :** z500 des versions 2025, membres individuels, 00 UTC, `/hpcperm/tow/S2S_MEMBRES/z500_*` (scripts `s2s_z500_membres*.py`, `$PERM/TEST_ADVECTION`). Contrôle à l'init contre ERA5 : r des anomalies ≥ 0,99. lfpw n'a pas l'échéance 0 dans MARS (jours J+1 à J+31).
- **Scripts :** `$PERM/TEST_C3/circ_mod.py` (`cm_0..2.txt`), `circ_verif.py` (`cv_0..2.txt`). t2m de la boîte en semaines 3+4 = part z500 (opérateur appris sur ERA5, identique pour obs et membres) + résidu. SO = Sibérie occidentale à J+12..18.

| Printemps | ecmf | lfpw | rums |
|---|---|---|---|
| SO → z500 de la boîte, obs / membres | -0,31 / 0,00 | -0,24 / +0,03 | -0,24 / -0,01 |
| SO → part z500, obs / membres | -0,27 / +0,02 | -0,23 / +0,03 | -0,20 / -0,01 |
| SO → résidu, obs / membres | 0,29 / 0,27 | 0,31 / 0,30 | 0,37 / 0,47 |
| Skill part z500, réel / potentiel | 0,04 / 0,13 | 0,05 / 0,20 | 0,11 / 0,26 |
| Skill résidu, réel / potentiel | 0,27 / 0,47 | 0,18 / 0,55 | 0,26 / 0,56 |
| Variance du résidu, membres / obs (hiver) | 1,44 (0,95) | 1,34 (1,08) | 1,48 (1,12) |

- **Défaut commun :** aucun des trois modèles ne met de creux sur la boîte après une Sibérie chaude, alors qu'en hiver ils reproduisent bien les liens. Écart significatif pour les trois.
- **Solidité moyenne :** sur ERA5 1980-2024, le lien SO → z500 de la boîte vaut -0,17 [-0,28 -0,06], et aucun des 33 membres n'est aussi négatif. Mais il n'apparaît pas en 1980-1990 (+0,06) et se renforce ensuite (-0,15 puis -0,30).
- **Ce défaut n'explique pas la perte de skill :** corriger le couplage dans les prévisions ne rend rien (ecmf 0,10 → 0,09 ; lfpw 0,19 → 0,18 ; rums 0,20 → 0,20). Le lien est trop faible (r² ≈ 0,03).
- **Où est l'écart entre potentiel et réel ?** La part z500 a peu de skill et un potentiel faible. Le plus gros écart vient souvent du **résidu**, hors circulation : au printemps, les membres le font varier de 34 à 48 % de trop et le croient bien plus prévisible qu'il ne l'est (significatif pour lfpw et rums, limite pour ecmf). En hiver, sa variance est à peu près juste.
- **Piste suivante :** la surface (fonte de la neige pendant la prévision, humidité du sol, flux), et non plus la circulation. Une prévisibilité de surface exagérée appuierait la lecture « modèles trop confiants ». Non démontré.
- **Limite :** le résidu dépend d'un opérateur linéaire appris sur ERA5 ; une partie peut venir d'une relation z500-t2m différente dans les modèles.

### Correction sur l'excès de variance
Avec un opérateur z500 → t2m propre à chaque monde (`var_carte.py`, `vc_*.txt`), l'excès de variance du résidu au printemps tombe de +44/+34/+48 % à **+31 % [+1 +79] (ecmf), +21 % [-4 +54] (lfpw), +23 % [-2 +58] (rums)** : même signe, à la limite du significatif. Il n'est pas au même endroit : 50-59N pour ecmf, 53-59N pour rums, sud de 44N pour lfpw.

## C3 (4) : neige prévue, dernier test de cause pour le printemps. Négatif
- **Données :** SWE (param 228141) des versions 2025, 11 membres, `/hpcperm/tow/S2S_MEMBRES/sd_*` (`s2s_sd_membres.py`). Scripts `$PERM/TEST_C3/neige_controle.py` (`nctl_*.txt`, `neige_controle_MM.png`) et `neige_mod.py` (`nm_*.txt`, seuil 5 : `nm5_*.txt`).
- **Pièges :**
  - Glaciers : neige irréaliste (lfpw jusqu'à 750 000 kg/m2, rums 10 000, ecmf environ 8 600), surtout Arctique et Himalaya. Points > 600 kg/m2 masqués ; un seul dans la boîte (ecmf).
  - lfpw : à cause de ces valeurs, le GRIB code la neige par pas de 16 kg/m2. On utilise donc la couverture au seuil de 8 kg/m2, pour tous les modèles et ERA5.
- **Qualité au jour 1, mars, contre ERA5 2005-2020 (boîte / Sibérie occidentale) :** r des années ecmf 0,88 / 0,92 ; lfpw 0,99 / 0,99 ; **rums 0,40 / 0,02**. Quantité sur la boîte : 129 %, 29 %, 51 %. **rums n'est pas utilisable pour conclure sur la neige.**
- **Fonte, inits du 1er avril (3 avril pour rums), couverture en semaines 3+4, modèle / ERA5 :** ecmf 29 / 15 %, lfpw 13 / 17 %, rums 14 / 17 %. ecmf trop tard, les autres trop tôt : pas d'erreur commune. (CDR 22-24 %, mais définition différente : plus de 50 % de la maille.)

| Printemps, boîte | ecmf | lfpw | rums |
|---|---|---|---|
| Neige J+12..18 → t2m sem. 3+4, membres / CDR | -0,30 / -0,28 | -0,34 / -0,23 | **-0,37 / -0,13** |
| Neige et t2m simultanées, membres / CDR | -0,53 / -0,44 | -0,47 / -0,43 | **-0,61 / -0,26** |
| Variance t2m membres/obs, mailles sans neige | 1,33 | 1,10 | 1,05 |
| idem, limite de la neige | 1,38 | 0,99 | 1,54 |

- **Lien neige-t2m :** réaliste chez ecmf et lfpw, trop fort chez rums seulement (écart significatif, en gras).
- **L'excès de variance ne suit pas la neige** chez ecmf (aussi fort sans neige) ni chez lfpw. Il la suit chez rums, dont la neige est mauvaise.
- **Verdict :** pas d'explication commune par la neige. Conformément à ce qui était convenu, on arrête de chercher la cause de la chute de printemps ; elle reste ouverte. Non testés : humidité du sol, flux.
- **À garder :** la couverture de neige de la boîte en semaines 3+4 est bien prévue (contre CDR, hiver / printemps : ecmf 0,65 / 0,77 ; lfpw 0,44 / 0,46 ; rums 0,40 / 0,42).
- **Seuil de neige :** à 5 kg/m2 au lieu de 8, les liens neige-t2m bougent de 0,03 au plus (ecmf et rums, printemps) ; conclusions inchangées. Non testable pour lfpw.
- **Pour l'article :** cause de la chute de printemps laissée ouverte, avec ce qui ne l'explique pas (AO, ENSO, neige initiale et prévue, creux de circulation) et ce qui n'est pas testé (humidité du sol, flux). Le mécanisme physique se cherche désormais sur l'hiver (C5).

## Le printemps est-il l'état normal ? (question de l'utilisateur : la chute peut être une limite naturelle de prévisibilité)
- **Test (`$PERM/TEST_C3/normal.py`, `no_0..2.txt`) :** même skill pour 294 régions de même taille (23° x 41°, au moins 60 % de terre, entre 26 et 74N, 0 et 196E), versions 2025. Régions très chevauchantes : rangs indicatifs.

| Skill sem. 3+4 | ecmf | lfpw | rums |
|---|---|---|---|
| Hiver, boîte / médiane des autres | 0,57 / 0,45 | 0,45 / 0,41 | 0,36 / 0,32 |
| Printemps, boîte / médiane des autres | 0,10 / 0,16 | 0,19 / 0,15 | 0,20 / 0,16 |
| Chute, boîte / médiane des autres | 0,47 / 0,28 | 0,26 / 0,26 | 0,16 / 0,16 |

- **Au printemps, la boîte est dans la norme** (aucun écart significatif). **En hiver**, elle est un peu au-dessus de la médiane, non significatif. La chute est générale ; plus forte sur la boîte seulement pour ecmf, de justesse ([+0,01 +0,33]).
- **ERA5, boîte, hiver → printemps :** corrélation J+12..18 → cible 0,43 → 0,19 ; écart-type 1,74 → 0,72 K ; lien avec la Sibérie occidentale 0,55 → 0,14. Compatible avec une limite naturelle.
- **Non démontré :** que la limite soit atteinte (potentiel des modèles 0,40 à 0,51 au printemps, sur la boîte) ; que l'hiver soit exceptionnel sur l'année entière (pas d'été ni d'automne en versions 2025).
- **Décision :** le printemps devient l'état de référence ; l'article cherche ce qui rend l'hiver prévisible. À faire : situer l'Eurasie par rapport à l'Europe et à l'Amérique du Nord.

## C5 : bilan de température à 850 hPa (ERA5). Un mécanisme pour l'hiver
- **Données :** ERA5 u, v, w, t à 850 et t à 700/925, moyennes journalières, 1,5°, janvier-juin 1979-2024 (`$PERM/TEST_C5/era5_850.py` → `/hpcperm/tow/ERA5_850/`). Scripts `bilan.py` (`b_0..1.txt`), `echange.py` (`e_0.txt`).
- **Méthode :** termes moyennés sur la boîte (points au-dessus de 1300 m exclus, 9 %), régressés sur t2m de Sibérie occidentale (SO, moyenne 7 j centrée sur J0, normalisée). K/jour par écart-type.

| Après une SO chaude, de J-3 à J+3 | Hiver | Printemps |
|---|---|---|
| Vent moyen × anomalie de température | **+0,41 [0,36 0,46]** | +0,04 [0,01 0,08] |
| Vent anormal × température moyenne | -0,16 [-0,24 -0,08] | -0,17 [-0,24 -0,10] |
| Non linéaire | -0,03 | +0,10 |
| Vertical | 0,00 | -0,03 |
| Résidu | -0,07 | +0,09 |
| Tendance | +0,16 [0,13 0,19] | +0,04 |

- **Hiver :** le vent moyen transporte l'anomalie jusqu'à la boîte. À 40-60N, le maximum de T' passe de 75-90E à J0 à 105-120E vers J+2 et 120-135E vers J+5. Boîte : +0,87 K à J-3..J+3, +1,43 à J+4..J+10, +0,57 [0,30 0,82] à J+11..J+20. L'anomalie est ensuite amortie (résidu -0,20 à J+4..J+10).
- **Stable :** advection par le vent moyen +0,35 / +0,32 / +0,33 (1979-1993, 1994-2008, 2009-2024 ; J-3..J+10).
- **Printemps :** l'anomalie s'amortit sur place, presque plus rien n'arrive à l'est de 120E.
- **Pourquoi ? Échange des vents (J-3..J+10, K/j) :** T' et vent d'hiver +0,33 ; T' d'hiver avec vent de printemps +0,12 ; T' de printemps avec vent d'hiver +0,05 ; T' et vent de printemps +0,03. Les deux changent : le vent moyen (de 4,7 / -3,6 m/s au 1er février à 3,3 / -0,4 au 1er mai, u / v : fin du flux de nord-ouest de la mousson d'hiver) et surtout la forme de l'anomalie, qui n'atteint plus la boîte.
- **Limites :** le bilan ne se ferme qu'en partie au jour le jour (r = 0,83 hiver, 0,81 printemps ; pente 0,63 et 0,62), à cause des moyennes journalières, de la grille et des processus non mesurés (turbulence, rayonnement). Sur la composite d'hiver J-3..J+3, le résidu est petit (-0,07 contre +0,41). Régression : diagnostic, pas preuve de causalité. L'essentiel du transport se fait en 10 jours environ ; en semaines 3+4, il reste surtout la persistance de ce qui est arrivé.
- **Suite :** même bilan dans les modèles (u, v, t à 850 des versions 2025).

## C5 (suite) : le même transport dans les modèles
- **Données :** u, v, t à 850 hPa (00 UTC), 11 membres, versions 2025, dans `/hpcperm/tow/S2S_MEMBRES/uvt850_*`. Script `$PERM/TEST_C5/bilan_mod.py` (`bm_<modèle>_<saison>.txt`). ERA5 aux mêmes inits et mêmes années (moyennes journalières, contre 00 UTC pour les modèles).
- **Méthode :** comme pour ERA5, par membre ; indice = t2m de Sibérie occidentale (SO) prévue à J+12..J+18, J0 = J+15 d'échéance. Régressions par écart-type de SO.

| Modèle / ERA5 | ecmf | lfpw | rums |
|---|---|---|---|
| Hiver, advection par le vent moyen, J-3..J+3 (K/j) | 0,32 / 0,36 | 0,34 / 0,41 | **0,32 / 0,45** |
| Hiver, T' de la boîte, J+4..J+10 (K) | 1,10 / 1,22 | 1,26 / 1,33 | 1,18 / 1,36 |
| Printemps, advection, J-3..J+3 (K/j) | 0,06 / 0,07 | 0,08 / 0,07 | 0,10 / 0,07 |
| Printemps, T' de la boîte, J+4..J+10 (K) | 0,16 / -0,01 | 0,36 / 0,05 | 0,32 / 0,07 |

- **Les trois modèles reproduisent le transport d'hiver et sa quasi-disparition au printemps.** Seul écart significatif sur l'advection : rums en hiver, trop faible (en gras).
- **Au printemps, à J+11..J+16,** les modèles gardent sur la boîte une anomalie de même signe que la Sibérie, absente d'ERA5 (écart significatif, ecmf et rums).

## Le lien Sibérie → boîte dans les prévisions (t2m, moyenne d'ensemble)
Script `$PERM/TEST_C5/lien.py` (`lien_0..5.txt`). Hiver / printemps.

| Corrélation | ecmf | lfpw | rums |
|---|---|---|---|
| Sibérie prévue / observée, J+12..J+18 | 0,64 / 0,60 | 0,54 / 0,34 | 0,50 / 0,32 |
| **Sibérie prévue (J+12..J+18) / boîte observée (J+19..J+31)** | **0,35 / 0,05** | **0,40 / 0,08** | **0,40 / 0,00** |
| Écart hiver - printemps, IC 95 % | [0,06 0,53] | [0,08 0,52] | [0,21 0,59] |
| Boîte prévue sans la part liée à la Sibérie / boîte observée | 0,46 / 0,09 | 0,24 / 0,17 | 0,11 / 0,23 |

- **La Sibérie prévue renseigne sur la boîte observée en hiver, pas au printemps,** dans les trois modèles, écart significatif. Même résultat sur 2005-2020. Au printemps la Sibérie reste prévue (surtout par ecmf) : c'est le lien vers la boîte qui manque.
- **Ce n'est pas tout le skill :** sans la part sibérienne, il reste 0,46 (ecmf) et 0,24 (lfpw) en hiver ; rien de significatif pour rums. Compatible avec C2 : la Sibérie n'ajoute rien une fois l'anomalie de la boîte en semaines 2-3 retirée.
- **Prévisible à l'avance :** en hiver, l'ACC de la boîte est plus élevé quand l'anomalie sibérienne prévue est forte (moitié forte / faible : ecmf 0,68 / 0,44 [0,02 0,52] ; lfpw 0,57 / 0,25 [0,06 0,57] ; rums 0,46 / 0,18 [0,06 0,53]). Pas au printemps. Attention : un signal prévu plus fort augmente en partie l'ACC mécaniquement, et le contrôle avec une autre région n'est pas fait.

## Eurasie, Europe, Amérique du Nord
Scripts `$PERM/TEST_C3/regions.py` (anciennes versions, 1996-2013, `rg_*.txt`) et `regions25.py` (versions 2025, `r25_*.txt`). ACC de la moyenne régionale, terres seules ; hiver / printemps.

| Versions 2025 | ecmf | lfpw | rums |
|---|---|---|---|
| Eurasie | 0,56 / 0,41 | 0,50 / 0,21 | 0,40 / 0,29 |
| Europe | 0,51 / -0,03 | 0,47 / -0,05 | 0,40 / -0,01 |
| Amérique du Nord | 0,45 / 0,49 | 0,29 / 0,26 | 0,17 / 0,28 |
| Boîte, maille médiane, hiver (Eurasie) | 0,46 (0,36) | 0,37 (0,32) | 0,29 (0,26) |

- **Hiver : l'Eurasie ne se distingue pas de l'Europe** (aucun écart significatif). Elle devance l'Amérique du Nord de justesse chez rums seulement ([0,00 0,45]), plus sur 2005-2020. L'avance vue dans les anciennes versions n'est pas confirmée.
- **Boîte :** plus haute maille médiane dans les trois modèles, mais écarts presque tous non significatifs.
- **Printemps :** l'Europe perd tout son skill, l'Amérique du Nord garde le sien. « Le printemps est l'état normal » vaut pour l'Eurasie, pas pour tout l'hémisphère.

## Correction : la Sibérie occidentale prévoit-elle la boîte « mieux » que la boîte elle-même ?
- **Non démontré.** C2 donnait 0,55 contre 0,41, avec des inits hebdomadaires depuis le 14/01. Selon le jour de départ, la persistance locale varie de 0,42 à 0,48 ; la Sibérie reste à 0,53-0,54.
- **Avec toutes les inits du 10/01 au 10/03 (ERA5 1980-2024) :** Sibérie 0,53 [0,43 0,62], boîte 0,45 [0,34 0,54], écart +0,09 [-0,02 0,19], non significatif.
- **Ce qui tient :** l'apport propre de la Sibérie, corrélation partielle 0,44 [0,34 0,52] ; de 0,39 à 0,48 sur trois sous-périodes de 15 ans. Printemps : 0,11 [-0,01 0,23] en simple.
- **À écrire :** « au moins aussi bien, et en plus de la persistance locale ». Figure 3 de l'article (`FIGURES/donnees_figures.py 3`).

## Contrôle du bilan sur 2005-2020
- **Mêmes conclusions que sur les périodes complètes.** Réchauffement de la boîte par le vent moyen en hiver, modèle / ERA5 (K/jour) : ecmf 0,30 / 0,36 ; lfpw 0,33 / 0,36 ; rums 0,29 / 0,40 (seul écart significatif). Printemps : 0,06 à 0,10 dans les modèles.

## Figures du supplément
- S1 à S7 tracées par `SCRIPTS/ARTICLE/FIGURES/figures_supplement.py`, à partir de résultats existants, sans nouveau calcul. PDF : `PLOTS/ARTICLE/figures_supplement.pdf`.
- **Reste à faire :** bibliographie, rangement des scripts de S5 et S7 (encore dans `$PERM/TEST_MCA` et `$PERM/TEST_C3`), puis rédaction.
