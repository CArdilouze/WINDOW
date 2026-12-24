# Article outline (draft, 23/12/2026)

Target: *Weather and Climate Dynamics* (fallback: QJRMS). One line per paragraph: message, then evidence. **[REF]** marks a citation to find, **[TODO]** something not done yet.

**Working title:** *Winter transport of Siberian temperature anomalies as a source of subseasonal predictability in Northeast Asia*

**Regions:** northern Eurasia (35-70°N, 40-146°E; changed 24/12, was 40-70°N, 40-150°E), western Siberia (50-65°N, 60-100°E, including northern Kazakhstan), Northeast Asia (35-58°N, 105-146°E).

## Key points
1. In three recent S2S systems, winter 2 m temperature is predictable at weeks 3+4 over northern Eurasia, including Northeast Asia.
2. In winter, the mean low-level wind carries western Siberian temperature anomalies to Northeast Asia; all three systems reproduce this.
3. In spring this transport nearly vanishes, and forecast Siberian anomalies no longer inform about Northeast Asia.

## Abstract (about 200 words, written last)
Gap (skill reported but unexplained) → data → winter skill → transport → spring contrast → implication: the source is physical and seasonal, and it can be recognised in the forecast itself.

## 1. Introduction
- **1.1 S2S predictability and windows of opportunity.** Reuse the first two paragraphs of the draft, shortened.
- **1.2 Known sources over Eurasia:** stratosphere, AO, snow, soil, persistence. The eastward/south-eastward transport of winter anomalies is already documented in reanalyses (Yang & Li 2016; Guan & Wang 2023); Yang & Li use it in a statistical forecast for southeast China, and Cui et al. (2021) assess S2S skill for the intraseasonal mode in winter, but neither makes a budget in the re-forecasts, looks at weeks 3+4 means, or compares with spring (both read). See `NOTES/bibliographie_2026-12-24.md`.
- **1.3 The gap.** Materia et al. (2020, their Fig. 4) reported skill at week 5 over Northeast Asia for starts on 1 March, 15 March and 1 April, and left its source to further studies. Here it belongs to a winter plateau, from January to mid-March, not to an early-March window.
- **1.4 Questions.** (i) How skilful are recent systems, where and when? (ii) What makes Northeast Asia predictable in winter? (iii) Why not in spring? Spring is the reference state, not an anomaly to explain.
- **1.5 Prepare the transport idea.** In winter the lower-tropospheric flow is westerly to north-westerly from western Siberia to Northeast Asia, and Siberia has large, lasting temperature anomalies: upstream anomalies are a plausible source to test, among others (local persistence, AO, ENSO, snow, stratosphere). Announce it as a hypothesis, not as the answer, and credit earlier work for the mechanism (Zhang et al. 1997; Yang & Li 2016).
- *Dropped from the draft: Liang-Kleeman causality.*

## 2. Data and methods
- **2.1 Re-forecasts.** ECMWF 2005-2024, CNRM 1999-2024, HMCR 1991-2020; 2025 versions; 11 members with control; 4 starts per month, January to May; 32 days. **Table 1.** BoM: former version only, so supplement only.
- **2.2 ERA5.** Daily t2m; u, v, w, T at 850 hPa, and T at 700 and 925 hPa, 1979-2024.
- **2.3 Skill.** Anomalies per start date, linear trend removed, starts pooled: winter 10 January-10 March, spring 1 April-20 May. Correlation of days 19-31 means. 95 % intervals: bootstrap over years. Regional means include sea points.
- **2.4 Potential predictability.** Mean of 10 members against the withheld member.
- **2.5 Temperature budget at 850 hPa.** Mean-wind, anomalous-wind and non-linear advection, vertical term, residual; points above 1300 m excluded. Regression on the 7-day western Siberian index. Same method on each member, without the vertical term; ERA5 daily means against 00 UTC in the re-forecasts.
- **2.6 Main tests against exploratory ones.** Main: winter and spring skill, transport term, forecast Siberia against observed Northeast Asia. All others are exploratory; no correction for multiple testing.

