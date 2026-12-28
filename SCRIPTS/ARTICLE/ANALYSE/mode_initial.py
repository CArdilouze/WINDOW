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
from article_tools import (DATA, EURASIA, MODELS, NE_ASIA, SEASONS, acc, ci95_text, detrend, era5_3deg, in_season,
                           load_era5_regions, mmdd, resample_years, split_years, start_dates, window_means)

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
DIMS = ('year', 'n')                                                # correlations pool years and start dates

rng = np.random.default_rng(0)
fields = {name: era5_3deg(name) for name in ('t2m', 'z500', 'z50')}
regions, _ = load_era5_regions()
ao = pd.read_csv(AO_FILE, sep=r'\s+', header=None, index_col=0, parse_dates=True).iloc[:, 0]
ao = xr.DataArray(ao.values, coords=dict(time=ao.index.values), dims='time')


def field_points(name, starts, d0, d1, box=None):
    """Window means weighted by sqrt(cos(lat)), with the grid points along one dimension `point`.

    With `box`, only the points of that box are kept.
    """
    f = fields[name]
    x = window_means(f, starts, d0, d1) * np.sqrt(np.cos(np.deg2rad(f.lat)))
    if box is not None:
        lat0, lat1, lon0, lon1 = box
        inside = (f.lat >= lat0) & (f.lat <= lat1) & (f.lon >= lon0) & (f.lon <= lon1)
        x = x.where(inside)
    x = x.stack(point=('lat', 'lon')).reset_index('point', drop=True)
    return x.dropna('point', how='all') if box is not None else x


def leading_mode(x, y, target):
    """Weights (dimension `point`) of the leading MCA mode of x and y; positive score for a warm target region.

    The pattern is the leading left singular vector of the cross-covariance matrix X'Y.
    It is computed in the space of the principal components of X and Y (same result,
    much smaller matrices).
    """
    as_matrix = lambda v: v.stack(sample=DIMS).transpose('sample', 'point').values
    ux, sx, vx = np.linalg.svd(as_matrix(x), full_matrices=False)
    uy, sy, _ = np.linalg.svd(as_matrix(y), full_matrices=False)
    weights = vx.T @ np.linalg.svd((ux * sx).T @ (uy * sy), full_matrices=False)[0][:, 0]
    weights = xr.DataArray(weights, dims='point')
    return weights * np.sign(float((xr.dot(x, weights, dims='point') * target).sum()))


def modes_without_each_year(x, y, target):
    """Weights of the leading mode learnt without each year in turn: (year, point).

    Anomalies are computed again on the remaining years.
    """
    def fold(k):
        part = lambda v: detrend(v.drop_sel(year=k))
        return leading_mode(part(x), part(y), part(target))

    with ThreadPoolExecutor(4) as pool:
        modes = list(pool.map(fold, YEARS))
    return xr.concat(modes, 'year').assign_coords(year=YEARS)


def without_mode(y, score):
    """Remove the regression on the score, with coefficients learnt on the other years."""
    yx, xx = (score * y).sum('n'), (score ** 2).sum('n')            # sums for each year
    coefficient = (yx.sum() - yx) / (xx.sum() - xx)                 # all years but the one it is applied to
    return y - coefficient * score


for period, name, d0, target in CASES:
    first, last, limits = PERIODS[period]
    days = pd.date_range(f'2001{first}', f'2001{last}', freq='7D').strftime('%m-%d')
    starts = start_dates([f'{y}-{d}' for y in YEARS for d in days])
    prepare = lambda v: detrend(split_years(v))                    # anomalies (year, n, ...)

    x = prepare(field_points(name, starts, d0, -1))
    y = prepare(field_points('t2m', starts, 19, 31, BOXES[target]))
    later = {region: prepare(window_means(regions[region], starts, 19, 31)) for region in BOXES}
    weights = leading_mode(x, y, later[target])
    weights_cv = modes_without_each_year(x, y, later[target])
    score = xr.dot(x, weights, dims='point')
    score_cv = xr.dot(x, weights_cv, dims='point')                  # each year uses the mode learnt without it
    ao_starts = starts.sel(init=starts.init.dt.year <= AO_YEARS[-1])
    ao_before = prepare(window_means(ao, ao_starts, -7, -1))
    eurasia_before = prepare(window_means(regions['Eurasie'], starts, -7, -1))
    sample = resample_years(len(YEARS), N_BOOT, np.random.default_rng(1))
    print(f'\n== {period}, mode 1 de {name} J{d0}..J-1, cible {target} : r avec AO J-7..J-1 '
          f'{float(acc(ao_before, score.sel(year=AO_YEARS), DIMS)):+.2f} | t2m Eurasie J-7..J-1 '
          f'{float(acc(eurasia_before, score, DIMS)):+.2f}')
    for region, observed in later.items():
        print(f'  score -> {region} J+19..J+31 : {float(acc(score, observed, DIMS)):+.2f} | validation croisee '
              f'{float(acc(score_cv, observed, DIMS)):+.2f} {ci95_text(acc(score_cv, observed, DIMS, sample))}')

    if (period, name, d0) == ('hiver', 't2m', -7):
        if target == 'Eurasie':                                     # maps of Fig. S5, in K per standard deviation
            reference, unit = weights, score / score.std()
            t2m = fields['t2m']
            maps = [((unit * prepare(window_means(t2m, starts, *w))).sum(DIMS) / unit.size).transpose('lat', 'lon').values
                    for w in ((-7, -1), (19, 31))]
            np.savez(DATA + 'mode_initial_cartes.npz', lat=t2m.lat.values, lon=t2m.lon.values,
                     initial=maps[0], later=maps[1])
        else:
            pattern = float(xr.dot(reference, weights) / np.sqrt(xr.dot(reference, reference) * xr.dot(weights, weights)))
            print(f'  ressemblance avec le mode de cible Eurasie : structures {pattern:+.2f}, '
                  f'scores {float(acc(unit, score, DIMS)):+.2f}')

    for model in MODELS:
        forecast = xr.open_dataset(f'{DATA}reg_{model}_v2025.nc').load()
        inits = pd.DatetimeIndex(forecast.init.values)
        years = np.unique(inits.year)
        season = in_season(mmdd(inits[inits.year == years[0]]), limits)
        model_sample = resample_years(len(years), N_BOOT, rng)
        standardise = lambda v: v / v.std('year')
        by_season = lambda v: detrend(split_years(v).isel(n=season))

        # Score of the initial field at the re-forecast start dates, with the mode learnt without that year
        z = standardise(xr.dot(by_season(field_points(name, forecast.init, d0, -1)), weights_cv.sel(year=years),
                               dims='point'))
        for region, d1, d2 in TARGETS:
            o = standardise(by_season(window_means(regions[region], forecast.init, d1, d2)))
            p = standardise(by_season(forecast[region].sel(day=slice(d1 + 1, d2 + 1)).mean('day')))
            o1, p1 = without_mode(o, z), without_mode(p, z)
            skill, skill1 = float(acc(o, p, DIMS)), float(acc(o1, p1, DIMS))
            change = acc(o1, p1, DIMS, model_sample) - acc(o, p, DIMS, model_sample)
            print(f'  {model} {region}: r obs {float(acc(z, o, DIMS)):+.2f} previ {float(acc(z, p, DIMS)):+.2f} '
                  f'skill {skill:+.2f} -> {skill1:+.2f} effet {skill1 - skill:+.2f} {ci95_text(change)}')
