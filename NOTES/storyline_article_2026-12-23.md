# Storyline de l'article (proposition du 23/12/2026)

Synthèse des journaux du 19 au 23/12. Chiffres : ACC de t2m en semaines 3+4 (moyenne régionale, tendance retirée), versions récentes sauf mention contraire.

## Message principal
1. En hiver, t2m est prévisible à 3-4 semaines dans le nord de l'Eurasie, et jusqu'en Asie du Nord-Est, dans trois systèmes S2S récents.
2. En Asie du Nord-Est, une partie de ce skill vient de l'ouest : le vent moyen d'hiver y transporte l'anomalie de température de Sibérie occidentale, déjà prévue en semaines 2-3. Les trois modèles reproduisent ce transport.
3. Au printemps, ce transport disparaît presque, et la Sibérie prévue ne renseigne plus sur l'Asie du Nord-Est, même quand elle est encore bien prévue.

*(Révisé le 23/12 après C5 et la comparaison des continents.)*

**Titre possible :** *Winter westerly transport of Siberian temperature anomalies as a source of subseasonal predictability in Northeast Asia* (à discuter)

**Question centrale (validée le 23/12, révisée le même jour) :** qu'est-ce qui rend t2m prévisible en semaines 3+4 en hiver dans le nord de l'Eurasie, et en particulier en Asie du Nord-Est ?

- **Le printemps est l'état de référence**, pas une anomalie à expliquer : le skill de la boîte y est celui des autres régions d'Eurasie de même taille. Valable pour l'Eurasie seulement : en versions 2025, l'Amérique du Nord garde son skill au printemps, alors que l'Europe perd le sien. La confiance excessive des modèles au printemps devient un résultat secondaire.
- **Ne pas écrire** que l'Asie du Nord-Est est exceptionnelle en hiver (un peu au-dessus de la médiane, non significatif), ni que la limite de prévisibilité est atteinte au printemps.

- **Noms des zones (décidés le 23/12), à définir à la première mention :**
  - « Northeast Asia » / Asie du Nord-Est = la boîte (35-58°N, 105-146°E) ; éviter « East Asia ».
  - « western Siberia » = 50-65°N, 60-100°E, nord du Kazakhstan compris.
  - « northern Eurasia » / nord de l'Eurasie = 40-70°N, 40-150°E. Dans ce document, « Eurasie » désigne cette zone (sauf dans la comparaison des régions de même taille). Elle exclut presque toute l'Europe et le sud de l'Asie.
  - Les moyennes régionales comprennent la mer ; les cartes et la comparaison des continents sont sur terre seulement.
- **Mécanisme physique d'hiver (C5, fait) :** transport par le vent moyen, dans les basses couches, de l'anomalie de Sibérie occidentale. Vu dans ERA5 et dans les trois modèles.
- **Eurasie contre autres continents :** en hiver, elle ne se distingue pas de l'Europe en versions récentes. Ne pas présenter l'Eurasie comme la zone la plus prévisible.
- **Printemps :** le dernier test de cause (neige prévue) est négatif. La cause reste ouverte ; les pistes écartées (AO, ENSO, neige initiale et prévue, creux de circulation) vont en supplément.

## Ce qui change par rapport au brouillon (`Contexte_scientifique.txt`)
- **Le pic de début mars n'est plus le sujet.** Il n'était significatif que pour l'ancienne version de rums, et la version 2025 ne le confirme pas. Il reste utile en introduction : Materia et al. signalaient ce skill, on montre qu'il fait partie d'un plateau de janvier à mi-mars.
- **Plus de causalité de Liang-Kleeman.** L'introduction et le paragraphe sur les métriques sont à réécrire.
- **Données à mettre à jour :** versions 2025 (ecmf 2005-2024, lfpw 1999-2024, rums 1991-2020), 11 membres avec contrôle, ERA5 jusqu'en 2024.

## Plan et preuves

### 1. Un plateau de skill en hiver, à l'échelle de l'Eurasie
- Boîte / Eurasie, inits 10/01-10/03 : ecmf 0,59 / 0,58 ; lfpw 0,46 / 0,50 ; rums 0,35 / 0,40 ; ecmf + lfpw 0,58 / 0,61. Tous significatifs.
- **Solidité : forte.** Se retrouve dans les anciennes versions, sauf l'Eurasie pour rums (0,20). Nuance : sur les années nouvelles seules, la boîte est plus basse (0,41 ; 0,28 ; 0,15, ce dernier non significatif).