## 3. Results
### 3.1 Skill in winter, and its drop in spring (Figs 1, 2)
- **P1. Winter skill is widespread and found in all three systems.** Northern Eurasia .58 / .51 / .42, Northeast Asia .59 / .46 / .35 (ECMWF / CNRM / HMCR), all significant. Northeast Asia is among the most skilful areas, not significantly above other regions.
- **P2. It is a plateau, not a March window.** Fig. 2; the early-March peak of the former HMCR version is not confirmed by the 2025 version.
- **P3. Spring over Northeast Asia:** .03 / .18 / .22. The drop is significant for ECMWF and CNRM, not for HMCR. With trends kept, the HMCR drop disappears (.38 / .38).
- **P4. This low spring skill is ordinary for Eurasia:** close to the median of same-size regions (.17 / .15 / .16). The drop is larger than their median for ECMWF only (+.21 [.02 .37]).

### 3.2 Where does the winter signal come from? (Figs 3 and 4, ERA5)
*Logic to make explicit: an open search, a clue, a hypothesis, then a test (3.3). The idea of advection must come out of the data.*
- **P5a. Open search.** Usual candidates explain little of the Northeast Asian signal: ENSO and initial snow hardly anything, initial AO a modest part. So we ask where t2m at days 12-18 is linked to Northeast Asia at days 19-31, over the whole of Eurasia, without choosing a region first.
- **P5b. The clue is upstream (Fig. 3).** In winter the strongest correlations lie north-west of Northeast Asia, extending over western Siberia. Western Siberia informs at least as well as Northeast Asia itself: r = .53 [.43 .62] against .45 [.34 .54] (ERA5, 1980-2024; difference not significant, so do not write "better"). Above all it adds to it: partial r = .44 [.34 .52]. It beats 99 % of 114 control regions of the same size, and still holds with a 5-day gap (partial r = .30). The box was drawn from these maps: say so, and note that the forecast test of 3.4 uses the model output, not the same relation.
- **P5c. The link has a direction:** west to east only. Given western Siberia's own anomaly, Northeast Asia tells nothing about western Siberia later (.05 [-.05 .14]).
- **P5d. In spring this precursor is almost gone:** r = .11 [-.01 .23].
- **P6. The anomaly is seen travelling (Fig. 4):** at 40-60°N it peaks at lag 0 in 75-90°E, around day 2 in 105-120°E and around day 5 in 120-135°E, but these delays also depend on growth and decay and do not give a speed (corrected 24/12: the centre moves at about 2 m/s eastward and 0.8 m/s southward, slower than the mean westerly wind of about 4 m/s; `vitesse_anomalie.py`). Northeast Asia: +0.87 K (days -3 to 3), +1.43 K (4 to 10), +0.57 K (11 to 20) per s.d. In spring it decays in place; almost nothing lasting gets past 120°E.
- **Transition to 3.3.** An upstream, one-way, travelling signal suggests transport by the mean flow, but three other mechanisms could give the same picture: anomalous winds (circulation anomaly, wave train), vertical motion, or local heating. The temperature budget separates them.

### 3.3 Testing the hypothesis: the mean wind does the transport (Fig. 5)
- **P7. ERA5:** mean-wind advection +0.41 K/day [.36 .46] in winter, +0.04 in spring. Stable over three sub-periods (.35 / .32 / .33, days -3 to 10). The alternatives fail: anomalous wind opposes the warming (-0.16), vertical motion is nil (0.00) and the residual, which includes local heating, is small (-0.07).
- **P8. Why the seasons differ:** wind and anomaly both change. Winter anomaly with spring wind: .12; spring anomaly with winter wind: .05; winter with winter: .33; spring with spring: .03. The north-westerly monsoon flow fades (v from -3.6 to -0.4 m/s, 1 February to 1 May).
- **P9. The re-forecasts reproduce it:** .32 / .34 / .32 in winter, .06 / .08 / .10 in spring. Only HMCR in winter is significantly too weak against ERA5 at the same dates (.32 against .45). Same conclusions on 2005-2020: winter .30 / .33 / .29 (ERA5 .36 / .36 / .40), spring .06 / .10 / .07 (ERA5 .07 / .07 / .08).

