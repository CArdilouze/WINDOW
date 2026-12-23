# Donnees des figures 1, 2, 3 et 5 -> DATA/ARTICLE/fig{1,2,3,5}.npz (la figure 4 se lit dans RESULTATS/bilan_*.txt). Usage: donnees_figures.py <1|2|3|5>
import sys,numpy as np,xarray as xr,pandas as pd
A_='/home/tow/WINDOW/DATA/ARTICLE/'; rng=np.random.default_rng(0); MOD=('ecmf','lfpw','rums'); SAI={'hiver':('0110','0310'),'printemps':('0401','0520')}; NB=2000; o={}; fig=sys.argv[1]
def an(x,A): x=x-x.mean(0); u=A-A.mean(); return x-np.tensordot(u,np.tensordot(u,x,(0,0))/(u@u),0).reshape(x.shape)
ic=lambda b:np.nanpercentile(b,[2.5,97.5],0)
if fig=='1':   # ACC par maille (blocs de 3 deg), moyenne d'ensemble
    z=np.load(A_+'t2m_3deg.npz'); T=pd.DatetimeIndex(z['t']); kl=(z['lat']>=21)&(z['lat']<=79); ko=z['lon']<=180; la,lo=z['lat'][kl],z['lon'][ko]; F=z['F'][:,kl][:,:,ko]; o.update(lat=la,lon=lo)
    L=xr.open_dataset(A_+'lsm.grib',engine='cfgrib',backend_kwargs={'indexpath':''}).lsm; o['terre']=L.sortby('latitude').interp(latitude=la,longitude=lo,method='nearest').values>.5
    for m in MOD:
        P=xr.open_dataset(f'{A_}s2s_t2m_{m}_v2025.nc').t2m.sel(day=slice(20,32)).mean('day').sortby('init').interp(lat=la,lon=lo).transpose('init','lat','lon').load(); t=pd.DatetimeIndex(P.init.values); A=np.unique(t.year); md=t[t.year==A[1]].strftime('%m%d').to_numpy(); i0=T.get_indexer(t); assert (i0>=0).all()
        f=lambda v:an(np.stack([v[t.year==y] for y in A]).astype('f8'),A); p,q=f(P.values),f(np.stack([F[i+19:i+32].mean(0) for i in i0]))
        for s,(a,b) in SAI.items():
            w=(md>=a)&(md<=b); x,y=p[:,w],q[:,w]; S=np.stack([x*y,x*x,y*y],-1).sum(1); r=lambda S:S[...,0]/np.sqrt(S[...,1]*S[...,2]); B=np.stack([r(S[i].sum(0)) for i in rng.integers(0,len(A),(1000,len(A)))]); o[f'{m}_{s}']=r(S.sum(0)); o[f'{m}_{s}_ic']=ic(B)
if fig in '25':
    E=xr.open_dataset(A_+'era5_reg.nc').load(); Et=pd.DatetimeIndex(E.time.values).normalize()
    for m in MOD:
        M=xr.open_dataset(f'{A_}mem_{m}.nc').load(); t=pd.DatetimeIndex(M.init.values); A=np.unique(t.year); ny=len(A); md=t[t.year==A[1]].strftime('%m%d').to_numpy(); j=Et.get_indexer(t); assert (j>=0).all(); ix=rng.integers(0,ny,(NB,ny)); g=lambda v:an(np.stack([v[t.year==y] for y in A]),A)
        ob=lambda k,a,b:g(np.array([E[k].values[i+a:i+b+1].mean() for i in j])); pr=lambda k,a,b:g(M[k].sel(day=slice(a+1,b+1)).mean('day').values)
        def r(x,y,i=None): s=np.stack([x*y,x*x,y*y],-1).reshape(ny,-1,3).sum(1); s=s.sum(0) if i is None else s[i].sum(1); return s[...,0]/np.sqrt(s[...,1]*s[...,2])
        if fig=='2':   # meme definition que previsibilite_potentielle.py : moyenne de 10 membres contre ERA5 (reel) ou contre le membre retire (potentiel), fenetres glissantes de 3 inits
            o[f'{m}_md']=md[1:-1].astype('U4')
            for k in ('Eurasie','boite'):
                O,P=ob(k,19,31),pr(k,19,31); R=[]
                for c in range(1,len(md)-1):
                    w=slice(c-1,c+2); x=O[:,w]; p=P[:,w]; x=x/x.std(0); p=p/np.sqrt((p**2).mean((0,2)))[None,:,None]; l=(p.sum(2,keepdims=True)-p)/10; x=np.repeat(x[...,None],11,2); R.append([r(l,x),*ic(r(l,x,ix)),r(l,p),*ic(r(l,p,ix))])
                o[f'{m}_{k}']=np.array(R)
        else:
            sp,bp,so,bo=pr('SibOcc',12,18).mean(2),pr('boite',19,31).mean(2),ob('SibOcc',12,18),ob('boite',19,31)
            for s,(a,b) in SAI.items():
                w=(md>=a)&(md<=b); x=[v[:,w] for v in (sp,bp,so,bo)]; o[f'{m}_{s}_liens']=np.array([[r(u,v),*ic(r(u,v,ix))] for u,v in ((x[2],x[3]),(x[0],x[1]),(x[0],x[3]))])
                f=(abs(x[0])>np.median(abs(x[0]),0)).astype(float); c=lambda f:r(x[1]*f,x[3]*f); d=lambda f:r(x[1]*f,x[3]*f,ix); o[f'{m}_{s}_force']=np.array([[c(f),*ic(d(f))],[c(1-f),*ic(d(1-f))],[c(f)-c(1-f),*ic(d(f)-d(1-f))]])
                print(m,s,o[f'{m}_{s}_liens'].round(2).tolist(),o[f'{m}_{s}_force'].round(2).tolist())
