"""Ensemble-mean daily 2 m temperature of the re-forecasts (Eurasia, days 1-32).

Usage: s2s_t2m_recent.py <model>
Output: DATA/ARTICLE/s2s_t2m_<model>_v2025.nc (init, day, lat, lon); overwritten if present.
"""
import os
import sys
import tempfile

import numpy as np
import xarray as xr

sys.path.insert(0, '/home/tow/WINDOW/SCRIPTS/ARTICLE')
from article_tools import DATA, NE_ASIA, region_mean
import s2s_tools as s2s

model = sys.argv[1]
STEPS = '/'.join(f'{24 * i}-{24 * (i + 1)}' for i in range(32))     # daily means

means, starts_all = [], []
with tempfile.TemporaryDirectory(dir=os.environ.get('TMPDIR')) as tmp:
    for k, (version, starts) in enumerate(s2s.requests(model)):
        grib = f'{tmp}/{k}.grib'
        s2s.retrieve(model, version, starts, grib, 'levtype=sfc, param=167', STEPS, '80/0/20/200')
        t2m = s2s.read_members(grib, ['t2m'], first_day=1).t2m
        os.remove(grib)
        assert t2m.sizes['init'] == len(starts) and t2m.sizes['number'] == s2s.N_MEMBERS and t2m.sizes['day'] == 32
        assert not bool(t2m.isnull().any())
        means.append(t2m.mean('number'))
        starts_all += starts
        print(version, len(starts), 'inits', flush=True)

t2m = xr.concat(means, 'init').sortby('init')
assert (t2m.init.values == np.array(sorted(starts_all), dtype='datetime64[ns]')).all()
t2m.astype('float32').to_dataset(name='t2m').to_netcdf(f'{DATA}s2s_t2m_{model}_v2025.nc')
print('ok', dict(t2m.sizes), f'East Asia mean {float(region_mean(t2m, NE_ASIA).mean()):.1f} K')
