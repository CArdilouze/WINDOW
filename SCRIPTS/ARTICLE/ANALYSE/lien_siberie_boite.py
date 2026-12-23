"""Link between western Siberia (days 12-18 after start) and Northeast Asia (days 19-31).

2 m temperature, ensemble means of the 2025 versions, ERA5 as observations. Winter, spring
and their difference (paired bootstrap over years).

Usage: lien_siberie_boite.py <model> [YYYY-YYYY]
"""
import glob
import sys

import numpy as np
import pandas as pd
import xarray as xr

sys.path.insert(0, '/home/tow/WINDOW/SCRIPTS/ARTICLE')
from article_tools import MEMBERS, NE_ASIA, SEASONS, W_SIBERIA, anomalies, fmt_ci, load_era5_regions, mmdd, pooled_corr, region_mean

model = sys.argv[1]
first, last = map(int, sys.argv[2].split('-')) if len(sys.argv) > 2 else (0, 9999)
rng = np.random.default_rng(0)

# --- Forecast ensemble means (init, day)
parts = []
for path in sorted(glob.glob(f'{MEMBERS}t2m_{model}_v2025_*.nc')):
    with xr.open_dataset(path) as ds:
        parts.append(xr.Dataset({name: region_mean(ds.t2m, box).mean('number').load()
                                 for name, box in (('siberia', W_SIBERIA), ('ne_asia', NE_ASIA))}))
forecast = xr.concat(parts, 'init').sortby('init').transpose('init', 'day')
starts = pd.DatetimeIndex(forecast.init.values)
forecast = forecast.isel(init=np.where((starts.year >= first) & (starts.year <= last))[0])
starts = pd.DatetimeIndex(forecast.init.values)
years, md = np.unique(starts.year), mmdd(starts)
n_years = len(years)

# --- Observations at the same dates
era5, era5_dates = load_era5_regions()
rows = era5_dates.get_indexer(starts)
assert (rows >= 0).all()


def observed(name, d0, d1):
    return np.stack([era5[name].values[i + d0:i + d1 + 1].mean() for i in rows])


series = {'siberia_fc': forecast.siberia.sel(day=slice(13, 19)).mean('day').values,
          'ne_asia_fc': forecast.ne_asia.sel(day=slice(20, 32)).mean('day').values,
          'siberia_obs': observed('SibOcc', 12, 18),
          'ne_asia_obs': observed('boite', 19, 31)}


def season_anomalies(limits):
    """(year, init) anomalies of each series, for the start dates of a season."""
    dates = [m for m in np.unique(md) if limits[0] <= m <= limits[1]]
    table = lambda v: np.stack([[v[(starts.year == y) & (md == m)][0] for m in dates] for y in years])
    return {name: anomalies(table(v).astype('f8'), years) for name, v in series.items()}


def statistics(a, sample):
    """The five correlations printed below, for one set of (resampled) years."""
    s_fc, b_fc, s_obs, b_obs = (a[k][sample] for k in ('siberia_fc', 'ne_asia_fc', 'siberia_obs', 'ne_asia_obs'))
    slope = (s_fc * b_fc).sum() / (s_fc ** 2).sum()
    b_without_siberia = b_fc - slope * s_fc
    return [pooled_corr(s_fc, s_obs), pooled_corr(b_fc, b_obs), pooled_corr(s_fc, b_obs),
            pooled_corr(b_without_siberia, b_obs), pooled_corr(s_obs, b_obs)]


LABELS = ('ACC Siberie J+12-18', 'ACC boite J+19-31', 'Siberie prevue / boite observee',
          'boite prevue sans la part Siberie / boite observee', 'Siberie observee / boite observee')
# First row: all years; other rows: bootstrap samples, shared by the two seasons
samples = [np.arange(n_years)] + list(rng.integers(0, n_years, (4000, n_years)))
values = {}
for season, limits in SEASONS.items():
    a = season_anomalies(limits)
    values[season] = np.array([statistics(a, s) for s in samples])

print(f'== {model} {years[0]}-{years[-1]} n={n_years}')
show = lambda x: f'{x[0]:+.2f} {fmt_ci(x[1:])}'
for k, label in enumerate(LABELS):
    winter, spring = values['hiver'][:, k], values['printemps'][:, k]
    print(f'  {label:52s} hiver {show(winter)} printemps {show(spring)} ecart {show(winter - spring)}')
