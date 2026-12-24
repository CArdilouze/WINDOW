"""Speed of the winter western Siberian anomaly in ERA5, against the mean wind (850 hPa).

Same regressions as bilan_era5.py (T' and advection terms on the Siberian index), kept as maps.
1. Eastward speed c of the 40-60N mean, 75-130E: least-squares fit of dT'/dt = -c dT'/dx, for
   the observed tendency and for each advection term (the speed that this term alone would give).
2. Centre of the anomaly (mean position of points above half the maximum, 35-65N, 60-150E).

The timing of the maximum at each longitude is not a good measure: it also depends on how the
broad anomaly grows and decays, and gives about 6 m/s.

Usage: vitesse_anomalie.py    (about one minute)
"""
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, '/home/tow/WINDOW/SCRIPTS/ARTICLE')
from article_tools import EARTH_RADIUS, INDEX_SEASONS, MAX_OROGRAPHY, SECONDS_PER_DAY, Gradient, era5_region_by_day, load_era5_850, load_orography, smooth_climatology

years = np.arange(1979, 2025)
LAGS = np.arange(-6, 13)
fields, lat, lon = load_era5_850(('t850', 'u', 'v'), years)
n_days = fields['u'].shape[1]
clim = {n: smooth_climatology(x.mean(0)) for n, x in fields.items()}
T_an, u_an, v_an = (fields[n] - clim[n] for n in ('t850', 'u', 'v'))
grad = Gradient(lat)
Tx_clim, Ty_clim = grad.x(clim['t850']), grad.y(clim['t850'])
low = load_orography(lat, lon) < MAX_OROGRAPHY
cos_lat = np.cos(np.deg2rad(lat))[:, None]

# --- Siberian index, as in bilan_era5.py
calendar = pd.date_range('2001-01-01', periods=n_days).strftime('%m%d')
first, last = INDEX_SEASONS['hiver']
centres = np.where((calendar >= first) & (calendar <= last))[0][::4]
siberia = era5_region_by_day('SibOcc', years, n_days)
index = np.stack([siberia[:, c - 3:c + 4].mean(1) for c in centres], 1)
index /= index.std()


def regress(field_of_day):
    """Regression map (lag, lat, lon) of a field given by calendar day (year, lat, lon)."""
    return np.array([sum(np.tensordot(index[:, k], field_of_day(c + lag), (0, 0)) for k, c in enumerate(centres))
                     for lag in LAGS]) / (index ** 2).sum()


T = regress(lambda d: T_an[:, d])
advection = {'vent moyen zonal': regress(lambda d: -clim['u'][d] * grad.x(T_an[:, d])),
             'vent moyen meridien': regress(lambda d: -clim['v'][d] * grad.y(T_an[:, d])),
             'vent anormal': regress(lambda d: -(u_an[:, d] * Tx_clim[d] + v_an[:, d] * Ty_clim[d]))}
advection['vent moyen'] = advection['vent moyen zonal'] + advection['vent moyen meridien']

# --- 1. Eastward speed of the 40-60N mean
weights = ((lat >= 40) & (lat <= 60))[:, None] * low * cos_lat
band = lambda x: (x * weights).sum(1) / np.maximum(weights.sum(0), 1e-9)
path = (lon >= 75) & (lon <= 130)
profile = band(T)
slope = np.gradient(profile, axis=1) / (EARTH_RADIUS * np.cos(np.deg2rad(50)) * np.deg2rad(1.5))
rates = {'tendance observee': np.gradient(profile, axis=0) / SECONDS_PER_DAY,
         **{name: band(x) for name, x in advection.items()}}
print('== hiver ; vitesse vers l est (m/s), moyenne 40-60N, 75-130E')
for l0, l1 in ((-3, 3), (4, 10), (-3, 10)):
    part = np.ix_((LAGS >= l0) & (LAGS <= l1), path)
    speeds = {n: -(r[part] * slope[part]).sum() / (slope[part] ** 2).sum() for n, r in rates.items()}
    print(f'  {l0:+d}..{l1:+d} : ' + ' | '.join(f'{n} {s:+.1f}' for n, s in speeds.items()))
peak = LAGS[np.argmax(profile[:, path], 0)]
print(f'  date du maximum a chaque longitude : {np.polyfit(peak, lon[path], 1)[0] * 111.2e3 * np.cos(np.deg2rad(50)) / SECONDS_PER_DAY:+.1f}')
u_path = band(clim['u'][centres])[:, path].mean()
print(f'  vent moyen zonal sur le trajet {u_path:+.1f}')

# --- 2. Centre of the anomaly
domain = ((lat >= 35) & (lat <= 65))[:, None] * ((lon >= 60) & (lon <= 150)) * low
position = {}
for lag in range(-2, 9, 2):
    x = T[LAGS == lag][0] * domain
    w = np.where(x > .5 * x.max(), x, 0) * cos_lat
    position[lag] = (w * lon).sum() / w.sum(), (w * lat[:, None]).sum() / w.sum()
print('== centre de l anomalie : ' + ' '.join(f'J{k:+d} {x:.0f}E {y:.0f}N' for k, (x, y) in position.items()))
lags = np.array(list(position))
x, y = np.array(list(position.values())).T
east = np.polyfit(lags, x, 1)[0] * 111.2e3 * np.cos(np.deg2rad(y.mean())) / SECONDS_PER_DAY
print(f'  vitesse J-2 a J+8 : vers l est {east:+.1f}, vers le nord {np.polyfit(lags, y, 1)[0] * 111.2e3 / SECONDS_PER_DAY:+.1f} m/s')
