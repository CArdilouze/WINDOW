# u, v, t a 850 hPa (00 UTC, J+1..J+31, 11 membres, versions 2025), 24-75N 30-171E, pour le bilan de temperature C5. Usage: s2s_uvt850_membres.py <modele> [parite]
# Re-previsions S2S recentes (MARS class=s2, stream=enfh), inits et versions :
#   ecmf: dates de version 2025 (cycle 49r1; une date sur deux jours), les plus proches des 1, 9, 17, 25 (dates_ecmf_2025.txt), re-previsions 2005-2024
#   lfpw: version fixe 2025-06-01, inits les 1, 9, 17, 25, re-previsions 1999-2024
#   rums: dates de version 2025, 4 premiers jeudis de chaque mois, re-previsions 1991-2020
# Sortie: /hpcperm/tow/S2S_MEMBRES/uvt850_<modele>_v2025_NN.nc. Usage: s2s_uvt850_membres.py <modele> [parite 0/1 : une requete sur deux]
import sys,os,subprocess,tempfile,numpy as np,pandas as pd,xarray as xr
mod=sys.argv[1]; OUT='/home/tow/WINDOW/DATA/ARTICLE/'; AREA='75/30/24/171'
STEPS='/'.join(str(24*i) for i in range(1,32))   # lfpw: pas d'echeance 0 dans MARS, jours 2 a 32. z500 instantane a 00 UTC, J+0..J+31, comme ERA5
CONF={'ecmf':('liste','dates_ecmf_2025.txt',range(2005,2025)),'rums':('vol','Thu',range(1991,2021)),'lfpw':('fixe','2025-06-01',range(1999,2025))}
kind,x,ANS=CONF[mod]
def requetes():
    if kind=='vol':
        for mo in range(1,6):
            d=pd.date_range(f'2025-{mo:02d}-01',f'2025-{mo:02d}-28',freq='D'); d=d[d.strftime('%a')==x][:4]
            for v in d: yield f'{v:%Y-%m-%d}',[pd.Timestamp(f'{y}-{v:%m-%d}') for y in ANS]
    elif kind=='liste':
        for v in pd.DatetimeIndex(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),x)).read().split()): yield f'{v:%Y-%m-%d}',[pd.Timestamp(f'{y}-{v:%m-%d}') for y in ANS]
    else:
        for mo in range(1,6): yield x,[pd.Timestamp(f'{y}-{mo:02d}-{dd:02d}') for y in ANS for dd in (1,9,17,25)]
def retrieve(date,hd,target):
    h='/'.join(t.strftime('%Y-%m-%d') for t in hd)
    with open(target+'.req','w') as f:
        for typ,num in (('cf',''),('pf',', number=1/to/10')):
            f.write(f'retrieve, class=s2, expver=prod, origin={mod}, stream=enfh, type={typ}{num}, date={date}, hdate={h}, '
                    f'time=00, step={STEPS}, levtype=pl, levelist=850, param=130/131/132, grid=1.5/1.5, area={AREA}, target="{target}"\n')
    subprocess.run(['mars',target+'.req'],check=True,stdout=subprocess.DEVNULL)
def membres(grib):
    o=[]
    for t in ('cf','pf'):
        d=xr.open_dataset(grib,engine='cfgrib',backend_kwargs={'indexpath':'','filter_by_keys':{'dataType':t}})[['u','v','t']]
        if 'number' not in d.dims: d=d.expand_dims('number')
        if 'time' not in d.dims: d=d.expand_dims('time')
        d=d.assign_coords(number=[0] if t=='cf' else d.number.values)
        o.append(d.drop_vars(['valid_time','isobaricInhPa'],errors='ignore').transpose('time','number','step','latitude','longitude').load())
    m=xr.concat(o,'number'); m=m.assign_coords(step=(m.step/np.timedelta64(1,'D')).astype(int)+1)   # day = d : date J+d-1, comme t2m
    assert list(m.step.values)==list(range(2,33))
    return m.rename(step='day',time='init',latitude='lat',longitude='lon')
R='/hpcperm/tow/S2S_MEMBRES/'; 
def era(hd,la,lo,dec):   # ERA5 (moyenne journaliere) au jour J+1+dec
    o=[]
    for h in hd:
        with xr.open_dataset(f'/hpcperm/tow/ERA5_850/bilan850_{h.year}.nc') as d: o.append(d[['u','v','t850']].sel(time=h+pd.Timedelta(days=1+dec),lat=la,lon=lo,method='nearest').load().drop_vars('time'))
    return xr.concat(o,'init')
with tempfile.TemporaryDirectory(dir=os.environ.get('TMPDIR')) as tmp:
    for k,(date,hd) in enumerate(requetes()):
        f=f'{R}uvt850_{mod}_v2025_{k:02d}.nc'
        if len(sys.argv)>2 and k%2!=int(sys.argv[2]): continue
        if os.path.exists(f): print(f,'existe'); continue
        g=f'{tmp}/t{k}.grib'; retrieve(date,hd,g); m=membres(g); os.remove(g)
        assert dict(m.sizes)=={'init':len(hd),'number':11,'day':31,'lat':35,'lon':95},m.sizes; nan=max(float(m[v].isnull().mean()) for v in m); assert nan<.05,nan; assert set(m.number.values)==set(range(11))
        hs=pd.DatetimeIndex(m.init.values); xm=m.sel(day=2).mean('number'); c={}
        for dec in (-1,0,1):
            e=era(hs,m.lat.values,m.lon.values,dec)
            for a,b in (('u','u'),('v','v'),('t','t850')):
                xa=xm[a].transpose('init','lat','lon').values; ya=e[b].transpose('init','lat','lon').values; xa=xa-xa.mean(0); ya=ya-ya.mean(0); gg=np.isfinite(xa)&np.isfinite(ya); c[a,dec]=float(np.corrcoef(xa[gg],ya[gg])[0,1])
        assert all(c[a,0]>max(.7,c[a,-1],c[a,1]) for a in 'uvt'),c
        m_=m.astype('float32'); m_.to_netcdf(f+'.tmp',encoding={v:{'dtype':'int16','scale_factor':.005,'add_offset':(265. if v=='t' else 0.),'_FillValue':-32768} for v in 'uvt'}); os.replace(f+'.tmp',f); print(date,len(hd),f'inits, J+1 contre ERA5: r anomalies u {c["u",0]:.3f} v {c["v",0]:.3f} t {c["t",0]:.3f}, NaN {nan:.4f}',flush=True)
print('ok')
