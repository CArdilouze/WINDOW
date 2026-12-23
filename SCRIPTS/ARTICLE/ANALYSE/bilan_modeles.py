"""850 hPa temperature advection over Northeast Asia in the re-forecasts, against ERA5.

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
from scipy.ndimage import uniform_filter1d

sys.path.insert(0, '/home/tow/WINDOW/SCRIPTS/ARTICLE')
from article_tools import ERA5_850, MAX_OROGRAPHY, MEMBERS, NE_ASIA, SEASONS, SECONDS_PER_DAY, W_SIBERIA, Gradient, box_weights, fmt_ci, in_box, in_season, load_era5_regions, load_orography, mmdd, pooled_corr, region_mean, smooth_climatology

model, season = sys.argv[1:3]
first_year, last_year = map(int, sys.argv[3].split('-')) if len(sys.argv) > 3 else (0, 9999)
rng = np.random.default_rng(0)
DOMAIN = dict(lat=slice(72, 31), lon=slice(40, 162))
LAGS = np.arange(1, 32) - 15                    # days 1-31 after the start
WINDOWS = ((-3, 3), (4, 10), (11, 16), (-3, 10))
INDEX_DAYS = slice(11, 18)                      # +12 to +18 in arrays starting at +1
TARGET_DAYS = slice(18, 31)                     # +19 to +31


# --- Forecast data -----------------------------------------------------------
def load_members(prefix, **selection):
    parts = []
    for path in sorted(glob.glob(f'{MEMBERS}{prefix}_{model}_v2025_*.nc')):
        with xr.open_dataset(path) as ds:
            year = pd.DatetimeIndex(ds.init.values).year
            keep = in_season(mmdd(ds.init.values), SEASONS[season]) & (year >= first_year) & (year <= last_year)
            if keep.any():
                parts.append(ds.isel(init=np.where(keep)[0]).sel(day=slice(2, 32), **selection).load())
    return xr.concat(parts, 'init').sortby('init').transpose('init', 'number', 'day', 'lat', 'lon')


uvt = load_members('uvt850', **DOMAIN)
t2m = load_members('t2m').t2m
assert (t2m.init.values == uvt.init.values).all() and (t2m.number.values == uvt.number.values).all()
lat, lon = uvt.lat.values.astype('f8'), uvt.lon.values.astype('f8')
starts = pd.DatetimeIndex(uvt.init.values)
years, start_md = np.unique(starts.year), np.unique(mmdd(starts))
n_years, n_starts = len(years), len(start_md)
assert len(starts) == n_years * n_starts
# Position of each (year, start date) along the init dimension
position = np.array([[np.where((starts.year == y) & (mmdd(starts) == m))[0][0] for m in start_md] for y in years])

# --- Weights: low points where the model and its neighbours have data --------
has_data = ~np.isnan(uvt.t.values).any((0, 1, 2))
valid = np.ones_like(has_data)
for i in (-1, 0, 1):
    for j in (-1, 0, 1):
        valid &= np.roll(has_data, (i, j), (0, 1))
valid &= load_orography(lat, lon) < MAX_OROGRAPHY
box = box_weights(lat, lon, NE_ASIA, valid)
bands = {f'{w}E': box_weights(lat, lon, (40, 60, w, w + 15), valid) for w in range(60, 150, 15)}
grad = Gradient(lat)


def weighted_mean(field, weights):
    """Mean over the last two dimensions, ignoring points of zero weight (possibly missing)."""
    filled = np.where(weights > 0, field, 0)
    return filled.reshape(field.shape[:-2] + (-1,)) @ weights.ravel()


def budget_terms(T, u, v, T_clim, u_clim, v_clim):
    """Box means of each term (K per day), and T' in the longitude bands."""
    T_an, u_an, v_an = T - T_clim, u - u_clim, v - v_clim
    advection = lambda a, dx, b, dy: weighted_mean(-(a * dx + b * dy) * np.float32(SECONDS_PER_DAY), box)
    Tx, Ty, zero = grad.x(T_an), grad.y(T_an), np.float32(0)
    out = {"T'": weighted_mean(T_an, box),
           'adv moy zonale': advection(u_clim, Tx, zero, zero),
           'adv moy merid.': advection(zero, zero, v_clim, Ty),
           'vent anormal': advection(u_an, grad.x(T_clim), v_an, grad.y(T_clim)),
           'non lineaire': advection(u_an, Tx, v_an, Ty)}
    for name, w in bands.items():
        out['L' + name] = weighted_mean(T_an, w)
    return out


