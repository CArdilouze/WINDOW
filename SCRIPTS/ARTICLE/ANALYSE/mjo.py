"""Does the MJO explain the weeks 3+4 skill? (2025 versions)

Index: OMI (NOAA PSL, from 1991), PC1 and PC2 averaged over the seven days before the start date.
Using both components accounts for a (linear) dependence on the phase. Prints the share of variance
explained in cross-validation, and the skill before and after removing the two components from
observations and forecasts (regression fitted without the year it is applied to).

Usage: mjo.py
"""
import sys

import numpy as np
import pandas as pd
import xarray as xr

sys.path.insert(0, '/home/tow/WINDOW/SCRIPTS/ARTICLE')
from article_tools import DATA, MODELS, SEASONS, anomalies, by_year, fmt_ci, in_season, load_era5_regions, mmdd, pooled_corr, window_mean

OMI_FILE = '/home/tow/WINDOW/DATA/RAW/NOAA_INDICES/OMI_1991_2026.txt'
rng = np.random.default_rng(0)
omi = pd.read_csv(OMI_FILE, sep=r'\s+', header=None, names=['year', 'month', 'day', 'pc1', 'pc2', 'amplitude'])
omi.index = pd.DatetimeIndex(pd.to_datetime(omi[['year', 'month', 'day']]))
assert (np.diff(omi.index) == np.timedelta64(1, 'D')).all()
era5, era5_dates = load_era5_regions()


def without(y, X):
    """y (year, init) minus its regression on the predictors X (year, init, predictor)."""
    out = np.empty_like(y)
    for k in range(len(y)):
        other = np.arange(len(y)) != k
        out[k] = y[k] - X[k] @ np.linalg.lstsq(X[other].reshape(-1, X.shape[-1]), y[other].ravel(), rcond=None)[0]
    return out


for region, d0, d1 in (('boite', 19, 32), ('Eurasie', 19, 32), ('SibOcc', 12, 18)):
    print(f'== {region} J{d0}-{d1}')
    for model in MODELS:
        forecast = xr.open_dataset(f'{DATA}reg_{model}_v2025.nc')[region].sortby('init').transpose('init', 'day')
        starts = pd.DatetimeIndex(forecast.init.values)
        years = np.unique(starts.year)
        md = mmdd(starts[starts.year == years[1]])
        samples = rng.integers(0, len(years), (5000, len(years)))

        def prepare(v, inits):
            x = anomalies(by_year(v, starts, years).astype('f8'), years)
            return (x / x.std(0))[:, inits]

        # Mean of the seven days before each start (the first starts of 1991 have no such week and are not used)
        week = omi[['pc1', 'pc2']].rolling(7).mean().reindex(starts - pd.Timedelta(days=1)).bfill()
        for season, limits in SEASONS.items():
            inits = in_season(md, limits)
            o = prepare(window_mean(era5[region].values, era5_dates, starts, d0 - 1, d1 - 1), inits)
            p = prepare(forecast.sel(day=slice(d0, d1)).mean('day').values, inits)
            X = np.stack([prepare(week[c].values, inits) for c in ('pc1', 'pc2')], -1)
            o2, p2 = without(o, X), without(p, X)
            show = lambda a, b: f'{pooled_corr(a, b):+.2f} {fmt_ci(pooled_corr(a, b, samples))}'
            gap = pooled_corr(o2, p2, samples) - pooled_corr(o, p, samples)
            print(f'{model} {season:9s} : R2 (validation croisee) obs {1 - (o2 ** 2).sum() / (o ** 2).sum():+.3f} '
                  f'prevision {1 - (p2 ** 2).sum() / (p ** 2).sum():+.3f} | skill {show(o, p)} | sans MJO {show(o2, p2)} '
                  f'| ecart {pooled_corr(o2, p2) - pooled_corr(o, p):+.2f} {fmt_ci(gap)}')
