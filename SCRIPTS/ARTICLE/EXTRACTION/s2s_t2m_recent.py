#!/usr/bin/env python
# Extraction des re-previsions S2S recentes de t2m (MARS class=s2, stream=enfh), moyenne d'ensemble (cf + pf), jours 1 a 32
# (2t: moyenne journaliere, step 0-24 ... 744-768). Inits de janvier a mai, 4 par mois.
#   ecmf: dates de version 2025 (cycle 49r1; une date sur deux jours), les plus proches des 1, 9, 17, 25 (dates_ecmf_2025.txt), re-previsions 2005-2024
#   lfpw: version fixe 2025-06-01, inits les 1, 9, 17, 25, re-previsions 1999-2024
#   rums: dates de version 2025, 4 premiers jeudis de chaque mois, re-previsions 1991-2020
# Sortie: s2s_t2m_<modele>_v2025.nc (init, day, lat, lon). Usage: python s2s_t2m_recent.py <modele>
import sys,os,subprocess,tempfile,numpy as np,pandas as pd,xarray as xr
mod=sys.argv[1]; OUT='/home/tow/WINDOW/DATA/ARTICLE/'; AREA='80/0/20/200'
STEPS='/'.join(f'{24*i}-{24*(i+1)}' for i in range(32))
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
                    f'time=00, step={STEPS}, levtype=sfc, param=167, grid=1.5/1.5, area={AREA}, target="{target}"\n')
    subprocess.run(['mars',target+'.req'],check=True,stdout=subprocess.DEVNULL)
def moy_ens(grib):
    o={}
    for t in ('cf','pf'):
        d=xr.open_dataset(grib,engine='cfgrib',backend_kwargs={'indexpath':'','filter_by_keys':{'dataType':t}}).t2m
        if 'number' not in d.dims: d=d.expand_dims('number')
        if 'time' not in d.dims: d=d.expand_dims('time')
        o[t]=d
    n=o['cf'].sizes['number']+o['pf'].sizes['number']
    m=(o['cf'].sum('number')+o['pf'].sum('number'))/n
    assert m.sizes['step']==32 and not bool(m.isnull().any())
    m=m.assign_coords(step=(m.step/np.timedelta64(1,'D')).astype(int)).rename(step='day',time='init',latitude='lat',longitude='lon')
    return m.drop_vars(['valid_time','heightAboveGround','number'],errors='ignore').load(),n
res=[];attendu=[]
with tempfile.TemporaryDirectory(dir=os.environ.get('TMPDIR')) as tmp:
    for k,(date,hd) in enumerate(requetes()):
        g=f'{tmp}/t{k}.grib'; retrieve(date,hd,g); m,nm=moy_ens(g); os.remove(g)
        assert m.sizes['init']==len(hd),(date,m.sizes['init'],len(hd)); assert nm==11,(date,nm)
        res.append(m); attendu+=hd; print(date,len(hd),'inits',nm,'membres',flush=True)
m=xr.concat(res,'init').sortby('init'); assert (m.init.values==np.array(sorted(attendu),dtype='datetime64[ns]')).all()
m.astype('float32').to_dataset(name='t2m').to_netcdf(f'{OUT}s2s_t2m_{mod}_v2025.nc')
b=m.sel(lat=slice(58,35),lon=slice(105,146)).mean(('lat','lon','day'))
print('ok',dict(m.sizes),f'boite moyenne {float(b.mean()):.1f} K, min {float(b.min()):.1f}, max {float(b.max()):.1f}')
