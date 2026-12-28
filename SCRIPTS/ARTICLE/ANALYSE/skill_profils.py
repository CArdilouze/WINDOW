"""Weeks 3+4 skill (anomaly correlation) over East Asia and Eurasia, recent and former versions.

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
from article_tools import DATA, SEASONS, acc, ci95_text, detrend, in_season, load_era5_regions, mmdd, resample_years, split_years, window_means

N_BOOT = 5000
rng = np.random.default_rng(0)
REGIONS = ['boite', 'Eurasie']
FILES = ('ecmf', 'ecmf_v2025', 'lfpw', 'lfpw_v2025', 'rums', 'rums_v2025', 'ammc')

era5, _ = load_era5_regions()                                       # daily ERA5 regional means


def load(name):
    """Observed and forecast weeks 3+4 means, as a Dataset with dimensions (region, year, n).

    `n` numbers the start dates within the year; the coordinate `md` gives
    their date (MMDD), taken from the second year.
    """
    ds = xr.open_dataset(f'{DATA}reg_{name}.nc')
    # Forecast: mean of days 20 to 32 (start date + 19 to + 31)
    forecast = ds[REGIONS].sel(day=slice(20, 32)).mean('day').to_array('region')
    # Observed: ERA5 mean from start date + 19 to + 31
    observed = window_means(era5[REGIONS].to_array('region'), ds.init, 19, 31)
    data = split_years(xr.Dataset({'obs': observed, 'fc': forecast}))
    starts = pd.DatetimeIndex(ds.init.values)
    md = mmdd(starts[starts.year == data.year.values[1]])
    return data.assign_coords(md=('n', md))


def standardise(da, remove_trend=True):
    """Anomalies divided by their standard deviation over the years, at each start date."""
    x = detrend(da) if remove_trend else da - da.mean('year')
    return x / x.std('year')


def skill(obs, fc, starts, sample=None):
    """ACC over the start dates `starts` (indices of n) and all years.

    With `sample`, one value per bootstrap sample.
    """
    return acc(obs.isel(n=starts), fc.isel(n=starts), ('year', 'n'), sample)


def summary(label, data, subset=None, remove_trend=True):
    """Print winter and spring skill, their difference, and the drop of the box relative to Eurasia.

    `subset`: optional list of years to keep. Returns the standardised
    observations and forecasts, the bootstrap sample and the MMDD dates.
    """
    if subset is not None:
        data = data.sel(year=data.year[data.year.isin(subset)])
    n_year = data.sizes['year']
    sample = resample_years(n_year, N_BOOT, rng)
    md = data.md.values
    winter, spring = (np.where(in_season(md, SEASONS[s]))[0] for s in SEASONS)

    obs = standardise(data.obs, remove_trend)
    fc = standardise(data.fc, remove_trend)
    w, s = skill(obs, fc, winter), skill(obs, fc, spring)
    w_boot, s_boot = skill(obs, fc, winter, sample), skill(obs, fc, spring, sample)
    drop, drop_boot = w - s, w_boot - s_boot

    text = f'{label:34s} n={n_year:2d}'
    for k in REGIONS:
        text += (f' | {k}: plat {float(w.sel(region=k)):+.2f} {ci95_text(w_boot.sel(region=k))}'
                 f' print {float(s.sel(region=k)):+.2f} {ci95_text(s_boot.sel(region=k))}'
                 f' chute {float(drop.sel(region=k)):+.2f} {ci95_text(drop_boot.sel(region=k))}')
    gap = drop.sel(region='boite') - drop.sel(region='Eurasie')
    gap_boot = drop_boot.sel(region='boite') - drop_boot.sel(region='Eurasie')
    print(text + f' | chute boite-Eurasie {float(gap):+.2f} {ci95_text(gap_boot)}')
    return obs, fc, sample, md


def multimodel(years):
    """ecmf + lfpw: ERA5, and the sum of the two standardised forecasts, on common years."""
    a = datasets['ecmf_v2025'].sel(year=years)
    b = datasets['lfpw_v2025'].sel(year=years)
    assert (a.md.values == b.md.values).all()
    return a.assign(fc=standardise(a.fc) + standardise(b.fc))


datasets = {name: load(name) for name in FILES}
common = np.arange(2005, 2025)

print('### 1. Bilan (tendance retiree)')
results = {name: summary(name, datasets[name]) for name in FILES}
results['mm'] = summary('ecmf+lfpw v2025', multimodel(common))
summary('lfpw_v2025 2005-2024', datasets['lfpw_v2025'], subset=common)

print('### 2. Sans retrait de tendance')
for name in ('ecmf_v2025', 'lfpw_v2025', 'rums_v2025'):
    summary(name + ' brut', datasets[name], remove_trend=False)

print('### 3. Annees communes ancienne/nouvelle version, puis annees nouvelles')
for m in ('ecmf', 'lfpw', 'rums'):
    former, recent = datasets[m].year.values, datasets[m + '_v2025'].year.values
    shared, new = np.intersect1d(former, recent), np.setdiff1d(recent, former)
    summary(m + ' ancien, communes', datasets[m], subset=shared)
    summary(m + ' v2025, communes', datasets[m + '_v2025'], subset=shared)
    summary(m + ' v2025, nouvelles', datasets[m + '_v2025'], subset=new)

SHOWN = ('ecmf', 'ecmf_v2025', 'lfpw', 'lfpw_v2025', 'mm', 'rums', 'rums_v2025')
print('### 4. Profils, fenetres de 3 inits (* : IC95 > 0)')
for name in SHOWN:
    obs, fc, sample, md = results[name]
    windows = [[i - 1, i, i + 1] for i in range(1, len(md) - 1)]       # 3 consecutive start dates
    print(f'{name:20s}', ' '.join(f'{md[w[1]]:>6s}' for w in windows))
    for k in REGIONS:
        line = f'  {k:18s}'
        for w in windows:
            value = float(skill(obs, fc, w).sel(region=k))
            low = float(skill(obs, fc, w, sample).sel(region=k).quantile(0.025, 'boot'))
            line += f' {value:+5.2f}' + ('*' if low > 0 else ' ')
        print(line)

print('### 5. Pic de debut mars sur la boite : 3 inits centrees sur le 1-6 mars moins le reste du 10/01-20/03')
for name in SHOWN:
    obs, fc, sample, md = results[name]
    obs, fc = obs.sel(region='boite'), fc.sel(region='boite')
    centre = int(np.where(md >= '0301')[0][0])                          # first start date in March
    peak = [centre - 1, centre, centre + 1]
    rest = [i for i in range(len(md)) if '0110' <= md[i] <= '0320' and i not in peak]
    a, b = float(skill(obs, fc, peak)), float(skill(obs, fc, rest))
    diff = skill(obs, fc, peak, sample) - skill(obs, fc, rest, sample)
    print(f'{name:12s} inits {md[peak]} pic {a:+.2f} reste {b:+.2f} diff {a - b:+.2f} {ci95_text(diff)}')
