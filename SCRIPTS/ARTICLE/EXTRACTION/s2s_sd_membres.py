"""Snow water equivalent (kg/m2, daily mean) of the individual members, 20-80N, 0-200E, days 1-32.

Missing over sea. Values are capped at 1500 kg/m2: glacier points are unrealistic, and make the
MARS packing of lfpw very coarse (steps of 16 kg/m2). Use snow cover rather than amounts.

Usage: s2s_sd_membres.py <model> [parity]
Output: /hpcperm/tow/S2S_MEMBRES/sd_<model>_v2025_NN.nc
"""
import sys

import numpy as np
import pandas as pd
import xarray as xr

sys.path.insert(0, '/home/tow/WINDOW/SCRIPTS/ARTICLE')
from article_tools import ERA5_DAILY, MEMBERS
import s2s_tools as s2s

model = sys.argv[1]
parity = int(sys.argv[2]) if len(sys.argv) > 2 else None


def era5_snow(start, lat, lon):
    """ERA5 snow water equivalent (kg/m2) on one day."""
    with xr.open_dataset(f'{ERA5_DAILY}sd/sd_era5_daily_{start.year}.nc') as ds:
        day = ds.sd.isel(time=np.where(pd.DatetimeIndex(ds.time.values).normalize() == start)[0][0]).load()
    return day.interp(latitude=lat, longitude=lon).values * 1000


def check(ds):
    """Same missing points everywhere; first-day values are printed next to ERA5 (Eurasia, no glacier)."""
    missing = ds.sd.isnull()
    assert bool((missing == missing.isel(init=0, number=0, day=0)).all()) and float(ds.sd.min()) >= 0
    first = ds.sd.sel(day=1, lat=slice(65, 40), lon=slice(40, 146)).mean('number').transpose('init', 'lat', 'lon')
    x = first.values
    y = np.stack([era5_snow(t, first.lat.values, first.lon.values) for t in pd.DatetimeIndex(ds.init.values)])
    keep = np.isfinite(x).all(0) & np.isfinite(y).all(0) & (np.nan_to_num(y).max(0) < 800)
    x, y = x[:, keep], y[:, keep]
    assert x.max() > 1
    r = np.corrcoef((x - x.mean(0)).ravel(), (y - y.mean(0)).ravel())[0, 1]
    return f'jour 1 contre ERA5: r anomalies {r:.3f}, moyenne {x.mean():.1f} / {y.mean():.1f} kg/m2'


s2s.extract(model, 'sd', MEMBERS, fields='levtype=sfc, param=228141', names=['sd'],
            steps='/'.join(f'{24 * i}-{24 * (i + 1)}' for i in range(32)), area='80/0/20/200',
            first_day=1, shape=(32, 41, 134), check=check, offsets={'sd': 0.}, parity=parity,
            allow_missing=.7, prepare=lambda ds: ds.clip(0, 1500), resolution=.05)
