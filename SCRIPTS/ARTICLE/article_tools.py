"""Shared settings and functions for the article scripts.

Conventions
-----------
* Days are counted as in the forecast files and in Vitart (2014): the start date is day 1, so `day` d is the
  daily mean (or 00 UTC field) valid at start date + d - 1.
* Weeks 3+4 = days 19 to 32 = start date +18 to +31.
* Precursor window (week 2) = days 12 to 18 = start date +11 to +17.
* Functions with arguments d0, d1 count from the start date (first day = 0).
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
# Matching ERA5 dates for the Siberian index: forecast day 15 (start dates + 14 days)
INDEX_SEASONS = {'hiver': ('0124', '0324'), 'printemps': ('0415', '0603')}

# (lat min, lat max, lon min, lon max)
NE_ASIA = (35, 58, 105, 146)
W_SIBERIA = (50, 65, 60, 100)
EURASIA = (35, 70, 40, 146)                       # same southern and eastern limits as East Asia

MAX_OROGRAPHY = 1300.                              # m; higher points cut the 850 hPa level

# --- Physics -----------------------------------------------------------------
EARTH_RADIUS = 6.371e6                             # m
SECONDS_PER_DAY = 86400.


# --- Statistics (xarray) -----------------------------------------------------
def split_years(da, dim='init'):
    """Reshape a DataArray along a date dimension (`init` or `time`) into (year, n, ...).

    `n` numbers the dates within each year (0, 1, 2, ...), in date order.
    Every year must have the same number of dates. The dates themselves may
    differ slightly from year to year (former lfpw version).
    """
    year = da[dim].dt.year.values
    n = pd.Series(year).groupby(year).cumcount().values
    da = da.assign_coords(year=(dim, year), n=(dim, n))
    return da.set_index({dim: ['year', 'n']}).unstack(dim)


def start_dates(dates):
    """DataArray of start dates (dimension and coordinate `init`), from a list of dates."""
    dates = pd.DatetimeIndex(dates)
    return xr.DataArray(dates, coords={'init': dates}, dims='init')


def window_means(daily, starts, d0, d1):
    """Mean of a daily DataArray from each start date + d0 to + d1 (both included).

    The running mean over d1 - d0 + 1 days, read on the last day of the window
    (start date + d1), is the mean from start date + d0 to + d1.
    `starts` is a DataArray of dates (dimension `init`); the result has dimension `init`.
    """
    assert (daily.time.diff('time') == np.timedelta64(1, 'D')).all()   # no missing day
    running = daily.astype('f8').rolling(time=d1 - d0 + 1).mean()
    return running.sel(time=starts + np.timedelta64(d1, 'D')).drop_vars('time')


def detrend(da, dim='year'):
    """Remove the mean and the linear trend along `dim` (separately at each start date)."""
    fit = da.polyfit(dim, deg=1).polyfit_coefficients
    return da - xr.polyval(da[dim], fit)


def _sum_by_year(products, dims, sample):
    """Sum each product over `dims`, with the years resampled by `sample` if given.

    The products are first summed year by year, then over the (resampled)
    years: same result as resampling the inputs, with much less memory.
    A missing value makes the result missing (no silent skipping).
    """
    other = [d for d in dims if d != 'year']
    by_year = xr.Dataset({k: v.sum(other, skipna=False) for k, v in products.items()})
    if sample is not None:
        by_year = by_year.isel(year=sample)          # adds the dimension `boot`
    return by_year.sum('year', skipna=False)


def acc(obs, fc, dims, sample=None):
    """Anomaly correlation coefficient, pooled over the dimensions `dims` (must include `year`).

    The inputs are already anomalies, so they are not centred again
    (standard ACC definition): sum(o*f) / sqrt(sum(o*o) * sum(f*f)).
    With `sample` (from resample_years), one value per bootstrap sample.
    A dimension missing from one input is filled by repeating it (e.g. one
    observation for all members). Shared coordinates must be identical.
    """
    obs, fc = xr.broadcast(*xr.align(obs, fc, join='exact'))
    s = _sum_by_year({'of': obs * fc, 'oo': obs ** 2, 'ff': fc ** 2}, dims, sample)
    return s.of / np.sqrt(s.oo * s.ff)


def regression(index, field, dims, sample=None):
    """Regression coefficient of `field` on `index`, pooled over `dims` (must include `year`).

    The inputs are anomalies: sum(index * field) / sum(index * index).
    With `sample` (from resample_years), one value per bootstrap sample.
    """
    index, field = xr.broadcast(*xr.align(index, field, join='exact'))
    s = _sum_by_year({'xy': index * field, 'xx': index ** 2}, dims, sample)
    return s.xy / s.xx


def resample_years(n_year, n_boot, rng):
    """Bootstrap indices: n_boot draws of n_year years, with replacement.

    Returns a (boot, year) DataArray, to be used as da.isel(year=indices).
    """
    return xr.DataArray(rng.integers(0, n_year, (n_boot, n_year)), dims=('boot', 'year'))


def ci95(boot):
    """95 % confidence interval of a bootstrap DataArray (dimension `boot`): (2, ...) array."""
    return boot.quantile([0.025, 0.975], 'boot').values


def ci95_text(boot):
    """95 % confidence interval of a bootstrap DataArray (dimension `boot`), as text."""
    return '[%+.2f %+.2f]' % tuple(ci95(boot))


def with_ci(value, boot):
    """[value, low, high] for a single statistic and its bootstrap samples."""
    return [float(value), *ci95(boot)]


def smooth(da, dim, window):
    """Centred running mean along `dim`, with shorter windows at both ends."""
    return da.rolling({dim: window}, center=True, min_periods=1).mean()


# --- Gradients (xarray) ------------------------------------------------------
def d_dx(da):
    """Eastward derivative (per metre) of a field on a lat/lon grid in degrees."""
    metres_per_degree = EARTH_RADIUS * np.deg2rad(1.) * np.cos(np.deg2rad(da.lat))
    return da.differentiate('lon') / metres_per_degree


def d_dy(da):
    """Northward derivative (per metre) of a field on a lat/lon grid in degrees."""
    return da.differentiate('lat') / (EARTH_RADIUS * np.deg2rad(1.))


# --- Statistics (numpy; for the scripts not yet rewritten with xarray) --------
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


def ci95_np(boot, axis=0):
    return np.nanpercentile(boot, [2.5, 97.5], axis)


def fmt_ci(boot):
    return '[%+.2f %+.2f]' % tuple(ci95_np(boot))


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
        spacing = EARTH_RADIUS * np.deg2rad(step)                      # metres per grid step along a meridian
        self.dx = (spacing * np.cos(np.deg2rad(lat))[:, None]).astype('f4')   # along a circle of latitude
        self.dy = np.float32(spacing)

    def x(self, field):
        # Centred differences along longitude (last axis), one-sided at the edges
        return np.gradient(field, axis=-1) / self.dx

    def y(self, field):
        # Latitude decreases along axis -2: the minus sign gives the northward derivative
        return -np.gradient(field, axis=-2) / self.dy


def smooth_climatology(mean_by_day, window=31):
    """Running mean along axis 0 (calendar days), with shorter windows at the ends."""
    kernel = np.ones(window)
    # Number of days inside the window: `window` in the middle, fewer near the ends
    count = np.convolve(np.ones(len(mean_by_day)), kernel, 'same')
    # Sum over the window at each grid point, then divided by the number of days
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


def era5_3deg(name):
    """Daily ERA5 field on 3 degree blocks, as a DataArray (time, lat, lon)."""
    values, dates, lat, lon = load_era5_3deg(name)
    return xr.DataArray(values, coords=dict(time=dates, lat=lat, lon=lon), dims=('time', 'lat', 'lon'), name=name)


def open_era5_850(names, years, **selection):
    """Daily ERA5 fields of the 850 hPa budget (time, lat, lon), January-June of the given years."""
    parts = []
    for y in years:
        with xr.open_dataset(f'{ERA5_850}bilan850_{y}.nc') as ds:
            parts.append(ds[list(names)].sel(**selection).load())
    return xr.concat(parts, 'time')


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
