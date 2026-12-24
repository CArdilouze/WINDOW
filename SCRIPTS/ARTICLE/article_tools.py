"""Shared settings and functions for the article scripts.

Conventions
-----------
* Forecast `day` d is the daily mean (or 00 UTC field) valid at start date + d - 1.
* Weeks 3+4 = start date +19 to +31 = days 20 to 32.
* Precursor window = start date +12 to +18 = days 13 to 19.
* Anomalies are taken across years, separately for each start date, and the
  linear trend is removed.
* Confidence intervals (95 %) come from a bootstrap over years.
"""
import glob

import numpy as np
import pandas as pd
import xarray as xr

# --- Paths -------------------------------------------------------------------
DATA = '/home/tow/WINDOW/DATA/ARTICLE/'            # intermediate files
RESULTS = DATA + 'RESULTATS/'                      # text output of the analyses
PLOTS = '/home/tow/WINDOW/PLOTS/ARTICLE/'
ERA5_DAILY = '/home/tow/WINDOW/DATA/ERA5_daily/'
ERA5_850 = '/hpcperm/tow/ERA5_850/'                # daily ERA5 fields for the 850 hPa budget
MEMBERS = '/hpcperm/tow/S2S_MEMBRES/'              # individual re-forecast members

# --- Systems, seasons, regions -----------------------------------------------
MODELS = ('ecmf', 'lfpw', 'rums')

# Forecast start dates (MMDD) of each season
SEASONS = {'hiver': ('0110', '0310'), 'printemps': ('0401', '0520')}
# Matching ERA5 dates for the Siberian index: start dates + 15 days
INDEX_SEASONS = {'hiver': ('0125', '0325'), 'printemps': ('0416', '0604')}

# (lat min, lat max, lon min, lon max)
NE_ASIA = (35, 58, 105, 146)
W_SIBERIA = (50, 65, 60, 100)
EURASIA = (35, 70, 40, 146)                       # same southern and eastern limits as Northeast Asia

MAX_OROGRAPHY = 1300.                              # m; higher points cut the 850 hPa level

# --- Physics -----------------------------------------------------------------
EARTH_RADIUS = 6.371e6                             # m
SECONDS_PER_DAY = 86400.


# --- Statistics --------------------------------------------------------------
def anomalies(x, years):
    """Remove the mean and the linear trend along axis 0 (years)."""
    x = x - x.mean(0)
    t = years - years.mean()
    slope = np.tensordot(t, x, (0, 0)) / (t @ t)
    return x - np.tensordot(t, slope, 0).reshape(x.shape)


def corr_sums(x, y):
    """Products needed for a correlation, stacked on a last axis (xy, xx, yy)."""
    return np.stack([x * y, x * x, y * y], -1)


def corr_from_sums(s):
    """Uncentred correlation from summed products (inputs are anomalies)."""
    return s[..., 0] / np.sqrt(s[..., 1] * s[..., 2])


def pooled_corr(x, y, sample=None):
    """Correlation of two (year, ...) arrays, pooled over all other axes.

    `sample` is an optional (n_boot, n_year) array of resampled year indices;
    one correlation per bootstrap sample is then returned.
    """
    s = corr_sums(x, y).reshape(len(x), -1, 3).sum(1)
    s = s.sum(0) if sample is None else s[sample].sum(1)
    return corr_from_sums(s)


def ci95(boot, axis=0):
    return np.nanpercentile(boot, [2.5, 97.5], axis)


def fmt_ci(boot):
    return '[%+.2f %+.2f]' % tuple(ci95(boot))


# --- Dates -------------------------------------------------------------------
def mmdd(times):
    return pd.DatetimeIndex(times).strftime('%m%d').to_numpy()


def in_season(md, limits):
    return (md >= limits[0]) & (md <= limits[1])


def by_year(values, times, years):
    """Reshape (init, ...) into (year, init in year, ...)."""
    return np.stack([values[times.year == y] for y in years])


def window_mean(values, dates, starts, d0, d1):
    """Mean of a daily (time, ...) array from each start date + d0 to + d1 (init, ...)."""
    rows = dates.get_indexer(starts)
    assert (rows + d0 >= 0).all() and (rows >= 0).all() and (rows + d1 < len(dates)).all()
    return np.stack([values[i + d0:i + d1 + 1].mean(0) for i in rows]).astype('f8')


