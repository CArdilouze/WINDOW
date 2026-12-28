"""Wind swap: advection of the temperature anomaly of one season by the mean wind of the other.

Tells whether the winter-spring contrast comes from the mean wind or from the shape of the
anomaly. Same data and method as bilan_era5.py, lags -3 to +10 days.

Usage: echange_vents.py
"""
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, '/home/tow/WINDOW/SCRIPTS/ARTICLE')
from article_tools import INDEX_SEASONS, MAX_OROGRAPHY, NE_ASIA, SECONDS_PER_DAY, Gradient, box_weights, era5_region_by_day, in_box, load_era5_850, load_orography, smooth_climatology, ci95_np

rng = np.random.default_rng(0)
years = np.arange(1979, 2025)
n_years = len(years)
fields, lat, lon = load_era5_850(('u', 'v', 't850'), years)
n_days = fields['u'].shape[1]
u_clim, v_clim = (smooth_climatology(fields[n].mean(0)) for n in 'uv')
T_an = fields['t850'] - smooth_climatology(fields['t850'].mean(0))
grad = Gradient(lat)

box = box_weights(lat, lon, NE_ASIA, load_orography(lat, lon) < MAX_OROGRAPHY)
kept = 100 * (box > 0).sum() / in_box(lat, lon, NE_ASIA).sum()
print(f'== echange ; mailles de la boite gardees {kept:.0f} %')

siberia = era5_region_by_day('SibOcc', years, n_days)
dates = pd.date_range('2001-01-01', periods=n_days)
calendar = dates.strftime('%m%d')
samples = rng.integers(0, n_years, (1000, n_years))

# --- Anomaly pattern (regression sums by year) and mean wind of each season
patterns = {}
for season, (first, last) in INDEX_SEASONS.items():
    centres = np.where((calendar >= first) & (calendar <= last))[0][::4]
    index = np.stack([siberia[:, c - 3:c + 4].mean(1) for c in centres], 1)
    index /= index.std()
    num = np.zeros((n_years, len(lat), len(lon)))
    for k, c in enumerate(centres):
        num += index[:, k][:, None, None] * T_an[:, c - 3:c + 11].mean(1)
    window_mean = lambda x: np.mean([x[c - 3:c + 11].mean(0) for c in centres], 0)
    patterns[season] = dict(num=num, den=(index ** 2).sum(1), u=window_mean(u_clim), v=window_mean(v_clim))

# --- All combinations of anomaly and wind
for anomaly in patterns:
    num, den = patterns[anomaly]['num'], patterns[anomaly]['den']

    def show(x):
        low, high = ci95_np(x[samples].sum(1) / den[samples].sum(1))
        return f'{x.sum() / den.sum():+.2f} [{low:+.2f} {high:+.2f}]'

    for wind in patterns:
        zonal = (-(patterns[wind]['u'] * grad.x(num)) * SECONDS_PER_DAY * box).sum((-1, -2))
        merid = (-(patterns[wind]['v'] * grad.y(num)) * SECONDS_PER_DAY * box).sum((-1, -2))
        print(f"  anomalie T' de {anomaly:9s} x vent moyen de {wind:9s} : total {show(zonal + merid)} K/j ; "
              f'zonal {show(zonal)} merid. {show(merid)}')

print('  vent moyen 850 sur la boite (u, v m/s), 1er et 15 du mois : '
      + ' '.join(f'{dates[c]:%d/%m} {(u_clim[c] * box).sum():.1f},{(v_clim[c] * box).sum():.1f}'
                 for c in np.where(np.isin(dates.day, (1, 15)))[0]))
