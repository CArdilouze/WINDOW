"""850 hPa temperature advection over East Asia in the re-forecasts, against ERA5.

Same method as bilan_era5.py, applied to each member, with ERA5 at the same start dates and
years. The index is the 2 m temperature of western Siberia at days 12-18 after the start
(centre: +15 days), so lag = days after start - 15. Regressions pool members, years and
start dates. Without vertical velocity, only the horizontal terms and the tendency are given.

Usage: bilan_modeles.py <model> <hiver|printemps> [YYYY-YYYY]
"""
import glob
import sys

import numpy as np
import pandas as pd
import xarray as xr

sys.path.insert(0, '/home/tow/WINDOW/SCRIPTS/ARTICLE')
from article_tools import (MAX_OROGRAPHY, MEMBERS, NE_ASIA, SEASONS, SECONDS_PER_DAY, W_SIBERIA, acc, ci95_text, d_dx, d_dy,
                           in_box, in_season, load_era5_regions, load_orography, mmdd, open_era5_850, region_mean,
                           regression, resample_years, smooth, split_years)

model, season = sys.argv[1:3]
first_year, last_year = map(int, sys.argv[3].split('-')) if len(sys.argv) > 3 else (0, 9999)
rng = np.random.default_rng(0)
DOMAIN = dict(lat=slice(72, 31), lon=slice(40, 162))
WINDOWS = ((-3, 3), (4, 10), (11, 16), (-3, 10))       # lag windows of the regressions
INDEX_LAGS = slice(-3, 3)                              # days +12 to +18 after the start
TARGET_LAGS = slice(4, 16)                             # days +19 to +31 (weeks 3+4)


# --- Forecast data (year, n, number, lag, lat, lon) ---------------------------
def load_members(prefix, **selection):
    """Members of one variable for the chosen season and years, days +1 to +31 after the start."""
    parts = []
    for path in sorted(glob.glob(f'{MEMBERS}{prefix}_{model}_v2025_*.nc')):
        with xr.open_dataset(path) as ds:
            year = ds.init.dt.year.values
            keep = in_season(mmdd(ds.init.values), SEASONS[season]) & (year >= first_year) & (year <= last_year)
            if keep.any():
                parts.append(ds.isel(init=np.where(keep)[0]).sel(day=slice(2, 32), **selection).load())
    ds = xr.concat(parts, 'init').sortby('init')
    # Forecast day d is valid at start + d - 1, so lag = (d - 1) - 15
    return ds.assign_coords(lag=ds.day - 16).swap_dims(day='lag').drop_vars('day')


uvt = load_members('uvt850', **DOMAIN)
t2m = load_members('t2m').t2m
assert (t2m.init.values == uvt.init.values).all() and (t2m.number.values == uvt.number.values).all()
starts = pd.DatetimeIndex(uvt.init.values)
years, start_md = np.unique(starts.year), np.unique(mmdd(starts))
n_years, n_starts = len(years), len(start_md)
assert len(starts) == n_years * n_starts                # the same start dates every year
uvt, t2m = split_years(uvt), split_years(t2m)
lat, lon = uvt.lat, uvt.lon

# --- Weights: low points where the model and its 8 neighbours have data -------
has_data = uvt.t.notnull().all(('year', 'n', 'number', 'lag')).astype(float)
neighbours_ok = has_data.rolling(lat=3, lon=3, center=True, min_periods=1).min() == 1
height = xr.DataArray(load_orography(lat.values, lon.values), coords=dict(lat=lat, lon=lon))
valid = neighbours_ok & (height < MAX_OROGRAPHY)


def box_weights(box):
    """cos(lat) weights over the valid points of a box (lat0, lat1, lon0, lon1), summing to 1."""
    lat0, lat1, lon0, lon1 = box
    inside = (lat >= lat0) & (lat <= lat1) & (lon >= lon0) & (lon <= lon1) & valid
    w = inside * np.cos(np.deg2rad(lat))
    return w / w.sum()


def box_mean(field, weights):
    """Weighted mean over lat and lon; points of zero weight (possibly missing) are ignored."""
    return (field.where(weights > 0, 0) * weights).sum(('lat', 'lon'))


box = box_weights(NE_ASIA)
bands = {f'{w}E': box_weights((40, 60, w, w + 15)) for w in range(60, 150, 15)}


