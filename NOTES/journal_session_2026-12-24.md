# Journal du 24/12/2026

- **Bibliographie :** `bibliographie_2026-12-24.md`. Le transport par le vent moyen est déjà connu (Yang & Li 2016) ; notre apport est le lien avec le skill des semaines 3+4 dans trois systèmes S2S, et le contraste hiver / printemps.
- **Materia et al. (2020) :** leurs départs vont du 1er mars au 1er avril. Contrôle avec les anciennes versions : pas de contradiction avec notre faible skill de printemps (tableau dans la bibliographie).
- **Unité « K/jour par écart-type » :** un écart-type de l'indice sibérien (t2m, 7 jours) vaut environ 4 K en hiver et 2,6 K au printemps. Rapporté au kelvin, le contraste entre saisons est d'un facteur 6 à 7 environ, au lieu de 10. À préciser dans l'article.
- **Scripts de S5 et S7 rangés dans `SCRIPTS/ARTICLE/` :** `ANALYSE/mode_initial.py`, `circulation_boite.py`, `neige_boite.py`, `neige_obs.py`, et `EXTRACTION/s2s_z500_membres.py`, `s2s_sd_membres.py`. Mêmes valeurs qu'avant, figures S5 et S7 identiques au pixel près. Extraction testée sur de petites requêtes MARS (z500 ecmf et lfpw, neige ecmf) : champs identiques aux fichiers existants.
- **Suite :** rédaction.

## Rédaction : sections 2 et 3
- **Article :** `ARTICLE/article.tex` (LaTeX, classe Copernicus pour WCD). Sections 2 et 3 rédigées ; introduction, discussion, conclusions et résumé à écrire. `ARTICLE/verifier_chiffres.py` contrôle les intervalles cités.
- **Vitesse de l'anomalie corrigée :** le centre va à environ 2 m/s vers l'est et 0,8 m/s vers le sud, moins vite que le vent moyen d'ouest (environ 4 m/s). L'ancienne valeur (6 à 7 m/s) venait de la date du maximum à chaque longitude, mesure trompeuse (`vitesse_anomalie.py`).
- **Tests rapatriés de `TEST_C2` et `TEST_C3` :** `precurseur_controles.py` (chiffres identiques) et `regions_meme_taille.py` (masque terre-mer d'ERA5 : 234 régions au lieu de 294 ; médianes de printemps 0,17 / 0,15 / 0,16 ; mêmes conclusions).
- **Nuance ajoutée :** pour ecmf, la chute sur la boîte dépasse la médiane des autres régions (+0,21 [0,02 0,37]). Le bas niveau de printemps est ordinaire, mais la chute d'ecmf est plus forte qu'ailleurs.

## Boîte Eurasie alignée sur la boîte cible
- **Demande de l'utilisateur :** la grande boîte devait mieux coïncider avec l'Asie du Nord-Est au sud et à l'est. Elle passe de 40-70°N, 40-150°E à **35-70°N, 40-146°E** (`article_tools.py`).
- **Effet (skill hiver / printemps, versions 2025) :** ecmf 0,58 / 0,43 ; lfpw 0,51 / 0,21 ; rums 0,42 / 0,28. Écarts de 0,03 au plus. Seul changement de statut cité dans l'article : lfpw au printemps devient tout juste significatif [0,01 0,39].
- **Inchangé à l'identique :** séries de l'Asie du Nord-Est et de la Sibérie occidentale, donc transport et lien entre les deux.
- **Refait :** figures 1 et 2, tableau 2, supplément. Les journaux et la storyline du 23/12 gardent les anciens chiffres. Anciens résultats dans `/perm/tow/AVANT_BOITE_EURASIE/`.

## Introduction et discussion rédigées
- **Introduction :** commitée (9da00f7). Titre encore à choisir.
- **Discussion :** ce que le transport explique, autres sources, printemps, autres régions, limites.
- **ENSO refait sur les versions 2025 (`enso.py`) :** retirer l'ENSO change le skill de la boîte de 0,02 au plus, dans les trois modèles et les deux saisons.
- **Référence trouvée** pour l'affaiblissement de la mousson d'hiver dès fin février : LinHo et al. (2008), J. Climate (résumé lu).
- **Reste :** conclusions, résumé, disponibilité des données et des codes, coauteurs et affiliations.

## Régions renommées (décision du 24/12)
- **35-70N, 40-146E :** « extratropical Asia » (ancien nom : northern Eurasia). « Eurasia » était trompeur, l'Europe étant exclue.
- **35-58N, 105-146E :** « East Asia », ou « mid-latitude East Asia » dans le titre, l'introduction et les légendes (ancien nom : Northeast Asia). Défini en section 2, sans le sud de la Chine.
- « western Siberia » inchangé. « Eurasia » reste pour les travaux cités. Les clés des fichiers de résultats (`boite`, `Eurasie`) ne changent pas.
- **Titre provisoire :** « Winter transport of Siberian temperature anomalies contributes to subseasonal forecast skill in mid-latitude East Asia ».
- Plan et anciennes notes gardent les anciens noms.
- **Prochaine étape :** conclusions, résumé.
