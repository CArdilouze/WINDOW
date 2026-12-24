# Bibliographie de l'article (24/12/2026)

Niveau de lecture : **R** = résumé lu ; **S** = connu seulement par une citation ou un extrait de moteur de recherche. **T** = texte lu : Yang & Li (2016), sections budget, prévision et conclusion ; Cui et al. (2021) en entier ; Materia et al. (2020), passages sur l'Asie et figure 4. Références vérifiées dans Crossref.

## Conclusion principale : le transport par le vent moyen n'est PAS nouveau
- Il est déjà décrit en hiver, dans les réanalyses, pour l'oscillation intrasaisonnière (10-30 jours) des moyennes et hautes latitudes d'Eurasie.
- **Aucun article trouvé** ne relie ce transport au skill S2S de t2m en semaines 3+4, ne fait ce bilan dans plusieurs systèmes S2S, ni ne compare l'hiver au printemps. Cui et al. (2021), lu en entier, ne le fait pas non plus. C'est là que se place notre apport.

## A. À lire en entier avant de rédiger
| Référence | Lu | Pourquoi |
|---|---|---|
| Yang & Li 2016, Clim. Dyn. 47, 2155-2175, 10.1007/s00382-015-2956-8 | T | Mécanisme déjà établi : voir la section « Lecture » |
| Cui, Yang & Li 2021, Clim. Dyn. 57, 503-521, 10.1007/s00382-021-05725-9 | T | Skill S2S de la température intrasaisonnière d'hiver : voir la section « Lecture » |
| Guan & Wang 2023, Environ. Res.: Climate 2, 025006, 10.1088/2752-5295/accd0f | R | Bilan en deux temps : le vent anormal crée l'anomalie à l'ouest, puis le vent d'ouest moyen la transporte vers l'est |
| Huang et al. 2026, Adv. Atmos. Sci. 43, 2650-2667, 10.1007/s00376-026-6110-9 | S | Changements brusques de température d'hiver en Asie de l'Est, par advection horizontale |
| Liu & Yang 2024, Clim. Dyn. 63, 67, 10.1007/s00382-024-07555-x | S | Diversité des propagations en hiver : toutes ne vont pas vers l'Asie du Nord-Est |

## B. Skill et sources de prévisibilité
- **Xiang et al. 2019**, GRL 46, 416-425, 10.1029/2018gl081314 (R). Skill de t2m en semaines 3-5 en hiver ; modes ENSO, NAO et dipôle méridien eurasien, les deux derniers liés au vortex stratosphérique. À discuter : nous trouvons z50 utile surtout de mi-mars à mi-avril.
- **Yoo et al. 2018**, J. Climate, 10.1175/jcli-d-17-0811.1 (R). Asie de l'Est en hiver, modèle statistique jusqu'à 6 semaines ; prédicteurs EA/WR, Scandinavie, polaire/Eurasie, tous situés en amont. Appuie l'idée d'une source en amont.
- **Xiang, EGU24-1376** (R, résumé de congrès). Froids extrêmes en Eurasie dans ECMWF ; prévision meilleure quand l'amplitude initiale est forte. À rapprocher de notre P13.
- **Materia et al. 2020**, Wea. Forecasting 35, 237-254, 10.1175/waf-d-19-0086.1 (T). Départs des 1er mars, 15 mars et 1er avril, 1996-2014, UKMO, CNRM, CMA, ECMWF. Fig. 4 : skill maximal en semaine 2, entre autres, sur le nord-est de la Chine ; en semaine 5, l'Asie du Nord-Est garde un skill significatif (> 0,5 dans le nord-est de la Chine). Ils écrivent que d'autres études sont prévues pour en chercher la source : c'est notre point de départ. **Ce sont des départs de début de printemps, pas d'hiver.**
- **Baker et al. 2023**, Meteorol. Appl. 30, e2169, 10.1002/met.2169 (R). Europe : skill de t2m à 30 jours, maximal au nord-est en hiver.

## C. Dynamique et mousson d'hiver
- **Takaya & Nakamura 2005**, JAS 62, 4423-4440, 10.1175/jas3629.1 (R). Les anomalies thermiques de surface migrent d'elles-mêmes vers l'est (ondes de Rossby thermiques de surface) ; l'advection anormale s'y oppose. **Mécanisme concurrent ou complémentaire de l'advection moyenne, à discuter** : il est cohérent avec notre terme de vent anormal négatif (-0,16).
- **Zhang, Sperber & Boyle 1997**, MWR 125, 2605-2619, 10.1175/1520-0493(1997)125<2605:CAIVOT>2.0.CO;2 (R). Vagues de froid nées au nord-ouest du Baïkal et au nord du Balkhach, évolution en 5-14 jours, mousson d'hiver de novembre à mars. Appuie notre région source, nos délais et notre saison.
- **Xiu et al. 2022**, J. Climate 35, 2675-2696, 10.1175/jcli-d-21-0495.1 (R). Anomalies surtout dues au vent anormal agissant sur la température moyenne. Pas contradictoire : il s'agit de la formation du mode, pas de l'arrivée sur l'Asie du Nord-Est.

