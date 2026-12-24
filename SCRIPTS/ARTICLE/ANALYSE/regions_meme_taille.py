"""Weeks 3+4 skill of Northeast Asia against all Eurasian regions of the same size.

Regions of 23 x 41 degrees, slid over 26-74N, 0-196E, with at least 60 % of land. Means include
sea points, as for the Northeast Asia box. Regions overlap widely: ranks are only indicative.
Ensemble means of the 2025 versions; anomalies in kelvin, trends removed.

Usage: regions_meme_taille.py <model>
"""
import sys

import numpy as np
import pandas as pd
import xarray as xr

sys.path.insert(0, '/home/tow/WINDOW/SCRIPTS/ARTICLE')
from article_tools import DATA, NE_ASIA, SEASONS, anomalies, by_year, corr_from_sums, corr_sums, fmt_ci, in_box, in_season, load_era5_3deg, load_land_mask, mmdd, window_mean

N_BOOT, HEIGHT, WIDTH = 2000, 23, 41
model = sys.argv[1]
rng = np.random.default_rng(0)

era5, era5_dates, lat, lon = load_era5_3deg('t2m')
keep_lat, keep_lon = (lat >= 23) & (lat <= 77), (lon >= 1) & (lon <= 196)
era5, lat, lon = era5[:, keep_lat][:, :, keep_lon], lat[keep_lat], lon[keep_lon]
land = load_land_mask().sortby('latitude').interp(latitude=lat, longitude=lon, method='nearest').values > .5

# --- Weights of each region (point, region); Northeast Asia comes first
area = np.cos(np.deg2rad(lat))[:, None]
corners = [(NE_ASIA[0], NE_ASIA[2])] + [(a, b) for a in range(26, 54, 3) for b in range(0, 156, 5)
                                        if (a, b) != (NE_ASIA[0], NE_ASIA[2])]
weights = []
for a, b in corners:
    w = area * in_box(lat, lon, (a, a + HEIGHT, b, b + WIDTH))
    if not weights or (w * land).sum() / w.sum() >= .6:
        weights.append((w / w.sum()).ravel())
weights = np.array(weights).T

# --- Regional means of forecasts and observations (year, init, region)
forecast = xr.open_dataset(f'{DATA}s2s_t2m_{model}_v2025.nc').t2m.sel(day=slice(20, 32)).mean('day').sortby('init')
starts = pd.DatetimeIndex(forecast.init.values)
forecast = forecast.interp(lat=lat, lon=lon).transpose('init', 'lat', 'lon').values
years = np.unique(starts.year)
md = mmdd(starts[starts.year == years[1]])
prepare = lambda x: anomalies(by_year(x.reshape(len(starts), -1).astype('f8') @ weights, starts, years), years)
p, o = prepare(forecast), prepare(window_mean(era5, era5_dates, starts, 19, 31))
assert np.isfinite(p).all() and np.isfinite(o).all()

samples = rng.integers(0, len(years), (N_BOOT, len(years)))
print(f'== {model} {years[0]}-{years[-1]} n={len(years)} : boite et {weights.shape[1] - 1} autres regions')


def report(label, skill, boot):
    others = skill[1:]
    print(f'  {label:9s} boite {skill[0]:+.2f} {fmt_ci(boot[:, 0])} | mediane des autres {np.median(others):+.2f} '
          f'(q10 {np.percentile(others, 10):+.2f} q90 {np.percentile(others, 90):+.2f}) | boite - mediane '
          f'{skill[0] - np.median(others):+.2f} {fmt_ci(boot[:, 0] - np.median(boot[:, 1:], 1))} | rang {100 * (others < skill[0]).mean():.0f} %')


results = {}
for season, limits in SEASONS.items():
    inits = in_season(md, limits)
    sums = corr_sums(p[:, inits], o[:, inits]).sum(1)                   # (year, region, 3)
    results[season] = corr_from_sums(sums.sum(0)), corr_from_sums(sums[samples].sum(1))
    report(season, *results[season])
(w, w_boot), (s, s_boot) = results['hiver'], results['printemps']
report('chute', w - s, w_boot - s_boot)
