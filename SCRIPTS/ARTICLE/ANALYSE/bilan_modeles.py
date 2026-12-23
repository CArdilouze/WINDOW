# C5 modeles : transport de T' a 850 hPa vers la boite dans les re-previsions v2025 (11 membres) contre ERA5 (memes inits, memes annees, meme methode). Usage: bilan_modeles.py <modele> <hiver|printemps>
# Indice : t2m Siberie occidentale J+12..J+18 (centre J+15), decalage = echeance - 15. Regression poolee membres x annees x inits ; IC : bootstrap des annees. Pas de w : adv. par le vent moyen, par le vent anormal, non lineaire, tendance.
import sys,glob,numpy as np,xarray as xr,pandas as pd
from scipy.ndimage import uniform_filter1d as uf
mod,sai=sys.argv[1:3]; rng=np.random.default_rng(0); H='/hpcperm/tow/S2S_MEMBRES/'; d0,d1={'hiver':('0110','0310'),'printemps':('0401','0520')}[sai]
def lire(p,**k):
    o=[]
    for g in sorted(glob.glob(f'{H}{p}_{mod}_v2025_*.nc')):
        with xr.open_dataset(g) as d:
            md=pd.DatetimeIndex(d.init.values).strftime('%m%d'); w=(md>=d0)&(md<=d1)
            if w.any(): o.append(d.isel(init=np.where(w)[0]).sel(**k).load())
    return xr.concat(o,'init').sortby('init')
D=lire('uvt850',lat=slice(72,31),lon=slice(40,162),day=slice(2,32)).transpose('init','number','day','lat','lon'); la,lo=D.lat.values.astype('f8'),D.lon.values.astype('f8'); t=pd.DatetimeIndex(D.init.values)
P=lire('t2m',day=slice(2,32)); assert (P.init.values==D.init.values).all() and (P.number.values==D.number.values).all(); P=P.t2m.transpose('init','number','day','lat','lon')
rg=lambda a,b,c,d:(lambda x:x.weighted(np.cos(np.deg2rad(x.lat))).mean(('lat','lon')).values.astype('f8'))(P.sel(lat=P.lat[(P.lat>=a)&(P.lat<=b)],lon=P.lon[(P.lon>=c)&(P.lon<=d)]))
YR=np.unique(t.year); ny=len(YR); MD=np.unique(t.strftime('%m%d')); ni=len(MD); nm=D.sizes['number']; assert len(t)==ny*ni; od=np.array([[np.where((t.year==y)&(t.strftime('%m%d')==m))[0][0] for m in MD] for y in YR])
a=6.371e6; dx=(a*np.cos(np.deg2rad(la))[:,None]*np.deg2rad(1.5)).astype('f4'); dy=np.float32(a*np.deg2rad(1.5)); J=np.float32(86400.); gx=lambda T:np.gradient(T,axis=-1)/dx; gy=lambda T:-np.gradient(T,axis=-2)/dy
z=xr.open_dataset('/home/tow/WINDOW/DATA/ARTICLE/orog.grib',engine='cfgrib',backend_kwargs={'indexpath':''}).z.sel(latitude=la,longitude=lo).values/9.81
nn=~np.isnan(D.t.values).any((0,1,2)); vo=np.ones_like(nn)
for i in (-1,0,1):
    for j in (-1,0,1): vo&=np.roll(nn,(i,j),(0,1))
bas=(z<1300)&vo; mk=lambda p,q,r,s:(lambda m:m/m.sum())(((la[:,None]>=p)&(la[:,None]<=q)&(lo>=r)&(lo<=s)&bas)*np.cos(np.deg2rad(la))[:,None])
B=mk(35,58,105,146); BB=(la[:,None]>=35)&(la[:,None]<=58)&(lo>=105)&(lo<=146); LN={f'{l}E':mk(40,60,l,l+15) for l in range(60,150,15)}
u=YR-YR.mean()
def an(x): x=x-x.mean((0,2),keepdims=True); return x-u.reshape((-1,)+(1,)*(x.ndim-1))*np.tensordot(u,x.mean(2),(0,0))[None,:,None]/(u@u)   # an,init,membre,...
mo=lambda X,k:np.where(k>0,X,0).reshape(X.shape[:-2]+(-1,))@k.ravel()
def termes(T,U,V,Tb,Ub,Vb):   # ... temps,lat,lon -> series
    Ta,ua,va=T-Tb,U-Ub,V-Vb; o={"T'":mo(Ta,B),'adv moy zonale':mo(-Ub*gx(Ta)*J,B),'adv moy merid.':mo(-Vb*gy(Ta)*J,B),'vent anormal':mo(-(ua*gx(Tb)+va*gy(Tb))*J,B),'non lineaire':mo(-(ua*gx(Ta)+va*gy(Ta))*J,B)}
    for n,k in LN.items(): o['L'+n]=mo(Ta,k)
    return o
