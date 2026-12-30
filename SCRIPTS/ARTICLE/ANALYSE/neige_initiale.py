"""Initial snow over extratropical Asia and later temperature over East Asia, ERA5 (Sect. S3).

Snow is averaged over the three days ending on the start date, and correlated with 2 m
temperature over East Asia at days 19-32 (1980-2024, weekly start dates).
* Maps: ERA5 snow water equivalent and snow cover (3 degree blocks), NOAA/Rutgers snow cover.
  The share of significant area is compared with that of permuted years. Each map is also
  computed over two halves of the period; an index built from the map of one half (its
  significant cells) is tested over the other half.
* Regional means: correlation over the full period and over each half.
* Central Siberia in winter: what remains once the Arctic Oscillation and the previous
  temperature are removed (1980-2022, the AO file stops in March 2023).

Usage: neige_initiale.py    (after champs_3deg.py t2m and series_regionales.py)
"""
import glob
import sys

import numpy as np
import pandas as pd
import xarray as xr

sys.path.insert(0, '/home/tow/WINDOW/SCRIPTS/ARTICLE')
from article_tools import DATA, ERA5_DAILY, EURASIA, NE_ASIA, W_SIBERIA, anomalies, box_weights, by_year, fmt_ci, in_box, load_era5_3deg, load_era5_regions, load_land_mask, pooled_corr, window_mean

N_PERM, N_BOOT = 1000, 3000
YEARS = np.arange(1980, 2025)
HALVES = (YEARS <= 2001, YEARS >= 2002)
AO_FILE = '/home/tow/WINDOW/DATA/RAW/NOAA_INDICES/NOAA_AO_index_1950_2023.txt'
SNOW_COVERED = 8.                                                   # kg/m2, as in neige_boite.py
GLACIER = 600.                                                      # kg/m2, empirical (ERA5 glaciers: up to 10 000)
BLOCK = 3                                                           # degrees
PERIODS = {'hiver': ('01-10', '03-10'), 'printemps': ('04-01', '05-20')}
CENTRAL_SIBERIA = (55, 70, 90, 130)
REGIONS = {'Asie extratropicale': EURASIA, 'boite': NE_ASIA, 'SibOcc': W_SIBERIA,
           'Oural 52-65N 40-60E': (52, 65, 40, 60), 'Asie centrale 35-50N 45-85E': (35, 50, 45, 85),
           'Siberie centrale 55-70N 90-130E': CENTRAL_SIBERIA, 'Mongolie 42-52N 90-118E': (42, 52, 90, 118)}
rng = np.random.default_rng(0)

# --- Snow: ERA5 (year, day of year, lat, lon) in kg/m2, and the satellite record (week, cell)
swe = []
for year in YEARS:
    with xr.open_dataset(f'{ERA5_DAILY}sd/sd_era5_daily_{year}.nc') as ds:
        ds = ds.sd.isel(time=slice(0, 150)).sel(latitude=slice(70, 35), longitude=slice(40, 146)).load()
        swe.append(ds.values * 1000)
swe, lat, lon = np.stack(swe), ds.latitude.values, ds.longitude.values
land = load_land_mask().sel(latitude=lat, longitude=lon, method='nearest').values > 0.5
land &= swe.mean(0).max(0) <= GLACIER

ds = xr.open_dataset(glob.glob('/hpcperm/tow/OBS_NEIGE/NOAA_CDR/*.nc')[0])
lat0, lat1, lon0, lon1 = EURASIA
cells = ((ds.land.values == 1) & (ds.latitude.values >= lat0) & (ds.latitude.values <= lat1)
         & (ds.longitude.values >= lon0) & (ds.longitude.values <= lon1))
cdr = ds.snow_cover_extent.sel(time=slice('1979-06-01', '2024-12-31'))
cdr, cdr_dates = cdr.values[:, cells].astype(float), pd.DatetimeIndex(cdr.time.values)
cdr_lat, cdr_lon, cdr_area = ds.latitude.values[cells], ds.longitude.values[cells], ds.area.values[cells]