def budget_terms(T, u, v, T_clim, u_clim, v_clim):
    """Box means of each advection term (K per day), and T' in the longitude bands."""
    T_an, u_an, v_an = T - T_clim, u - u_clim, v - v_clim
    Tx, Ty = d_dx(T_an), d_dy(T_an)
    advection = lambda x: box_mean(-x * SECONDS_PER_DAY, box)
    terms = {"T'": box_mean(T_an, box),
             'adv moy zonale': advection(u_clim * Tx),                                    # mean wind, T' gradient
             'adv moy merid.': advection(v_clim * Ty),
             'vent anormal': advection(u_an * d_dx(T_clim) + v_an * d_dy(T_clim)),          # wind anomaly, mean gradient
             'non lineaire': advection(u_an * Tx + v_an * Ty)}
    for name, w in bands.items():
        terms['L' + name] = box_mean(T_an, w)
    return xr.Dataset(terms)


def mean_state(T_clim, u_clim, v_clim):
    """Mean wind (m/s) and temperature gradient (K per 1000 km) over the box."""
    return [float(box_mean(u_clim, box).mean()), float(box_mean(v_clim, box).mean()),
            1e6 * float(box_mean(d_dx(T_clim), box).mean()), 1e6 * float(box_mean(d_dy(T_clim), box).mean())]


def smooth_7_days(da):
    """7-day running mean along lag; at both ends the first and last values are repeated."""
    return da.pad(lag=3, mode='edge').rolling(lag=7, center=True).mean().isel(lag=slice(3, -3))


# --- Model terms (n, year, number, lag) --------------------------------------
model_terms, model_state = [], []
for i in uvt.n.values:                                  # one start date at a time, to limit memory
    T, u, v = (uvt[name].sel(n=i) for name in 'tuv')
    # Climatology by start date and lag, over years and members, smoothed over 7 days
    clim = [smooth_7_days(x.mean(('year', 'number'))) for x in (T, u, v)]
    model_state.append(mean_state(*clim))
    model_terms.append(budget_terms(T, u, v, *clim))
model_terms = xr.concat(model_terms, 'n')
model_siberia = region_mean(t2m, W_SIBERIA).astype('f8')
model_box = region_mean(t2m, NE_ASIA).astype('f8')

# --- ERA5 terms at the same dates (n, year, lag) -----------------------------
era5 = open_era5_850(('t850', 'u', 'v'), years, **DOMAIN)
assert np.allclose(era5.lat, lat) and np.allclose(era5.lon, lon)
era5 = era5.assign_coords(lat=lat, lon=lon)
# Climatology by calendar day (without 29 February), smoothed over 31 days
no_feb29 = era5.isel(time=mmdd(era5.time.values) != '0229')
era5_clim = smooth(no_feb29.groupby(no_feb29.time.dt.strftime('%m%d').rename('md')).mean(), 'md', 31)

# Dates (year, n, lag): days +1 to +31 after each start date
lags = xr.DataArray(np.arange(1, 32) - 15, dims='lag')
start_grid = xr.DataArray(np.array([[np.datetime64(f'{y}-{m[:2]}-{m[2:]}') for m in start_md] for y in years]),
                          coords=dict(year=years), dims=('year', 'n'))
days = (start_grid + (lags + 15) * np.timedelta64(1, 'D')).assign_coords(lag=lags)
# 29 February uses the climatology of 28 February
days_md = xr.DataArray(mmdd(days.values.ravel()).reshape(days.shape), dims=days.dims)
days_md = days_md.where(days_md != '0229', '0228')

era5_terms, era5_state = [], []
for i in range(n_starts):
    fields = era5.sel(time=days.isel(n=i)).drop_vars('time')          # (year, lag, lat, lon)
    clim = era5_clim.sel(md=days_md.isel(n=i)).drop_vars('md')
    era5_state.append(mean_state(clim.t850, clim.u, clim.v))
    era5_terms.append(budget_terms(fields.t850, fields.u, fields.v, clim.t850, clim.u, clim.v))
era5_terms = xr.concat(era5_terms, 'n')

regional, _ = load_era5_regions()
era5_siberia = regional.SibOcc.sel(time=days).drop_vars('time')     # (year, n, lag)
era5_box = regional.boite.sel(time=days).drop_vars('time')


# --- Regressions -------------------------------------------------------------
def member_anomalies(x):
    """Remove, at each start date and lag, the mean over years and members and the linear trend of the ensemble mean."""
    ensemble_mean = x.mean('number') if 'number' in x.dims else x
    fit = ensemble_mean.polyfit('year', deg=1).polyfit_coefficients
    return x - xr.polyval(x.year, fit)


def prepare(terms, siberia, ne_asia):
    """Anomalies of all terms, standardised index (year, n[, number]) and its s.d."""
    terms = terms.map(member_anomalies)
    terms['t2m boite'] = member_anomalies(ne_asia)
    terms['adv vent moyen'] = terms['adv moy zonale'] + terms['adv moy merid.']
    T = terms["T'"]
    terms['tendance'] = (T.shift(lag=-1) - T.shift(lag=1)) / 2       # centred difference, missing at both ends
    index = member_anomalies(siberia).sel(lag=INDEX_LAGS).mean('lag')
    return terms, index / index.std(), float(index.std())


