"""Daily 2 m temperature of the individual members, western hemisphere (20-80N, 180W-0), days 1-32.

Only used to compare Eurasia with Europe and North America.

Usage: s2s_t2m_ouest.py <model>    (run ANALYSE/champs_3deg.py t2m first)
Output: /hpcperm/tow/S2S_MEMBRES/t2mW_<model>_v2025_NN.nc
"""
import sys

import numpy as np

sys.path.insert(0, '/home/tow/WINDOW/SCRIPTS/ARTICLE')
from article_tools import DATA, MEMBERS
import s2s_tools as s2s

model = sys.argv[1]
era5 = np.load(DATA + 't2m_3deg.npz')
keep_lat = (era5['lat'] > 21) & (era5['lat'] < 79)
keep_lon = (era5['lon'] > 181) & (era5['lon'] < 359)


def check(ds):
    """Day-1 anomalies must correlate with ERA5 (detects date or grid errors)."""
    forecast = ds.t2m.sel(day=1).mean('number').interp(lat=era5['lat'][keep_lat], lon=era5['lon'][keep_lon] - 360)
    forecast = forecast.transpose('init', 'lat', 'lon').values
    rows = np.searchsorted(era5['t'], ds.init.values.astype('datetime64[D]'))
    observed = era5['F'][rows][:, keep_lat][:, :, keep_lon]
    r = float(np.corrcoef((forecast - forecast.mean(0)).ravel(), (observed - observed.mean(0)).ravel())[0, 1])
    assert r > .8, r
    return f'jour 1 contre ERA5: r anomalies {r:.3f}'


s2s.extract(model, 't2mW', MEMBERS, fields='levtype=sfc, param=167', names=['t2m'],
            steps='/'.join(f'{24 * i}-{24 * (i + 1)}' for i in range(32)), area='80/-180/20/0',
            first_day=1, shape=(32, 41, 121), check=check, offsets={'t2m': 270.})
