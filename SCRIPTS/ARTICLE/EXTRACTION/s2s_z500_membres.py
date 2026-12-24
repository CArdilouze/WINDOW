"""500 hPa height (m, 00 UTC) of the individual members, 20-80N, 0-200E.

lfpw has no step 0 on pressure levels: its files hold days 2 to 32, the others days 1 to 32.

Usage: s2s_z500_membres.py <model> [parity]    (run ANALYSE/champs_3deg.py z500 first)
Output: /hpcperm/tow/S2S_MEMBRES/z500_<model>_v2025_NN.nc
"""
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, '/home/tow/WINDOW/SCRIPTS/ARTICLE')
from article_tools import MEMBERS, load_era5_3deg, window_mean
import s2s_tools as s2s

model = sys.argv[1]
parity = int(sys.argv[2]) if len(sys.argv) > 2 else None
first_day = 2 if model == 'lfpw' else 1

era5, dates, lat, lon = load_era5_3deg('z500')
in_lat, in_lon = (lat > 21) & (lat < 79), lon < 199


def check(ds):
    """First-day anomalies must match ERA5."""
    x = ds.z500.sel(day=first_day).mean('number').interp(lat=lat[in_lat], lon=lon[in_lon])
    x = x.transpose('init', 'lat', 'lon').values
    lag = first_day - 1
    y = window_mean(era5, dates, pd.DatetimeIndex(ds.init.values), lag, lag)[:, in_lat][:, :, in_lon] / 9.81
    r = np.corrcoef((x - x.mean(0)).ravel(), (y - y.mean(0)).ravel())[0, 1]
    assert r > .95, r
    return f'J+{lag} contre ERA5: r anomalies {r:.4f}, rms {np.sqrt(((x - y) ** 2).mean()):.1f} m'


s2s.extract(model, 'z500', MEMBERS, fields='levtype=pl, levelist=500, param=156', names=['gh'],
            steps='/'.join(str(24 * i) for i in range(first_day - 1, 32)), area='80/0/20/200',
            first_day=first_day, shape=(33 - first_day, 41, 134), check=check, offsets={'z500': 5400.},
            parity=parity, prepare=lambda ds: ds.rename(gh='z500'), resolution=.05)
