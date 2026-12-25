"""Share of the weeks 3+4 skill linked to the initial state of the atmosphere (Fig. S5).

Maximum covariance analysis (ERA5, 1980-2024, weekly start dates) between an initial field
(20-90N, before the start date) and 2 m temperature over extratropical Asia at weeks 3+4. The
leading mode is removed by regression (each year left out in turn) from the observations and
from the ensemble-mean forecasts, and the skill is computed again.

Usage: mode_initial.py    (after champs_3deg.py t2m, z500 and z50)
"""
import sys

import numpy as np
import pandas as pd
import xarray as xr

sys.path.insert(0, '/home/tow/WINDOW/SCRIPTS/ARTICLE')
from article_tools import DATA, EURASIA, MODELS, SEASONS, anomalies, by_year, fmt_ci, in_box, in_season, load_era5_3deg, load_era5_regions, mmdd, pooled_corr, window_mean

N_BOOT = 5000
YEARS = np.arange(1980, 2025)
AO_FILE = '/home/tow/WINDOW/DATA/RAW/NOAA_INDICES/NOAA_AO_index_1950_2023.txt'
AO_YEARS = YEARS[YEARS <= 2022]                                     # the file stops in March 2023
# Weekly ERA5 start dates, and limits (MMDD) of the forecast start dates
PERIODS = {'hiver': ('0114', '0311', SEASONS['hiver']), 'transition': ('0315', '0415', ('0315', '0415'))}
# Period, initial field, first day of the averaging window (which ends on the day before the start)
CASES = (('hiver', 't2m', -7), ('hiver', 't2m', -30), ('hiver', 'z500', -7), ('hiver', 'z50', -30),
         ('transition', 'z50', -30))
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


def leading_mode(name, d0, starts, prepare):
    """Weights of the leading mode for the initial field, and its score; positive for a warm Eurasia."""
    x = prepare(field_mean(name, starts, d0, -1))
    y = prepare(field_mean('t2m', starts, 19, 31, EURASIA))
    ux, sx, vx = np.linalg.svd(x, full_matrices=False)
    uy, sy, _ = np.linalg.svd(y, full_matrices=False)
    weights = vx.T @ np.linalg.svd((ux * sx).T @ (uy * sy), full_matrices=False)[0][:, 0]
    target = prepare(region_mean_at('Eurasie', starts, 19, 31)).ravel()
    weights *= np.sign((x @ weights) @ target)
    return weights, x @ weights


def without_mode(y, score):
    """Remove the regression on the score, with coefficients learnt on the other years."""
    out = np.empty_like(y)
    for k in range(len(y)):
        other = np.arange(len(y)) != k
        out[k] = y[k] - score[k] * (score[other] * y[other]).sum() / (score[other] ** 2).sum()
    return out


for period, name, d0 in CASES:
    first, last, limits = PERIODS[period]
    days = pd.date_range(f'2001{first}', f'2001{last}', freq='7D').strftime('%m-%d')
    starts = pd.DatetimeIndex([f'{y}-{d}' for y in YEARS for d in days])

    def prepare(v, years=YEARS):
        """Anomalies of (init, ...) values for the weekly dates, back to (init, ...)."""
        v = v.reshape((len(years), len(days)) + v.shape[1:])
        return anomalies(v, years).reshape((-1,) + v.shape[2:])

    weights, score = leading_mode(name, d0, starts, prepare)
    r = lambda x: np.corrcoef(x, score)[0, 1]
    with_ao = starts.year <= AO_YEARS[-1]
    ao_before = prepare(window_mean(ao.values, ao.index, starts[with_ao], -7, -1), AO_YEARS)
    print(f'\n== {period}, mode 1 de {name} J{d0}..J-1 : r avec AO J-7..J-1 '
          f'{np.corrcoef(ao_before, score[with_ao])[0, 1]:+.2f} | t2m Eurasie J-7..J-1 '
          f'{r(prepare(region_mean_at("Eurasie", starts, -7, -1))):+.2f} | Eurasie J+19..J+31 '
          f'{r(prepare(region_mean_at("Eurasie", starts, 19, 31))):+.2f} | boite J+19..J+31 '
          f'{r(prepare(region_mean_at("boite", starts, 19, 31))):+.2f}')

    for model in MODELS:
        forecast = xr.open_dataset(f'{DATA}reg_{model}_v2025.nc').load()
        inits = pd.DatetimeIndex(forecast.init.values)
        years = np.unique(inits.year)
        season = in_season(mmdd(inits[inits.year == years[0]]), limits)
        sample = rng.integers(0, len(years), (N_BOOT, len(years)))

        def standardised(v):
            x = anomalies(by_year(v, inits, years)[:, season], years)
            return x / x.std(0)

        z = standardised(field_mean(name, inits, d0, -1) @ weights)
        for region, d1, d2 in TARGETS:
            o = standardised(region_mean_at(region, inits, d1, d2))
            p = standardised(forecast[region].sel(day=slice(d1 + 1, d2 + 1)).mean('day').values)
            o1, p1 = without_mode(o, z), without_mode(p, z)
            change = pooled_corr(o1, p1, sample) - pooled_corr(o, p, sample)
            print(f'  {model} {region}: r obs {pooled_corr(z, o):+.2f} previ {pooled_corr(z, p):+.2f} '
                  f'skill {pooled_corr(o, p):+.2f} -> {pooled_corr(o1, p1):+.2f} d{fmt_ci(change)}')