# modele
M={}; VM=[]; CM={}
for i in range(ni):
    X=[D[v].values[od[:,i]] for v in 'tuv']; C=[uf(x.mean((0,1)),7,axis=0,mode='nearest') for x in X]; CM[i]=C; VM.append([(mo(C[1],B)).mean(),(mo(C[2],B)).mean(),1e6*mo(gx(C[0]),B).mean(),1e6*mo(gy(C[0]),B).mean()])
    for n,s in termes(*X,*C).items(): M.setdefault(n,[]).append(s)
M={n:np.stack(x,1) for n,x in M.items()}
so=rg(50,65,60,100)[od]; bo=rg(35,58,105,146)[od]
# ERA5
EV={}; TE=[]
for y in YR:
    with xr.open_dataset(f'/hpcperm/tow/ERA5_850/bilan850_{y}.nc') as d:
        d=d[['t850','u','v']].sel(lat=slice(72,31),lon=slice(40,162)).load(); TE.append(pd.DatetimeIndex(d.time.values)); assert np.allclose(d.lat,la) and np.allclose(d.lon,lo)
        for n in d: EV.setdefault(n,[]).append(d[n].values)
cal=TE[0][~((TE[0].month==2)&(TE[0].day==29))].strftime('%m%d').to_numpy(); nd=len(cal); K=np.ones(31); nk=np.convolve(np.ones(nd),K,'same')
CE={n:np.apply_along_axis(lambda q:np.convolve(q,K,'same'),0,np.mean([x[tt.strftime('%m%d')!='0229'] for x,tt in zip(X,TE)],0))/nk[:,None,None] for n,X in EV.items()}; CE={n:x.astype('f4') for n,x in CE.items()}
R=xr.open_dataset('/home/tow/WINDOW/DATA/ARTICLE/era5_reg.nc').load(); Rt=pd.DatetimeIndex(R.time.values).normalize(); E={}; VE=[]; CEI={}
for i,m in enumerate(MD):
    ii=[]; Xs={n:[] for n in EV}
    for j,y in enumerate(YR):
        p=TE[j].get_loc(pd.Timestamp(f'{y}-{m[:2]}-{m[2:]}')); s=slice(p+1,p+32); c=[np.where(cal==('0228' if q=='0229' else q))[0][0] for q in TE[j][s].strftime('%m%d')]; ii.append(c)
        for n in EV: Xs[n].append(EV[n][j][s])
    ii=np.array(ii); X=[np.stack(Xs[n]) for n in ('t850','u','v')]; C=[CE[n][ii] for n in ('t850','u','v')]; CEI[i]=[c.mean(0) for c in C]
    VE.append([mo(C[1],B).mean(),mo(C[2],B).mean(),1e6*mo(gx(C[0]),B).mean(),1e6*mo(gy(C[0]),B).mean()])
    for n,s in termes(*X,*C).items(): E.setdefault(n,[]).append(s[:,None])