if fig=='3':   # T' 850 hPa regresse sur la Siberie occidentale (methode de bilan_era5.py)
    YR=np.arange(1979,2025); ny=len(YR); V={k:[] for k in ('t850','u','v')}
    for y in YR:
        with xr.open_dataset(f'/hpcperm/tow/ERA5_850/bilan850_{y}.nc') as d:
            d=d[list(V)].sel(lat=slice(72,31),lon=slice(40,162)).load(); t=pd.DatetimeIndex(d.time.values); k=~((t.month==2)&(t.day==29)); la,lo=d.lat.values,d.lon.values
            for n in V: V[n].append(d[n].values[k])
    V={n:np.stack(x) for n,x in V.items()}; nd=V['u'].shape[1]; cal=pd.date_range('2001-01-01',periods=nd); K=np.ones(31); nk=np.convolve(np.ones(nd),K,'same'); cl={n:np.apply_along_axis(lambda q:np.convolve(q,K,'same'),0,x.mean(0))/nk[:,None,None] for n,x in V.items()}; T=V['t850']-cl['t850'].astype('f4')
    z=xr.open_dataset(A_+'orog.grib',engine='cfgrib',backend_kwargs={'indexpath':''}).z.sel(latitude=la,longitude=lo).values/9.81; W=((la[:,None]>=40)&(la[:,None]<=60)&(z<1300))*np.cos(np.deg2rad(la))[:,None]; n=W.sum(0); H=(T*W).sum(2)/np.where(n>0,n,np.nan)
    E=xr.open_dataset(A_+'era5_reg.nc').load(); x=E.SibOcc.to_series(); x.index=pd.DatetimeIndex(E.time.values).normalize(); so=an(np.stack([x[(x.index.year==y)&~((x.index.month==2)&(x.index.day==29))].values[:nd] for y in YR]),YR); H=an(H,YR); mm=cal.strftime('%m%d'); ix=rng.integers(0,ny,(NB,ny)); LG=np.arange(-10,21); o.update(lat=la,lon=lo,lag=LG,z=z)
    for s,(a,b) in {'hiver':('0125','0325'),'printemps':('0416','0604')}.items():
        C=np.where((mm>=a)&(mm<=b))[0][::4]; I=np.stack([so[:,c-3:c+4].mean(1) for c in C],1); I/=I.std(); D=(I**2).sum(1); N=sum(I[:,q][:,None,None]*H[:,c-10:c+21] for q,c in enumerate(C)); bt=np.stack([N[i].sum(0)/D[i].sum() for i in ix]); o[s+'_H']=N.sum(0)/D.sum(); o[s+'_Hic']=ic(bt)
        o[s+'_T']=np.stack([sum((I[:,q][:,None,None]*an(T[:,c+l0:c+l1+1].mean(1),YR)).sum(0) for q,c in enumerate(C))/D.sum() for l0,l1 in ((-3,3),(4,10))]); o[s+'_u'],o[s+'_v']=(np.mean([cl[n][c-3:c+11].mean(0) for c in C],0) for n in 'uv')
np.savez(f'{A_}fig{fig}.npz',**o); print('fig',fig,'ok')