model_terms, model_index, model_std = prepare(model_terms, model_siberia, model_box)
era5_terms, era5_index, era5_std = prepare(era5_terms, era5_siberia, era5_box)
sample = resample_years(n_years, 2000, rng)
pooled = lambda x: [d for d in ('year', 'n', 'number') if d in x.dims]   # members, years and start dates


def slope(terms, index, name, l0, l1, s=None):
    """Regression of a term, averaged over lags l0 to l1 (missing if one lag is), on the index."""
    term = terms[name].sel(lag=slice(l0, l1)).mean('lag', skipna=False)
    return regression(index, term, pooled(index), s)


kept = 100 * float((box > 0).sum()) / in_box(lat.values, lon.values, NE_ASIA).sum()
print(f'== {model} {season} {years[0]}-{years[-1]} n={n_years} inits={n_starts} membres={uvt.sizes["number"]} ; '
      f'mailles de la boite gardees {kept:.0f} % ; ecart-type indice SO modele {model_std:.2f} ERA5 {era5_std:.2f} K')
for name in ("T'", 't2m boite', 'tendance', 'adv vent moyen', 'adv moy zonale', 'adv moy merid.', 'vent anormal',
             'non lineaire'):
    text = f'  {name:15s}'
    for l0, l1 in WINDOWS:
        m, e = slope(model_terms, model_index, name, l0, l1), slope(era5_terms, era5_index, name, l0, l1)
        m_boot = slope(model_terms, model_index, name, l0, l1, sample)
        e_boot = slope(era5_terms, era5_index, name, l0, l1, sample)
        text += (f' | {l0:+d}..{l1:+d} mod {float(m):+.2f} {ci95_text(m_boot)} '
                 f'era {float(e):+.2f} {ci95_text(e_boot)} ecart {ci95_text(m_boot - e_boot)}')
    print(text)

# Eastward progression of T' at 40-60N
SHOWN = [-5, -2, 0, 2, 5, 10, 15]
for name in bands:
    m = regression(model_index, model_terms['L' + name], pooled(model_index)).sel(lag=SHOWN)
    e = regression(era5_index, era5_terms['L' + name], pooled(era5_index)).sel(lag=SHOWN)
    print(f"  T' 40-60N {name:5s} mod " + ' '.join(f'J{lag:+d} {float(x):+.2f}' for lag, x in zip(SHOWN, m))
          + ' || era ' + ' '.join(f'{float(x):+.2f}' for x in e))
print('  vent moyen u,v (m/s), gradT zonal, merid. (K/1000 km) boite : mod '
      + ' '.join(f'{x:+.1f}' for x in np.mean(model_state, 0)) + ' || era '
      + ' '.join(f'{x:+.1f}' for x in np.mean(era5_state, 0)))

# --- Ensemble-mean skill, and skill by strength of the Siberian anomaly ------
window_mean = lambda x, lags: member_anomalies(x).sel(lag=lags).mean([d for d in ('number', 'lag') if d in x.dims])
box_fc, box_obs = window_mean(model_box, TARGET_LAGS), window_mean(era5_box, TARGET_LAGS)        # (year, n)
sib_fc, sib_obs = window_mean(model_siberia, INDEX_LAGS), window_mean(era5_siberia, INDEX_LAGS)
corr = lambda x, y: float(xr.corr(x, y))                # Pearson correlation over all years and start dates
dims = ('year', 'n')
print(f'  ACC boite sem. 3+4 {float(acc(box_fc, box_obs, dims)):+.2f} {ci95_text(acc(box_fc, box_obs, dims, sample))} ; '
      f'ACC SO J+12-18 {corr(sib_fc, sib_obs):+.2f} ; r(SO prevu, boite prevue) {corr(sib_fc, box_fc):+.2f} ; '
      f'r(SO prevu, boite observee) {corr(sib_fc, box_obs):+.2f} ; r(SO obs, boite obs) {corr(sib_obs, box_obs):+.2f}')
for label, siberia in (('|SO prevu|', sib_fc), ('|SO observe|', sib_obs)):
    # Strong: above the median magnitude of each start date. A 0/1 factor selects the cases.
    strong = (abs(siberia) > abs(siberia).median('year')).astype(float)
    skill = lambda f, s=None: acc(box_fc * f, box_obs * f, dims, s)
    print(f'  {label} fort : ACC {float(skill(strong)):+.2f} faible {float(skill(1 - strong)):+.2f} '
          f'ecart {ci95_text(skill(strong, sample) - skill(1 - strong, sample))}')
