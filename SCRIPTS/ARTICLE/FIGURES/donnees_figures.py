"""Data for figures 1 to 4 and 6 (figure 5 reads the text results of the budget scripts).

Usage: donnees_figures.py <1|2|3|4|6>
Output: DATA/ARTICLE/fig<N>.npz
"""
import sys

import numpy as np
import pandas as pd
import xarray as xr

sys.path.insert(0, '/home/tow/WINDOW/SCRIPTS/ARTICLE')
from article_tools import (DATA, INDEX_SEASONS, MAX_OROGRAPHY, MODELS, SEASONS, acc, ci95, detrend, era5_3deg, in_season,
                           load_era5_regions, load_land_mask, load_orography, mmdd, open_era5_850, regression,
                           resample_years, smooth, split_years, start_dates, window_means, with_ci)

N_BOOT = 2000
rng = np.random.default_rng(0)


def era5_t2m_maps():
    """Daily ERA5 t2m on 3 degree blocks, 21-79N, west of 180E."""
    t2m = era5_3deg('t2m')
    return t2m.sel(lat=t2m.lat[(t2m.lat >= 21) & (t2m.lat <= 79)], lon=t2m.lon[t2m.lon <= 180])


def skill_maps():
    """Figure 1: correlation of the ensemble mean with ERA5 on 3 degree grid cells."""
    era5 = era5_t2m_maps()
    land = load_land_mask().sortby('latitude').interp(latitude=era5.lat.values, longitude=era5.lon.values,
                                                       method='nearest').values > .5
    out = dict(lat=era5.lat.values, lon=era5.lon.values, terre=land)
    for model in MODELS:
        # Ensemble mean at weeks 3+4 (days 20 to 32 = start date + 19 to + 31), on the 3 degree blocks
        t2m = xr.open_dataset(f'{DATA}s2s_t2m_{model}_v2025.nc').t2m.sel(day=slice(20, 32)).mean('day').sortby('init')
        forecast = t2m.interp(lat=era5.lat, lon=era5.lon).load()
        observed = window_means(era5, forecast.init, 19, 31)
        # Anomalies (year, n, lat, lon): mean and trend removed at each start date
        p, o = detrend(split_years(forecast.astype('f8'))), detrend(split_years(observed))
        starts = pd.DatetimeIndex(forecast.init.values)
        md = mmdd(starts[starts.year == p.year.values[1]])
        for season, limits in SEASONS.items():
            keep = in_season(md, limits)
            sample = resample_years(p.sizes['year'], 1000, rng)
            p_season, o_season = p.isel(n=keep), o.isel(n=keep)
            out[f'{model}_{season}'] = acc(p_season, o_season, ('year', 'n')).transpose('lat', 'lon').values
            boot = acc(p_season, o_season, ('year', 'n'), sample).transpose('boot', 'lat', 'lon')
            out[f'{model}_{season}_ic'] = ci95(boot)
    return out


def load_regional(model):
    """Functions giving regional anomalies, (year, n) for ERA5 and (year, n, number) for the members.

    Also returns the start dates (MMDD) and a bootstrap sample of the years.
    """
    era5, _ = load_era5_regions()
    members = xr.open_dataset(f'{DATA}mem_{model}.nc').load()

    def observed(region, d0, d1):
        """ERA5 mean from start date + d0 to + d1."""
        return detrend(split_years(window_means(era5[region], members.init, d0, d1)))

    def forecast(region, d0, d1):
        """Mean of each member from start date + d0 to + d1 (forecast day d is start date + d - 1)."""
        return detrend(split_years(members[region].sel(day=slice(d0 + 1, d1 + 1)).mean('day')))

    starts = pd.DatetimeIndex(members.init.values)
    years = np.unique(starts.year)
    sample = resample_years(len(years), N_BOOT, rng)
    return observed, forecast, mmdd(starts[starts.year == years[1]]), sample