### 2. D'où vient ce skill ?
- **Persistance de grande échelle :** retirer l'anomalie de la cible à J+12..J+18 fait passer le skill eurasien d'hiver de 0,58 à 0,23 (ecmf), 0,50 à 0,24 (lfpw), 0,41 à 0,25 (rums). **Solidité : bonne.**
- **Précurseur sibérien (obs, boîte, hiver) :** la Sibérie occidentale à J+12..J+18 prévoit la boîte (r = 0,53 [0,43 0,62]) au moins aussi bien que la boîte elle-même (0,45 [0,34 0,54], écart non significatif) et y ajoute une information propre (corrélation partielle 0,44 [0,34 0,52]), avec un sens ouest → est net, même avec 5 jours d'écart. **Solidité : forte dans les obs.** Côté modèles, elle n'ajoute rien au skill une fois l'anomalie propre retirée.
- **État initial :** mode AO+ / Eurasie chaude. Prévision statistique à 0,3 environ ; sans lui, le skill eurasien baisse de 0,14 à 0,16. **Solidité : bonne** pour t2m (robuste sur années séparées), moyenne pour z500.
- **Stratosphère :** n'agit que sur l'Eurasie, inits 15/03-15/04. **Solidité : bonne dans les obs**, limite côté modèles.
- **Écartés :** ENSO, MJO, SST et neige locale à l'init ; neige de Russie occidentale (artefact d'échantillon probable).

- **Mécanisme (C5) :** en hiver, l'advection par le vent moyen apporte +0,41 K/j [0,36 0,46] à la boîte par écart-type de l'anomalie sibérienne (ERA5, stable sur trois sous-périodes), contre +0,04 au printemps. Modèles : 0,32 à 0,34 en hiver, 0,06 à 0,10 au printemps. **Solidité : forte** (diagnostic, pas preuve de causalité ; bilan fermé en partie seulement).
- **Lien avec le skill :** Sibérie prévue / boîte observée, hiver contre printemps : 0,35 / 0,05 (ecmf), 0,40 / 0,08 (lfpw), 0,40 / 0,00 (rums), écarts significatifs. **Solidité : forte.** Une partie du skill seulement : sans elle, il reste 0,46, 0,24 et 0,11 (non significatif) en hiver.

### 3. La chute de printemps sur la boîte
- Skill au printemps : ecmf 0,03, lfpw 0,18. Chute significative pour ces deux modèles et leur moyenne, pas pour rums (0,35 → 0,22).
- Dans les obs (1980-2024), le lien Sibérie occidentale → boîte passe de 0,53 à 0,11 [-0,01 0,23] (toutes les inits), et la part de variance de t2m liée à l'AO et à l'anticyclone de Sibérie de 55 % à 20 %. ecmf prévoit pourtant encore bien la Sibérie occidentale (0,58).
- **Prévisibilité potentielle (C1) :** sur la boîte, elle ne baisse que de 0,12-0,13 entre hiver et printemps, contre 0,53 (ecmf) et 0,29 (lfpw) pour le skill réel. Au printemps, les trois modèles sont nettement sous leur potentiel (-0,22 à -0,31, significatif).
- **Solidité : bonne sur le constat. L'interprétation reste ouverte :** skill accessible mais manqué, ou prévisibilité exagérée par les modèles.

- **Mécanisme observé (C3, ERA5) :** en hiver, une Sibérie occidentale chaude réchauffe la boîte par deux voies (circulation +0,29, reste +0,53). Au printemps, elles s'opposent (-0,16 et +0,38), à cause d'un creux en aval. **Solidité : moyenne** (absent en 1980-1990).
- **Côté modèles (C3) :** les trois ratent ce creux, mais le corriger ne rend pas de skill. L'écart entre potentiel et réel tient surtout à la part de t2m non liée à la circulation, un peu trop variable dans les membres (+21 à +31 %, limite du significatif). La neige prévue ne l'explique pas : lien neige-t2m réaliste chez ecmf et lfpw, erreurs de fonte de sens opposés, neige de rums non fiable.

- **Dans le texte des résultats (décidé le 23/12) :** un court paragraphe sur la prévisibilité potentielle, après le lien Sibérie → boîte. Au printemps, les modèles gardent le lien Sibérie prévue / boîte prévue (0,30 ecmf, 0,38 lfpw, 0,49 rums), absent avec la boîte observée (0,05 ; 0,08 ; 0,00). Formulation : « Au printemps, la prévisibilité potentielle dépasse nettement le skill réel dans les trois modèles, ce qui suggère un excès de confiance. » Ne pas écrire que la prévisibilité réelle est surestimée : elle peut aussi exister et être manquée par les modèles.

- **Nuance (figure 2) :** pour lfpw et rums, le skill réel sur la boîte est sous le potentiel en hiver aussi, sauf ponctuellement début mars pour lfpw. L'écart n'apparaît au printemps que pour ecmf. Écrire qu'il existe au printemps dans les trois modèles, pas qu'il est propre au printemps.

### 4. Ailleurs en Eurasie, les modèles divergent au printemps
- ecmf 0,44, lfpw 0,18, rums 0,26. lfpw a perdu ce skill en changeant de version (0,61 → 0,21 sur les mêmes années), rums en a gagné (-0,13 → 0,29).
- **Solidité : le constat est net, la cause est inconnue.** À garder en discussion.

## Ce qu'il ne faut pas écrire
- « Fenêtre de début mars », ou « chute propre à la boîte » comme résultat général : seuls ecmf récent et ammc la montrent.
- « Persistance excessive démontrée » ou « sur-couplage des modèles » : la comparaison moyenne d'ensemble / obs ne le prouve pas.
- « Driver » ou « cause » pour le précurseur : on a des liens statistiques.

