"""Daily 2 m temperature of the individual members, Eurasia (20-80N, 0-200E), days 1-32.

Usage: s2s_t2m_membres.py <model>    (run s2s_t2m_recent.py first)
Output: /hpcperm/tow/S2S_MEMBRES/t2m_<model>_v2025_NN.nc
"""
import sys

import xarray as xr

sys.path.insert(0, '/home/tow/WINDOW/SCRIPTS/ARTICLE')
from article_tools import DATA, MEMBERS
import s2s_tools as s2s

model = sys.argv[1]
reference = xr.open_dataset(f'{DATA}s2s_t2m_{model}_v2025.nc').t2m


def check(ds):
    """The mean of the members must match the ensemble mean extracted separately."""
    gap = float(abs(ds.t2m.mean('number') - reference.sel(init=ds.init)).max())
    assert gap < .02, gap
    return f'ecart max a la moyenne deja extraite {gap:.4f} K'


s2s.extract(model, 't2m', MEMBERS, fields='levtype=sfc, param=167', names=['t2m'],
            steps='/'.join(f'{24 * i}-{24 * (i + 1)}' for i in range(32)), area='80/0/20/200',
            first_day=1, shape=(32, 41, 134), check=check, offsets={'t2m': 270.})
