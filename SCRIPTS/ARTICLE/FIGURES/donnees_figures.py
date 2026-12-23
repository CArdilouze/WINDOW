"""Data for figures 1 to 4 and 6 (figure 5 reads the text results of the budget scripts).

Usage: donnees_figures.py <1|2|3|4|6>
Output: DATA/ARTICLE/fig<N>.npz
"""
import sys

import numpy as np
import pandas as pd
import xarray as xr

sys.path.insert(0, '/home/tow/WINDOW/SCRIPTS/ARTICLE')
from article_tools import DATA, INDEX_SEASONS, MAX_OROGRAPHY, MODELS, SEASONS, anomalies, by_year, ci95, corr_from_sums, corr_sums, era5_region_by_day, in_box, in_season, load_era5_850, load_era5_regions, load_land_mask, load_orography, mmdd, pooled_corr, smooth_climatology

N_BOOT = 2000
rng = np.random.default_rng(0)


def skill_maps():
    """Figure 1: correlation of the ensemble mean with ERA5 on 3 degree grid cells."""
    z = np.load(DATA + 't2m_3deg.npz')
    dates = pd.DatetimeIndex(z['t'])
    keep_lat, keep_lon = (z['lat'] >= 21) & (z['lat'] <= 79), z['lon'] <= 180
    lat, lon, era5 = z['lat'][keep_lat], z['lon'][keep_lon], z['F'][:, keep_lat][:, :, keep_lon]
    land = load_land_mask().sortby('latitude').interp(latitude=lat, longitude=lon, method='nearest').values > .5
    out = dict(lat=lat, lon=lon, terre=land)
    for model in MODELS:
        t2m = xr.open_dataset(f'{DATA}s2s_t2m_{model}_v2025.nc').t2m.sel(day=slice(20, 32)).mean('day').sortby('init')
        t2m = t2m.interp(lat=lat, lon=lon).transpose('init', 'lat', 'lon').load()
        starts = pd.DatetimeIndex(t2m.init.values)
        years = np.unique(starts.year)
        md = mmdd(starts[starts.year == years[1]])
        rows = dates.get_indexer(starts)
        assert (rows >= 0).all()
        observed = np.stack([era5[i + 19:i + 32].mean(0) for i in rows])
        p, o = (anomalies(by_year(x, starts, years).astype('f8'), years) for x in (t2m.values, observed))
        for season, limits in SEASONS.items():
            inits = in_season(md, limits)
            sums = corr_sums(p[:, inits], o[:, inits]).sum(1)
            samples = rng.integers(0, len(years), (1000, len(years)))
            boot = np.stack([corr_from_sums(sums[s].sum(0)) for s in samples])
            out[f'{model}_{season}'] = corr_from_sums(sums.sum(0))
            out[f'{model}_{season}_ic'] = ci95(boot)
    return out


def load_regional(model):
    """Functions giving regional anomalies (year, init[, member]) for ERA5 and the members."""
    era5, era5_dates = load_era5_regions()
    members = xr.open_dataset(f'{DATA}mem_{model}.nc').load()
    starts = pd.DatetimeIndex(members.init.values)
    years = np.unique(starts.year)
    rows = era5_dates.get_indexer(starts)
    assert (rows >= 0).all()
    prepare = lambda x: anomalies(by_year(x, starts, years), years)
    observed = lambda region, d0, d1: prepare(np.array([era5[region].values[i + d0:i + d1 + 1].mean() for i in rows]))
    forecast = lambda region, d0, d1: prepare(members[region].sel(day=slice(d0 + 1, d1 + 1)).mean('day').values)
    samples = rng.integers(0, len(years), (N_BOOT, len(years)))
    return observed, forecast, mmdd(starts[starts.year == years[1]]), samples


def with_ci(x, y, samples):
    """Correlation and its 95 % confidence interval."""
    return [pooled_corr(x, y), *ci95(pooled_corr(x, y, samples))]


