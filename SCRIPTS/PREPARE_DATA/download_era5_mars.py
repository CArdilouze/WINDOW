#!/usr/bin/env python
# Extrait ERA5 journalier (global, 1 degre) depuis MARS, un fichier par an et par variable.
# Usage: python download_era5_mars.py ANNEE     (en batch: download_era5_mars.sh)
#
# Memes definitions que les donnees du CNRM (verifie sur fevrier 2010):
#   t2m : moyenne journaliere (8 valeurs par jour, pas de 3h), en K
#   z500: valeur instantanee de 00 UTC, PAS une moyenne journaliere
# Ajoute ensuite (pas de reference CNRM):
#   sd  : epaisseur de neige en equivalent en eau (m), valeur de 00 UTC
#   msl : pression au niveau de la mer (Pa), moyenne journaliere (00, 06, 12, 18 UTC)
#   t850: temperature a 850 hPa (K, variable 't'), moyenne journaliere (00, 06, 12, 18 UTC)
#   sst : temperature de surface de la mer (K), valeur de 00 UTC, manquante sur les continents
#   z50 : geopotentiel a 50 hPa (m2 s-2, variable 'z'), valeur de 00 UTC
#   u10hpa: vent zonal a 10 hPa (m/s, variable 'u'), valeur de 00 UTC
# Les fichiers sont au format attendu par rd.read_ref: <dirout>/<var>/<var>_era5_daily_<annee>.nc,
# avec z500 stocke en geopotentiel (variable 'z', m2 s-2): read_ref divise par 9.81.
import os
import subprocess
import sys
import tempfile
import numpy as np
import pandas as pd
import xarray as xr

dirout='/home/tow/WINDOW/DATA/ERA5_daily/'
year=int(sys.argv[1])

champs={
 't2m' :{'nom':'t2m','mars':'levtype=sfc, param=167.128, time=00/to/21/by/3','npj':8,'bornes':(170,345)},
 'z500':{'nom':'z',  'mars':'levtype=pl, levelist=500, param=129.128, time=00','npj':1,'bornes':(40000,61000)},
 'sd'  :{'nom':'sd', 'mars':'levtype=sfc, param=141.128, time=00','npj':1,'bornes':(-0.001,20)},
 'msl' :{'nom':'msl','mars':'levtype=sfc, param=151.128, time=00/06/12/18','npj':4,'bornes':(80000,112000)},
 't850':{'nom':'t',  'mars':'levtype=pl, levelist=850, param=130.128, time=00/06/12/18','npj':4,'bornes':(190,330)},
 'sst' :{'nom':'sst','mars':'levtype=sfc, param=34.128, time=00','npj':1,'bornes':(265,320),'terre_nan':True},
 'z50' :{'nom':'z',  'mars':'levtype=pl, levelist=50, param=129.128, time=00','npj':1,'bornes':(170000,220000)},
 'u10hpa':{'nom':'u','mars':'levtype=pl, levelist=10, param=131.128, time=00','npj':1,'bornes':(-150,200)},
}
jours=pd.date_range(f'{year}-01-01',f'{year}-12-31',freq='D')

for var,c in champs.items():
 fic=f'{dirout}{var}/{var}_era5_daily_{year}.nc'
 if os.path.exists(fic):
  print(fic,'existe deja, on passe')
  continue
 os.makedirs(os.path.dirname(fic),exist_ok=True)
 with tempfile.TemporaryDirectory(dir=os.environ.get('TMPDIR')) as tmp:
  grib=f'{tmp}/{var}.grib'
  requete=(f'retrieve, class=ea, expver=1, stream=oper, type=an, '
           f'date={year}-01-01/to/{year}-12-31, {c["mars"]}, grid=1.0/1.0, target="{grib}"\n')
  subprocess.run(['mars'],input=requete,text=True,check=True)
  ds=xr.open_dataset(grib,engine='cfgrib',backend_kwargs={'indexpath':''},chunks={'time':8*30})
  ds=ds[[c['nom']]].drop_vars(['number','step','surface','isobaricInhPa','valid_time'],errors='ignore')
  if ds.sizes['time']!=len(jours)*c['npj']:
   sys.exit(f"{var} {year}: {ds.sizes['time']} echeances au lieu de {len(jours)*c['npj']}")
  attrs=ds[c['nom']].attrs
  ds=ds.resample(time='1D').mean().compute()
  da=ds[c['nom']].astype('float32')
  # Controles avant ecriture
  vmin,vmax=float(da.min()),float(da.max())
  # sst: valeurs manquantes sur les continents, mais le masque doit etre le meme tous les jours et couvrir les oceans
  manq=bool(da.isnull().any()) if not c.get('terre_nan') else bool((da.isnull().any('time')!=da.isnull().all('time')).any()) or float(da.isel(time=0).notnull().mean())<0.5
  if not (da.time.values==jours.values).all() or manq or vmin<c['bornes'][0] or vmax>c['bornes'][1]:
   sys.exit(f'{var} {year}: dates, valeurs manquantes ou bornes suspectes ({vmin}, {vmax})')
  da.attrs={'units':attrs.get('units',''),'long_name':attrs.get('long_name','')}
  ds=da.to_dataset(name=c['nom'])
  ds.attrs={'source':'ERA5, MARS class=ea stream=oper type=an, grille 1 degre',
            'traitement':{'t2m':'moyenne journaliere (pas de 3h)','msl':'moyenne journaliere (00, 06, 12, 18 UTC)','t850':'moyenne journaliere (00, 06, 12, 18 UTC)'}.get(var,'valeur instantanee 00 UTC')}
  # Ecriture sous un nom provisoire: un job interrompu ne laisse pas de fichier incomplet
  prov=fic+'.tmp'
  ds.to_netcdf(prov,engine='netcdf4',encoding={c['nom']:{'zlib':True,'complevel':1,'shuffle':True}})
  os.replace(prov,fic)
  print(f'{fic} ok: {dict(ds.sizes)} min {vmin:.1f} max {vmax:.1f} {os.path.getsize(fic)/1e6:.0f} Mo',flush=True)
