"""Observed snow over Northeast Asia, on the land cells of the NOAA snow cover record.

* NOAA/Rutgers climate data record (weekly snow cover, 0 or 1), downloaded by hand to
  /hpcperm/tow/OBS_NEIGE/NOAA_CDR/ (file nhsce_v01r01_*.nc).
* ERA5 snow water equivalent (daily, kg/m2), nearest point.

Usage: neige_obs.py
Output: DATA/ARTICLE/neige_obs.npz (lat, lon, area; cover, cover_time; era5, era5_time), 1979-2024
"""
import glob
import sys

import numpy as np
import xarray as xr

sys.path.insert(0, '/home/tow/WINDOW/SCRIPTS/ARTICLE')
from article_tools import DATA, ERA5_DAILY, NE_ASIA

ds = xr.open_dataset(glob.glob('/hpcperm/tow/OBS_NEIGE/NOAA_CDR/*.nc')[0])
lat, lon = ds.latitude.values, ds.longitude.values
lat0, lat1, lon0, lon1 = NE_ASIA
cells = (ds.land.values == 1) & (lat >= lat0) & (lat <= lat1) & (lon >= lon0) & (lon <= lon1)
lat, lon = lat[cells], lon[cells]

snow = ds.snow_cover_extent.sel(time=slice('1978-12-01', '2024-12-31'))
cover = snow.values[:, cells].astype(float)
cover[(cover < 0) | (cover > 1)] = np.nan

amounts, times = [], []
points = dict(latitude=xr.DataArray(lat, dims='p'), longitude=xr.DataArray(lon, dims='p'))
for year in range(1979, 2025):
    with xr.open_dataset(f'{ERA5_DAILY}sd/sd_era5_daily_{year}.nc') as era5:
        region = era5.sd.sel(latitude=slice(lat1 + 2, lat0 - 2), longitude=slice(lon0 - 2, lon1 + 2)).load()
        amounts.append(region.sel(**points, method='nearest').values.astype('f4') * 1000)
        times.append(era5.time.values.astype('datetime64[D]'))

np.savez(DATA + 'neige_obs.npz', lat=lat, lon=lon, area=ds.area.values[cells], cover=cover,
         cover_time=snow.time.values.astype('datetime64[D]'), era5=np.concatenate(amounts),
         era5_time=np.concatenate(times))
print(cover.shape, 'nan', int(np.isnan(cover).sum()))
