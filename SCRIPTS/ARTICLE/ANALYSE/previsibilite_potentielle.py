# C1: previsibilite potentielle (modele parfait) contre skill reel, t2m sem. 3+4, versions 2025, 11 membres. Usage: previsibilite_potentielle.py <modele>
#  reel : moyenne de 10 membres (chaque membre retire a tour de role) contre ERA5 ; potentiel : la meme moyenne contre le membre retire.
#  S/T : part de variance inter-annuelle previsible, var(moy. ens.) - var intra/11, sur variance totale.
#  couplages par membre individuel (comparables aux obs, contrairement a la moyenne d'ensemble).
import sys,glob,os,numpy as np,xarray as xr,pandas as pd
mod=sys.argv[1]; rng=np.random.default_rng(0); NB=3000
REG={'boite':(35,58,105,146),'Eurasie':(40,70,40,150),'SibOcc':(50,65,60,100)}; f=f'/home/tow/WINDOW/DATA/ARTICLE/mem_{mod}.nc'
if not os.path.exists(f):
    o=[]
    for g in sorted(glob.glob(f'/hpcperm/tow/S2S_MEMBRES/t2m_{mod}_v2025_*.nc')):
        d=xr.open_dataset(g).t2m.load(); o.append(xr.Dataset({k:(lambda x:x.weighted(np.cos(np.deg2rad(x.lat))).mean(('lat','lon')))(d.sel(lat=slice(b,a),lon=slice(c,e))) for k,(a,b,c,e) in REG.items()}))
    xr.concat(o,'init').sortby('init').transpose('init','number','day').to_netcdf(f)
M=xr.open_dataset(f).load(); t=pd.DatetimeIndex(M.init.values); A0=np.unique(t.year); assert not any(bool(M[k].isnull().any()) for k in M) and t.is_unique
E=xr.open_dataset('/home/tow/WINDOW/DATA/ARTICLE/era5_reg.nc').load(); j=pd.DatetimeIndex(E.time.values).normalize().get_indexer(t); md=t[t.year==A0[1]].strftime('%m%d').to_numpy()
ob=lambda k,a,b:np.array([E[k].values[i+a:i+b+1].mean() for i in j]); pr=lambda k,a,b:M[k].sel(day=slice(a+1,b+1)).mean('day').values   # (init, membre)
q=lambda x:'[%+.2f %+.2f]'%tuple(np.percentile(x,[2.5,97.5]))
for A in (A0,np.arange(2005,2021)):
    ny=len(A); ix=rng.integers(0,ny,(NB,ny)); u=A-A.mean()
    def an(v,w):   # -> (an, init[, membre]) anomalies, tendance retiree
        z=np.stack([v[t.year==y] for y in A])[:,w]; z=z-z.mean(0); return z-np.tensordot(u,np.tensordot(u,z,(0,0))/(u@u),0)
    def r(x,y,i=None): s=np.stack([(x*y),(x*x),(y*y)],-1).reshape(ny,-1,3).sum(1); s=s.sum(0) if i is None else s[i].sum(1); return s[...,0]/np.sqrt(s[...,1]*s[...,2])
    for k in ('boite','Eurasie'):
        B={}; print(f'\n== {mod} {A[0]}-{A[-1]} n={ny} {k}')
        for ns,(a,b) in {'plateau':('0110','0310'),'printemps':('0401','0520')}.items():
            w=(md>=a)&(md<=b); o=an(ob(k,19,31),w); p=an(pr(k,19,31),w); so=o.std(0); sp=np.sqrt((p**2).mean((0,2))); O=o/so; P=p/sp[None,:,None]; L=(P.sum(2,keepdims=True)-P)/10   # L[...,m]: moyenne sans m
            OO=np.repeat(O[...,None],11,2); re,po=r(L,OO),r(L,P); bre,bpo=r(L,OO,ix),r(L,P,ix); B[ns]=(re,po,bre,bpo)
            ve=(P.mean(2)**2).mean(); vi=((P-P.mean(2,keepdims=True))**2).sum()/(P.shape[0]*P.shape[1]*10); S=(ve-vi/11)/(ve-vi/11+vi)
            print(f'  {ns:9s} skill reel {re:+.2f} {q(bre)} | potentiel {po:+.2f} {q(bpo)} | reel-potentiel {re-po:+.2f} {q(bre-bpo)} | S/T {S:.2f} | ecart-type obs {so.mean():.2f} K, membre {sp.mean():.2f} K')
            if k=='boite' or k=='Eurasie':
                for n,(kx,a1,b1) in {'SibOcc J12-18':('SibOcc',12,18),'propre J12-18':(k,12,18)}.items():
                    x=an(ob(kx,a1,b1),w); xp=an(pr(kx,a1,b1),w); x=x/x.std(0); xp=xp/np.sqrt((xp**2).mean((0,2)))[None,:,None]; rm=np.array([r(xp[...,m],P[...,m]) for m in range(11)]); ro=r(x,O); rb=r(xp,P,ix)-r(x,O,ix)
                    print(f'      {n} -> cible : obs {ro:+.2f} {q(r(x,O,ix))} | membres individuels {rm.mean():+.2f} (min {rm.min():+.2f} max {rm.max():+.2f}) | membres-obs {q(rb)} | moy. ens. {r(xp.mean(2),P.mean(2)):+.2f}')
                x=an(ob(k,-30,-1),w); x=x/x.std(0); X=np.repeat(x[...,None],11,2); print(f'      persistance 30j -> cible : obs {r(x,O):+.2f} | membres individuels {r(X,P):+.2f} | membres-obs {q(r(X,P,ix)-r(x,O,ix))}')
        a,b=B['plateau'],B['printemps']; print(f'  CHUTE plateau-printemps : reel {a[0]-b[0]:+.2f} {q(a[2]-b[2])} | potentiel {a[1]-b[1]:+.2f} {q(a[3]-b[3])} | chute reelle - potentielle {q((a[2]-b[2])-(a[3]-b[3]))}')