# --- Temperature and Arctic Oscillation
regions, region_dates = load_era5_regions()
t2m, t2m_dates, t2m_lat, t2m_lon = load_era5_3deg('t2m')
ao = pd.read_csv(AO_FILE, sep=r'\s+', header=None, index_col=0, parse_dates=True).iloc[:, 0]


def blocks(values):
    """Means over the land points of 3 degree blocks (init, block); NaN with fewer than 5 points."""
    ny, nx = len(lat) // BLOCK, len(lon) // BLOCK
    total = lambda v: v[..., :ny * BLOCK, :nx * BLOCK].reshape(v.shape[:-2] + (ny, BLOCK, nx, BLOCK)).sum((-3, -1))
    count = total(land.astype(float))
    mean = np.where(count >= 5, total(np.where(land, values, 0)) / np.maximum(count, 1), np.nan)
    return mean.reshape(len(values), -1)


def corr_map(x, y):
    """Correlation of y (year, init) with each cell of x (year, init, cell), and with the years of y permuted."""
    products = np.einsum('aik,bi->abk', x, y, optimize=True)        # snow of year a, target of year b
    norm = np.sqrt((x ** 2).sum((0, 1)) * (y ** 2).sum())
    rows = np.arange(len(y))
    null = np.stack([products[rows, rng.permutation(len(y))].sum(0) for _ in range(N_PERM)])
    return products[rows, rows].sum(0) / norm, null / norm


def standardise(x):
    return x / x.std(0)


def without(y, predictors):
    """y minus its regression on the predictors, all years pooled."""
    a = np.stack([p.ravel() for p in predictors], -1)
    return y - (a @ np.linalg.lstsq(a, y.ravel(), rcond=None)[0]).reshape(y.shape)


def test_map(name, snow, cell_lat, cell_lon, weight):
    """Map statistics for one snow variable (year, init, cell), without the trend."""
    r, null = corr_map(anomalies(snow, YEARS), target)
    limit = np.quantile(abs(null), .95, 0)
    share = lambda c: ((abs(c) > limit) * weight).sum(-1) / weight.sum()
    area, chance = share(r), share(null)
    best = ', '.join(f'{r[i]:+.2f} a {cell_lat[i]:.0f}N {cell_lon[i]:.0f}E' for i in np.argsort(-abs(r))[:3])
    print(f'  carte {name}, {len(r)} mailles : surface significative {100 * area:.0f} % (hasard : mediane '
          f'{100 * np.median(chance):.0f}, 95e centile {100 * np.quantile(chance, .95):.0f}), '
          f'p={(1 + (chance >= area).sum()) / (N_PERM + 1):.3f} ; max {best}')
    halves = []
    for h in HALVES:
        x = anomalies(snow[h], YEARS[h])
        r, null = corr_map(x, target_half(h))
        halves.append((x / x.std((0, 1)), r * (abs(r) > np.quantile(abs(null), .95, 0)) * weight, target_half(h)))
    for (_, learnt, _), (x, _, y), label in ((halves[0], halves[1], '1980-2001 -> 2002-2024'),
                                             (halves[1], halves[0], '2002-2024 -> 1980-2001')):
        if learnt.any():
            index = x @ learnt
            boot = pooled_corr(index, y, rng.integers(0, len(y), (N_BOOT, len(y))))
            print(f'     indice hors echantillon, {label} : {pooled_corr(index, y):+.2f} {fmt_ci(boot)}')


