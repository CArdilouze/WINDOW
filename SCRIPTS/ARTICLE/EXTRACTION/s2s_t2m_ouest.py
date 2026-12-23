#!/usr/bin/env python
# HEMISPHERE OUEST (180W-0) pour Europe de l'Ouest et Amerique du Nord. VERSION MEMBRES INDIVIDUELS (membre 0 = controle), un fichier par requete dans /hpcperm/tow/S2S_MEMBRES/ ; relancable (fichiers existants sautes).
# Extraction des re-previsions S2S recentes de t2m (MARS class=s2, stream=enfh), moyenne d'ensemble (cf + pf), jours 1 a 32
# (2t: moyenne journaliere, step 0-24 ... 744-768). Inits de janvier a mai, 4 par mois.
#   ecmf: dates de version 2025 (cycle 49r1; une date sur deux jours), les plus proches des 1, 9, 17, 25 (dates_ecmf_2025.txt), re-previsions 2005-2024
#   lfpw: version fixe 2025-06-01, inits les 1, 9, 17, 25, re-previsions 1999-2024
#   rums: dates de version 2025, 4 premiers jeudis de chaque mois, re-previsions 1991-2020
# Sortie: /hpcperm/tow/S2S_MEMBRES/t2mW_<modele>_v2025_NN.nc. Usage: s2s_t2m_ouest.py <modele>
import sys,os,subprocess,tempfile,numpy as np,pandas as pd,xarray as xr
mod=sys.argv[1]; OUT='/home/tow/WINDOW/DATA/ARTICLE/'; AREA='80/-180/20/0'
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
def membres(grib):
    o=[]
    for t in ('cf','pf'):
        d=xr.open_dataset(grib,engine='cfgrib',backend_kwargs={'indexpath':'','filter_by_keys':{'dataType':t}}).t2m
        if 'number' not in d.dims: d=d.expand_dims('number')
        if 'time' not in d.dims: d=d.expand_dims('time')
        d=d.assign_coords(number=[0] if t=='cf' else d.number.values)
        o.append(d.drop_vars(['valid_time','heightAboveGround'],errors='ignore').transpose('time','number','step','latitude','longitude').load())
    m=xr.concat(o,'number'); m=m.assign_coords(step=(m.step/np.timedelta64(1,'D')).astype(int))
    return m.rename(step='day',time='init',latitude='lat',longitude='lon')
R='/hpcperm/tow/S2S_MEMBRES/'; Z=np.load('/home/tow/WINDOW/DATA/ARTICLE/t2m_3deg.npz'); kl=(Z['lat']>21)&(Z['lat']<79); ko=(Z['lon']>181)&(Z['lon']<359)
with tempfile.TemporaryDirectory(dir=os.environ.get('TMPDIR')) as tmp:
    for k,(date,hd) in enumerate(requetes()):
        f=f'{R}t2mW_{mod}_v2025_{k:02d}.nc'
        if os.path.exists(f): print(f,'existe'); continue
        g=f'{tmp}/t{k}.grib'; retrieve(date,hd,g); m=membres(g); os.remove(g)
        assert dict(m.sizes)=={'init':len(hd),'number':11,'day':32,'lat':41,'lon':121},m.sizes; assert not bool(m.isnull().any()); assert set(m.number.values)==set(range(11))
        m=m.assign_coords(lon=((m.lon+180)%360)-180).sortby('lon') if float(m.lon.max())>180 else m
        xm=m.sel(day=1).mean('number').interp(lat=Z['lat'][kl],lon=Z['lon'][ko]-360).transpose('init','lat','lon').values; ym=Z['F'][np.searchsorted(Z['t'],m.init.values.astype('datetime64[D]'))][:,kl][:,:,ko]
        e=float(np.corrcoef((xm-xm.mean(0)).ravel(),(ym-ym.mean(0)).ravel())[0,1]); assert e>.8,e
        m.astype('float32').to_dataset(name='t2m').to_netcdf(f+'.tmp',encoding={'t2m':{'dtype':'int16','scale_factor':.005,'add_offset':270.,'_FillValue':-32768}}); os.replace(f+'.tmp',f); print(date,len(hd),f'inits, jour 1 contre ERA5: r anomalies {e:.3f}',flush=True)
print('ok')