- « Tout le skill vient de Sibérie » : une partie seulement (C5). La Sibérie n'ajoute rien à l'anomalie de la boîte déjà prévue en semaines 2-3 (C2).
- « L'Eurasie est le continent le plus prévisible en hiver » : non confirmé en versions récentes.
- « Le lien disparaît au printemps » : il s'affaiblit fortement.
- « Skill maximal en hiver » : non démontré. Sur 1996-2013, l'hiver ne dépasse pas nettement les autres saisons sur l'Eurasie.
- « La chute vient d'une perte de prévisibilité réelle » : non confirmé (C1).
- « Les modèles perdent leur skill parce qu'ils ratent le creux de printemps » : non, le corriger ne change rien (C3).

## Questions ouvertes

### Critiques (à régler avant de soumettre)
| Question | Pourquoi | Travail |
|---|---|---|
| **C1. FAIT (23/12).** La perte de prévisibilité au printemps est-elle réelle, ou un défaut commun aux modèles ? *Le potentiel baisse peu, le skill réel beaucoup : défaut des modèles probable, non démontré.* | C'est la conclusion de la partie 3. Un relecteur la posera. | Prévisibilité potentielle (« modèle parfait » : un membre prévu par la moyenne des autres), hiver contre printemps. Il faut réextraire les membres individuels. |
| **C2. FAIT (23/12).** Le rôle du précurseur est-il autre chose que de la persistance de grande échelle ? *Oui dans les obs pour la boîte en hiver ; non pour l'Eurasie ni pour le skill des modèles.* | Il touche la cible (J+18 / J+19) et, pour l'Eurasie, il est dedans. | Cible Eurasie sans la Sibérie occidentale ; laisser un écart de quelques jours ; comparer au retrait d'une zone témoin de même taille. |
| **C3. Pourquoi le lien amont → Chine du Nord s'affaiblit-il au printemps, et que ratent les modèles sur cette région ?** | Sans mécanisme, l'article reste descriptif. Un élément suffit. | ERA5 : advection de t2m (vent moyen, gradient) par saison ; fonte de la neige et rayonnement comme facteurs locaux. |
| **C4. Harmoniser les analyses finales.** | Trois périodes et des jeux de modèles différents coexistent. | Tout refaire sur les versions 2025 et choisir la place d'ammc (ancienne version seulement). |

- **C5. FAIT (23/12). Mécanisme d'hiver :** *oui, dans ERA5 et dans les trois modèles.* Question : l'advection explique-t-elle l'arrivée de l'anomalie sur la boîte ? Bilan de température à 850 hPa dans ERA5 (vent moyen × gradient d'anomalie, vent anormal × gradient moyen, résidu), hiver contre printemps, stabilité par période ; puis les modèles.

### Utiles, non bloquantes
- **Skill sur toute l'année** (demande de l'utilisateur) : premier calcul fait sur les anciennes versions. Pour les versions 2025, extraire juin à décembre. Devient critique si l'article affirme un maximum d'hiver.
- Tests multiples : fixer peu de tests principaux et présenter le reste comme exploratoire.
- Tendance : sans la retirer, le skill monte et la chute de rums disparaît. À montrer en supplément.
- T850 à la place de t2m pour le précurseur : cartes déjà faites (`lag_t850_*.png`), à exploiter.
- Retirer le mode initial appris sur d'autres années que celles des prévisions.

### Non critiques (discussion ou autre article)
- Pourquoi lfpw et rums ont changé de comportement au printemps d'une version à l'autre.
- Anomalies de l'ancienne version de rums (semaine 1 faible au printemps) : sans objet si on ne garde que la nouvelle.
- Sur-couplage des modèles : traité au passage si les membres sont réextraits pour C1.
- Autres modèles récents (rjtd, rksl).

## Figures proposées (révisées après C5)
1. Cartes de skill, hiver et printemps, versions 2025, avec la boîte et la Sibérie occidentale.
2. Profil de skill de janvier à mai, Eurasie et boîte, par modèle, avec IC ; prévisibilité potentielle en pointillés (les courbes s'écartent au printemps sur la boîte).
3. ERA5 : précurseurs observés de la boîte (t2m à J+12-18 contre boîte à J+19-31), hiver et printemps. D'où vient l'idée du transport.
4. ERA5 : trajet de l'anomalie (longitude × décalage), hiver contre printemps, avec le vent moyen à 850 hPa.
5. Bilan de température sur la boîte : ERA5 et trois modèles, hiver et printemps.
6. Sibérie prévue / boîte observée, hiver contre printemps, et skill selon la force de l'anomalie sibérienne prévue.

Supplément : mode initial AO+ / Eurasie chaude, persistance, prévisibilité potentielle (méthode et valeurs détaillées), neige, creux de printemps, comparaison des continents, contrôle 2005-2020, tendance non retirée.

## Reste à faire
Plus de nouvelle analyse exploratoire. C4 : tout harmoniser sur les versions 2025, placer ammc (proposition : supplément), ranger les scripts dans `SCRIPTS/`, faire les 5 figures. Puis rédiger. Périodes : complète par modèle, contrôle sur 2005-2020.
