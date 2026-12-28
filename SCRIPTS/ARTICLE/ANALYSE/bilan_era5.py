"""850 hPa temperature budget over East Asia in ERA5, 1979-2024.

With [ ] the smoothed daily climatology and ' the anomaly:

    dT'/dt = -[V].grad T'  -  V'.grad [T]  -  (V'.grad T')'  +  (S w)'  +  residual
             mean wind        anomalous wind   non-linear       vertical

Each term is averaged over the box (points below 1300 m) and regressed on the standardised
7-day mean 2 m temperature of western Siberia, for lags of -10 to +20 days.

Usage: bilan_era5.py <hiver|printemps>
"""
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, '/home/tow/WINDOW/SCRIPTS/ARTICLE')
from article_tools import INDEX_SEASONS, MAX_OROGRAPHY, NE_ASIA, SECONDS_PER_DAY, Gradient, anomalies, box_weights, era5_region_by_day, fmt_ci, in_box, load_era5_850, load_orography, smooth_climatology

season = sys.argv[1]
rng = np.random.default_rng(0)
years = np.arange(1979, 2025)
n_years = len(years)
LAGS = np.arange(-10, 21)
PERIODS = ((1979, 1993), (1994, 2008), (2009, 2024))

# --- Fields, climatologies and anomalies (year, day, lat, lon)
# Daily means, 1 January to 30 June, without 29 February: day k is the same calendar day every year.
# w is the vertical velocity in pressure coordinates (Pa/s, positive downward).
fields, lat, lon = load_era5_850(('u', 'v', 'w', 't700', 't850', 't925'), years)
n_days = fields['u'].shape[1]
T, u, v = fields['t850'], fields['u'], fields['v']
# [x]: mean over the 46 years for each calendar day, smoothed by a 31-day running mean
T_clim, u_clim, v_clim = (smooth_climatology(x.mean(0)) for x in (T, u, v))
T_an, u_an, v_an = T - T_clim, u - u_clim, v - v_clim
grad = Gradient(lat)

# --- Budget terms (K per day)
# Winds are in m/s and gradients in K/m, so advection is in K/s: SECONDS_PER_DAY converts to K per day.
# Static stability S = kappa T / p - dT/dp at p = 850 hPa, with kappa = R/cp = 0.2857 and dT/dp
# estimated from 925 and 700 hPa (22500 Pa apart). S w is the adiabatic warming by descent (w > 0)
# or cooling by ascent (w < 0).
stability = 0.2857 * T / 85000. - (fields['t925'] - fields['t700']) / 22500.    # K per Pa
# Observed tendency: centred difference of daily means (K per day); missing on the first and last day
tendency = np.full_like(T, np.nan)
tendency[:, 1:-1] = (T[:, 2:] - T[:, :-2]) / 2
# The terms below use full fields or anomalies; anomalies of their box means are taken further down,
# which removes the climatological part of S w, of the tendency and of the non-linear term.
terms = {"T'": T_an,
         'adv moy zonale': -u_clim * grad.x(T_an) * SECONDS_PER_DAY,
         'adv moy merid.': -v_clim * grad.y(T_an) * SECONDS_PER_DAY,
         'vent anormal u': -u_an * grad.x(T_clim) * SECONDS_PER_DAY,
         'vent anormal v': -v_an * grad.y(T_clim) * SECONDS_PER_DAY,
         'non lineaire': -(u_an * grad.x(T_an) + v_an * grad.y(T_an)) * SECONDS_PER_DAY,
         'vertical': stability * fields['w'] * SECONDS_PER_DAY,
         'tendance': tendency}

# --- Box means, as anomalies (year, day)
# Points above 1300 m are left out: there the 850 hPa level is close to or below the ground.
low = load_orography(lat, lon) < MAX_OROGRAPHY
box = box_weights(lat, lon, NE_ASIA, low)                  # cos(lat) weights summing to 1
kept = 100 * (box > 0).sum() / in_box(lat, lon, NE_ASIA).sum()
print(f'== {season} ; mailles de la boite gardees {kept:.0f} %')
# Box mean of each term, then mean and linear trend over the years removed for each calendar day
R = {name: anomalies((x * box).sum((-1, -2)), years) for name, x in terms.items()}
R['adv vent moyen'] = R['adv moy zonale'] + R['adv moy merid.']
R['adv vent anormal'] = R['vent anormal u'] + R['vent anormal v']
# Residual: what the resolved terms do not explain (diabatic heating, sub-daily variations,
# numerical errors)
R['residu'] = R['tendance'] - R['adv vent moyen'] - R['adv vent anormal'] - R['non lineaire'] - R['vertical']

