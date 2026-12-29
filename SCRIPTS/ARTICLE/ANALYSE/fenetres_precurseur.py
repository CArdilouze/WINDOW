"""Why the precursor window is days 12-18: link of earlier windows with East Asia at weeks 3+4 (Sect. 3.2).

ERA5 1980-2024, every day of each season used as a start date (as for Fig. 3). For 7-day
windows from the week before the start to days 12-18, prints the correlation
with East Asia at days 19-32 of: 1. the highest grid cell of the Fig. 3 map; 2. East Asia
itself, western Siberia, and western Siberia given East Asia (partial correlation).

Usage: fenetres_precurseur.py
"""
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, '/home/tow/WINDOW/SCRIPTS/ARTICLE')
from article_tools import (SEASONS, acc, ci95_text, detrend, era5_3deg, load_era5_regions, mmdd, resample_years,
                           split_years, start_dates, window_means)

YEARS = np.arange(1980, 2025)
WINDOWS = ((-7, -1), (0, 6), (4, 10), (11, 17))        # days after the start date: week before, days 1-7, 5-11, 12-18
DIMS = ('year', 'n')
sample = resample_years(len(YEARS), 2000, np.random.default_rng(0))
regional, _ = load_era5_regions()
t2m = era5_3deg('t2m')
t2m = t2m.sel(lat=t2m.lat[(t2m.lat >= 21) & (t2m.lat <= 79)], lon=t2m.lon[t2m.lon <= 180])     # domain of Fig. 3

for season, limits in SEASONS.items():
    days = [md for md in mmdd(pd.date_range('2001-01-01', '2001-05-31')) if limits[0] <= md <= limits[1]]
    starts = start_dates([f'{y}-{md[:2]}-{md[2:]}' for y in YEARS for md in days])

    def window(daily, d0, d1):
        """Anomalies (year, n, ...) of the mean from start + d0 to + d1, standardised at each start date."""
        x = detrend(split_years(window_means(daily, starts, d0, d1)))
        return x / x.std('year')

    target = window(regional.boite, 18, 31)
    print(f'== {season} : correlation avec la boite a J19..J32')
    for d0, d1 in WINDOWS:
        # 1. Highest grid cell of the map
        r = acc(window(t2m, d0, d1), target, DIMS)
        peak = r.argmax(...)
        text = (f'  J{d0:+d}..J{d1:+d} : maille max {float(r.max()):.2f} '
                f'({float(r.lat[peak["lat"]]):.0f}N {float(r.lon[peak["lon"]]):.0f}E)')

        # 2. Regional means, and partial correlation of western Siberia given East Asia
        siberia, own = window(regional.SibOcc, d0, d1), window(regional.boite, d0, d1)

        def partial(s=None):
            a, b, c = (acc(x, y, DIMS, s) for x, y in ((siberia, target), (own, target), (siberia, own)))
            return (a - b * c) / np.sqrt((1 - b ** 2) * (1 - c ** 2))

        for label, value, boot in (('boite', acc(own, target, DIMS), acc(own, target, DIMS, sample)),
                                   ('SO', acc(siberia, target, DIMS), acc(siberia, target, DIMS, sample)),
                                   ('SO sachant boite', partial(), partial(sample))):
            text += f' | {label} {float(value):+.2f} {ci95_text(boot)}'
        print(text)