E={n:np.stack(x,1) for n,x in E.items()}
ser=lambda n:np.stack([np.stack([R[n].values[(q:=Rt.get_loc(pd.Timestamp(f'{y}-{m[:2]}-{m[2:]}')))+1:q+32] for m in MD]) for y in YR])[:,:,None].astype('f8')
soE,boE=ser('SibOcc'),ser('boite')
LG=np.arange(1,32)-15; F=[(-3,3),(4,10),(11,16),(-3,10)]; ix=rng.integers(0,ny,(2000,ny)); q=lambda x:'[%+.2f %+.2f]'%tuple(np.percentile(x,[2.5,97.5]))
def prep(S,so,bo):
    S={n:an(x) for n,x in S.items()}; S['t2m boite']=an(bo); S['adv vent moyen']=S['adv moy zonale']+S['adv moy merid.']; d=np.full_like(S["T'"],np.nan); d[...,1:-1]=(S["T'"][...,2:]-S["T'"][...,:-2])/2; S['tendance']=d; I=an(so)[...,11:18].mean(-1); sd=I.std(); return S,I/sd,sd
M,IM,sm=prep(M,so,bo); E,IE,se=prep(E,soE,boE)
def reg(S,I,n): return np.einsum('aim,aiml->al',I,S[n]),(I**2).sum((1,2))
print(f'== {mod} {sai} {YR[0]}-{YR[-1]} n={ny} inits={ni} membres={nm} ; mailles de la boite gardees {100*(B>0).sum()/BB.sum():.0f} % ; ecart-type indice SO modele {sm:.2f} ERA5 {se:.2f} K')
for n in ("T'",'t2m boite','tendance','adv vent moyen','adv moy zonale','adv moy merid.','vent anormal','non lineaire'):
    Nm,Dm=reg(M,IM,n); Ne,De=reg(E,IE,n); s=f'  {n:15s}'
    for a_,b_ in F:
        k=(LG>=a_)&(LG<=b_); x,y=Nm[:,k].mean(1),Ne[:,k].mean(1); bx,by=x[ix].sum(1)/Dm[ix].sum(1),y[ix].sum(1)/De[ix].sum(1); s+=f' | {a_:+d}..{b_:+d} mod {x.sum()/Dm.sum():+.2f} {q(bx)} era {y.sum()/De.sum():+.2f} {q(by)} ecart {q(bx-by)}'
    print(s)
for n in LN:
    f=lambda S,I:(lambda r:r[0].sum(0)/r[1].sum())(reg(S,I,'L'+n)); x,y=f(M,IM),f(E,IE); print(f"  T' 40-60N {n:5s} mod "+' '.join(f'J{L:+d} {x[LG==L][0]:+.2f}' for L in (-5,-2,0,2,5,10,15))+' || era '+' '.join(f'{y[LG==L][0]:+.2f}' for L in (-5,-2,0,2,5,10,15)))
print('  vent moyen u,v (m/s), gradT zonal, merid. (K/1000 km) boite : mod '+' '.join(f'{x:+.1f}' for x in np.mean(VM,0))+' || era '+' '.join(f'{x:+.1f}' for x in np.mean(VE,0)))
# prevision : moyenne d'ensemble et fenetre d'opportunite selon |SO prevu|
p,o=an(bo)[...,18:31].mean((2,3)),an(boE)[...,18:31].mean((2,3)); sp=an(so)[...,11:18].mean((2,3)); soo=an(soE)[...,11:18].mean((2,3)); r=lambda w,j=slice(None):(p[j]*o[j]*w[j]).sum()/np.sqrt((p[j]**2*w[j]).sum()*(o[j]**2*w[j]).sum())
print(f'  ACC boite sem. 3+4 {r(np.ones_like(p)):+.2f} {q([r(np.ones_like(p),j) for j in ix])} ; ACC SO J+12-18 {np.corrcoef(sp.ravel(),soo.ravel())[0,1]:+.2f} ; r(SO prevu, boite prevue) {np.corrcoef(sp.ravel(),p.ravel())[0,1]:+.2f} ; r(SO prevu, boite observee) {np.corrcoef(sp.ravel(),o.ravel())[0,1]:+.2f} ; r(SO obs, boite obs) {np.corrcoef(soo.ravel(),o.ravel())[0,1]:+.2f}')
for nom,x in (('|SO prevu|',abs(sp)),('|SO observe|',abs(soo))):
    g=(x>np.median(x,0)).astype(float); f=1-g; print(f'  {nom} fort : ACC {r(g):+.2f} faible {r(f):+.2f} ecart {q([r(g,j)-r(f,j) for j in ix])}')
