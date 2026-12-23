"""Weeks 3+4 skill (anomaly correlation) over Northeast Asia and Eurasia, recent and former versions.

Prints: 1. winter and spring skill and its drop; 2. the same with trends kept;
3. former against recent versions on common years, and recent versions on new years;
4. profiles along the start dates; 5. test of the early-March peak.

Usage: skill_profils.py
"""
import sys

import numpy as np
import pandas as pd
import xarray as xr

sys.path.insert(0, '/home/tow/WINDOW/SCRIPTS/ARTICLE')
from article_tools import DATA, SEASONS, anomalies, by_year, corr_from_sums, corr_sums, fmt_ci, in_season, load_era5_regions, mmdd

N_BOOT = 5000
rng = np.random.default_rng(0)
REGIONS = ('boite', 'Eurasie')
FILES = ('ecmf', 'ecmf_v2025', 'lfpw', 'lfpw_v2025', 'rums', 'rums_v2025', 'ammc')
era5, era5_dates = load_era5_regions()


def load(name):
    """Return years, start dates (MMDD) and {region: (observed, forecast)} as (year, init) arrays."""
    ds = xr.open_dataset(f'{DATA}reg_{name}.nc')
    starts = pd.DatetimeIndex(ds.init.values)
    rows = era5_dates.get_indexer(starts)
    assert (rows >= 0).all() and (era5_dates[rows + 31] - starts == pd.Timedelta(days=31)).all()
    years = np.unique(starts.year)
    data = {}
    for region in REGIONS:
        observed = np.array([era5[region].values[i + 19:i + 32].mean() for i in rows])
        forecast = ds[region].sel(day=slice(20, 32)).mean('day').values
        data[region] = by_year(observed, starts, years), by_year(forecast, starts, years)
    return years, mmdd(starts[starts.year == years[1]]), data


def standardise(x, years, detrend=True):
    """Anomalies divided by their standard deviation, for each start date."""
    x = anomalies(x, years) if detrend else x - x.mean(0)
    return x / x.std(0)


def acc(sums, inits, sample=None):
    """Correlation pooled over start dates; one value per bootstrap sample if given."""
    s = sums[:, inits].sum(1)
    s = s.sum(0) if sample is None else s[sample].sum(1)
    return corr_from_sums(s)


def summary(label, years, md, data, subset=None, detrend=True):
    """Print winter and spring skill, their difference, and the drop of the box relative to Eurasia."""
    keep = np.ones(len(years), bool) if subset is None else np.isin(years, subset)
    years = years[keep]
    sample = rng.integers(0, len(years), (N_BOOT, len(years)))
    winter, spring = (in_season(md, SEASONS[s]) for s in SEASONS)
    sums = {k: corr_sums(standardise(o[keep], years, detrend), standardise(p[keep], years, detrend))
            for k, (o, p) in data.items()}
    text, drop = f'{label:34s} n={len(years):2d}', {}
    for k in sums:
        w, s = acc(sums[k], winter), acc(sums[k], spring)
        w_boot, s_boot = acc(sums[k], winter, sample), acc(sums[k], spring, sample)
        drop[k] = w - s, w_boot - s_boot
        text += (f' | {k}: plat {w:+.2f} {fmt_ci(w_boot)} print {s:+.2f} {fmt_ci(s_boot)} '
                 f'chute {w - s:+.2f} {fmt_ci(w_boot - s_boot)}')
    gap = drop['boite'][0] - drop['Eurasie'][0]
    print(text + f' | chute boite-Eurasie {gap:+.2f} {fmt_ci(drop["boite"][1] - drop["Eurasie"][1])}')
    return sums, sample, md


def multimodel(years):
    """ecmf + lfpw: sum of the standardised forecasts on common years."""
    a, b = datasets['ecmf_v2025'], datasets['lfpw_v2025']
    assert (a[1] == b[1]).all()
    keep_a, keep_b = np.isin(a[0], years), np.isin(b[0], years)
    data = {k: (a[2][k][0][keep_a],
                standardise(a[2][k][1][keep_a], years) + standardise(b[2][k][1][keep_b], years)) for k in REGIONS}
    return years, a[1], data


datasets = {name: load(name) for name in FILES}
common = np.arange(2005, 2025)

print('### 1. Bilan (tendance retiree)')
results = {name: summary(name, *datasets[name]) for name in FILES}
results['mm'] = summary('ecmf+lfpw v2025', *multimodel(common))
summary('lfpw_v2025 2005-2024', *datasets['lfpw_v2025'], subset=common)

print('### 2. Sans retrait de tendance')
for name in ('ecmf_v2025', 'lfpw_v2025', 'rums_v2025'):
    summary(name + ' brut', *datasets[name], detrend=False)

print('### 3. Annees communes ancienne/nouvelle version, puis annees nouvelles')
for m in ('ecmf', 'lfpw', 'rums'):
    former, recent = datasets[m][0], datasets[m + '_v2025'][0]
    shared, new = np.intersect1d(former, recent), np.setdiff1d(recent, former)
    summary(m + ' ancien, communes', *datasets[m], subset=shared)
    summary(m + ' v2025, communes', *datasets[m + '_v2025'], subset=shared)
    summary(m + ' v2025, nouvelles', *datasets[m + '_v2025'], subset=new)

SHOWN = ('ecmf', 'ecmf_v2025', 'lfpw', 'lfpw_v2025', 'mm', 'rums', 'rums_v2025')
print('### 4. Profils, fenetres de 3 inits (* : IC95 > 0)')
for name in SHOWN:
    sums, sample, md = results[name]
    windows = [np.arange(i - 1, i + 2) for i in range(1, len(md) - 1)]
    print(f'{name:20s}', ' '.join(f'{md[w[1]]:>6s}' for w in windows))
    for k in sums:
        star = lambda w: '*' if np.percentile(acc(sums[k], w, sample), 2.5) > 0 else ' '
        print(f'  {k:18s}', ' '.join(f'{acc(sums[k], w):+5.2f}' + star(w) for w in windows))

print('### 5. Pic de debut mars sur la boite : 3 inits centrees sur le 1-6 mars moins le reste du 10/01-20/03')
for name in SHOWN:
    sums, sample, md = results[name]
    centre = int(np.where(md >= '0301')[0][0])
    peak = np.arange(centre - 1, centre + 2)
    rest = np.array([i for i in range(len(md)) if '0110' <= md[i] <= '0320' and i not in peak])
    a, b = acc(sums['boite'], peak), acc(sums['boite'], rest)
    diff = acc(sums['boite'], peak, sample) - acc(sums['boite'], rest, sample)
    print(f'{name:12s} inits {md[peak]} pic {a:+.2f} reste {b:+.2f} diff {a - b:+.2f} {fmt_ci(diff)}')
