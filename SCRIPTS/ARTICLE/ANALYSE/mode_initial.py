"""Share of the weeks 3+4 skill linked to the initial state of the atmosphere (Fig. S5).

Maximum covariance analysis (ERA5, 1980-2024, weekly start dates) between an initial field
(20-90N, before the start date) and 2 m temperature at weeks 3+4, over extratropical Asia or,
as a check, over East Asia. The leading mode is removed by regression from the observations and
from the ensemble-mean forecasts, and the skill is computed again. Cross-validation: for each
year, both the pattern of the mode and the regression coefficients come from the other years.

Usage: mode_initial.py    (after champs_3deg.py t2m, z500 and z50)
Output: text, and the maps of Fig. S5 in DATA/ARTICLE/mode_initial_cartes.npz
"""
import sys
from concurrent.futures import ThreadPoolExecutor

import numpy as np
import pandas as pd
import xarray as xr

sys.path.insert(0, '/home/tow/WINDOW/SCRIPTS/ARTICLE')
from article_tools import DATA, EURASIA, MODELS, NE_ASIA, SEASONS, anomalies, by_year, fmt_ci, in_box, in_season, load_era5_3deg, load_era5_regions, mmdd, pooled_corr, window_mean

N_BOOT = 5000
YEARS = np.arange(1980, 2025)
AO_FILE = '/home/tow/WINDOW/DATA/RAW/NOAA_INDICES/NOAA_AO_index_1950_2023.txt'
AO_YEARS = YEARS[YEARS <= 2022]                                     # the file stops in March 2023
# Weekly ERA5 start dates, and limits (MMDD) of the forecast start dates
PERIODS = {'hiver': ('0114', '0311', SEASONS['hiver']), 'transition': ('0315', '0415', ('0315', '0415'))}
# Period, initial field, first day of the averaging window (which ends on the day before the start), target region
CASES = (('hiver', 't2m', -7, 'Eurasie'), ('hiver', 't2m', -7, 'boite'), ('hiver', 't2m', -30, 'Eurasie'),
         ('hiver', 'z500', -7, 'Eurasie'), ('hiver', 'z50', -30, 'Eurasie'), ('transition', 'z50', -30, 'Eurasie'))
BOXES = {'Eurasie': EURASIA, 'boite': NE_ASIA}
# Regions and windows (days after the start date) whose skill is tested
TARGETS = (('Eurasie', 19, 31), ('boite', 19, 31), ('SibOcc', 12, 18))

rng = np.random.default_rng(0)
fields = {name: load_era5_3deg(name) for name in ('t2m', 'z500', 'z50')}
regions, region_dates = load_era5_regions()
ao = pd.read_csv(AO_FILE, sep=r'\s+', header=None, index_col=0, parse_dates=True).iloc[:, 0]


def field_mean(name, starts, d0, d1, box=None):
    """Window means weighted by sqrt(cos(lat)), as a (init, point) array."""
    values, dates, lat, lon = fields[name]
    x = window_mean(values, dates, starts, d0, d1) * np.sqrt(np.cos(np.deg2rad(lat)))[:, None]
    return x.reshape(len(x), -1) if box is None else x[:, in_box(lat, lon, box)]


def region_mean_at(name, starts, d0, d1):
    return window_mean(regions[name].values, region_dates, starts, d0, d1)


def leading_mode(x, y, target):
    """Weights of the leading mode for the initial field x; positive for a warm target region."""
    ux, sx, vx = np.linalg.svd(x, full_matrices=False)
    uy, sy, _ = np.linalg.svd(y, full_matrices=False)
    weights = vx.T @ np.linalg.svd((ux * sx).T @ (uy * sy), full_matrices=False)[0][:, 0]
    return weights * np.sign((x @ weights) @ target)


def modes_without_each_year(x, y, target):
    """Weights of the leading mode learnt without each year in turn (year, point); inputs are (year, date, ...)."""
    def fold(k):
        other = np.arange(len(YEARS)) != k
        part = lambda v: anomalies(v[other], YEARS[other]).reshape((-1,) + v.shape[2:])
        return leading_mode(part(x), part(y), part(target))

    with ThreadPoolExecutor(4) as pool:
        return np.stack(list(pool.map(fold, range(len(YEARS)))))


def without_mode(y, score):
    """Remove the regression on the score, with coefficients learnt on the other years."""
    out = np.empty_like(y)
    for k in range(len(y)):
        other = np.arange(len(y)) != k
        out[k] = y[k] - score[k] * (score[other] * y[other]).sum() / (score[other] ** 2).sum()
    return out


