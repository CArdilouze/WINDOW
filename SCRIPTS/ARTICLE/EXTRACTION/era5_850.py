# ERA5 pour le bilan de temperature a 850 hPa : u, v, w, t a 850 ; t a 700 et 925. Moyennes journalieres (00,06,12,18 UTC), 1,5 deg (grille S2S), 15-80N 0-200E, janvier a juin.
# Sortie /hpcperm/tow/ERA5_850/bilan850_<annee>.nc. Usage: era5_850.py <annee> [annee...] ; annees deja faites sautees
import sys,os,subprocess,tempfile,numpy as np,pandas as pd,xarray as xr
O='/hpcperm/tow/ERA5_850/'
def lire(g): return xr.open_dataset(g,engine='cfgrib',backend_kwargs={'indexpath':''}).load()
for an in map(int,sys.argv[1:]):
    f=f'{O}bilan850_{an}.nc'
    if os.path.exists(f): print(f,'existe'); continue
    R=[]
    with tempfile.TemporaryDirectory(dir=os.environ.get('TMPDIR')) as tmp:
        with open(tmp+'/r','w') as q:
            for m in range(1,7):
                d=pd.Period(f'{an}-{m:02d}'); base=f'retrieve, class=ea, expver=1, stream=oper, type=an, levtype=pl, date={d.start_time:%Y-%m-%d}/to/{d.end_time:%Y-%m-%d}, time=00/06/12/18, grid=1.5/1.5, area=80/0/15/200'
                q.write(f'{base}, levelist=850, param=u/v/w, target="{tmp}/v{m}.grib"\n{base}, levelist=700/850/925, param=t, target="{tmp}/t{m}.grib"\n')
        subprocess.run(['mars',tmp+'/r'],check=True,stdout=subprocess.DEVNULL)
        for m in range(1,7):
            V,T=lire(f'{tmp}/v{m}.grib'),lire(f'{tmp}/t{m}.grib'); D=V[['u','v','w']].drop_vars('isobaricInhPa')
            for n in (700,850,925): D[f't{n}']=T.t.sel(isobaricInhPa=n,drop=True)
            assert D.sizes['time']==4*pd.Period(f'{an}-{m:02d}').days_in_month
            R.append(D.drop_vars(['valid_time','step','number'],errors='ignore').resample(time='1D').mean())
    X=xr.concat(R,'time').rename(latitude='lat',longitude='lon').astype('f4'); n=X.sizes['time']; assert n==181+(an%4==0),n; assert not any(bool(X[v].isnull().any()) for v in X)
    with xr.open_dataset(f'/home/tow/WINDOW/DATA/ERA5_daily/t850/t850_era5_daily_{an}.nc') as r:   # controle : points communs (multiples de 3 deg)
        la=X.lat.values[(X.lat.values%3)==0]; lo=X.lon.values[(X.lon.values%3)==0]; i=[0,60,n-1]; e=float(abs(X.t850.isel(time=i).sel(lat=la,lon=lo).values-r.t.isel(time=i).sel(latitude=la).sel(longitude=np.where(lo%360>float(r.longitude.max()),lo-360,lo)).transpose('time','latitude','longitude').values).mean())
    assert e<.3,e
    X.to_netcdf(f+'.tmp',encoding={v:{'zlib':True,'complevel':1} for v in X}); os.replace(f+'.tmp',f); print(an,n,f'jours, ecart moyen a t850 deja sur disque {e:.3f} K',flush=True)
