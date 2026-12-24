"""Snow cover and 2 m temperature over Northeast Asia, observations and members (Fig. S7b).

A cell counts as snow-covered above 8 kg/m2, because the lfpw values only exist in steps of
16 kg/m2. Glacier cells (more than 600 kg/m2 in the forecasts) are left out.

Usage: neige_boite.py <model>    (after neige_obs.py and previsibilite_potentielle.py)
"""
import sys

import numpy as np
import pandas as pd
import xarray as xr

sys.path.insert(0, '/home/tow/WINDOW/SCRIPTS/ARTICLE')
from article_tools import DATA, SEASONS, anomalies, by_year, fmt_ci, in_season, load_era5_regions, load_members, mmdd, pooled_corr, window_mean

N_BOOT, N_MEMBERS = 3000, 11
THRESHOLD, GLACIER = 8., 600.                                       # kg/m2
WINDOWS = {'ini': (0, 2), 'prec': (12, 18), 'cible': (19, 31)}      # days after the start date
PERIODS = {'hiver': SEASONS['hiver'], 'transition': ('0311', '0410'), 'printemps': SEASONS['printemps']}
model = sys.argv[1]
rng = np.random.default_rng(0)

members = xr.open_dataset(f'{DATA}mem_{model}.nc').load()
starts = pd.DatetimeIndex(members.init.values)
years = np.unique(starts.year)
md = mmdd(starts[starts.year == years[0]])
samples = rng.integers(0, len(years), (N_BOOT, len(years)))

# --- Forecast snow at the observation cells (init, member, day, cell)
obs = np.load(DATA + 'neige_obs.npz')
points = dict(lat=xr.DataArray(obs['lat'], dims='p'), lon=xr.DataArray(obs['lon'], dims='p'))
snow = load_members('sd', model, lambda ds: ds.sd.sel(**points, method='nearest'))
snow = snow.transpose('init', 'number', 'day', 'p')
assert (snow.init.values == members.init.values).all()
snow = snow.values
land = ~np.isnan(snow).any((0, 1, 2))
cells = land & (np.nan_to_num(snow).max((0, 1, 2)) < GLACIER)
area = obs['area'][cells] / obs['area'][cells].sum()

# --- Snow-covered share of the box for each window
days = pd.DatetimeIndex(obs['era5_time'])
weekly = pd.DataFrame(obs['cover'][:, cells], index=pd.DatetimeIndex(obs['cover_time']))
cdr = weekly.reindex(days, method='nearest', tolerance=pd.Timedelta('8D')).values @ area
era5 = (obs['era5'][:, cells] > THRESHOLD) @ area
forecast = (snow[..., cells] > THRESHOLD) @ area
assert np.isfinite(window_mean(cdr, days, starts, 0, 31)).all()

regions, region_dates = load_era5_regions()
t2m_obs = window_mean(regions['boite'].values, region_dates, starts, 19, 31)
t2m_fc = members.boite.sel(day=slice(20, 32)).mean('day').values

print(f'== {model} {years[0]}-{years[-1]} n={len(years)} ; {cells.sum()}/{len(cells)} mailles, '
      f'dont {land.sum() - cells.sum()} retirees pour glacier')
for period, limits in PERIODS.items():
    inits = in_season(md, limits)
    table = lambda v: anomalies(by_year(v, starts, years)[:, inits], years)
    o, p = table(t2m_obs), table(t2m_fc)
    print(f'  -- {period}')
    for name, (d0, d1) in WINDOWS.items():
        m = table(forecast[:, :, d0:d1 + 1].mean(2))
        observed = {'ERA5': table(window_mean(era5, days, starts, d0, d1)),
                    'CDR': table(window_mean(cdr, days, starts, d0, d1))}
        link, boot = pooled_corr(m, p), pooled_corr(m, p, samples)
        text = f'   neige {name:5s} -> t2m cible : membres {link:+.2f} {fmt_ci(boot)}'
        for source, x in observed.items():
            boot_obs = pooled_corr(x, o, samples)
            text += f' | {source} {pooled_corr(x, o):+.2f} {fmt_ci(boot_obs)} membres-{source} {fmt_ci(boot - boot_obs)}'
        print(text + f' | skill neige contre CDR {pooled_corr(m.mean(2), observed["CDR"]):+.2f}')