for period, name, d0, target in CASES:
    first, last, limits = PERIODS[period]
    days = pd.date_range(f'2001{first}', f'2001{last}', freq='7D').strftime('%m-%d')
    starts = pd.DatetimeIndex([f'{y}-{d}' for y in YEARS for d in days])

    def prepare(v, years=YEARS):
        """Anomalies (year, date, ...) of (init, ...) values for the weekly dates."""
        return anomalies(v.reshape((len(years), len(days)) + v.shape[1:]), years)

    flat = lambda v: v.reshape((-1,) + v.shape[2:])
    x = prepare(field_mean(name, starts, d0, -1))
    y = prepare(field_mean('t2m', starts, 19, 31, BOXES[target]))
    later = {region: prepare(region_mean_at(region, starts, 19, 31)) for region in BOXES}
    weights = leading_mode(flat(x), flat(y), later[target].ravel())
    weights_cv = modes_without_each_year(x, y, later[target])
    score, score_cv = x @ weights, np.einsum('kij,kj->ki', x, weights_cv)
    with_ao = YEARS <= AO_YEARS[-1]
    ao_before = prepare(window_mean(ao.values, ao.index, starts[starts.year <= AO_YEARS[-1]], -7, -1), AO_YEARS)
    samples = np.random.default_rng(1).integers(0, len(YEARS), (N_BOOT, len(YEARS)))
    print(f'\n== {period}, mode 1 de {name} J{d0}..J-1, cible {target} : r avec AO J-7..J-1 '
          f'{pooled_corr(ao_before, score[with_ao]):+.2f} | t2m Eurasie J-7..J-1 '
          f'{pooled_corr(prepare(region_mean_at("Eurasie", starts, -7, -1)), score):+.2f}')
    for region, observed in later.items():
        print(f'  score -> {region} J+19..J+31 : {pooled_corr(score, observed):+.2f} | validation croisee '
              f'{pooled_corr(score_cv, observed):+.2f} {fmt_ci(pooled_corr(score_cv, observed, samples))}')

    if (period, name, d0) == ('hiver', 't2m', -7):
        if target == 'Eurasie':                                     # maps of Fig. S5, in K per standard deviation
            reference, unit = weights, score / score.std()
            values, dates, lat, lon = fields['t2m']
            maps = [np.tensordot(unit, prepare(window_mean(values, dates, starts, *w)), 2) / unit.size
                    for w in ((-7, -1), (19, 31))]
            np.savez(DATA + 'mode_initial_cartes.npz', lat=lat, lon=lon, initial=maps[0], later=maps[1])
        else:
            pattern = reference @ weights / np.sqrt((reference @ reference) * (weights @ weights))
            print(f'  ressemblance avec le mode de cible Eurasie : structures {pattern:+.2f}, '
                  f'scores {pooled_corr(unit, score):+.2f}')

    for model in MODELS:
        forecast = xr.open_dataset(f'{DATA}reg_{model}_v2025.nc').load()
        inits = pd.DatetimeIndex(forecast.init.values)
        years = np.unique(inits.year)
        season = in_season(mmdd(inits[inits.year == years[0]]), limits)
        sample = rng.integers(0, len(years), (N_BOOT, len(years)))
        standardise = lambda v: v / v.std(0)
        by_season = lambda v: anomalies(by_year(v, inits, years)[:, season], years)

        z = standardise(np.einsum('kij,kj->ki', by_season(field_mean(name, inits, d0, -1)), weights_cv[years - YEARS[0]]))
        for region, d1, d2 in TARGETS:
            o = standardise(by_season(region_mean_at(region, inits, d1, d2)))
            p = standardise(by_season(forecast[region].sel(day=slice(d1 + 1, d2 + 1)).mean('day').values))
            o1, p1 = without_mode(o, z), without_mode(p, z)
            change = pooled_corr(o1, p1, sample) - pooled_corr(o, p, sample)
            print(f'  {model} {region}: r obs {pooled_corr(z, o):+.2f} previ {pooled_corr(z, p):+.2f} '
                  f'skill {pooled_corr(o, p):+.2f} -> {pooled_corr(o1, p1):+.2f} '
                  f'effet {pooled_corr(o1, p1) - pooled_corr(o, p):+.2f} {fmt_ci(change)}')
