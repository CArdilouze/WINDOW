"""Does the initial snow cover explain the weeks 3+4 skill over East Asia? (2025 versions)

Snow: weekly NOAA/Rutgers cover (0 or 1), last week ending on or before the start date (the dates of
the file are the last days of the weeks). Same test as enso.py: skill before and after removing a
snow index from observations and forecasts (regression fitted without the year it is applied to).
Indices, by season:
* mean cover over East Asia, over extratropical Asia and over parts of it;
* the three leading modes (EOFs) of cover over extratropical Asia, from weekly start dates 1980-2024;
* map index: snow weighted by its covariance with observed East Asian temperature at days 19-32,
  over the same dates but without the year considered. It uses any area linked to the target.

Usage: neige_retrait.py <model>    (after series_regionales.py)
       neige_retrait.py carte      (modes and correlation map: neige_initiale_noaa.png)
"""
import glob
import sys

import numpy as np
import pandas as pd
import xarray as xr

sys.path.insert(0, '/home/tow/WINDOW/SCRIPTS/ARTICLE')
from article_tools import DATA, EURASIA, NE_ASIA, PLOTS, W_SIBERIA, anomalies, by_year, fmt_ci, in_season, load_era5_regions, mmdd, pooled_corr, window_mean

YEARS = np.arange(1980, 2025)
SEASONS = {'hiver': ('0110', '0310'), 'printemps': ('0401', '0520')}
REGIONS = {'East Asia': NE_ASIA, 'Asie extratropicale': EURASIA, 'Siberie occidentale': W_SIBERIA,
           'Asie centrale 35-50N 45-85E': (35, 50, 45, 85), 'Tibet 35-40N 75-105E': (35, 40, 75, 105),
           'Mongolie 42-52N 90-118E': (42, 52, 90, 118), 'Chine du Nord 35-45N 105-125E': (35, 45, 105, 125)}
N_MODES = 3
rng = np.random.default_rng(0)

ds = xr.open_dataset(glob.glob('/hpcperm/tow/OBS_NEIGE/NOAA_CDR/*.nc')[0])
inside = lambda lat, lon, box: (lat >= box[0]) & (lat <= box[1]) & (lon >= box[2]) & (lon <= box[3])
cells = (ds.land.values == 1) & inside(ds.latitude.values, ds.longitude.values, EURASIA)
snow = ds.snow_cover_extent.sel(time=slice('1979-06-01', '2024-12-31'))
cover, weeks = snow.values[:, cells].astype(float), pd.DatetimeIndex(snow.time.values)
assert ((cover == 0) | (cover == 1)).all()
lat, lon, area = ds.latitude.values[cells], ds.longitude.values[cells], ds.area.values[cells]
era5, era5_dates = load_era5_regions()


def initial_snow(starts, years):
    """Anomalies of cover (year, init, cell)."""
    return anomalies(by_year(cover[weeks.get_indexer(starts, method='ffill')], starts, years), years)


def standardised(values, starts, years):
    x = anomalies(by_year(values, starts, years).astype('f8'), years)
    return x / x.std(0)


def observed(starts, years):
    return standardised(window_mean(era5.boite.values, era5_dates, starts, 18, 31), starts, years)


def without(y, X):
    """y (year, init) minus its regression on the predictors X (year, init, predictor)."""
    out = np.empty_like(y)
    for k in range(len(y)):
        other = np.arange(len(y)) != k
        out[k] = y[k] - X[k] @ np.linalg.lstsq(X[other].reshape(-1, X.shape[-1]), y[other].ravel(), rcond=None)[0]
    return out


def long_period(limits):
    """Snow anomalies and target 1980-2024 (weekly starts), and the modes: patterns (mode, cell), share of variance."""
    days = pd.date_range(f'2001-{limits[0][:2]}-{limits[0][2:]}', f'2001-{limits[1][:2]}-{limits[1][2:]}', freq='7D')
    starts = pd.DatetimeIndex([f'{y}-{d}' for y in YEARS for d in days.strftime('%m-%d')])
    x, y = initial_snow(starts, YEARS), observed(starts, YEARS)
    _, s, patterns = np.linalg.svd(x.reshape(-1, x.shape[-1]) * np.sqrt(area), full_matrices=False)
    return x, y, patterns[:N_MODES], (s ** 2 / (s ** 2).sum())[:N_MODES]


