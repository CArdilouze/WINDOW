# Lien Siberie occidentale (J+12-18) -> boite (J+19-31), t2m, versions 2025, moyenne d'ensemble : hiver, printemps, ecart (bootstrap des annees apparie). Usage: lien_siberie_boite.py <modele> [AAAA-AAAA]
import sys,glob,numpy as np,xarray as xr,pandas as pd
mod=sys.argv[1]; per=tuple(map(int,sys.argv[2].split('-'))) if len(sys.argv)>2 else (0,9999); rng=np.random.default_rng(0); P=[]
for g in sorted(glob.glob(f'/hpcperm/tow/S2S_MEMBRES/t2m_{mod}_v2025_*.nc')):
    with xr.open_dataset(g) as d:
        x=d.t2m.sel(day=slice(2,32)); f=lambda a,b,c,e:(lambda q:q.weighted(np.cos(np.deg2rad(q.lat))).mean(('lat','lon')))(x.sel(lat=x.lat[(x.lat>=a)&(x.lat<=b)],lon=x.lon[(x.lon>=c)&(x.lon<=e)])).mean('number').load()
        P.append(xr.Dataset({'so':f(50,65,60,100),'bo':f(35,58,105,146)}))
P=xr.concat(P,'init').sortby('init'); t=pd.DatetimeIndex(P.init.values); P=P.isel(init=np.where((t.year>=per[0])&(t.year<=per[1]))[0]); t=pd.DatetimeIndex(P.init.values); YR=np.unique(t.year); ny=len(YR); u=YR-YR.mean()
R=xr.open_dataset('/home/tow/WINDOW/DATA/ARTICLE/era5_reg.nc').load(); Rt=pd.DatetimeIndex(R.time.values).normalize(); i0=Rt.get_indexer(t); assert (i0>=0).all()
so,bo=P.so.transpose('init','day').values,P.bo.transpose('init','day').values; o=lambda n,a,b:np.stack([R[n].values[i+a:i+b+1].mean() for i in i0])
S={'sp':so[:,11:18].mean(1),'bp':bo[:,18:31].mean(1),'so':o('SibOcc',12,18),'bo':o('boite',19,31)}; md=t.strftime('%m%d')
def an(x): x=x.astype('f8')-x.mean(0); return x-u[:,None]*(u@x)[None]/(u@u)
D={}
for s,(a,b) in {'hiver':('0110','0310'),'printemps':('0401','0520')}.items():
    M=[m for m in np.unique(md) if a<=m<=b]; D[s]={k:an(np.stack([[v[(t.year==y)&(md==m)][0] for m in M] for y in YR])) for k,v in S.items()}
ix=[np.arange(ny)]+list(rng.integers(0,ny,(4000,ny)))
def cr(x,y): return (x*y).sum()/np.sqrt((x*x).sum()*(y*y).sum())
def stats(d,j):
    e={k:v[j] for k,v in d.items()}; b=(e['sp']*e['bp']).sum()/(e['sp']**2).sum(); res=e['bp']-b*e['sp']
    return [cr(e['sp'],e['so']),cr(e['bp'],e['bo']),cr(e['sp'],e['bo']),cr(res,e['bo']),cr(e['so'],e['bo'])]
Z={s:np.array([stats(d,j) for j in ix]) for s,d in D.items()}; print(f'== {mod} {YR[0]}-{YR[-1]} n={ny}')
for k,n in enumerate(('ACC Siberie J+12-18','ACC boite J+19-31','Siberie prevue / boite observee','boite prevue sans la part Siberie / boite observee','Siberie observee / boite observee')):
    f=lambda x:f'{x[0]:+.2f} [{np.percentile(x[1:],2.5):+.2f} {np.percentile(x[1:],97.5):+.2f}]'; print(f'  {n:52s} hiver {f(Z["hiver"][:,k])} printemps {f(Z["printemps"][:,k])} ecart {f(Z["hiver"][:,k]-Z["printemps"][:,k])}')
