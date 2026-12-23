"""Daily ERA5 fields averaged on 3 degree blocks, 18-90N, 1979-2024.

Usage: champs_3deg.py <t2m|z500|z50>
Output: DATA/ARTICLE/<variable>_3deg.npz (F: time, lat, lon; t; lat; lon)
"""
import sys

import numpy as np
import xarray as xr

sys.path.insert(0, '/home/tow/WINDOW/SCRIPTS/ARTICLE')
from article_tools import DATA, ERA5_DAILY

N_LAT, N_LON = 24, 120                          # 3 degree blocks, from the 1 degree grid
name = sys.argv[1]
fields, times = [], []
for year in range(1979, 2025):
    with xr.open_dataset(f'{ERA5_DAILY}{name}/{name}_era5_daily_{year}.nc') as ds:
        x = ds['t2m' if name == 't2m' else 'z']
        assert x.latitude[0] == 90
        values = x.isel(latitude=slice(0, 3 * N_LAT)).values
        lat, lon = x.latitude.values[:3 * N_LAT], x.longitude.values
        times.append(ds.time.values.astype('datetime64[D]'))
    # Plain mean over 3 longitudes, then cos(lat)-weighted mean over 3 latitudes
    weights = np.cos(np.deg2rad(lat)).clip(1e-6).reshape(N_LAT, 3)
    blocks = values.reshape(len(values), N_LAT, 3, N_LON, 3).mean(-1)
    blocks = (blocks * weights[None, :, :, None]).sum(2) / weights.sum(1)[None, :, None]
    fields.append(blocks.astype('f4'))

F = np.concatenate(fields)
assert np.isfinite(F).all()
np.savez(f'{DATA}{name}_3deg.npz', F=F, t=np.concatenate(times),
         lat=lat.reshape(N_LAT, 3).mean(1), lon=lon.reshape(N_LON, 3).mean(1))
print(name, F.shape)