def report(name, X, o, p, samples, label):
    show = lambda a, b: f'{pooled_corr(a, b):+.2f} {fmt_ci(pooled_corr(a, b, samples))}'
    link = f'neige-obs {show(X[..., 0], o)} | neige-prevision {show(X[..., 0], p)} | ' if X.shape[-1] == 1 else ''
    o2, p2 = without(o, X), without(p, X)
    gap = pooled_corr(o2, p2, samples) - pooled_corr(o, p, samples)
    print(f'{label} {name:30s}: {link}skill {show(o, p)} | sans neige {show(o2, p2)} '
          f'| ecart {pooled_corr(o2, p2) - pooled_corr(o, p):+.2f} {fmt_ci(gap)}')


if sys.argv[1] == 'carte':
    import cartopy.crs as ccrs
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    fig, axes = plt.subplots(2, 4, figsize=(17, 6), subplot_kw=dict(projection=ccrs.PlateCarree()), layout='constrained')
    samples = rng.integers(0, len(YEARS), (5000, len(YEARS)))
    for row, (season, limits) in zip(axes, SEASONS.items()):
        x, y, patterns, share = long_period(limits)
        ready = lambda v: v / np.maximum(v.std((0, 1)), 1e-9)
        maps = [('neige - t2m East Asia sem. 3+4', (ready(x) * y[..., None]).mean((0, 1)))]
        for n in range(N_MODES):
            pc = (x * np.sqrt(area)) @ patterns[n]
            pc = pc / pc.std(0)
            print(f'{season:9s} 1980-2024 mode {n + 1} ({100 * share[n]:.0f} % de la variance) - t2m East Asia : '
                  f'{pooled_corr(pc, y):+.2f} {fmt_ci(pooled_corr(pc, y, samples))}')
            maps.append((f'mode {n + 1} ({100 * share[n]:.0f} %)', (ready(x) * pc[..., None]).mean((0, 1))))
        varies = x.std((0, 1)) > .1
        for ax, (title, r), top in zip(row, maps, (.3, .8, .8, .8)):
            dots = ax.scatter(lon[varies], lat[varies], c=r[varies], s=14, marker='s', cmap='RdBu_r', vmin=-top, vmax=top)
            ax.coastlines(lw=.5)
            ax.set_extent((40, 146, 34, 71))
            ax.set_title(f'{season} : {title}', fontsize=9)
            fig.colorbar(dots, ax=ax, shrink=.6)
    fig.savefig(PLOTS + 'neige_initiale_noaa.png', dpi=110)
    sys.exit()

model = sys.argv[1]
forecast = xr.open_dataset(f'{DATA}reg_{model}_v2025.nc').boite.sortby('init').transpose('init', 'day')
all_starts = pd.DatetimeIndex(forecast.init.values)
predicted = forecast.sel(day=slice(19, 32)).mean('day').values
for season, limits in SEASONS.items():
    keep = in_season(mmdd(all_starts), limits)
    starts = all_starts[keep]
    years = np.unique(starts.year)
    samples = rng.integers(0, len(years), (5000, len(years)))
    o, p = observed(starts, years), standardised(predicted[keep], starts, years)
    x = initial_snow(starts, years)
    # Zero at the start dates where a region is always covered (western Siberia in winter)
    scale = lambda v: np.divide(v, v.std(0), out=np.zeros_like(v), where=v.std(0) > 1e-9)[..., None]
    label = f'{model} {season:9s} {years[0]}-{years[-1]}'
    for name, box in REGIONS.items():
        report(name, scale(x @ (area * inside(lat, lon, box))), o, p, samples, label)

    x_long, y_long, patterns, share = long_period(limits)
    pcs = np.concatenate([scale((x * np.sqrt(area)) @ e) for e in patterns], -1)
    for n in range(N_MODES):
        report(f'mode {n + 1} ({100 * share[n]:.0f} %)', pcs[..., n:n + 1], o, p, samples, label)
    report(f'modes 1 a {N_MODES}', pcs, o, p, samples, label)

    index = np.stack([x[k] @ (area * np.einsum('yic,yi->c', x_long[YEARS != year], y_long[YEARS != year]))
                      for k, year in enumerate(years)])
    report('indice de carte', scale(index), o, p, samples, label)
