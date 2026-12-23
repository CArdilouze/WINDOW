"""Potential predictability ("perfect model") against actual skill at weeks 3+4.

* Actual skill: mean of 10 members (each member withheld in turn) against ERA5.
* Potential predictability: the same mean against the withheld member.
* S/T: predictable share of the interannual variance, i.e. variance of the ensemble mean
  corrected for sampling noise, over the total variance.
* Links with precursors use individual members, which are comparable with observations
  (unlike the ensemble mean).

Usage: previsibilite_potentielle.py <model>
Also writes DATA/ARTICLE/mem_<model>.nc (regional means of each member), used by the figures.
"""
import glob
import os
import sys

import numpy as np
import pandas as pd
import xarray as xr

sys.path.insert(0, '/home/tow/WINDOW/SCRIPTS/ARTICLE')
from article_tools import DATA, EURASIA, MEMBERS, NE_ASIA, SEASONS, W_SIBERIA, anomalies, by_year, fmt_ci, in_season, load_era5_regions, mmdd, pooled_corr, region_mean

N_BOOT, N_MEMBERS = 3000, 11
REGIONS = {'boite': NE_ASIA, 'Eurasie': EURASIA, 'SibOcc': W_SIBERIA}
model = sys.argv[1]
rng = np.random.default_rng(0)

# --- Regional means of each member (computed once)
path = f'{DATA}mem_{model}.nc'
if not os.path.exists(path):
    parts = []
    for name in sorted(glob.glob(f'{MEMBERS}t2m_{model}_v2025_*.nc')):
        t2m = xr.open_dataset(name).t2m.load()
        parts.append(xr.Dataset({region: region_mean(t2m, box) for region, box in REGIONS.items()}))
    xr.concat(parts, 'init').sortby('init').transpose('init', 'number', 'day').to_netcdf(path)
members = xr.open_dataset(path).load()
starts = pd.DatetimeIndex(members.init.values)
assert starts.is_unique and not any(bool(members[k].isnull().any()) for k in members)
all_years = np.unique(starts.year)
md = mmdd(starts[starts.year == all_years[1]])

era5, era5_dates = load_era5_regions()
rows = era5_dates.get_indexer(starts)


def observed(region, d0, d1):
    """ERA5 mean from start date + d0 to + d1 (init)."""
    return np.array([era5[region].values[i + d0:i + d1 + 1].mean() for i in rows])


def forecast(region, d0, d1):
    """Member means over the same days (init, member)."""
    return members[region].sel(day=slice(d0 + 1, d1 + 1)).mean('day').values


def analyse(years, region):
    """Print skill, potential predictability and precursor links for one region and period."""
    n_years = len(years)
    prepare = lambda v, inits: anomalies(by_year(v, starts, years)[:, inits], years)
    member_std = lambda p: np.sqrt((p ** 2).mean((0, 2)))       # per start date
    per_member = lambda x: np.repeat(x[..., None], N_MEMBERS, 2)
    print(f'\n== {model} {years[0]}-{years[-1]} n={n_years} {region}')
    result = {}

    for label, limits in (('plateau', SEASONS['hiver']), ('printemps', SEASONS['printemps'])):
        inits = in_season(md, limits)
        o, p = prepare(observed(region, 19, 31), inits), prepare(forecast(region, 19, 31), inits)
        o_std, p_std = o.std(0), member_std(p)
        o, p = o / o_std, p / p_std[None, :, None]
        others = (p.sum(2, keepdims=True) - p) / (N_MEMBERS - 1)        # mean without member m

        actual, potential = pooled_corr(others, per_member(o)), pooled_corr(others, p)
        actual_boot = pooled_corr(others, per_member(o), samples)
        potential_boot = pooled_corr(others, p, samples)
        result[label] = actual, potential, actual_boot, potential_boot

        var_mean = (p.mean(2) ** 2).mean()
        var_within = ((p - p.mean(2, keepdims=True)) ** 2).sum() / (p.shape[0] * p.shape[1] * (N_MEMBERS - 1))
        signal = var_mean - var_within / N_MEMBERS
        share = signal / (signal + var_within)
        print(f'  {label:9s} skill reel {actual:+.2f} {fmt_ci(actual_boot)} | potentiel {potential:+.2f} '
              f'{fmt_ci(potential_boot)} | reel-potentiel {actual - potential:+.2f} '
              f'{fmt_ci(actual_boot - potential_boot)} | S/T {share:.2f} | '
              f'ecart-type obs {o_std.mean():.2f} K, membre {p_std.mean():.2f} K')

        # Links between a precursor at days 12-18 and the target
        for name, source in (('SibOcc J12-18', 'SibOcc'), ('propre J12-18', region)):
            x, xp = prepare(observed(source, 12, 18), inits), prepare(forecast(source, 12, 18), inits)
            x, xp = x / x.std(0), xp / member_std(xp)[None, :, None]
            each = np.array([pooled_corr(xp[..., m], p[..., m]) for m in range(N_MEMBERS)])
            gap = pooled_corr(xp, p, samples) - pooled_corr(x, o, samples)
            print(f'      {name} -> cible : obs {pooled_corr(x, o):+.2f} {fmt_ci(pooled_corr(x, o, samples))} | '
                  f'membres individuels {each.mean():+.2f} (min {each.min():+.2f} max {each.max():+.2f}) | '
                  f'membres-obs {fmt_ci(gap)} | moy. ens. {pooled_corr(xp.mean(2), p.mean(2)):+.2f}')

        # Persistence of the observed anomaly of the 30 days before the start
        x = prepare(observed(region, -30, -1), inits)
        x = x / x.std(0)
        gap = pooled_corr(per_member(x), p, samples) - pooled_corr(x, o, samples)
        print(f'      persistance 30j -> cible : obs {pooled_corr(x, o):+.2f} | membres individuels '
              f'{pooled_corr(per_member(x), p):+.2f} | membres-obs {fmt_ci(gap)}')

    w, s = result['plateau'], result['printemps']
    actual_drop, potential_drop = w[2] - s[2], w[3] - s[3]
    print(f'  CHUTE plateau-printemps : reel {w[0] - s[0]:+.2f} {fmt_ci(actual_drop)} | potentiel '
          f'{w[1] - s[1]:+.2f} {fmt_ci(potential_drop)} | chute reelle - potentielle '
          f'{fmt_ci(actual_drop - potential_drop)}')


for years in (all_years, np.arange(2005, 2021)):                        # full period, common period
    samples = rng.integers(0, len(years), (N_BOOT, len(years)))         # shared by both regions
    for region in ('boite', 'Eurasie'):
        analyse(years, region)
