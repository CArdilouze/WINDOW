# Series regionales de t2m pour les analyses des re-previsions recentes. Sorties: era5_reg.nc (journalier 1979-2024), reg_<fichier>.nc (init, day).
# Usage: series_regionales.py <era5|ecmf|ecmf_v2025|lfpw|...>
import sys,numpy as np,xarray as xr
from concurrent.futures import ProcessPoolExecutor
REG={'boite':(35,58,105,146),'Eurasie':(40,70,40,150),'SibOcc':(50,65,60,100),'EurRus':(45,65,20,60),'Mongolie':(40,55,85,105)}
def rm(d): return xr.Dataset({k:(lambda x:x.weighted(np.cos(np.deg2rad(x.lat))).mean(('lat','lon')))(d.sel(lat=slice(b,a),lon=slice(c,e))) for k,(a,b,c,e) in REG.items()})
def un(y):
    with xr.open_dataset(f'/home/tow/WINDOW/DATA/ERA5_daily/t2m/t2m_era5_daily_{y}.nc') as d:
        return rm(d.t2m.sel(latitude=slice(80,20),longitude=slice(0,200)).rename(latitude='lat',longitude='lon').load())
if __name__=='__main__':
    m=sys.argv[1]
    if m=='era5':
        with ProcessPoolExecutor(6) as ex: o=xr.concat(list(ex.map(un,range(1979,2025))),'time')
        o.to_netcdf('/home/tow/WINDOW/DATA/ARTICLE/era5_reg.nc')
    else: o=rm(xr.open_dataset(f'/home/tow/WINDOW/DATA/ARTICLE/s2s_t2m_{m}.nc').t2m.load()); o.to_netcdf(f'/home/tow/WINDOW/DATA/ARTICLE/reg_{m}.nc')
    print(m,dict(o.sizes),'nan',int(sum(o[k].isnull().sum() for k in o)))
