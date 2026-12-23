"""Weeks 3+4 skill over Eurasia, Northeast Asia, Europe and North America (land only).

Three measures: correlation of the regional mean, median correlation of the 3 degree grid
cells, and median correlation of all 23 x 41 degree regions (the size of the Northeast Asia
box) that fit in each continent with at least 60 % of land.

Usage: continents.py <model> [YYYY-YYYY]
"""
import glob
import sys

import numpy as np
import pandas as pd
import xarray as xr

sys.path.insert(0, '/home/tow/WINDOW/SCRIPTS/ARTICLE')
from article_tools import DATA, MEMBERS, NE_ASIA, EURASIA, SEASONS, anomalies, by_year, corr_from_sums, corr_sums, fmt_ci, in_box, in_season, load_land_mask, mmdd

N_BOOT = 2000
model = sys.argv[1]
period = tuple(map(int, sys.argv[2].split('-'))) if len(sys.argv) > 2 else None
rng = np.random.default_rng(0)

REGIONS = {'Eurasie': EURASIA, 'boite': NE_ASIA, 'Europe': (36, 70, -10, 40), 'Am.Nord': (30, 70, -168, -55)}
# Where the 23 x 41 degree regions may lie
CONTINENTS = {'Eurasie': (30, 76, 40, 178), 'Europe': (30, 76, -14, 58), 'Am.Nord': (25, 76, -170, -50)}
HEIGHT, WIDTH = 23, 41

# --- ERA5 on 3 degree blocks, longitudes from -180 to 180
z = np.load(DATA + 't2m_3deg.npz')
lon = np.where(z['lon'] > 181, z['lon'] - 360, z['lon'])
order = np.argsort(lon)
lon = lon[order]
keep_lat, keep_lon = (z['lat'] >= 23) & (z['lat'] <= 77), (lon >= -178) & (lon <= 178)
era5 = z['F'][:, keep_lat][:, :, order][:, :, keep_lon]
era5_dates = pd.DatetimeIndex(z['t'])
lat, lon = z['lat'][keep_lat], lon[keep_lon]


# --- Forecasts: eastern and western files joined, interpolated to the same points
def load(prefix):
    parts = []
    for path in sorted(glob.glob(f'{MEMBERS}{prefix}_{model}_v2025_*.nc')):
        with xr.open_dataset(path) as ds:
            parts.append(ds.t2m.sel(day=slice(20, 32)).mean('day').mean('number').load())
    return xr.concat(parts, 'init').sortby('init')


east, west = load('t2m'), load('t2mW')
assert (east.init.values == west.init.values).all()
forecast = xr.concat([west.sel(lon=west.lon < 0), east.sel(lon=(east.lon >= 0) & (east.lon <= 180))], 'lon')
forecast = forecast.interp(lat=lat, lon=lon).transpose('init', 'lat', 'lon')
assert not bool(forecast.isnull().any())
starts = pd.DatetimeIndex(forecast.init.values)
forecast = forecast.values.astype('f8')
if period:
    keep = (starts.year >= period[0]) & (starts.year <= period[1])
    forecast, starts = forecast[keep], starts[keep]
years = np.unique(starts.year)
n_years = len(years)
md = mmdd(starts[starts.year == years[1]])

rows = era5_dates.get_indexer(starts)
assert (rows >= 0).all()
observed = np.stack([era5[i + 19:i + 32].mean(0) for i in rows]).astype('f8')
forecast = anomalies(by_year(forecast, starts, years), years)           # (year, init, lat, lon)
observed = anomalies(by_year(observed, starts, years), years)

# --- Weights
mask = load_land_mask()
mask = mask.assign_coords(longitude=((mask.longitude + 180) % 360) - 180).sortby('longitude').sortby('latitude')
land = mask.interp(latitude=lat, longitude=lon, method='nearest').values > .5
area = np.cos(np.deg2rad(lat))[:, None]
same_size = {n: [] for n in CONTINENTS}                                 # normalised weights, flattened
for name, (lat0, lat1, lon0, lon1) in CONTINENTS.items():
    for a in range(lat0, lat1 - HEIGHT + 1, 3):
        for b in range(lon0, lon1 - WIDTH + 1, 4):
            w = area * in_box(lat, lon, (a, a + HEIGHT, b, b + WIDTH))
            if (w * land).sum() / w.sum() >= .6:
                same_size[name].append((w / w.sum()).ravel())

samples = rng.integers(0, n_years, (N_BOOT, n_years))
print(f'== {model} v2025 {years[0]}-{years[-1]} n={n_years}; regions 23x41 : '
      + ' '.join(f'{n} {len(v)}' for n, v in same_size.items()))

for season, limits in SEASONS.items():
    inits = in_season(md, limits)
    p, o = forecast[:, inits], observed[:, inits]
    p_flat, o_flat = p.reshape(n_years, p.shape[1], -1), o.reshape(n_years, o.shape[1], -1)
    cell_sums = corr_sums(p_flat, o_flat).sum(1)                        # (year, cell, 3)
    cell_acc = corr_from_sums(cell_sums.sum(0))
    cell_boot = np.stack([corr_from_sums(cell_sums[s].sum(0)) for s in samples])

    boot = {'moyenne': {}, 'maille': {}, 'region': {}}
    print(f' {season}')
    for name, box in REGIONS.items():
        inside = in_box(lat, lon, box)
        w = area * land * inside
        w = w / w.sum()
        sums = corr_sums((p * w).sum((2, 3)), (o * w).sum((2, 3))).sum(1)
        boot['moyenne'][name] = corr_from_sums(sums[samples].sum(1))
        cells = (land & inside).ravel()
        boot['maille'][name] = np.median(cell_boot[:, cells], 1)
        text = (f'{name} moyenne {corr_from_sums(sums.sum(0)):+.2f} {fmt_ci(boot["moyenne"][name])} '
                f'maille {np.median(cell_acc[cells]):+.2f} {fmt_ci(boot["maille"][name])}')
        if name in same_size:
            weights = np.array(same_size[name]).T
            sums = corr_sums(p_flat @ weights, o_flat @ weights).sum(1)
            boot['region'][name] = np.median(corr_from_sums(sums[samples].sum(1)), 1)
            text += f' region {np.median(corr_from_sums(sums.sum(0))):+.2f} {fmt_ci(boot["region"][name])}'
        print('   ' + text)
    for other in ('Europe', 'Am.Nord'):
        print(f'   ecart Eurasie-{other} : '
              + ' '.join(f'{kind} {fmt_ci(b["Eurasie"] - b[other])}' for kind, b in boot.items()))
    for other in ('Eurasie', 'Europe', 'Am.Nord'):
        print(f'   ecart boite-{other} maille {fmt_ci(boot["maille"]["boite"] - boot["maille"][other])}')
