# C5 : echange des vents. Advection de T' (850 hPa, ERA5 1979-2024) par le vent moyen, en croisant anomalie et vent d hiver et de printemps. Meme methode que bilan_era5.py. Usage: echange_vents.py
import sys,glob,numpy as np,xarray as xr,pandas as pd
rng=np.random.default_rng(0); YR=np.arange(1979,2025); ny=len(YR)
sel=dict(lat=slice(72,31),lon=slice(40,162)); V={k:[] for k in ('u','v','w','t700','t850','t925')}
for y in YR:
    with xr.open_dataset(f'/hpcperm/tow/ERA5_850/bilan850_{y}.nc') as d:
        d=d.sel(**sel).load(); t=pd.DatetimeIndex(d.time.values); k=~((t.month==2)&(t.day==29)); la,lo=d.lat.values.astype('f8'),d.lon.values.astype('f8')
        for n in V: V[n].append(d[n].values[k])
V={n:np.stack(x) for n,x in V.items()}; nd=V['u'].shape[1]; cal=pd.date_range('2001-01-01',periods=nd)
a=6.371e6; dx=a*np.cos(np.deg2rad(la))[:,None]*np.deg2rad(1.5); dy=a*np.deg2rad(1.5); J=86400.
gx=lambda T:np.gradient(T,axis=-1)/dx.astype('f4'); gy=lambda T:-np.gradient(T,axis=-2)/np.float32(dy)   # lat decroissante
def clim(X):
    m=X.mean(0); K=np.ones(31); n=np.convolve(np.ones(nd),K,'same'); return (np.apply_along_axis(lambda z:np.convolve(z,K,'same'),0,m)/n[:,None,None]).astype('f4')
T=V['t850']; Tb,ub,vb=clim(T),clim(V['u']),clim(V['v']); Ta,ua,va=T-Tb,V['u']-ub,V['v']-vb
z=xr.open_dataset('/home/tow/WINDOW/DATA/ARTICLE/orog.grib',engine='cfgrib',backend_kwargs={'indexpath':''}).z.sel(latitude=la,longitude=lo).values/9.81; bas=z<1300
mk=lambda p,q,r,s:((la[:,None]>=p)&(la[:,None]<=q)&(lo>=r)&(lo<=s)&bas)*np.cos(np.deg2rad(la))[:,None]
B=mk(35,58,105,146); print(f'== echange ; mailles de la boite gardees {100*(B>0).sum()/((la[:,None]>=35)&(la[:,None]<=58)&(lo>=105)&(lo<=146)).sum():.0f} %'); B=B/B.sum(); SO=mk(50,65,60,100); SO/=SO.sum()
def an(x): x=x-x.mean(0); u=YR-YR.mean(); return x-np.tensordot(u,np.tensordot(u,x,(0,0))/(u@u),0)
E=xr.open_dataset('/home/tow/WINDOW/DATA/ARTICLE/era5_reg.nc').load(); Te=pd.DatetimeIndex(E.time.values).normalize()
def ser(n): x=E[n].to_series(); x.index=Te; return an(np.stack([x[(x.index.year==y)&~((x.index.month==2)&(x.index.day==29))].values[:nd] for y in YR]))
so,bo=ser('SibOcc'),ser('boite')
mm=cal.strftime('%m%d'); LG=np.arange(-3,11); ix=rng.integers(0,ny,(1000,ny)); D={}
for sa,(d0,d1) in {'hiver':('0125','0325'),'printemps':('0416','0604')}.items():
    C=np.where((mm>=d0)&(mm<=d1))[0][::4]; I=np.stack([so[:,c-3:c+4].mean(1) for c in C],1); I/=I.std()
    m_=sum(I[:,q_][:,None,None]*0 for q_ in [0]); N=np.zeros((ny,len(la),len(lo)))
    for q_,c in enumerate(C): N+=I[:,q_][:,None,None]*Ta[:,c-3:c+11].mean(1)   # motif T' moyen, decalages -3..+10
    D[sa]=dict(N=N,d=(I**2).sum(1),u=np.mean([ub[c-3:c+11].mean(0) for c in C],0),v=np.mean([vb[c-3:c+11].mean(0) for c in C],0))
for a_,b_ in ((x,y) for x in D for y in D):
    w=D[b_]; F=[(-(w['u']*gx(D[a_]['N']))*J*B).sum((-1,-2)),(-(w['v']*gy(D[a_]['N']))*J*B).sum((-1,-2))]; d=D[a_]['d']; q=lambda f:'%+.2f [%+.2f %+.2f]'%((f.sum()/d.sum(),)+tuple(np.percentile(f[ix].sum(1)/d[ix].sum(1),[2.5,97.5])))
    print(f"  anomalie T' de {a_:9s} x vent moyen de {b_:9s} : total {q(F[0]+F[1])} K/j ; zonal {q(F[0])} merid. {q(F[1])}")
print('  vent moyen 850 sur la boite (u, v m/s), 1er et 15 du mois : '+' '.join(f'{cal[c]:%d/%m} {(ub[c]*B).sum():.1f},{(vb[c]*B).sum():.1f}' for c in np.where(np.isin(cal.day,(1,15)))[0]))
