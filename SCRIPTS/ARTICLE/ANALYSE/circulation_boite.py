"""Role of the 500 hPa circulation in the link from western Siberia to Northeast Asia (Fig. S7a).

* Correlation between western Siberian t2m (days 12-18) and, over Northeast Asia at days 19-31,
  the mean 500 hPa height and the part of t2m explained by the height field: ERA5 and members.
* That part comes from a regression of t2m on the 10 leading principal components of the height
  (30-80N, 40-180E), learnt on ERA5 1980-2024 for the same season (verified year left out).
* Skill of the ensemble mean after giving the forecasts the observed link with Siberia.

Usage: circulation_boite.py <model>    (after champs_3deg.py z500 and previsibilite_potentielle.py)
"""
import sys

import numpy as np
import pandas as pd
import xarray as xr

sys.path.insert(0, '/home/tow/WINDOW/SCRIPTS/ARTICLE')
from article_tools import DATA, NE_ASIA, SEASONS, anomalies, box_weights, by_year, fmt_ci, in_season, load_era5_3deg, load_era5_regions, load_members, mmdd, pooled_corr, window_mean

N_BOOT, N_MEMBERS, N_PC = 3000, 11, 10
ERA5_YEARS = np.arange(1980, 2025)
model = sys.argv[1]
rng = np.random.default_rng(0)

# --- ERA5
height, dates, lat, lon = load_era5_3deg('z500')
in_lat, in_lon = (lat >= 30) & (lat <= 80), (lon >= 40) & (lon <= 180)
height, lat, lon = height[:, in_lat][:, :, in_lon] / 9.81, lat[in_lat], lon[in_lon]
regions, region_dates = load_era5_regions()
eof_weights = np.sqrt(np.cos(np.deg2rad(lat)))[:, None]
box = box_weights(lat, lon, NE_ASIA, True)
region_at = lambda name, starts, d0, d1: window_mean(regions[name].values, region_dates, starts, d0, d1)

# --- Members
members = xr.open_dataset(f'{DATA}mem_{model}.nc').load()
starts = pd.DatetimeIndex(members.init.values)
years = np.unique(starts.year)
md = mmdd(starts[starts.year == years[0]])
height_fc = load_members('z500', model, lambda ds: ds.z500.sel(day=slice(20, 32)).mean('day').interp(lat=lat, lon=lon))
height_fc = height_fc.transpose('init', 'number', 'lat', 'lon')
assert (height_fc.init.values == members.init.values).all() and not bool(height_fc.isnull().any())
samples = rng.integers(0, len(years), (N_BOOT, len(years)))


def member_links(x, y):
    """Correlation of each member's own precursor and target."""
    return np.array([pooled_corr(x[..., m], y[..., m]) for m in range(N_MEMBERS)])


for season, limits in SEASONS.items():
    # Long ERA5 sample: weekly start dates of the season, 1980-2024
    days = pd.date_range(f'2001{limits[0]}', f'2001{limits[1]}', freq='7D').strftime('%m-%d')
    long_starts = pd.DatetimeIndex([f'{y}-{d}' for y in ERA5_YEARS for d in days])
    long_table = lambda v: anomalies(v.reshape((len(ERA5_YEARS), len(days)) + v.shape[1:]), ERA5_YEARS)
    long_height = long_table(window_mean(height, dates, long_starts, 19, 31))
    long_t2m = long_table(region_at('boite', long_starts, 19, 31))
    long_siberia = long_table(region_at('SibOcc', long_starts, 12, 18))

    def operator(left_out=None):
        """Regression map (lat, lon) from height to Northeast Asian t2m."""
        keep = ERA5_YEARS != left_out
        x = (long_height[keep] * eof_weights).reshape(-1, len(lat) * len(lon))
        u, s, v = np.linalg.svd(x, full_matrices=False)
        coefficients = (u[:, :N_PC].T @ long_t2m[keep].ravel()) / s[:N_PC]
        return (coefficients @ v[:N_PC]).reshape(len(lat), len(lon)) * eof_weights

    apply = lambda field, weights: (field * weights).sum((-1, -2))
    maps = {y: operator(y) for y in np.union1d(ERA5_YEARS, years)}
    long_part = np.stack([apply(long_height[i], maps[y]) for i, y in enumerate(ERA5_YEARS)])

    # Same dates as the forecasts: (year, start) for ERA5, (year, start, member) for the forecasts
    inits = in_season(md, limits)
    table = lambda v: anomalies(by_year(v, starts, years)[:, inits], years)
    obs = {'siberia': table(region_at('SibOcc', starts, 12, 18)), 't2m': table(region_at('boite', starts, 19, 31))}
    fc = {'siberia': table(members.SibOcc.sel(day=slice(13, 19)).mean('day').values),
          't2m': table(members.boite.sel(day=slice(20, 32)).mean('day').values)}
    h_obs, h_fc = table(window_mean(height, dates, starts, 19, 31)), table(height_fc.values.astype('f8'))
    obs['z500'], fc['z500'] = apply(h_obs, box), apply(h_fc, box)
    obs['part'] = np.stack([apply(h_obs[i], maps[y]) for i, y in enumerate(years)])
    fc['part'] = apply(h_fc, operator())

    print(f'\n== {model} {years[0]}-{years[-1]} n={len(years)} {season}')
    print(f'  part z500 / t2m boite : r obs {pooled_corr(obs["part"], obs["t2m"]):+.2f}, '
          f'membres {pooled_corr(fc["part"], fc["t2m"]):+.2f}')
    long_samples = rng.integers(0, len(ERA5_YEARS), (N_BOOT, len(ERA5_YEARS)))
    for key, label, long_y in (('z500', 'z500 boite', apply(long_height, box)), ('part', 'part z500', long_part),
                               ('t2m', 't2m boite', long_t2m)):
        each = member_links(fc['siberia'], fc[key])
        gap = pooled_corr(fc['siberia'], fc[key], samples) - pooled_corr(obs['siberia'], obs[key], samples)
        print(f'  Siberie -> {label}: obs {pooled_corr(obs["siberia"], obs[key]):+.2f} '
              f'{fmt_ci(pooled_corr(obs["siberia"], obs[key], samples))} | membres {each.mean():+.2f} '
              f'(min {each.min():+.2f} max {each.max():+.2f}) | membres-obs {fmt_ci(gap)} | ERA5 1980-2024 '
              f'{pooled_corr(long_siberia, long_y):+.2f} {fmt_ci(pooled_corr(long_siberia, long_y, long_samples))}')

    # Correct the ensemble mean: replace the members' slope on Siberia by the observed one
    mean, siberia = fc['t2m'].mean(2), fc['siberia'].mean(2)
    before = pooled_corr(mean, obs['t2m'], samples)
    text = f'  skill boite brut {pooled_corr(mean, obs["t2m"]):+.2f}'
    for key, label, long_y in (('part', 'part z500 du lien corrigee', long_part), ('t2m', 'lien total corrige', long_t2m)):
        slope_fc = (fc['siberia'] * fc[key]).sum() / (fc['siberia'] ** 2).sum()
        corrected = np.empty_like(mean)
        for i, y in enumerate(years):
            keep = ERA5_YEARS != y
            slope = (long_siberia[keep] * long_y[keep]).sum() / (long_siberia[keep] ** 2).sum()
            corrected[i] = mean[i] + (slope - slope_fc) * siberia[i]
        change = pooled_corr(corrected, obs['t2m'], samples) - before
        text += f' | {label} {pooled_corr(corrected, obs["t2m"]):+.2f} d{fmt_ci(change)}'
    print(text)
