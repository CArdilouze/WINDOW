"""MARS requests for the 2025 versions of the S2S re-forecasts (class=s2, stream=enfh).

Four start dates per month from January to May, 11 members (control = member 0).

* ecmf: 2025 version dates (cycle 49r1) closest to days 1, 9, 17 and 25 of each
  month (dates_ecmf_2025.txt), re-forecasts 2005-2024
* lfpw: fixed version 2025-06-01, start dates 1, 9, 17 and 25, re-forecasts 1999-2024
* rums: first four Thursdays of each month in 2025, re-forecasts 1991-2020
"""
import os
import subprocess
import tempfile

import numpy as np
import pandas as pd
import xarray as xr

HERE = os.path.dirname(os.path.abspath(__file__))
YEARS = {'ecmf': range(2005, 2025), 'lfpw': range(1999, 2025), 'rums': range(1991, 2021)}
MONTHS = range(1, 6)
N_MEMBERS = 11


def requests(model):
    """Yield (version date, list of re-forecast start dates), one MARS request each."""
    years = YEARS[model]
    if model == 'lfpw':
        for month in MONTHS:
            yield '2025-06-01', [pd.Timestamp(f'{y}-{month:02d}-{d:02d}') for y in years for d in (1, 9, 17, 25)]
        return
    if model == 'ecmf':
        with open(os.path.join(HERE, 'dates_ecmf_2025.txt')) as f:
            versions = pd.DatetimeIndex(f.read().split())
    else:
        versions = []
        for month in MONTHS:
            days = pd.date_range(f'2025-{month:02d}-01', f'2025-{month:02d}-28', freq='D')
            versions += list(days[days.dayofweek == 3][:4])     # Thursdays
    for v in versions:
        yield f'{v:%Y-%m-%d}', [pd.Timestamp(f'{y}-{v:%m-%d}') for y in years]


def retrieve(model, version, starts, target, fields, steps, area):
    """Retrieve control and perturbed members of one request into a GRIB file."""
    hdates = '/'.join(t.strftime('%Y-%m-%d') for t in starts)
    with open(target + '.req', 'w') as f:
        for kind, number in (('cf', ''), ('pf', ', number=1/to/10')):
            f.write(f'retrieve, class=s2, expver=prod, origin={model}, stream=enfh, type={kind}{number}, '
                    f'date={version}, hdate={hdates}, time=00, step={steps}, {fields}, '
                    f'grid=1.5/1.5, area={area}, target="{target}"\n')
    subprocess.run(['mars', target + '.req'], check=True, stdout=subprocess.DEVNULL)


def read_members(grib, names, first_day):
    """Read a GRIB file into (init, number, day, lat, lon); steps start at `first_day`."""
    parts = []
    for kind in ('cf', 'pf'):
        ds = xr.open_dataset(grib, engine='cfgrib',
                             backend_kwargs={'indexpath': '', 'filter_by_keys': {'dataType': kind}})[names]
        for dim in ('number', 'time'):
            if dim not in ds.dims:
                ds = ds.expand_dims(dim)
        ds = ds.assign_coords(number=[0] if kind == 'cf' else ds.number.values)
        ds = ds.drop_vars(['valid_time', 'heightAboveGround', 'isobaricInhPa', 'surface'], errors='ignore')
        parts.append(ds.transpose('time', 'number', 'step', 'latitude', 'longitude').load())
    ds = xr.concat(parts, 'number')
    days = (ds.step / np.timedelta64(1, 'D')).astype(int).values
    ds = ds.assign_coords(step=days - days[0] + first_day)
    return ds.rename(step='day', time='init', latitude='lat', longitude='lon')


def extract(model, prefix, out_dir, fields, names, steps, area, first_day, shape, check, offsets,
            parity=None, allow_missing=0., prepare=None, resolution=.005):
    """Extract all members, one NetCDF file per request; existing files are skipped.

    `shape` is the expected (day, lat, lon) size. `check` receives the dataset, raises
    an error if it does not look right, and returns a message for the log. `parity`
    (0 or 1) keeps every other request, so that two jobs can share one model. `prepare`
    is applied to the dataset first (new names, limits); `resolution` is that of the packed values.
    """
    with tempfile.TemporaryDirectory(dir=os.environ.get('TMPDIR')) as tmp:
        for k, (version, starts) in enumerate(requests(model)):
            path = f'{out_dir}{prefix}_{model}_v2025_{k:02d}.nc'
            if parity is not None and k % 2 != parity:
                continue
            if os.path.exists(path):
                print(path, 'existe')
                continue
            grib = f'{tmp}/{k}.grib'
            retrieve(model, version, starts, grib, fields, steps, area)
            ds = read_members(grib, names, first_day)
            os.remove(grib)
            if prepare:
                ds = prepare(ds)

            expected = dict(zip(('init', 'number', 'day', 'lat', 'lon'), (len(starts), N_MEMBERS) + shape))
            assert dict(ds.sizes) == expected, ds.sizes
            assert set(ds.number.values) == set(range(N_MEMBERS))
            assert max(float(ds[v].isnull().mean()) for v in ds) <= allow_missing
            if float(ds.lon.max()) > 180 and prefix == 't2mW':      # store western longitudes as negative
                ds = ds.assign_coords(lon=((ds.lon + 180) % 360) - 180).sortby('lon')
            message = check(ds)

            # Packed as 16-bit integers; renamed only once complete
            encoding = {v: {'dtype': 'int16', 'scale_factor': resolution, 'add_offset': offsets[v], '_FillValue': -32768}
                        for v in ds}
            ds.astype('float32').to_netcdf(path + '.tmp', encoding=encoding)
            os.replace(path + '.tmp', path)
            print(version, len(starts), 'inits,', message, flush=True)
    print('ok')