def skill_and_potential():
    """Figure 2: actual skill and potential predictability, sliding windows of 3 start dates.

    Same definitions as previsibilite_potentielle.py: mean of 10 members against ERA5
    (actual) or against the withheld member (potential).
    """
    out = {}
    dims = ('year', 'n', 'number')
    for model in MODELS:
        observed, forecast, md, sample = load_regional(model)
        out[f'{model}_md'] = md[1:-1].astype('U4')
        for region in ('Eurasie', 'boite'):
            obs, fc = observed(region, 19, 31), forecast(region, 19, 31)
            # Standardised at each start date: ERA5 over the years, members over years and members
            obs = obs / obs.std('year')
            fc = fc / np.sqrt((fc ** 2).mean(('year', 'number')))
            # For each member, the mean of the 10 other members
            others = (fc.sum('number') - fc) / (fc.sizes['number'] - 1)
            profile = []
            for centre in range(1, len(md) - 1):
                window = slice(centre - 1, centre + 2)
                o, p, e = obs.isel(n=window), fc.isel(n=window), others.isel(n=window)
                actual = with_ci(acc(e, o, dims), acc(e, o, dims, sample))
                potential = with_ci(acc(e, p, dims), acc(e, p, dims, sample))
                profile.append(actual + potential)
            out[f'{model}_{region}'] = np.array(profile)
    return out


def precursor_maps():
    """Figure 3: where observed t2m at days 12-18 is linked to East Asia at days 19-31.

    ERA5 1980-2024, every day of each season used as a start date (the correlation of East
    Asia with itself changes by up to 0.06 with weekly samples). The bootstrap over years accounts
    for the overlap. Also gives the correlations of the two regional means, and the partial
    correlation of western Siberia given East Asia at days 12-18.
    """
    era5 = era5_t2m_maps()
    years = np.arange(1980, 2025)
    sample = resample_years(len(years), N_BOOT, rng)
    regional, _ = load_era5_regions()
    dims = ('year', 'n')
    out = dict(lat=era5.lat.values, lon=era5.lon.values)
    for season, limits in SEASONS.items():
        days = [md for md in mmdd(pd.date_range('2001-01-01', '2001-05-31')) if limits[0] <= md <= limits[1]]
        starts = start_dates([f'{y}-{md[:2]}-{md[2:]}' for y in years for md in days])

        def window(daily, d0, d1):
            """Anomalies (year, n, ...) of the mean from start + d0 to + d1, standardised at each start date."""
            x = detrend(split_years(window_means(daily, starts, d0, d1)))
            return x / x.std('year')

        target = window(regional.boite, 19, 31)
        field = window(era5, 12, 18)
        out[season] = acc(field, target, dims).transpose('lat', 'lon').values
        out[season + '_ic'] = ci95(acc(field, target, dims, sample).transpose('boot', 'lat', 'lon'))
        siberia, local = window(regional.SibOcc, 12, 18), window(regional.boite, 12, 18)
        out[f'{season}_SibOcc'] = np.array(with_ci(acc(siberia, target, dims), acc(siberia, target, dims, sample)))
        out[f'{season}_boite'] = np.array(with_ci(acc(local, target, dims), acc(local, target, dims, sample)))

        def partial(s=None):
            """Partial correlation of western Siberia with the target, East Asia at days 12-18 held fixed."""
            a, b, c = (acc(x, y, dims, s) for x, y in ((siberia, target), (local, target), (siberia, local)))
            return (a - b * c) / np.sqrt((1 - b ** 2) * (1 - c ** 2))

        out[f'{season}_partiel'] = np.array(with_ci(partial(), partial(sample)))
        for name in ('SibOcc', 'boite', 'partiel'):
            print(season, name, len(days), 'starts', np.round(out[f'{season}_{name}'], 2))
        peak = np.unravel_index(np.argmax(out[season]), out[season].shape)
        print(season, f'max {out[season][peak]:.2f} at {out["lat"][peak[0]]:.0f}N {out["lon"][peak[1]]:.0f}E')
    return out


