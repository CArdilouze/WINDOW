"""Does the stratosphere explain the weeks 3+4 skill over East Asia and extratropical Asia? (2025 versions)

Index: ERA5 geopotential at 50 hPa averaged over the polar cap (65-90N) and over the 30 days before
the start date (low = strong vortex). Prints its correlation with observed and forecast temperature, and
the skill before and after removing it from both (regression fitted without the year it is applied to).
The transition period (starts from 15 March to 15 April) is added to the two seasons of the article.

Usage: stratosphere.py
"""
import sys

import numpy as np
import pandas as pd
import xarray as xr

sys.path.insert(0, '/home/tow/WINDOW/SCRIPTS/ARTICLE')
from article_tools import DATA, ERA5_DAILY, MODELS, SEASONS, anomalies, by_year, fmt_ci, in_season, load_era5_regions, mmdd, pooled_corr, window_mean

PERIODS = {**SEASONS, 'transition': ('0315', '0415')}
rng = np.random.default_rng(0)
era5, era5_dates = load_era5_regions()

caps = []
for year in range(1990, 2025):
    with xr.open_dataset(f'{ERA5_DAILY}z50/z50_era5_daily_{year}.nc') as ds:
        z = ds.z.sel(latitude=slice(90, 65)).load()
        caps.append(z.weighted(np.cos(np.deg2rad(z.latitude))).mean(('latitude', 'longitude')).to_series())
cap = pd.concat(caps)
cap.index = pd.DatetimeIndex(cap.index).normalize()
assert cap.notna().all() and (np.diff(cap.index) == np.timedelta64(1, 'D')).all()


def without(y, x):
    out = np.empty_like(y)
    for k in range(len(y)):
        other = np.arange(len(y)) != k
        out[k] = y[k] - x[k] * (x[other] * y[other]).sum() / (x[other] ** 2).sum()
    return out


for region in ('boite', 'Eurasie'):
    print(f'== {region}')
    for model in MODELS:
        forecast = xr.open_dataset(f'{DATA}reg_{model}_v2025.nc')[region].sortby('init').transpose('init', 'day')
        starts = pd.DatetimeIndex(forecast.init.values)
        years = np.unique(starts.year)
        md = mmdd(starts[starts.year == years[1]])
        samples = rng.integers(0, len(years), (5000, len(years)))

        def prepare(v, inits):
            x = anomalies(by_year(v, starts, years).astype('f8'), years)
            return (x / x.std(0))[:, inits]

        for period, limits in PERIODS.items():
            inits = in_season(md, limits)
            o = prepare(window_mean(era5[region].values, era5_dates, starts, 18, 31), inits)
            p = prepare(forecast.sel(day=slice(19, 32)).mean('day').values, inits)
            x = prepare(window_mean(cap.values, cap.index, starts, -30, -1), inits)
            o2, p2 = without(o, x), without(p, x)
            show = lambda a, b: f'{pooled_corr(a, b):+.2f} {fmt_ci(pooled_corr(a, b, samples))}'
            gap = pooled_corr(o2, p2, samples) - pooled_corr(o, p, samples)
            print(f'{model} {period:10s} ({inits.sum()} inits) : z50-obs {show(x, o)} | z50-prevision {show(x, p)} | skill {show(o, p)} '
                  f'| sans z50 {show(o2, p2)} | ecart {pooled_corr(o2, p2) - pooled_corr(o, p):+.2f} {fmt_ci(gap)}')
