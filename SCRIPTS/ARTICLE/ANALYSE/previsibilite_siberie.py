"""How well, and why, is western Siberian temperature predicted at days 12-18?

2025 versions, 2 m temperature, East Asia shown for comparison. For each season:
* skill of the 11-member mean; actual skill of 10 members and potential predictability;
* persistence: correlation of the region's own ERA5 temperature in the week before the start date
  with the observed temperature at days 12-18;
* skill once this initial temperature is removed from forecast and observation (regression fitted
  without the year it is applied to).
The share linked to the initial large-scale mode is in mode_initial.py.

Usage: previsibilite_siberie.py    (after previsibilite_potentielle.py)
"""
import sys

import numpy as np
import pandas as pd
import xarray as xr

sys.path.insert(0, '/home/tow/WINDOW/SCRIPTS/ARTICLE')
from article_tools import DATA, MODELS, SEASONS, anomalies, by_year, fmt_ci, in_season, load_era5_regions, mmdd, pooled_corr, window_mean

N_BOOT = 3000
rng = np.random.default_rng(0)
era5, era5_dates = load_era5_regions()


def without(y, x):
    out = np.empty_like(y)
    for k in range(len(y)):
        other = np.arange(len(y)) != k
        out[k] = y[k] - x[k] * (x[other] * y[other]).sum() / (x[other] ** 2).sum()
    return out


for model in MODELS:
    members = xr.open_dataset(f'{DATA}mem_{model}.nc').load().transpose('init', 'number', 'day')
    starts = pd.DatetimeIndex(members.init.values)
    years = np.unique(starts.year)
    md = mmdd(starts[starts.year == years[0]])
    samples = rng.integers(0, len(years), (N_BOOT, len(years)))

    def show(value, boot):
        return f'{value:+.2f} {fmt_ci(boot)}'

    for region in ('SibOcc', 'boite'):
        kept = {}
        for season, limits in SEASONS.items():
            inits = in_season(md, limits)

            def prepare(v):
                x = anomalies(by_year(v, starts, years).astype('f8'), years)
                return (x / x.std(0))[:, inits]

            obs = lambda d0, d1: prepare(window_mean(era5[region].values, era5_dates, starts, d0, d1))
            target, initial = obs(12, 18), obs(-7, -1)
            each = members[region].sel(day=slice(13, 19)).mean('day').values
            mean = prepare(each.mean(1))
            corr = lambda x, y: np.r_[pooled_corr(x, y), pooled_corr(x, y, samples)]
            skill, persistence = corr(mean, target), corr(initial, target)
            rest = corr(without(mean, initial), without(target, initial))
            actual, potential = [], []
            for k in range(each.shape[1]):
                others = prepare(np.delete(each, k, 1).mean(1))
                actual.append(corr(others, target))
                potential.append(corr(others, prepare(each[:, k])))
            actual, potential = np.mean(actual, 0), np.mean(potential, 0)
            kept[season] = skill
            text = lambda c: show(c[0], c[1:])
            print(f'{model} {region} J+12-18 {season:9s} : skill {text(skill)} | persistance {text(persistence)} '
                  f'| skill - persistance {text(skill - persistence)} | sans etat initial {text(rest)} '
                  f'effet {text(rest - skill)} | 10 membres {text(actual)} potentiel {text(potential)} '
                  f'reel - potentiel {text(actual - potential)}')
        gap = kept['hiver'] - kept['printemps']
        print(f'{model} {region} : skill hiver - printemps {show(gap[0], gap[1:])}')