def siberian_anomaly():
    """Figure 4: ERA5 850 hPa temperature regressed on western Siberia (as in bilan_era5.py)."""
    years = np.arange(1979, 2025)
    lags = np.arange(-10, 21)
    sample = resample_years(len(years), N_BOOT, rng)

    # Daily fields (year, day, lat, lon), January-June without 29 February; day 0 = 1 January
    era5 = open_era5_850(('t850', 'u', 'v'), years, lat=slice(72, 31), lon=slice(40, 162))
    era5 = split_years(era5.isel(time=mmdd(era5.time.values) != '0229'), 'time').rename(n='day')
    # Climatology: mean over the years, smoothed over 31 days
    clim = smooth(era5.mean('year'), 'day', 31)
    T_an = era5.t850 - clim.t850
    height = xr.DataArray(load_orography(era5.lat.values, era5.lon.values), coords=dict(lat=era5.lat, lon=era5.lon))

    # Mean over 40-60N at each longitude, low points only (no value where all points are high)
    low_T = T_an.sel(lat=slice(60, 40)).where(height < MAX_OROGRAPHY)
    band = detrend(low_T.weighted(np.cos(np.deg2rad(low_T.lat))).mean('lat'))

    # Daily index: western Siberia regional mean, anomalies at each calendar day
    regional, _ = load_era5_regions()
    siberia = regional.SibOcc.isel(time=mmdd(regional.time.values) != '0229')
    siberia = split_years(siberia.sel(time=siberia.time.dt.year.isin(years)), 'time').rename(n='day')
    siberia = detrend(siberia.isel(day=slice(0, era5.sizes['day'])))

    calendar = pd.date_range('2001-01-01', periods=era5.sizes['day']).strftime('%m%d')
    out = dict(lat=era5.lat.values, lon=era5.lon.values, lag=lags, z=height.values)
    for season, (first, last) in INDEX_SEASONS.items():
        # Index days (every 4 days of the season): 7-day mean centred on each, standardised
        centres = np.where((calendar >= first) & (calendar <= last))[0][::4]
        index = xr.concat([siberia.isel(day=slice(c - 3, c + 4)).mean('day') for c in centres], 'centre')
        index = index / index.std()
        dims = ('year', 'centre')

        # Longitude-lag section: band values from 10 days before to 20 days after each index day
        section = xr.concat([band.isel(day=slice(c - 10, c + 21)).assign_coords(day=lags).rename(day='lag')
                             for c in centres], 'centre')
        out[season + '_H'] = regression(index, section, dims).transpose('lag', 'lon').values
        out[season + '_Hic'] = ci95(regression(index, section, dims, sample).transpose('boot', 'lag', 'lon'))

        # Maps for two lag windows (anomalies of the window mean), and mean wind over days -3 to +10
        maps = []
        for l0, l1 in ((-3, 3), (4, 10)):
            T_window = xr.concat([detrend(T_an.isel(day=slice(c + l0, c + l1 + 1)).mean('day')) for c in centres],
                                 'centre')
            maps.append(regression(index, T_window, dims).transpose('lat', 'lon').values)
        out[season + '_T'] = np.stack(maps)
        for n in 'uv':
            mean_wind = xr.concat([clim[n].isel(day=slice(c - 3, c + 11)).mean('day') for c in centres], 'centre')
            out[f'{season}_{n}'] = mean_wind.mean('centre').transpose('lat', 'lon').values
    return out


def siberian_link():
    """Figure 6: Siberia - East Asia links, and skill by strength of the Siberian anomaly."""
    out = {}
    dims = ('year', 'n')
    for model in MODELS:
        observed, forecast, md, sample = load_regional(model)
        series = (forecast('SibOcc', 12, 18).mean('number'), forecast('boite', 19, 31).mean('number'),
                  observed('SibOcc', 12, 18), observed('boite', 19, 31))
        for season, limits in SEASONS.items():
            sib_fc, box_fc, sib_obs, box_obs = (x.isel(n=in_season(md, limits)) for x in series)
            links = ((sib_obs, box_obs), (sib_fc, box_fc), (sib_fc, box_obs))
            out[f'{model}_{season}_liens'] = np.array([with_ci(acc(x, y, dims), acc(x, y, dims, sample))
                                                       for x, y in links])

            # Strong: above the median magnitude of each start date. A 0/1 factor selects the cases.
            strong = (abs(sib_fc) > abs(sib_fc).median('year')).astype(float)
            skill = lambda f, s=None: acc(box_fc * f, box_obs * f, dims, s)
            table = [with_ci(skill(f), skill(f, sample)) for f in (strong, 1 - strong)]
            table.append(with_ci(skill(strong) - skill(1 - strong), skill(strong, sample) - skill(1 - strong, sample)))
            out[f'{model}_{season}_force'] = np.array(table)
    return out


FIGURES = {'1': skill_maps, '2': skill_and_potential, '3': precursor_maps, '4': siberian_anomaly, '6': siberian_link}
number = sys.argv[1]
np.savez(f'{DATA}fig{number}.npz', **FIGURES[number]())
print('fig', number, 'ok')