### 3.4 From transport to skill (Fig. 6)
- **P10. Forecast Siberia (days 12-18) against observed Northeast Asia (days 19-31):** .35 / .40 / .40 in winter, .05 / .08 / .00 in spring; difference significant in all three, also on 2005-2020. Using the *observed* target shows real predictability, not only model behaviour.
- **P11. The source alone does not explain spring:** Siberia is still predicted in spring (.60 / .34 / .32); it is the link that is missing.
- **P12. Only part of the winter skill:** without the Siberian part, .46 / .24 / .11 remains (not significant for HMCR). Siberia adds nothing once the week 2-3 anomaly of Northeast Asia itself is known: it explains the skill, it does not improve the forecast.
- **P13. Recognisable in advance:** winter skill is higher when the forecast Siberian anomaly is strong (.68 against .44; .57 against .25; .46 against .18). Partly by construction; to be worded with care.

### 3.5 Potential against actual skill (Fig. 2)
- **P14. In spring, potential predictability exceeds actual skill over Northeast Asia in all three systems** (gaps of .31 / .31 / .22, significant), which suggests overconfidence. In winter the gap also exists for CNRM and HMCR (.15 / .21), so it is specific to spring only for ECMWF.
- **P15. Consistent with a link kept by the systems:** forecast Siberia against *forecast* Northeast Asia stays at .30 / .38 / .49 in spring, close to zero with the observed target.

## 4. Discussion
- **D1. Physical reading:** transport takes about 10 days; at weeks 3+4 what remains is mostly the persistence of what has arrived. Link with the East Asian winter monsoon **[REF]**.
- **D2. Where the rest of the winter skill comes from:** persistence of the large-scale anomaly; initial AO+ / warm Eurasia mode (cross-validated correlation about .3) (supplement).
- **D3. Spring:** ruled out as explanations: AO, ENSO, initial and forecast snow, missing downstream trough. Not tested: soil moisture, surface fluxes. Two readings of the gap remain: overconfidence, or predictability missed by the systems.
- **D4. Other continents:** Northern Eurasia does not stand out from Europe in winter; North America keeps its skill in spring. "Low skill in spring" is not a general rule.
- **D5. Limits:** 20 to 30 years; different periods (2005-2020 as control); only January to May starts, so no claim of a yearly maximum; budget closed only in part (r = .83, slope .63 in winter); regression is a diagnosis, not proof of cause.

## 5. Conclusions
Answer the three questions of 1.4 in order. Implication: check in the forecast itself whether a strong Siberian anomaly is present and whether the mean flow can carry it.

## Figures and tables
Main: Figs 1-6 (`PLOTS/ARTICLE/figures_article.pdf`), Table 1 (re-forecasts).
Supplement: Figs S1-S7 (`PLOTS/ARTICLE/figures_supplement.pdf`).

| Supplement | Status |
|---|---|
| S1. Skill on the common period 2005-2020 | Drawn (Figs 1, 5 and 6) |
| S2. Skill with trends kept | Drawn |
| S3. Former versions, with BoM | Drawn |
| S4. Skill over Europe and North America | Drawn |
| S5. Initial mode (AO+ / warm Eurasia) and persistence | Drawn |
| S6. Potential predictability: method and values | Drawn |
| S7. Spring: snow and circulation tests | Drawn; HMCR snow not reliable |

## Still to do before writing
1. **Done (24/12)** Literature: `NOTES/bibliographie_2026-12-24.md`. Still open: a reference for the spring weakening of the north-westerly flow, and the full text of Guan & Wang (2023), Huang et al. (2026), Liu & Yang (2024).
2. **Done (24/12)** Scripts behind S5 and S7 are in `SCRIPTS/ARTICLE/` (same results as before).

## Do not write
"First evidence of transport by the mean wind" (already known in reanalyses); "Early-March window"; "Eurasia is the most predictable continent"; "all the skill comes from Siberia"; "the link disappears in spring" (it weakens strongly); "cause" or "driver" for the statistical links; "skill is highest in winter" (year not covered).
