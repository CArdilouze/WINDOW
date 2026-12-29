"""Do the results depend on how winter and spring are defined? (2025 versions, Fig. S8)

The article compares starts from 10 January-10 March and 1 April-20 May. Two divisions without
a gap are added. For each, prints winter, spring and their difference (paired bootstrap over
years) for the skill at weeks 3+4 and for the link from western Siberia to East Asia.

Usage: decoupage_saisons.py <model>
"""
import sys

import numpy as np
import pandas as pd
import xarray as xr

sys.path.insert(0, '/home/tow/WINDOW/SCRIPTS/ARTICLE')
from article_tools import DATA, SEASONS, anomalies, by_year, fmt_ci, in_season, load_era5_regions, mmdd, pooled_corr, window_mean

DIVISIONS = {'article': (SEASONS['hiver'], SEASONS['printemps']),
             'moities': (('0101', '0315'), ('0316', '0531')),
             'calendrier': (('0101', '0331'), ('0401', '0531'))}
model = sys.argv[1]
era5, era5_dates = load_era5_regions()
forecast = xr.open_dataset(f'{DATA}reg_{model}_v2025.nc').sortby('init')
starts = pd.DatetimeIndex(forecast.init.values)
years = np.unique(starts.year)
md = mmdd(starts[starts.year == years[1]])
samples = np.random.default_rng(0).integers(0, len(years), (5000, len(years)))

prepare = lambda v: anomalies(by_year(v, starts, years).astype('f8'), years)
fc = lambda region, d0, d1: prepare(forecast[region].transpose('init', 'day').sel(day=slice(d0, d1)).mean('day').values)
obs = lambda region, d0, d1: prepare(window_mean(era5[region].values, era5_dates, starts, d0 - 1, d1 - 1))
standard = lambda x: x / x.std(0)

pairs = {f'skill {region}': (standard(fc(region, 19, 32)), standard(obs(region, 19, 32))) for region in ('boite', 'Eurasie')}
pairs['Siberie prevue / boite observee'] = fc('SibOcc', 12, 18), obs('boite', 19, 32)
pairs['Siberie observee / boite observee'] = obs('SibOcc', 12, 18), obs('boite', 19, 32)

for division, seasons in DIVISIONS.items():
    inits = [in_season(md, limits) for limits in seasons]
    print(f'== {model} {division} : ' + ' | '.join(f'{a}-{b} ({k.sum()} inits)' for (a, b), k in zip(seasons, inits)))
    for name, (x, y) in pairs.items():
        (w, w_boot), (s, s_boot) = ((pooled_corr(x[:, k], y[:, k]), pooled_corr(x[:, k], y[:, k], samples)) for k in inits)
        print(f'  {name:34s} hiver {w:+.2f} {fmt_ci(w_boot)} printemps {s:+.2f} {fmt_ci(s_boot)} '
              f'ecart {w - s:+.2f} {fmt_ci(w_boot - s_boot)}')