## D. Prévisibilité potentielle et surconfiance
- **Roberts & Vitart 2026**, QJRMS, 10.1002/qj.70224 (R). Fiabilité des ensembles ECMWF sur des indices de circulation ; rôle de l'échantillonnage. Appelle à la prudence pour P14 (« suggère », pas « montre »).

## Lecture des articles clés
**Yang & Li (2016)**, NCEP, décembre-mars, 1979-2014, anomalies filtrées 10-60 jours.
- Bilan 925-500 hPa sur 45-55°N, 100-125°E, donc en grande partie **dans notre boîte**. Terme dominant : advection de l'anomalie par le vent moyen **méridien** (vent du nord). Chez nous aussi au moment du maximum (J-3 à J+3) : méridien 0,25, zonal 0,16 K/jour par écart-type ; ensuite (J+4 à J+10) le zonal domine (0,16 contre 0,09).
- Vitesses : 3,2 m/s vers l'est et 2,5 m/s vers le sud. Chez nous, le centre de l'anomalie va à environ 2 m/s vers l'est et 0,8 m/s vers le sud (`vitesse_anomalie.txt`) : même ordre de grandeur vers l'est. L'ancienne valeur de 7 m/s venait de la date du maximum à chaque longitude, qui n'est pas une vitesse fiable.
- Ils ajoutent une propagation d'énergie par ondes de Rossby : le transport n'est pas la seule explication.
- Ils relient déjà ce signal à la prévisibilité, mais avec un modèle **statistique** et pour le **sud-est de la Chine** (r environ 0,4 à 25 jours).

**Cui et al. (2021)**, 5 modèles S2S (ECMWF, ECCC, JMA, CMA, BoM), décembre-mars, 1999-2010.
- Skill de l'indice des deux premières EOF, prévision quotidienne : utile jusqu'à 10-19 jours, environ 20 pour ECMWF. Prévisibilité potentielle d'ECMWF : 25 jours.
- **Absent de l'article :** bilan de température, moyennes des semaines 3+4, printemps, lien d'une région amont avec l'Asie du Nord-Est.
- L'amplitude **initiale** joue peu sur le skill, l'amplitude à l'échéance **cible** joue beaucoup. À citer avec P13, qui trie sur l'anomalie sibérienne *prévue* : c'est encore un autre critère.
- Pas de lien significatif avec le vortex stratosphérique, contrairement à Xiang et al. (2019).

## Contrôle : Materia et al. contre notre faible skill de printemps
Script `/perm/tow/TEST_MATERIA/departs_mars.py`. Anciennes versions, 1996-2013, semaines 3+4, sans tendance, ACC de la moyenne sur la boîte.

| Départs | ecmf | lfpw | Moyenne des deux |
|---|---|---|---|
| 3 et 17 mars, 7 avril (proche de Materia) | 0,54 [0,27 0,73] | 0,63 [0,39 0,77] | 0,62 [0,38 0,78] |
| Début mars | 0,65 | 0,64 | 0,69 |
| Fin mars | 0,47 | 0,59 | 0,56 |
| Avril | 0,18 [-0,06 0,42] | 0,49 [0,07 0,76] | 0,35 [-0,01 0,62] |

- **Pas de contradiction :** nos données donnent aussi un skill élevé pour ces départs. Il vient surtout de mars ; la baisse vient en avril.
- **Nuances :** semaines 3+4 et non semaine 5 ; dans l'ancienne version, lfpw garde du skill en avril. Dans ces anciennes versions, le skill reste élevé jusqu'à fin mars : écrire « jusqu'en mars », pas « jusqu'à mi-mars », pour elles.

## Conséquences pour l'article
1. **Intro 1.2 et 1.5 :** citer le transport comme connu ; l'hypothèse vient aussi de la littérature, pas seulement des données.
2. **Message :** « un transport connu explique une partie du skill S2S d'hiver ; les systèmes le reproduisent ; il s'éteint au printemps, et avec lui l'information ».
3. **Phrase à éviter :** « nous montrons pour la première fois que le vent moyen transporte... ».
4. **Discussion D1 :** ajouter Takaya & Nakamura (2005) et la propagation d'énergie par ondes de Rossby (Yang & Li 2016).
5. **Titre et résumé :** mettre en avant le skill et le contraste saisonnier plutôt que le transport seul.

## Non trouvé
- Comparaison directe hiver / printemps du skill de t2m en semaines 3+4 sur l'Eurasie.
- Article sur l'affaiblissement printanier du flux de nord-ouest à 850 hPa : chercher encore.