def skill_and_potential():
    """Figure 2: actual skill and potential predictability, sliding windows of 3 start dates.

    Same definitions as previsibilite_potentielle.py: mean of 10 members against ERA5
    (actual) or against the withheld member (potential).
    """
    out = {}
    for model in MODELS:
        observed, forecast, md, samples = load_regional(model)
        out[f'{model}_md'] = md[1:-1].astype('U4')
        for region in ('Eurasie', 'boite'):
            obs, fc = observed(region, 19, 31), forecast(region, 19, 31)
            n_members, profile = fc.shape[2], []
            for centre in range(1, len(md) - 1):
                window = slice(centre - 1, centre + 2)
                o, p = obs[:, window], fc[:, window]
                o, p = o / o.std(0), p / np.sqrt((p ** 2).mean((0, 2)))[None, :, None]
                others = (p.sum(2, keepdims=True) - p) / (n_members - 1)
                o = np.repeat(o[..., None], n_members, 2)
                profile.append(with_ci(others, o, samples) + with_ci(others, p, samples))
            out[f'{model}_{region}'] = np.array(profile)
    return out


def precursor_maps():
    """Figure 3: where observed t2m at days 12-18 is linked to Northeast Asia at days 19-31.

    ERA5 1980-2024, every day of each season used as a start date (the correlation of Northeast
    Asia with itself changes by up to 0.06 with weekly samples). The bootstrap over years accounts
    for the overlap. Also gives the correlations of the two regional means, and the partial
    correlation of western Siberia given Northeast Asia at days 12-18.
    """
    z = np.load(DATA + 't2m_3deg.npz')
    dates = pd.DatetimeIndex(z['t'])
    keep_lat, keep_lon = (z['lat'] >= 21) & (z['lat'] <= 79), z['lon'] <= 180
    lat, lon, era5 = z['lat'][keep_lat], z['lon'][keep_lon], z['F'][:, keep_lat][:, :, keep_lon]
    years = np.arange(1980, 2025)
    samples = rng.integers(0, len(years), (N_BOOT, len(years)))
    regional, regional_dates = load_era5_regions()
    out = dict(lat=lat, lon=lon)
    for season, limits in SEASONS.items():
        starts = [md for md in mmdd(pd.date_range('2001-01-01', '2001-05-31')) if limits[0] <= md <= limits[1]]

        def window(values, index, d0, d1):
            """Anomalies (year, start, ...) of the mean from start + d0 to + d1, standardised by start date."""
            first = [[index.get_loc(pd.Timestamp(f'{y}-{md[:2]}-{md[2:]}')) for md in starts] for y in years]
            x = np.stack([np.stack([values[i + d0:i + d1 + 1].mean(0) for i in row]) for row in first])
            x = anomalies(x.astype('f8'), years)
            return x / x.std(0)

        target = window(regional.boite.values, regional_dates, 19, 31)
        field = window(era5, dates, 12, 18)
        sums = corr_sums(field, np.broadcast_to(target[:, :, None, None], field.shape)).sum(1)
        boot = np.stack([corr_from_sums(sums[s].sum(0)) for s in samples])
        out[season], out[season + '_ic'] = corr_from_sums(sums.sum(0)), ci95(boot)
        siberia, local = (window(regional[name].values, regional_dates, 12, 18) for name in ('SibOcc', 'boite'))
        out[f'{season}_SibOcc'] = np.array(with_ci(siberia, target, samples))
        out[f'{season}_boite'] = np.array(with_ci(local, target, samples))

        def partial(s=None):
            a, b, c = (pooled_corr(x, y, s) for x, y in ((siberia, target), (local, target), (siberia, local)))
            return (a - b * c) / np.sqrt((1 - b ** 2) * (1 - c ** 2))

        out[f'{season}_partiel'] = np.array([partial(), *ci95(partial(samples))])
        for name in ('SibOcc', 'boite', 'partiel'):
            print(season, name, len(starts), 'starts', np.round(out[f'{season}_{name}'], 2))
        peak = np.unravel_index(np.argmax(out[season]), out[season].shape)
        print(season, f'max {out[season][peak]:.2f} at {lat[peak[0]]:.0f}N {lon[peak[1]]:.0f}E')
    return out