def mean_state(T_clim, u_clim, v_clim):
    """Mean wind (m/s) and temperature gradient (K per 1000 km) over the box."""
    return [weighted_mean(u_clim, box).mean(), weighted_mean(v_clim, box).mean(),
            1e6 * weighted_mean(grad.x(T_clim), box).mean(), 1e6 * weighted_mean(grad.y(T_clim), box).mean()]


# --- Model terms (year, start date, member, day) -----------------------------
model_terms, model_state = {}, []
for i in range(n_starts):
    T, u, v = (uvt[n].values[position[:, i]] for n in 'tuv')            # (year, member, day, lat, lon)
    # Climatology by start date and lead time, over years and members, smoothed over 7 days
    clim = [uniform_filter1d(x.mean((0, 1)), 7, axis=0, mode='nearest') for x in (T, u, v)]
    model_state.append(mean_state(*clim))
    for name, x in budget_terms(T, u, v, *clim).items():
        model_terms.setdefault(name, []).append(x)
model_terms = {n: np.stack(x, 1) for n, x in model_terms.items()}
regional = lambda region: region_mean(t2m, region).values.astype('f8')[position]
model_siberia, model_box = regional(W_SIBERIA), regional(NE_ASIA)

# --- ERA5 terms at the same dates (year, start date, 1, day) -----------------
era5_fields, era5_times = {n: [] for n in ('t850', 'u', 'v')}, []
for y in years:
    with xr.open_dataset(f'{ERA5_850}bilan850_{y}.nc') as ds:
        ds = ds[list(era5_fields)].sel(**DOMAIN).load()
    assert np.allclose(ds.lat, lat) and np.allclose(ds.lon, lon)
    era5_times.append(pd.DatetimeIndex(ds.time.values))
    for n in era5_fields:
        era5_fields[n].append(ds[n].values)
no_leap_day = [mmdd(t) != '0229' for t in era5_times]
calendar = mmdd(era5_times[0])[no_leap_day[0]]
era5_clim = {n: smooth_climatology(np.mean([a[k] for a, k in zip(x, no_leap_day)], 0)) for n, x in era5_fields.items()}

era5_terms, era5_state = {}, []
for m in start_md:
    values, clim_days = {n: [] for n in era5_fields}, []
    for j, y in enumerate(years):
        first = era5_times[j].get_loc(pd.Timestamp(f'{y}-{m[:2]}-{m[2:]}'))
        days = slice(first + 1, first + 32)
        # 29 February uses the climatology of 28 February
        clim_days.append([np.where(calendar == ('0228' if d == '0229' else d))[0][0] for d in mmdd(era5_times[j][days])])
        for n in era5_fields:
            values[n].append(era5_fields[n][j][days])
    clim_days = np.array(clim_days)
    clim = [era5_clim[n][clim_days] for n in era5_fields]
    era5_state.append(mean_state(*clim))
    for name, x in budget_terms(*(np.stack(values[n]) for n in era5_fields), *clim).items():
        era5_terms.setdefault(name, []).append(x[:, None])
era5_terms = {n: np.stack(x, 1) for n, x in era5_terms.items()}

era5, era5_dates = load_era5_regions()


def era5_region(name):
    rows = lambda y, m: era5_dates.get_loc(pd.Timestamp(f'{y}-{m[:2]}-{m[2:]}'))
    return np.stack([np.stack([era5[name].values[rows(y, m) + 1:rows(y, m) + 32] for m in start_md])
                     for y in years])[:, :, None].astype('f8')


era5_siberia, era5_box = era5_region('SibOcc'), era5_region('boite')


# --- Regressions -------------------------------------------------------------
def member_anomalies(x):
    """Remove the mean over years and members, and the linear trend of the ensemble mean."""
    x = x - x.mean((0, 2), keepdims=True)
    t = years - years.mean()
    slope = np.tensordot(t, x.mean(2), (0, 0))[None, :, None] / (t @ t)
    return x - t.reshape((-1,) + (1,) * (x.ndim - 1)) * slope


def prepare(terms, siberia, ne_asia):
    """Anomalies of all terms, standardised index (year, start date, member) and its s.d."""
    terms = {n: member_anomalies(x) for n, x in terms.items()}
    terms['t2m boite'] = member_anomalies(ne_asia)
    terms['adv vent moyen'] = terms['adv moy zonale'] + terms['adv moy merid.']
    T = terms["T'"]
    terms['tendance'] = np.full_like(T, np.nan)
    terms['tendance'][..., 1:-1] = (T[..., 2:] - T[..., :-2]) / 2
    index = member_anomalies(siberia)[..., INDEX_DAYS].mean(-1)
    return terms, index / index.std(), index.std()


