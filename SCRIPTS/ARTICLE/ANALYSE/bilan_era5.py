# C5 : bilan de temperature a 850 hPa, ERA5 1979-2024, moyennes journalieres, 1,5 deg. dT'/dt = -[V].grad T' - V'.grad[T] - (V'.grad T')' + (S w)' + residu. [ ] = climatologie journaliere lissee 31 j.
# Regression de chaque terme moyenne sur la boite (altitude < 1300 m) sur l'indice SO (t2m Siberie occidentale, moyenne 7 j, normalise), decalages -10..+20 j autour du centre de la semaine. Usage: bilan_era5.py <hiver|printemps>
import sys,glob,numpy as np,xarray as xr,pandas as pd
sai=sys.argv[1]; rng=np.random.default_rng(0); YR=np.arange(1979,2025); ny=len(YR)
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
S=(0.2857*T/85000.-(V['t925']-V['t700'])/22500.)*V['w']
A={"T'":Ta,'adv moy zonale':-ub*gx(Ta)*J,'adv moy merid.':-vb*gy(Ta)*J,'vent anormal u':-ua*gx(Tb)*J,'vent anormal v':-va*gy(Tb)*J,'non lineaire':-(ua*gx(Ta)+va*gy(Ta))*J,'vertical':S*J}
dT=np.full_like(T,np.nan); dT[:,1:-1]=(T[:,2:]-T[:,:-2])/2; A['tendance']=dT
z=xr.open_dataset('/home/tow/WINDOW/DATA/ARTICLE/orog.grib',engine='cfgrib',backend_kwargs={'indexpath':''}).z.sel(latitude=la,longitude=lo).values/9.81; bas=z<1300
mk=lambda p,q,r,s:((la[:,None]>=p)&(la[:,None]<=q)&(lo>=r)&(lo<=s)&bas)*np.cos(np.deg2rad(la))[:,None]
B=mk(35,58,105,146); print(f'== {sai} ; mailles de la boite gardees {100*(B>0).sum()/((la[:,None]>=35)&(la[:,None]<=58)&(lo>=105)&(lo<=146)).sum():.0f} %'); B=B/B.sum(); SO=mk(50,65,60,100); SO/=SO.sum()
def an(x): x=x-x.mean(0); u=YR-YR.mean(); return x-np.tensordot(u,np.tensordot(u,x,(0,0))/(u@u),0)
R={n:an((X*B).sum((-1,-2))) for n,X in A.items()}; R['adv vent moyen']=R['adv moy zonale']+R['adv moy merid.']; R['adv vent anormal']=R['vent anormal u']+R['vent anormal v']
R['residu']=R['tendance']-R['adv vent moyen']-R['adv vent anormal']-R['non lineaire']-R['vertical']
E=xr.open_dataset('/home/tow/WINDOW/DATA/ARTICLE/era5_reg.nc').load(); Te=pd.DatetimeIndex(E.time.values).normalize()
def ser(n): x=E[n].to_series(); x.index=Te; return an(np.stack([x[(x.index.year==y)&~((x.index.month==2)&(x.index.day==29))].values[:nd] for y in YR]))
so,bo=ser('SibOcc'),ser('boite'); d0,d1={'hiver':('0125','0325'),'printemps':('0416','0604')}[sai]; mm=cal.strftime('%m%d'); C=np.where((mm>=d0)&(mm<=d1))[0][::4]
wk=lambda x,c:x[:,c-3:c+4].mean(1); I=np.stack([wk(so,c) for c in C],1); I/=I.std(); LG=np.arange(-10,21)
f=np.stack([R['tendance'][:,c-10:c+21] for c in C],1); g=np.stack([(R['tendance']-R['residu'])[:,c-10:c+21] for c in C],1); print(f'  fermeture jour a jour sur la boite : r(tendance, somme des termes) {np.corrcoef(f.ravel(),g.ravel())[0,1]:.2f}, pente {(f*g).sum()/(g*g).sum():.2f}, ecart-type tendance {f.std():.2f} residu {(f-g).std():.2f} K/j')
ix=rng.integers(0,ny,(2000,ny)); q=lambda x:'[%+.2f %+.2f]'%tuple(np.percentile(x,[2.5,97.5]))
def reg(I,X): # X an,date,lag -> pente par annee (num,den)
    return (I[...,None]*X).sum(1),(I**2).sum(1)
def out(I,win,nom):
    print(f'  -- {nom} : K (T\') et K/j par ecart-type d\'indice ; fenetres de decalage en jours'); 
    for n in ("T'",'tendance','adv vent moyen','adv moy zonale','adv moy merid.','adv vent anormal','vent anormal u','vent anormal v','non lineaire','vertical','residu'):
        X=np.stack([R[n][:,c-10:c+21] for c in C],1); N,D=reg(I,X); s='   %-17s'%n
        for a_,b_ in win: k=(LG>=a_)&(LG<=b_); v=N[:,k].mean(1); s+=f' {a_:+d}..{b_:+d}: {v.sum()/D.sum():+.2f} {q(v[ix].sum(1)/D[ix].sum(1))}'
        k=(LG>=-3)&(LG<=10); v=N[:,k].mean(1); s+=' | -3..+10 par periode '+' '.join(f'{v[(YR>=p)&(YR<=r)].sum()/D[(YR>=p)&(YR<=r)].sum():+.2f}' for p,r in ((1979,1993),(1994,2008),(2009,2024))); print(s)
out(I,((-10,-4),(-3,3),(4,10),(11,20)),'apres une Siberie occidentale chaude')
I2=np.stack([bo[:,c-6:c+7].mean(1) for c in C],1); I2/=I2.std(); out(I2,((-10,-4),(-3,3),(4,10)),'autour d une boite chaude (t2m 13 j, centre = 0)')
# suivi vers l'est : T' 850 par longitude, 40-60N, et part de chaque terme
for l1 in range(60,150,15):
    k=mk(40,60,l1,l1+15); k=k/k.sum(); s=f'   T\' 40-60N {l1}-{l1+15}E :'; x=an((Ta*k).sum((-1,-2))); N,D=reg(I,np.stack([x[:,c-10:c+21] for c in C],1)); b=N.sum(0)/D.sum(); print(s+' '.join(f'J{L:+d} {b[LG==L][0]:+.2f}' for L in (-10,-5,-2,0,2,5,10,15,20)))
k=B>0; print(f'  vent moyen u 850 sur la boite {np.mean([(ub[c]*B).sum() for c in C]):.1f} m/s, v {np.mean([(vb[c]*B).sum() for c in C]):.1f}; gradient zonal moyen de T (K/1000 km) {1e6*np.mean([(gx(Tb[c])*B).sum() for c in C]):+.1f}, meridien {1e6*np.mean([(gy(Tb[c])*B).sum() for c in C]):+.1f}')
