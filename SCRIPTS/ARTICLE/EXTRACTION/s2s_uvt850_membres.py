"""850 hPa wind and temperature (00 UTC) of the individual members, 24-75N, 30-171E.

lfpw has no step 0 on pressure levels, so days 2 to 32 (start date +1 to +31) are used
for all systems.

Usage: s2s_uvt850_membres.py <model> [parity]    (run era5_850.py first)
  parity 0 or 1: keep every other request, to share one model between two jobs
Output: /hpcperm/tow/S2S_MEMBRES/uvt850_<model>_v2025_NN.nc (u, v, t)
"""
import sys

import numpy as np
import pandas as pd
import xarray as xr

sys.path.insert(0, '/home/tow/WINDOW/SCRIPTS/ARTICLE')
from article_tools import ERA5_850, MEMBERS
import s2s_tools as s2s

model = sys.argv[1]
parity = int(sys.argv[2]) if len(sys.argv) > 2 else None
ERA5_NAMES = {'u': 'u', 'v': 'v', 't': 't850'}


def era5_fields(ds, shift):
    """ERA5 daily means on the day after each start date, shifted by `shift` days."""
    fields = []
    for start in pd.DatetimeIndex(ds.init.values):
        with xr.open_dataset(f'{ERA5_850}bilan850_{start.year}.nc') as era5:
            day = era5[list(ERA5_NAMES.values())].sel(time=start + pd.Timedelta(days=1 + shift), lat=ds.lat.values,
                                                      lon=ds.lon.values, method='nearest')
            fields.append(day.load().drop_vars('time'))
    return xr.concat(fields, 'init')


def check(ds):
    """First-day anomalies must match ERA5, and better than with a one-day shift."""
    first = ds.sel(day=2).mean('number')
    r = {}
    for shift in (-1, 0, 1):
        era5 = era5_fields(ds, shift)
        for name, era5_name in ERA5_NAMES.items():
            x = first[name].transpose('init', 'lat', 'lon').values
            y = era5[era5_name].transpose('init', 'lat', 'lon').values
            x, y = x - x.mean(0), y - y.mean(0)
            valid = np.isfinite(x) & np.isfinite(y)
            r[name, shift] = float(np.corrcoef(x[valid], y[valid])[0, 1])
    assert all(r[n, 0] > max(.7, r[n, -1], r[n, 1]) for n in ERA5_NAMES), r
    return f'J+1 contre ERA5: r anomalies u {r["u", 0]:.3f} v {r["v", 0]:.3f} t {r["t", 0]:.3f}'


s2s.extract(model, 'uvt850', MEMBERS, fields='levtype=pl, levelist=850, param=130/131/132', names=['u', 'v', 't'],
            steps='/'.join(str(24 * i) for i in range(1, 32)), area='75/30/24/171',
            first_day=2, shape=(31, 35, 95), check=check, offsets={'u': 0., 'v': 0., 't': 265.},
            parity=parity, allow_missing=.05)
