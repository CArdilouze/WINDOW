"""ERA5 fields for the 850 hPa temperature budget.

Daily means (00, 06, 12, 18 UTC) of u, v, w and t at 850 hPa, and t at 700 and 925 hPa,
on the S2S 1.5 degree grid, 15-80N, 0-200E, January to June.

Usage: era5_850.py <year> [year ...]    (existing years are skipped)
Output: /hpcperm/tow/ERA5_850/bilan850_<year>.nc
"""
import os
import subprocess
import sys
import tempfile

import numpy as np
import pandas as pd
import xarray as xr

sys.path.insert(0, '/home/tow/WINDOW/SCRIPTS/ARTICLE')
from article_tools import ERA5_850, ERA5_DAILY


def read_grib(path):
    return xr.open_dataset(path, engine='cfgrib', backend_kwargs={'indexpath': ''}).load()


def month_fields(tmp, month, n_days):
    """Daily means of one month, all variables in one dataset."""
    wind = read_grib(f'{tmp}/v{month}.grib')
    temperature = read_grib(f'{tmp}/t{month}.grib')
    ds = wind[['u', 'v', 'w']].drop_vars('isobaricInhPa')
    for level in (700, 850, 925):
        ds[f't{level}'] = temperature.t.sel(isobaricInhPa=level, drop=True)
    assert ds.sizes['time'] == 4 * n_days
    return ds.drop_vars(['valid_time', 'step', 'number'], errors='ignore').resample(time='1D').mean()


def gap_to_existing_t850(ds, year):
    """Mean absolute gap (K) to the daily t850 already on disk, at common points of three dates."""
    lat = ds.lat.values[ds.lat.values % 3 == 0]
    lon = ds.lon.values[ds.lon.values % 3 == 0]
    rows = [0, 60, ds.sizes['time'] - 1]
    with xr.open_dataset(f'{ERA5_DAILY}t850/t850_era5_daily_{year}.nc') as ref:
        ref_lon = np.where(lon % 360 > float(ref.longitude.max()), lon - 360, lon)
        old = ref.t.isel(time=rows).sel(latitude=lat).sel(longitude=ref_lon).transpose('time', 'latitude', 'longitude')
        return float(abs(ds.t850.isel(time=rows).sel(lat=lat, lon=lon).values - old.values).mean())


for year in map(int, sys.argv[1:]):
    path = f'{ERA5_850}bilan850_{year}.nc'
    if os.path.exists(path):
        print(path, 'existe')
        continue
    months = [pd.Period(f'{year}-{m:02d}') for m in range(1, 7)]
    with tempfile.TemporaryDirectory(dir=os.environ.get('TMPDIR')) as tmp:
        with open(tmp + '/request', 'w') as f:
            for p in months:
                base = (f'retrieve, class=ea, expver=1, stream=oper, type=an, levtype=pl, '
                        f'date={p.start_time:%Y-%m-%d}/to/{p.end_time:%Y-%m-%d}, time=00/06/12/18, '
                        f'grid=1.5/1.5, area=80/0/15/200')
                f.write(f'{base}, levelist=850, param=u/v/w, target="{tmp}/v{p.month}.grib"\n')
                f.write(f'{base}, levelist=700/850/925, param=t, target="{tmp}/t{p.month}.grib"\n')
        subprocess.run(['mars', tmp + '/request'], check=True, stdout=subprocess.DEVNULL)
        ds = xr.concat([month_fields(tmp, p.month, p.days_in_month) for p in months], 'time')

    ds = ds.rename(latitude='lat', longitude='lon').astype('f4')
    assert ds.sizes['time'] == 181 + (year % 4 == 0)
    assert not any(bool(ds[v].isnull().any()) for v in ds)
    gap = gap_to_existing_t850(ds, year)
    assert gap < .3, gap
    ds.to_netcdf(path + '.tmp', encoding={v: {'zlib': True, 'complevel': 1} for v in ds})
    os.replace(path + '.tmp', path)
    print(year, ds.sizes['time'], f'jours, ecart moyen a t850 deja sur disque {gap:.3f} K', flush=True)
