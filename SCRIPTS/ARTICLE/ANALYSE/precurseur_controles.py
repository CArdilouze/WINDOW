"""Is western Siberia more than large-scale persistence for East Asia? Control tests.

Target: 2 m temperature of East Asia at days 19-32, winter and spring start dates.
* era5: weekly start dates, 1980-2024.
  - Partial correlation of western Siberia given East Asia in the same window, for three
    windows (days 12-18, 9-15 and 7-13; the last leaves five days before the target).
  - Reverse link: East Asia -> later western Siberia, given western Siberia.
  - Comparison with 15 x 40 degree boxes slid over 20-80N, 0-200E.
* <model>: ensemble mean of the 2025 version. Skill once the part linked to western Siberia,
  to East Asia itself (days 12-18), or to both, is removed from forecast and
  observation (regressions fitted without the year they are applied to).

ERA5 comes from the 3 degree blocks, so correlations differ slightly from lien_siberie_boite.py.
Usage: precurseur_controles.py <era5|model>
"""
import sys

import numpy as np
import pandas as pd
import xarray as xr

sys.path.insert(0, '/home/tow/WINDOW/SCRIPTS/ARTICLE')
from article_tools import DATA, NE_ASIA, SEASONS, W_SIBERIA, anomalies, box_weights, by_year, fmt_ci, in_season, load_era5_3deg, mmdd, pooled_corr, window_mean

N_BOOT = 3000
TARGET, WINDOWS = (18, 31), ((11, 17), (8, 14), (6, 12))              # days after the start date
CONTROLS = [(a, a + 15, b, b + 40) for a in range(20, 66, 5) for b in range(0, 161, 10)]
source = sys.argv[1]
rng = np.random.default_rng(0)
era5, era5_dates, lat, lon = load_era5_3deg('t2m')

if source == 'era5':
    years = np.arange(1980, 2025)
    start_md = [d for a, b in (('0114', '0310'), SEASONS['printemps'])
                for d in pd.date_range(f'2001-{a[:2]}-{a[2:]}', f'2001-{b[:2]}-{b[2:]}', freq='7D').strftime('%m-%d')]
    starts = pd.DatetimeIndex([f'{y}-{d}' for y in years for d in start_md])
else:
    forecast = xr.open_dataset(f'{DATA}s2s_t2m_{source}_v2025.nc').t2m.sortby('init').transpose('init', 'day', 'lat', 'lon')
    starts = pd.DatetimeIndex(forecast.init.values)
    years = np.unique(starts.year)
md = mmdd(starts[starts.year == years[1]])
samples = rng.integers(0, len(years), (N_BOOT, len(years)))


def box_mean(fields, lat, lon, box):
    """Area-weighted mean over a box (init, ...)."""
    return np.tensordot(fields, box_weights(lat, lon, box, True), ((-2, -1), (0, 1)))


def standardise(series, inits):
    """Anomalies (year, init) of a season, divided by their standard deviation for each start date."""
    x = anomalies(by_year(series, starts, years).astype('f8'), years)
    return (x / x.std(0))[:, inits]


def without(y, *predictors):
    """y minus its regression on the predictors, all years pooled."""
    X = np.stack(predictors, -1).reshape(-1, len(predictors))
    return y - (X @ np.linalg.lstsq(X, y.ravel(), rcond=None)[0]).reshape(y.shape)


def without_cv(y, *predictors):
    """Same, with coefficients fitted without the year they are applied to."""
    X, out = np.stack(predictors, -1), np.empty_like(y)
    for k in range(len(y)):
        train = np.arange(len(y)) != k
        A = X[train].reshape(-1, X.shape[-1])
        out[k] = y[k] - X[k] @ np.linalg.lstsq(A, y[train].ravel(), rcond=None)[0]
    return out


def show(x, y):
    return f'{pooled_corr(x, y):+.2f} {fmt_ci(pooled_corr(x, y, samples))}'


observed = {w: window_mean(era5, era5_dates, starts, *w) for w in WINDOWS + (TARGET,)}

for season, limits in SEASONS.items():
    inits = in_season(md, limits)
    obs = lambda window, box: standardise(box_mean(observed[window], lat, lon, box), inits)
    target = obs(TARGET, NE_ASIA)
    print(f'== {source} {years[0]}-{years[-1]} n={len(years)} {season}, {inits.sum()} inits')

    if source == 'era5':
        siberia_later = obs(TARGET, W_SIBERIA)
        for w in WINDOWS:
            siberia, local = obs(w, W_SIBERIA), obs(w, NE_ASIA)
            print(f'  J{w[0] + 1}-{w[1] + 1} : SO {show(siberia, target)} | propre {show(local, target)}'
                  f' | SO sachant propre {show(without(siberia, local), without(target, local))}'
                  f' | sens inverse, boite sachant SO {show(without(local, siberia), without(siberia_later, siberia))}')
        r = np.array([abs(pooled_corr(obs(WINDOWS[0], box), target)) for box in CONTROLS])
        reference = abs(pooled_corr(obs(WINDOWS[0], W_SIBERIA), target))
        outside = np.array([a1 <= NE_ASIA[0] or a0 >= NE_ASIA[1] or b1 <= NE_ASIA[2] or b0 >= NE_ASIA[3]
                            for a0, a1, b0, b1 in CONTROLS])
        best = [f'{CONTROLS[i]} {r[i]:.2f}' for i in np.argsort(-r)[:3]]
        print(f'  zones temoins : |r| de SO depasse {100 * (r < reference).mean():.0f} % des {len(r)} zones, '
              f'{100 * (r[outside] < reference).mean():.0f} % des {outside.sum()} hors de la boite ; meilleures ' + ', '.join(best))
    else:
        fc_lat, fc_lon = forecast.lat.values, forecast.lon.values
        fc = lambda w, box: standardise(
            box_mean(forecast.sel(day=slice(w[0] + 1, w[1] + 1)).mean('day').values, fc_lat, fc_lon, box), inits)
        predicted = fc(TARGET, NE_ASIA)
        siberia, local = obs(WINDOWS[0], W_SIBERIA), obs(WINDOWS[0], NE_ASIA)
        siberia_fc, local_fc = fc(WINDOWS[0], W_SIBERIA), fc(WINDOWS[0], NE_ASIA)
        pairs = {'skill': (target, predicted),
                 'sans SO': (without_cv(target, siberia), without_cv(predicted, siberia_fc)),
                 'sans propre': (without_cv(target, local), without_cv(predicted, local_fc)),
                 'sans les deux': (without_cv(target, local, siberia), without_cv(predicted, local_fc, siberia_fc))}
        print('  ' + ' | '.join(f'{name} {show(*p)}' for name, p in pairs.items()))
        for name in ('sans SO', 'sans propre'):
            a, b = pairs[name], pairs['skill']
            print(f'  effet du retrait, {name} : {pooled_corr(*a) - pooled_corr(*b):+.2f} '
                  f'{fmt_ci(pooled_corr(*a, samples) - pooled_corr(*b, samples))}')
        a, b = pairs['sans les deux'], pairs['sans propre']
        print(f'  effet du retrait de SO, une fois propre retiree : {pooled_corr(*a) - pooled_corr(*b):+.2f} '
              f'{fmt_ci(pooled_corr(*a, samples) - pooled_corr(*b, samples))}')
