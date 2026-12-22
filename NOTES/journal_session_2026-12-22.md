# Journal de session — 22/12/2026

## Retrait conjoint de tous les prédicteurs : le plateau reste (sauf rums), la chute aussi
- **Script :** `$PERM/TEST_JOINT/joint_all.py <modèle>`, sorties `joint_all_<modèle>.txt`. Il reprend la préparation de `sh_models.py` (1996-2013, inits janvier-mai, fenêtres de 3 inits, tendance retirée). Prédicteurs à l'init : composante lente de t2m de la boîte (7 j ; 60 j sauf les 7 derniers), ONI, neige de la boîte (SWE à l'init). Prédicteurs simultanés en semaines 3+4 : AO500 et anticyclone de Sibérie (observés pour les obs, prévus pour les prévisions). Régression en validation croisée (une année retirée). Nul : mêmes prédicteurs permutés entre années (300 tirages), pour contrôler la perte de skill due au seul nombre de régresseurs.

| Début mars (fenêtre centrée sur le 3-7/03) | ecmf | lfpw | ammc | rums |
|---|---|---|---|---|
| Skill t2m brut | 0,66 | 0,61 | 0,53 | 0,65 |
| Sans prédicteurs initiaux (7 j, 60 j, ENSO, neige) | 0,62 | 0,68 | 0,46 | 0,62 |
| Sans circulation (AO, SH) | 0,49 | 0,61 | 0,33 | 0,27 |
| Sans tout | 0,50 | 0,69 | 0,48 | 0,24 |
| Nul (médiane, prédicteurs permutés) | 0,64 | 0,58 | 0,52 | 0,64 |
| Sans tout, février - mi-mars | 0,50-0,70 | 0,50-0,78 | 0,21-0,57 | 0,11-0,43 |
| Sans tout, mi-avril → mai | 0,03-0,23 | 0,41-0,59 | -0,27 à -0,09 | -0,19 à 0,48 |

- **Les prédicteurs initiaux n'ont aucun pouvoir prédictif en validation croisée sur t2m observée** de février à mai (R² en VC négatif, de -0,1 à -0,5). Seul janvier fait exception (R² ≈ 0,1). Les retirer ajoute surtout du bruit, et le skill monte parfois (lfpw en février : 0,54 → 0,70).
- **Le nul est proche du skill brut** (à 0,03 près) : la perte de skill vient bien des prédicteurs, pas du nombre de régresseurs.
- **ecmf, lfpw, ammc : le plateau survit au retrait conjoint.** Après retrait, le skill reste à 0,5-0,7 (ecmf, lfpw) ou 0,2-0,6 (ammc) de février à mi-mars, avec une chute au printemps pour ecmf et ammc. lfpw garde environ 0,5 en avril-mai (son skill brut chute moins sur ces fenêtres).
- **rums : le pic de début mars disparaît** (0,65 → 0,24, très en dessous du nul, p < 0,01). Il passe par la circulation (AO, SH), comme déjà vu.
- **En janvier,** le retrait conjoint fait baisser le skill d'ecmf et de lfpw (ecmf 0,57 → 0,30 ; lfpw 0,56 → 0,19, p ≤ 0,01). Le skill de janvier vient en partie de la persistance et de la circulation. Ce n'est pas le cas du plateau de février-mars.
- **Conclusion :** pour 3 modèles sur 4, la part prévisible de t2m pendant le plateau n'est résumée par aucun des indices testés, ni seuls ni ensemble (persistance 7-60 j, AO, SH, ENSO, neige locale). Il faut la chercher dans la structure spatiale : cartes de t2m et advection, autres modes de circulation, SST (étapes 2 et 3 du plan).