# --- Index dates: one day in four within the season
# Index dates are kept 4 days apart, so that consecutive 7-day index windows overlap little.
calendar = pd.date_range('2001-01-01', periods=n_days).strftime('%m%d')
first, last = INDEX_SEASONS[season]
centres = np.where((calendar >= first) & (calendar <= last))[0][::4]
siberia = era5_region_by_day('SibOcc', years, n_days)
ne_asia = era5_region_by_day('boite', years, n_days)


def standard_index(series, half_width):
    """Standardised running mean of a daily series at the index dates (year, date)."""
    x = np.stack([series[:, c - half_width:c + half_width + 1].mean(1) for c in centres], 1)
    return x / x.std()


def lagged(series):
    """(year, date, lag) array of a (year, day) series."""
    return np.stack([series[:, c + LAGS[0]:c + LAGS[-1] + 1] for c in centres], 1)


def regression_sums(index, x):
    """Numerator (year, lag) and denominator (year) of the regression slope."""
    return (index[..., None] * x).sum(1), (index ** 2).sum(1)


# Day-to-day closure of the budget over the box: how well the sum of the resolved terms
# follows the observed tendency, at all lags around all index dates
left, right = lagged(R['tendance']), lagged(R['tendance'] - R['residu'])
print(f'  fermeture jour a jour sur la boite : r(tendance, somme des termes) '
      f'{np.corrcoef(left.ravel(), right.ravel())[0, 1]:.2f}, pente {(left * right).sum() / (right * right).sum():.2f}, '
      f'ecart-type tendance {left.std():.2f} residu {(left - right).std():.2f} K/j')

# Bootstrap: 2000 draws of the 46 years with replacement. The regression sums are kept year by
# year, so each draw only needs a sum over the drawn years.
samples = rng.integers(0, n_years, (2000, n_years))


def report(index, windows, title):
    """Print the regression of each term, averaged over lag windows, and by sub-period."""
    print(f"  -- {title} : K (T') et K/j par ecart-type d'indice ; fenetres de decalage en jours")
    for name in ("T'", 'tendance', 'adv vent moyen', 'adv moy zonale', 'adv moy merid.', 'adv vent anormal',
                 'vent anormal u', 'vent anormal v', 'non lineaire', 'vertical', 'residu'):
        num, den = regression_sums(index, lagged(R[name]))
        text = f'   {name:17s}'
        for l0, l1 in windows:
            # Mean over the lag window of the numerator, for each year; slope = sum over years / sum of den
            x = num[:, (LAGS >= l0) & (LAGS <= l1)].mean(1)
            boot = x[samples].sum(1) / den[samples].sum(1)
            text += f' {l0:+d}..{l1:+d}: {x.sum() / den.sum():+.2f} {fmt_ci(boot)}'
        # Same for lags -3 to +10, on three sub-periods of 15 or 16 years (stability of the result)
        x = num[:, (LAGS >= -3) & (LAGS <= 10)].mean(1)
        by_period = [(years >= a) & (years <= b) for a, b in PERIODS]
        text += ' | -3..+10 par periode ' + ' '.join(f'{x[k].sum() / den[k].sum():+.2f}' for k in by_period)
        print(text)


index = standard_index(siberia, 3)                         # 7-day mean centred on each index date
report(index, ((-10, -4), (-3, 3), (4, 10), (11, 20)), 'apres une Siberie occidentale chaude')
# Check: the same budget around a warm box itself (13-day mean of its t2m, centred on lag 0)
report(standard_index(ne_asia, 6), ((-10, -4), (-3, 3), (4, 10)), 'autour d une boite chaude (t2m 13 j, centre = 0)')

# --- Eastward progression: T' at 40-60N in 15 degree longitude bands
for west in range(60, 150, 15):
    band = box_weights(lat, lon, (40, 60, west, west + 15), low)
    num, den = regression_sums(index, lagged(anomalies((T_an * band).sum((-1, -2)), years)))
    slope = num.sum(0) / den.sum()
    print(f"   T' 40-60N {west}-{west + 15}E :"
          + ' '.join(f'J{lag:+d} {slope[LAGS == lag][0]:+.2f}' for lag in (-10, -5, -2, 0, 2, 5, 10, 15, 20)))

# Mean state over the box at the index dates, for the text
season_mean = lambda x: np.mean([(x[c] * box).sum() for c in centres])
print(f'  vent moyen u 850 sur la boite {season_mean(u_clim):.1f} m/s, v {season_mean(v_clim):.1f}; '
      f'gradient zonal moyen de T (K/1000 km) {1e6 * season_mean(grad.x(T_clim)):+.1f}, '
      f'meridien {1e6 * season_mean(grad.y(T_clim)):+.1f}')
