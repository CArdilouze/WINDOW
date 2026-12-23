# Skill (ACC) de t2m sem. 3+4 (J+19..J+31), boite et Eurasie: re-previsions recentes (v2025) et anciennes. IC95 par bootstrap sur les annees.
# Anomalies par init (annees du sous-echantillon), tendance retiree (sauf 'brut'). Plateau: inits 10/01-10/03 ; printemps: 01/04-20/05.
import numpy as np,xarray as xr,pandas as pd
rng=np.random.default_rng(0); NB=5000
O=xr.open_dataset('/home/tow/WINDOW/DATA/ARTICLE/era5_reg.nc').load(); os_={k:O[k].to_series() for k in O}
def charge(f,k):
    d=xr.open_dataset(f'/home/tow/WINDOW/DATA/ARTICLE/reg_{f}.nc'); t=pd.DatetimeIndex(d.init.values); p=d[k].sel(day=slice(20,32)).mean('day').values
    s=os_[k]; dd=s.index.normalize(); i=dd.get_indexer(t); assert (i>=0).all()
    o=np.array([s.values[j+19:j+32].mean() for j in i]); assert (dd[i+31]-t==pd.Timedelta(days=31)).all()
    A=np.unique(t.year); m=lambda v:np.stack([v[t.year==y] for y in A]); return A,t[t.year==A[1]].strftime('%m%d').to_numpy(),m(o),m(p)
def an(z,A,det=True):
    z=z-z.mean(0); u=A-A.mean()
    if det: z=z-np.outer(u,(u@z)/(u@u))
    return z/z.std(0)
def prod(o,p): return np.stack([o*p,o*o,p*p],-1)          # (an, init, 3)
def acc(P,w,ix=None):                                      # w: inits ; ix (NB, ny) -> ACC pour chaque tirage
    S=P[:,w].sum(1); S=S.sum(0) if ix is None else S[ix].sum(1); return S[...,0]/np.sqrt(S[...,1]*S[...,2])
q=lambda x:'[%+.2f %+.2f]'%tuple(np.nanpercentile(x,[2.5,97.5]))
def bloc(nom,A,md,D,sel=None,det=True):
    s=np.ones(len(A),bool) if sel is None else np.isin(A,sel); A=A[s]; ny=len(A); ix=rng.integers(0,ny,(NB,ny))
    pl=(md>='0110')&(md<='0310'); pr=(md>='0401')&(md<='0520'); R={}
    P={k:prod(an(o[s],A,det),an(p[s],A,det)) for k,(o,p) in D.items()}
    txt=f'{nom:34s} n={ny:2d}'
    for k in P:
        a,b=acc(P[k],pl),acc(P[k],pr); ba,bb=acc(P[k],pl,ix),acc(P[k],pr,ix); R[k]=(a-b,ba-bb)
        txt+=f' | {k}: plat {a:+.2f} {q(ba)} print {b:+.2f} {q(bb)} chute {a-b:+.2f} {q(ba-bb)}'
    d=R['boite'][0]-R['Eurasie'][0]; txt+=f' | chute boite-Eurasie {d:+.2f} {q(R["boite"][1]-R["Eurasie"][1])}'
    print(txt); return P,A,ix
L={f:{k:charge(f,k) for k in ('boite','Eurasie')} for f in ('ecmf','ecmf_v2025','lfpw','lfpw_v2025','rums','rums_v2025','ammc')}
def don(f): x=L[f]; return x['boite'][0],x['boite'][1],{k:x[k][2:] for k in x}
def mm(annees):
    a,b=don('ecmf_v2025'),don('lfpw_v2025'); assert (a[1]==b[1]).all(); sa,sb=np.isin(a[0],annees),np.isin(b[0],annees); D={}
    for k in a[2]: D[k]=(a[2][k][0][sa],(an(a[2][k][1][sa],annees)+an(b[2][k][1][sb],annees)))
    return annees,a[1],D
C=np.arange(2005,2025); print('### 1. Bilan (tendance retiree)'); Z={}
for f in L: Z[f]=bloc(f,*don(f))
Z['mm']=bloc('ecmf+lfpw v2025',*mm(C)); bloc('lfpw_v2025 2005-2024',*don('lfpw_v2025'),sel=C)
print('### 2. Sans retrait de tendance')
for f in ('ecmf_v2025','lfpw_v2025','rums_v2025'): bloc(f+' brut',*don(f),det=False)
print('### 3. Annees communes ancienne/nouvelle version, puis annees nouvelles')
for m in ('ecmf','lfpw','rums'):
    a,b=don(m)[0],don(m+'_v2025')[0]; c=np.intersect1d(a,b); n=np.setdiff1d(b,a)
    bloc(m+' ancien, communes',*don(m),sel=c); bloc(m+' v2025, communes',*don(m+'_v2025'),sel=c); bloc(m+' v2025, nouvelles',*don(m+'_v2025'),sel=n)
print('### 4. Profils, fenetres de 3 inits (* : IC95 > 0)')
for f in ('ecmf','ecmf_v2025','lfpw','lfpw_v2025','mm','rums','rums_v2025'):
    P,A,ix=Z[f]; md=don('ecmf_v2025' if f=='mm' else f)[1]; W=[np.arange(i-1,i+2) for i in range(1,len(md)-1)]
    print(f'{f:20s}',' '.join(f'{md[w[1]]:>6s}' for w in W))
    for k in P: print(f'  {k:18s}',' '.join(f'{acc(P[k],w):+5.2f}'+('*' if np.percentile(acc(P[k],w,ix),2.5)>0 else ' ') for w in W))
print('### 5. Pic de debut mars sur la boite : 3 inits centrees sur le 1-6 mars moins le reste du 10/01-20/03')
for f in ('ecmf','ecmf_v2025','lfpw','lfpw_v2025','mm','rums','rums_v2025'):
    P,A,ix=Z[f]; md=don('ecmf_v2025' if f=='mm' else f)[1]; c=int(np.where(md>='0301')[0][0]); w=np.arange(c-1,c+2)
    r=np.array([i for i in range(len(md)) if '0110'<=md[i]<='0320' and i not in w]); a,b=acc(P['boite'],w),acc(P['boite'],r); d=acc(P['boite'],w,ix)-acc(P['boite'],r,ix)
    print(f'{f:12s} inits {md[w]} pic {a:+.2f} reste {b:+.2f} diff {a-b:+.2f} {q(d)}')