model_terms, model_index, model_std = prepare(model_terms, model_siberia, model_box)
era5_terms, era5_index, era5_std = prepare(era5_terms, era5_siberia, era5_box)
samples = rng.integers(0, n_years, (2000, n_years))


def regression_sums(terms, index, name):
    return np.einsum('aim,aiml->al', index, terms[name]), (index ** 2).sum((1, 2))


kept = 100 * (box > 0).sum() / in_box(lat, lon, NE_ASIA).sum()
print(f'== {model} {season} {years[0]}-{years[-1]} n={n_years} inits={n_starts} membres={uvt.sizes["number"]} ; '
      f'mailles de la boite gardees {kept:.0f} % ; ecart-type indice SO modele {model_std:.2f} ERA5 {era5_std:.2f} K')
for name in ("T'", 't2m boite', 'tendance', 'adv vent moyen', 'adv moy zonale', 'adv moy merid.', 'vent anormal',
             'non lineaire'):
    m_num, m_den = regression_sums(model_terms, model_index, name)
    e_num, e_den = regression_sums(era5_terms, era5_index, name)
    text = f'  {name:15s}'
    for l0, l1 in WINDOWS:
        window = (LAGS >= l0) & (LAGS <= l1)
        x, y = m_num[:, window].mean(1), e_num[:, window].mean(1)
        x_boot, y_boot = x[samples].sum(1) / m_den[samples].sum(1), y[samples].sum(1) / e_den[samples].sum(1)
        text += (f' | {l0:+d}..{l1:+d} mod {x.sum() / m_den.sum():+.2f} {fmt_ci(x_boot)} '
                 f'era {y.sum() / e_den.sum():+.2f} {fmt_ci(y_boot)} ecart {fmt_ci(x_boot - y_boot)}')
    print(text)

# Eastward progression of T' at 40-60N
SHOWN = (-5, -2, 0, 2, 5, 10, 15)
for name in bands:
    slopes = []
    for terms, index in ((model_terms, model_index), (era5_terms, era5_index)):
        num, den = regression_sums(terms, index, 'L' + name)
        slopes.append(num.sum(0) / den.sum())
    print(f"  T' 40-60N {name:5s} mod " + ' '.join(f'J{lag:+d} {slopes[0][LAGS == lag][0]:+.2f}' for lag in SHOWN)
          + ' || era ' + ' '.join(f'{slopes[1][LAGS == lag][0]:+.2f}' for lag in SHOWN))
print('  vent moyen u,v (m/s), gradT zonal, merid. (K/1000 km) boite : mod '
      + ' '.join(f'{x:+.1f}' for x in np.mean(model_state, 0)) + ' || era '
      + ' '.join(f'{x:+.1f}' for x in np.mean(era5_state, 0)))

# --- Ensemble-mean skill, and skill by strength of the Siberian anomaly ------
window_mean = lambda x, days: member_anomalies(x)[..., days].mean((2, 3))      # (year, start date)
box_fc, box_obs = window_mean(model_box, TARGET_DAYS), window_mean(era5_box, TARGET_DAYS)
sib_fc, sib_obs = window_mean(model_siberia, INDEX_DAYS), window_mean(era5_siberia, INDEX_DAYS)
corr = lambda x, y: np.corrcoef(x.ravel(), y.ravel())[0, 1]
print(f'  ACC boite sem. 3+4 {pooled_corr(box_fc, box_obs):+.2f} {fmt_ci(pooled_corr(box_fc, box_obs, samples))} ; '
      f'ACC SO J+12-18 {corr(sib_fc, sib_obs):+.2f} ; r(SO prevu, boite prevue) {corr(sib_fc, box_fc):+.2f} ; '
      f'r(SO prevu, boite observee) {corr(sib_fc, box_obs):+.2f} ; r(SO obs, boite obs) {corr(sib_obs, box_obs):+.2f}')
for label, siberia in (('|SO prevu|', sib_fc), ('|SO observe|', sib_obs)):
    # Strong: above the median magnitude of each start date. A 0/1 factor selects the cases.
    strong = (abs(siberia) > np.median(abs(siberia), 0)).astype(float)
    skill = lambda f, s=None: pooled_corr(box_fc * f, box_obs * f, s)
    print(f'  {label} fort : ACC {skill(strong):+.2f} faible {skill(1 - strong):+.2f} '
          f'ecart {fmt_ci(skill(strong, samples) - skill(1 - strong, samples))}')