# --- Regions and grids -------------------------------------------------------
def region_mean(field, box):
    """Area-weighted mean over a box, for a DataArray with lat/lon coordinates."""
    lat0, lat1, lon0, lon1 = box
    f = field.sel(lat=field.lat[(field.lat >= lat0) & (field.lat <= lat1)],
                  lon=field.lon[(field.lon >= lon0) & (field.lon <= lon1)])
    return f.weighted(np.cos(np.deg2rad(f.lat))).mean(('lat', 'lon'))


def in_box(lat, lon, box):
    """Boolean (lat, lon) mask of a box."""
    lat0, lat1, lon0, lon1 = box
    return (lat[:, None] >= lat0) & (lat[:, None] <= lat1) & (lon >= lon0) & (lon <= lon1)


def box_weights(lat, lon, box, valid):
    """Normalised cos(lat) weights over the valid points of a box."""
    w = (in_box(lat, lon, box) & valid) * np.cos(np.deg2rad(lat))[:, None]
    return w / w.sum()


def load_orography(lat, lon):
    """ERA5 surface height (m) on the requested 1.5 degree points."""
    ds = xr.open_dataset(DATA + 'orog.grib', engine='cfgrib', backend_kwargs={'indexpath': ''})
    return ds.z.sel(latitude=lat, longitude=lon).values / 9.81


def load_land_mask():
    """ERA5 land-sea fraction (1.5 degrees, longitudes 0-360)."""
    return xr.open_dataset(DATA + 'lsm.grib', engine='cfgrib', backend_kwargs={'indexpath': ''}).lsm


# --- 850 hPa temperature budget ----------------------------------------------
class Gradient:
    """Horizontal gradients (per metre) on a regular 1.5 degree grid, latitude decreasing."""

    def __init__(self, lat, step=1.5):
        spacing = EARTH_RADIUS * np.deg2rad(step)
        self.dx = (spacing * np.cos(np.deg2rad(lat))[:, None]).astype('f4')
        self.dy = np.float32(spacing)

    def x(self, field):
        return np.gradient(field, axis=-1) / self.dx

    def y(self, field):
        return -np.gradient(field, axis=-2) / self.dy


def smooth_climatology(mean_by_day, window=31):
    """Running mean along axis 0 (calendar days), with shorter windows at the ends."""
    kernel = np.ones(window)
    count = np.convolve(np.ones(len(mean_by_day)), kernel, 'same')
    smooth = np.apply_along_axis(lambda s: np.convolve(s, kernel, 'same'), 0, mean_by_day)
    return (smooth / count[:, None, None]).astype('f4')


def load_era5_850(names, years):
    """Daily ERA5 fields (year, day, lat, lon) for January-June, without 29 February.

    Domain 31-72N, 40-162E. Returns a dict of arrays, lat and lon.
    """
    fields = {n: [] for n in names}
    for y in years:
        with xr.open_dataset(f'{ERA5_850}bilan850_{y}.nc') as ds:
            ds = ds[list(names)].sel(lat=slice(72, 31), lon=slice(40, 162)).load()
        keep = mmdd(ds.time.values) != '0229'
        for n in names:
            fields[n].append(ds[n].values[keep])
    lat, lon = ds.lat.values.astype('f8'), ds.lon.values.astype('f8')
    return {n: np.stack(x) for n, x in fields.items()}, lat, lon


def load_era5_3deg(name):
    """Daily ERA5 field on 3 degree blocks: values (time, lat, lon), dates, lat, lon."""
    with np.load(f'{DATA}{name}_3deg.npz') as z:
        return z['F'], pd.DatetimeIndex(z['t']), z['lat'], z['lon']


def load_members(prefix, model, prepare):
    """All files of one variable, each reduced by `prepare` (Dataset -> DataArray), sorted by start date."""
    parts = []
    for path in sorted(glob.glob(f'{MEMBERS}{prefix}_{model}_v2025_*.nc')):
        with xr.open_dataset(path) as ds:
            parts.append(prepare(ds).load())
    return xr.concat(parts, 'init').sortby('init')


def load_era5_regions():
    """Daily regional-mean ERA5 t2m 1979-2024, and its dates."""
    ds = xr.open_dataset(DATA + 'era5_reg.nc').load()
    return ds, pd.DatetimeIndex(ds.time.values).normalize()


def era5_region_by_day(name, years, n_days):
    """Anomalies (year, day of year) of one regional series, without 29 February."""
    ds, dates = load_era5_regions()
    series = ds[name].to_series()
    series.index = dates
    keep = lambda y: (dates.year == y) & (dates.strftime('%m%d') != '0229')
    return anomalies(np.stack([series[keep(y)].values[:n_days] for y in years]), years)
