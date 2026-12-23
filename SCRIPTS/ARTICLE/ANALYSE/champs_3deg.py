# Champs journaliers ERA5 20-90N moyennes sur des blocs de 3 deg, 1979-2024 -> <var>_3deg.npz. Usage: champs_3deg.py <t2m|z500|z50>
import sys,numpy as np,xarray as xr
v=sys.argv[1]; F=[];T=[]
for y in range(1979,2025):
    with xr.open_dataset(f'/home/tow/WINDOW/DATA/ERA5_daily/{v}/{v}_era5_daily_{y}.nc') as d:
        x=d[{'t2m':'t2m'}.get(v,'z')]; assert x.latitude[0]==90
        a=x.isel(latitude=slice(0,72)).values; la=x.latitude.values[:72]; lo=x.longitude.values; T.append(d.time.values.astype('datetime64[D]'))
    w=np.cos(np.deg2rad(la)).clip(1e-6).reshape(24,3); a=a.reshape(len(a),24,3,120,3).mean(-1)
    F.append(((a*w[None,:,:,None]).sum(2)/w.sum(1)[None,:,None]).astype('f4'))
F=np.concatenate(F); assert np.isfinite(F).all()
np.savez(f'/home/tow/WINDOW/DATA/ARTICLE/{v}_3deg.npz',F=F,t=np.concatenate(T),lat=la.reshape(24,3).mean(1),lon=lo.reshape(120,3).mean(1)); print(v,F.shape)
