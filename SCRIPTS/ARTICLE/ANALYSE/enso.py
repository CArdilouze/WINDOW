"""Does ENSO explain the weeks 3+4 skill over East Asia? (2025 versions)

Index: NOAA three-month Nino 3.4 anomaly centred on the month before the start date. Prints its
correlation with observed and forecast temperature, and the skill before and after removing it
from both (regression fitted without the year it is applied to).

Usage: enso.py
"""
import sys

import numpy as np
import pandas as pd
import xarray as xr

sys.path.insert(0, '/home/tow/WINDOW/SCRIPTS/ARTICLE')
from article_tools import DATA, MODELS, SEASONS, anomalies, by_year, fmt_ci, in_season, load_era5_regions, mmdd, pooled_corr, window_mean

ENSO_FILE = '/home/tow/WINDOW/DATA/RAW/NOAA_INDICES/NOAA_ENSO_index_1950_2025.txt'
CENTRE = dict(zip('DJF JFM FMA MAM AMJ MJJ JJA JAS ASO SON OND NDJ'.split(), range(1, 13)))
rng = np.random.default_rng(0)
table = pd.read_csv(ENSO_FILE, sep=r'\s+')
enso = {(int(k[3:]), CENTRE[k[:3]]): v for k, v in zip(table.iloc[:, 0], table.ANOM)}      # (year, central month)
era5, era5_dates = load_era5_regions()


def without(y, x):
    out = np.empty_like(y)
    for k in range(len(y)):
        other = np.arange(len(y)) != k
        out[k] = y[k] - x[k] * (x[other] * y[other]).sum() / (x[other] ** 2).sum()
    return out


for model in MODELS:
    forecast = xr.open_dataset(f'{DATA}reg_{model}_v2025.nc').boite.sortby('init').transpose('init', 'day')
    starts = pd.DatetimeIndex(forecast.init.values)
    years = np.unique(starts.year)
    md = mmdd(starts[starts.year == years[1]])
    samples = rng.integers(0, len(years), (5000, len(years)))
    index = np.array([enso[(t - pd.DateOffset(months=1)).year, (t - pd.DateOffset(months=1)).month] for t in starts])

    def prepare(v, inits):
        x = anomalies(by_year(v, starts, years).astype('f8'), years)
        return (x / x.std(0))[:, inits]

    for season, limits in SEASONS.items():
        inits = in_season(md, limits)
        o = prepare(window_mean(era5.boite.values, era5_dates, starts, 19, 31), inits)
        p = prepare(forecast.sel(day=slice(20, 32)).mean('day').values, inits)
        x = prepare(index, inits)
        o2, p2 = without(o, x), without(p, x)
        show = lambda a, b: f'{pooled_corr(a, b):+.2f} {fmt_ci(pooled_corr(a, b, samples))}'
        gap = pooled_corr(o2, p2, samples) - pooled_corr(o, p, samples)
        print(f'{model} {season:9s} : ENSO-obs {show(x, o)} | ENSO-prevision {show(x, p)} | skill {show(o, p)} '
              f'| sans ENSO {show(o2, p2)} | ecart {pooled_corr(o2, p2) - pooled_corr(o, p):+.2f} {fmt_ci(gap)}')
