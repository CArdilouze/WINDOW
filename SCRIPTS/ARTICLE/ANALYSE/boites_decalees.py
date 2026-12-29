"""Why the western Siberian box stops at 100E, west of the maximum of Fig. 3a (Sect. 3.2).

15 x 40 degree boxes (50-65N) are shifted in longitude, from 40-80E to 105-145E.
* era5: weekly start dates, 1980-2024 (as in precurseur_controles.py). For precursors at days
  12-18 and 7-13: share of the box inside East Asia, correlation with East Asia at days 19-32,
  with East Asia in the same window, partial correlation given East Asia in the same window,
  and differences from western Siberia (60-100E).
* <model>: correlation of the box forecast for days 12-18 (ensemble mean, 2025 version) with
  East Asia observed at days 19-32.

Series are standardised for each start date, so values differ slightly from lien_siberie_boite.py.
Usage: boites_decalees.py <era5|model>
"""
import sys

import numpy as np
import pandas as pd
import xarray as xr

sys.path.insert(0, '/home/tow/WINDOW/SCRIPTS/ARTICLE')
from article_tools import (DATA, NE_ASIA, SEASONS, anomalies, box_weights, by_year, fmt_ci, in_season, load_era5_3deg,
                           mmdd, pooled_corr, window_mean)

N_BOOT = 3000
TARGET, WINDOWS = (18, 31), ((11, 17), (6, 12))                       # days after the start date
BOXES = [(50, 65, west, west + 40) for west in (40, 50, 60, 70, 80, 90, 105)]
REFERENCE = BOXES[2]                                                                # western Siberia
source = sys.argv[1]
era5, era5_dates, lat, lon = load_era5_3deg('t2m')

if source == 'era5':
    years = np.arange(1980, 2025)
    start_md = [d for a, b in (('01-14', '03-10'), ('04-01', '05-20'))
                for d in pd.date_range(f'2001-{a}', f'2001-{b}', freq='7D').strftime('%m-%d')]
    starts = pd.DatetimeIndex([f'{y}-{d}' for y in years for d in start_md])
else:
    forecast = xr.open_dataset(f'{DATA}s2s_t2m_{source}_v2025.nc').t2m.sortby('init').transpose('init', 'day', 'lat', 'lon')
    starts = pd.DatetimeIndex(forecast.init.values)
    years = np.unique(starts.year)
md = mmdd(starts[starts.year == years[1]])
samples = np.random.default_rng(0).integers(0, len(years), (N_BOOT, len(years)))


def index(fields, lat, lon, box, inits):
    """Box-mean anomalies (year, init) of a season, divided by their standard deviation for each start date."""
    series = np.tensordot(fields, box_weights(lat, lon, box, True), ((-2, -1), (0, 1)))
    x = anomalies(by_year(series, starts, years).astype('f8'), years)
    return (x / x.std(0))[:, inits]


def partial(xt, ct, xc):
    """Partial correlation of x and t given c."""
    return (xt - ct * xc) / np.sqrt((1 - ct ** 2) * (1 - xc ** 2))


observed = {w: window_mean(era5, era5_dates, starts, *w) for w in WINDOWS + (TARGET,)}
in_target = box_weights(lat, lon, NE_ASIA, True) > 0

for season, limits in SEASONS.items():
    inits = in_season(md, limits)
    target = index(observed[TARGET], lat, lon, NE_ASIA, inits)
    print(f'== {source} {years[0]}-{years[-1]} {season}, {inits.sum()} inits')

    if source != 'era5':
        predicted = forecast.sel(day=slice(WINDOWS[0][0] + 1, WINDOWS[0][1] + 1)).mean('day').values
        for box in BOXES:
            x = index(predicted, forecast.lat.values, forecast.lon.values, box, inits)
            print(f'  {box[2]}-{box[3]}E : prevue J12-18 -> cible obs {pooled_corr(x, target):+.2f} '
                  f'{fmt_ci(pooled_corr(x, target, samples))}')
        continue

    for w in WINDOWS:
        local = index(observed[w], lat, lon, NE_ASIA, inits)
        stats = {}
        for box in BOXES:
            x = index(observed[w], lat, lon, box, inits)
            r, boot = ([pooled_corr(a, b, *s) for a, b in ((x, target), (local, target), (x, local))] for s in ((), (samples,)))
            stats[box] = (r[0], boot[0], partial(*r), partial(*boot), r[2])
        r0, b0, p0, q0, _ = stats[REFERENCE]
        for box, (r, b, p, q, same) in stats.items():
            weights = box_weights(lat, lon, box, True)
            print(f'  J{w[0] + 1}-{w[1] + 1} {box[2]}-{box[3]}E : dans la cible {weights[in_target].sum() / weights.sum():.0%}'
                  f' | r {r:+.2f} {fmt_ci(b)} | avec la cible, meme fenetre {same:+.2f} | sachant la cible {p:+.2f} {fmt_ci(q)}'
                  f' | ecart a SO : r {r - r0:+.2f} {fmt_ci(b - b0)}, partiel {p - p0:+.2f} {fmt_ci(q - q0)}')
