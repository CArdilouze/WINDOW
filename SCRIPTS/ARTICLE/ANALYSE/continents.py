# Skill t2m sem. 3+4, versions 2025 : Eurasie, boite, Europe, Amerique du Nord (terres). Est (t2m_) + ouest (t2mW_). ACC regional, ACC median des mailles, ACC median des regions 23x41 deg, avec tests des ecarts. Usage: continents.py <modele> [AAAA-AAAA]
import sys,glob,numpy as np,xarray as xr,pandas as pd
mod=sys.argv[1]; per=tuple(map(int,sys.argv[2].split('-'))) if len(sys.argv)>2 else None; rng=np.random.default_rng(0); H='/hpcperm/tow/S2S_MEMBRES/'
z=np.load('/home/tow/WINDOW/DATA/ARTICLE/t2m_3deg.npz'); T=pd.DatetimeIndex(z['t']); lon=np.where(z['lon']>181,z['lon']-360,z['lon']); o_=np.argsort(lon); lon=lon[o_]; kl=(z['lat']>=23)&(z['lat']<=77); ko=(lon>=-178)&(lon<=178); la,lo=z['lat'][kl],lon[ko]; F=z['F'][:,kl][:,:,o_][:,:,ko]
def lire(p):
    o=[]
    for g in sorted(glob.glob(f'{H}{p}_{mod}_v2025_*.nc')):
        with xr.open_dataset(g) as d: o.append(d.t2m.sel(day=slice(20,32)).mean('day').mean('number').load())
    return xr.concat(o,'init').sortby('init')
E,O=lire('t2m'),lire('t2mW'); assert (E.init.values==O.init.values).all()
P=xr.concat([O.sel(lon=O.lon<0),E.sel(lon=(E.lon>=0)&(E.lon<=180))],'lon').interp(lat=la,lon=lo).transpose('init','lat','lon'); assert not bool(P.isnull().any()); t=pd.DatetimeIndex(P.init.values); P=P.values.astype('f8')
if per: k=(t.year>=per[0])&(t.year<=per[1]); P,t=P[k],t[k]
yy=t.year.values; A=np.unique(yy); ny=len(A); md=t[yy==A[1]].strftime('%m%d').to_numpy(); u=A-A.mean()
def an(v): x=np.stack([v[yy==y] for y in A]); x=x-x.mean(0); return x-np.tensordot(u,np.tensordot(u,x,(0,0))/(u@u),0)
i0=T.get_indexer(t); assert (i0>=0).all(); P=an(P); O=an(np.stack([F[i+19:i+32].mean(0) for i in i0]).astype('f8'))
L=xr.open_dataset('/home/tow/WINDOW/DATA/ARTICLE/lsm.grib',engine='cfgrib',backend_kwargs={'indexpath':''}).lsm; L=L.assign_coords(longitude=((L.longitude+180)%360)-180).sortby('longitude').sortby('latitude'); terre=L.interp(latitude=la,longitude=lo,method='nearest').values>.5; W=np.cos(np.deg2rad(la))[:,None]*terre
bx=lambda a,b,c,d:(la[:,None]>=a)&(la[:,None]<=b)&(lo>=c)&(lo<=d); RG={'Eurasie':bx(40,70,40,150),'boite':bx(35,58,105,146),'Europe':bx(36,70,-10,40),'Am.Nord':bx(30,70,-168,-55)}
ix=rng.integers(0,ny,(2000,ny)); q=lambda x:'[%+.2f %+.2f]'%tuple(np.percentile(x,[2.5,97.5]))
sm=lambda x,y,w:np.stack([x*y,x*x,y*y],-1).sum(1); rr=lambda s:s[...,0]/np.sqrt(s[...,1]*s[...,2])
# regions 23x41 deg contenues dans chaque continent
TU={n:[] for n in ('Eurasie','Europe','Am.Nord')}; dom={'Eurasie':(30,76,40,178),'Europe':(30,76,-14,58),'Am.Nord':(25,76,-170,-50)}
for n,(a0,a1,b0,b1) in dom.items():
    for a in range(a0,a1-22,3):
        for b in range(b0,b1-40,4):
            m=bx(a,a+23,b,b+41); w=np.cos(np.deg2rad(la))[:,None]*m
            if (w*terre).sum()/w.sum()>=.6: TU[n].append((w/w.sum()).ravel())
print(f'== {mod} v2025 {A[0]}-{A[-1]} n={ny}; regions 23x41 : '+' '.join(f'{n} {len(v)}' for n,v in TU.items()))
for s,(a,b) in {'hiver':('0110','0310'),'printemps':('0401','0520')}.items():
    w=(md>=a)&(md<=b); p,o=P[:,w],O[:,w]; B1,B2,B3={},{},{}; g=sm(p.reshape(ny,-1,len(la)*len(lo)),o.reshape(ny,-1,len(la)*len(lo)),0); txt=[]
    gb=np.stack([rr(g[i].sum(0)) for i in ix]); g0=rr(g.sum(0))
    for n,m in RG.items():
        k=W*m; k=k/k.sum(); S=sm((p*k).sum((2,3)),(o*k).sum((2,3)),0); B1[n]=rr(S[ix].sum(1)); j=(terre&m).ravel(); B2[n]=np.median(gb[:,j],1); l=f'{n} moyenne {rr(S.sum(0)):+.2f} {q(B1[n])} maille {np.median(g0[j]):+.2f} {q(B2[n])}'
        if n in TU: K=np.array(TU[n]).T; S=sm(p.reshape(ny,-1,len(K))@K,o.reshape(ny,-1,len(K))@K,0); B3[n]=np.median(rr(S[ix].sum(1)),1); l+=f' region {np.median(rr(S.sum(0))):+.2f} {q(B3[n])}'
        txt.append(l)
    print(f' {s}'); [print('   '+l) for l in txt]
    for x,y in (('Eurasie','Europe'),('Eurasie','Am.Nord')): print(f'   ecart {x}-{y} : moyenne {q(B1[x]-B1[y])} maille {q(B2[x]-B2[y])} region {q(B3[x]-B3[y])}')
    for y in ('Eurasie','Europe','Am.Nord'): print(f'   ecart boite-{y} maille {q(B2["boite"]-B2[y])}')