def siberian_anomaly():
    """Figure 4: ERA5 850 hPa temperature regressed on western Siberia (as in bilan_era5.py)."""
    years = np.arange(1979, 2025)
    lags = np.arange(-10, 21)
    fields, lat, lon = load_era5_850(('t850', 'u', 'v'), years)
    n_days = fields['u'].shape[1]
    clim = {n: smooth_climatology(x.mean(0)) for n, x in fields.items()}
    T_an = fields['t850'] - clim['t850']
    height = load_orography(lat, lon)

    # Mean over 40-60N at each longitude, low points only
    weights = (in_box(lat, lon, (40, 60, -999, 999)) & (height < MAX_OROGRAPHY)) * np.cos(np.deg2rad(lat))[:, None]
    total = weights.sum(0)
    band = anomalies((T_an * weights).sum(2) / np.where(total > 0, total, np.nan), years)

    siberia = era5_region_by_day('SibOcc', years, n_days)
    calendar = pd.date_range('2001-01-01', periods=n_days).strftime('%m%d')
    samples = rng.integers(0, len(years), (N_BOOT, len(years)))
    out = dict(lat=lat, lon=lon, lag=lags, z=height)
    for season, (first, last) in INDEX_SEASONS.items():
        centres = np.where((calendar >= first) & (calendar <= last))[0][::4]
        index = np.stack([siberia[:, c - 3:c + 4].mean(1) for c in centres], 1)
        index /= index.std()
        den = (index ** 2).sum(1)

        # Longitude-lag section
        num = sum(index[:, k][:, None, None] * band[:, c - 10:c + 21] for k, c in enumerate(centres))
        boot = np.stack([num[s].sum(0) / den[s].sum() for s in samples])
        out[season + '_H'], out[season + '_Hic'] = num.sum(0) / den.sum(), ci95(boot)

        # Maps for two lag windows, and mean wind
        out[season + '_T'] = np.stack([
            sum((index[:, k][:, None, None] * anomalies(T_an[:, c + l0:c + l1 + 1].mean(1), years)).sum(0)
                for k, c in enumerate(centres)) / den.sum() for l0, l1 in ((-3, 3), (4, 10))])
        for n in 'uv':
            out[f'{season}_{n}'] = np.mean([clim[n][c - 3:c + 11].mean(0) for c in centres], 0)
    return out


def siberian_link():
    """Figure 6: Siberia - Northeast Asia links, and skill by strength of the Siberian anomaly."""
    out = {}
    for model in MODELS:
        observed, forecast, md, samples = load_regional(model)
        series = (forecast('SibOcc', 12, 18).mean(2), forecast('boite', 19, 31).mean(2),
                  observed('SibOcc', 12, 18), observed('boite', 19, 31))
        for season, limits in SEASONS.items():
            sib_fc, box_fc, sib_obs, box_obs = (x[:, in_season(md, limits)] for x in series)
            links = ((sib_obs, box_obs), (sib_fc, box_fc), (sib_fc, box_obs))
            out[f'{model}_{season}_liens'] = np.array([with_ci(x, y, samples) for x, y in links])

            # Strong: above the median magnitude of each start date (0/1 factor)
            strong = (abs(sib_fc) > np.median(abs(sib_fc), 0)).astype(float)
            skill = lambda f, s=None: pooled_corr(box_fc * f, box_obs * f, s)
            table = [[skill(f), *ci95(skill(f, samples))] for f in (strong, 1 - strong)]
            table.append([skill(strong) - skill(1 - strong), *ci95(skill(strong, samples) - skill(1 - strong, samples))])
            out[f'{model}_{season}_force'] = np.array(table)
    return out


FIGURES = {'1': skill_maps, '2': skill_and_potential, '3': precursor_maps, '4': siberian_anomaly, '6': siberian_link}
number = sys.argv[1]
np.savez(f'{DATA}fig{number}.npz', **FIGURES[number]())
print('fig', number, 'ok')