for period, limits in PERIODS.items():
    start_md = pd.date_range(*(f'2001-{x}' for x in limits), freq='7D').strftime('%m-%d')
    starts = pd.DatetimeIndex([f'{y}-{d}' for y in YEARS for d in start_md])
    table = lambda v: by_year(v, starts, YEARS)
    t2m_target = table(window_mean(regions['boite'].values, region_dates, starts, 18, 31))
    target = standardise(anomalies(t2m_target, YEARS))
    target_half = lambda h: standardise(anomalies(t2m_target[h], YEARS[h]))
    samples = rng.integers(0, len(YEARS), (N_BOOT, len(YEARS)))
    print(f'\n== {period} 1980-2024, {len(start_md)} dates par an')

    initial = np.stack([swe[y - YEARS[0], d - 3:d].mean(0) for y, d in zip(starts.year, starts.dayofyear)])
    satellite = cdr[cdr_dates.get_indexer(starts, method='ffill')]
    block_lat, block_lon = (v[:len(v) // BLOCK * BLOCK].reshape(-1, BLOCK).mean(1) for v in (lat, lon))
    block_lat, block_lon = (v.ravel() for v in np.meshgrid(block_lat, block_lon, indexing='ij'))
    era5_grid = block_lat, block_lon, np.cos(np.deg2rad(block_lat))
    for name, snow, grid in (('ERA5 SWE', blocks(initial), era5_grid),
                             ('ERA5 couverture', blocks((initial > SNOW_COVERED).astype(float)), era5_grid),
                             ('CDR couverture', satellite, (cdr_lat, cdr_lon, cdr_area))):
        # Cells with snow often enough (SWE) or with a cover that varies enough, in both halves
        filled = np.nan_to_num(snow)
        keep = np.isfinite(snow).all(0) & ((filled > 1).mean(0) > .2 if name == 'ERA5 SWE' else filled.std(0) > .15)
        for h in HALVES:
            keep &= anomalies(table(filled)[h], YEARS[h]).std((0, 1)) > 1e-3
        test_map(name, table(filled)[..., keep], *(v[keep] for v in grid))

    for name, box in REGIONS.items():
        weight = box_weights(lat, lon, box, land)
        area = cdr_area * ((cdr_lat >= box[0]) & (cdr_lat <= box[1]) & (cdr_lon >= box[2]) & (cdr_lon <= box[3]))
        for kind, series in (('ERA5 SWE', np.tensordot(initial, weight)),
                             ('ERA5 couverture', np.tensordot((initial > SNOW_COVERED).astype(float), weight)),
                             ('CDR couverture', satellite @ area / area.sum())):
            x = anomalies(table(series), YEARS)
            halves = []
            for h in HALVES:                                        # no value where the cover never varies
                part = anomalies(table(series)[h], YEARS[h])
                halves.append(f'{pooled_corr(part, target_half(h)):+.2f}' if part.std() > 1e-6 else '--')
            print(f'  {name:32s} {kind:16s} {pooled_corr(x, target):+.2f} {fmt_ci(pooled_corr(x, target, samples))}'
                  f' | 1980-2001 {halves[0]} | 2002-2024 {halves[1]}')

    if period == 'hiver':
        with_ao = YEARS <= 2022
        years, dates = YEARS[with_ao], starts[starts.year <= 2022]
        prepare = lambda v: anomalies(by_year(v, dates, years), years)
        snow = prepare(np.tensordot(initial, box_weights(lat, lon, CENTRAL_SIBERIA, land))[starts.year <= 2022])
        y = standardise(anomalies(t2m_target[with_ao], years))
        ao30, ao60, ao7 = (prepare(window_mean(ao.values, ao.index, dates, -n, -1)) for n in (30, 60, 7))
        asia = np.tensordot(t2m, box_weights(t2m_lat, t2m_lon, EURASIA, True))
        t30 = prepare(window_mean(asia, t2m_dates, dates, -30, -1))
        samples = np.random.default_rng(0).integers(0, len(years), (N_BOOT, len(years)))
        print('  SWE Siberie centrale, 1980-2022')
        for name, predictors in (('brut', None), ('sans AO 30 j', (ao30,)), ('sans t2m Asie 30 j', (t30,)),
                                 ('sans AO 60 j, AO 7 j, t2m Asie 30 j', (ao60, ao7, t30))):
            a, b = (snow, y) if predictors is None else (without(snow, predictors), without(y, predictors))
            print(f'     {name:36s} {pooled_corr(a, b):+.2f} {fmt_ci(pooled_corr(a, b, samples))}')
        print(f'     r avec AO 30 j {pooled_corr(snow, ao30):+.2f}, avec t2m Asie 30 j {pooled_corr(snow, t30):+.2f}')
