"""Regional-mean daily 2 m temperature.

Usage: series_regionales.py era5             -> DATA/ARTICLE/era5_reg.nc (daily, 1979-2024)
       series_regionales.py <model>_v2025    -> DATA/ARTICLE/reg_<model>_v2025.nc (init, day)
       series_regionales.py <model>          -> same for the former versions (1996-2013, also ammc)
"""
import sys
from concurrent.futures import ProcessPoolExecutor

import xarray as xr

sys.path.insert(0, '/home/tow/WINDOW/SCRIPTS/ARTICLE')
from article_tools import DATA, ERA5_DAILY, EURASIA, NE_ASIA, W_SIBERIA, region_mean

REGIONS = {'boite': NE_ASIA, 'Eurasie': EURASIA, 'SibOcc': W_SIBERIA,
           'EurRus': (45, 65, 20, 60), 'Mongolie': (40, 55, 85, 105)}


def regional_means(t2m):
    return xr.Dataset({name: region_mean(t2m, box) for name, box in REGIONS.items()})


def era5_year(year):
    with xr.open_dataset(f'{ERA5_DAILY}t2m/t2m_era5_daily_{year}.nc') as ds:
        t2m = ds.t2m.sel(latitude=slice(80, 20), longitude=slice(0, 200)).rename(latitude='lat', longitude='lon')
        return regional_means(t2m.load())


if __name__ == '__main__':
    source = sys.argv[1]
    if source == 'era5':
        with ProcessPoolExecutor(6) as pool:
            out = xr.concat(list(pool.map(era5_year, range(1979, 2025))), 'time')
        path = DATA + 'era5_reg.nc'
    else:
        out = regional_means(xr.open_dataset(f'{DATA}s2s_t2m_{source}.nc').t2m.load())
        path = f'{DATA}reg_{source}.nc'
    out.to_netcdf(path)
    print(source, dict(out.sizes), 'nan', int(sum(out[k].isnull().sum() for k in out)))
