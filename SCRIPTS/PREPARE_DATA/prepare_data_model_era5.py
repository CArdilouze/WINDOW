#!/usr/bin/env python
# Le script type qui a telecharge les donnees de prevision au format grib est: /home/ardilouzec/SCRIPTS/GET_DATA/GET_S2S/download_CNRM.py 
import os
import sys
import gc
import glob
#os.environ['QT_QPA_PLATFORM']='offscreen' #Necessaire pour utiliser ipython en interactif hors du CNRM, sinon erreur avec le Display
from datetime import datetime, timedelta
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import xarray_regrid
import xarray as xr
import xesmf as xe
import sys; sys.path.insert(0, "/home/tow/WINDOW/SCRIPTS/tools")
import readnc_tools as rd
import readnc2_tools as rd2
import plot_tools as pt

pathin="/home/tow/WINDOW/DATA/RAW/"
pathobs="/cnrm/pastel/DATA/REF/era5/ncdf/daily/"
ref='era5'
z500={'varname':'z500', 'vartodrop':'isobaricInhPa','grib_pattern':'pl' }
t2m={'varname':'t2m', 'vartodrop':'heightAboveGround','grib_pattern':'sfc'}
var=t2m
models=['ecmf','ammc','rums']
# Ici on ne cible que les semaines 3 et 4 de la previ soit leadtime [19,32]
def prepro(ds):
 #       ds   = ds.rename({'number': 'member','latitude': 'lat','longitude': 'lon','time':'init'})
        ds   = ds.rename({'latitude': 'lat','longitude': 'lon','time':'init'})
        if (var == z500):
         ds  = ds.isel(step=slice(19,32)).sel({'isobaricInhPa':500.0}).mean(dim=['step']).squeeze()
        elif (var == t2m):
         ds  = ds.isel(step=slice(19,32)).mean(dim=['step']).squeeze()
        out = ds.sortby('lat').drop_vars(var['vartodrop'])
        return out
# Fonction pour vérifier si une liste est non-vide
def non_empty(lst):
    return lst if any(lst) else None

for mod in models:
 #for mo in range(12,13):
 for mo in range(1,13):
  m=f"{mo:02d}"
  print(m)
  fic1=[ f for f in glob.glob(pathin+mod+'_pf'+var['grib_pattern']+'_????'+m+'.grb') ] 
  fic2=[ f for f in glob.glob(pathin+mod+'_cf'+var['grib_pattern']+'_????'+m+'.grb') ]
  fic1.sort() ; fic2.sort()
  fic3=[ f for f in glob.glob(pathin+mod+'_pf'+var['grib_pattern']+'_'+m+'??.grb') ]
  fic4=[ f for f in glob.glob(pathin+mod+'_cf'+var['grib_pattern']+'_'+m+'??.grb') ]
  fic3.sort(); fic4.sort()

  # Filtrage des listes non-vides
  non_empty_lists = list(filter(None, map(non_empty,[fic1,fic2,fic3,fic4])))
  print(len(non_empty_lists))
  if (len(non_empty_lists)==1):
   ds= xr.open_mfdataset(non_empty_lists[0],combine='nested',concat_dim='init',preprocess=prepro,decode_timedelta=False).mean(['number']).squeeze()
  elif ((len(non_empty_lists)==2) & (len(non_empty_lists[0]) == len(non_empty_lists[1]))):
   ds=[]
   for i in range(0,len(non_empty_lists[0])):
    ds.append(xr.open_mfdataset([non_empty_lists[0][i],non_empty_lists[1][i]],combine='nested',concat_dim='number',preprocess=prepro,decode_timedelta=False))
   ds=xr.concat(ds,dim='init').mean(['number']).squeeze()

  ds=ds.rename({list(ds.data_vars.keys())[0]:var['varname']}) 
  # pour ne garder que les 4 premieres init des mois qui en contienent 5
  grouped=ds.groupby('init.year')
  indices_to_keep=[]
  for year,group in grouped:
      if len(group['init']) ==5:
          indices_to_keep.extend(group['init'].values[:4])
      else:
          indices_to_keep.extend(group['init'].values)
  ds=ds.sel(init=indices_to_keep).compute()
 
  #pour interpoler les obs: grille cible
  target_grid=xr.Dataset(coords={"lat":ds.lat.values,"lon":ds.lon.values})
  if (mod == 'ammc'):
      target_grid=xr.open_dataset(pathin+'target_grid.nc')
      ds=ds.regrid.linear(target_grid)

  #on reconstitue les dates à conserver pour les obs a partir des init des previs
  a=[ pd.date_range(pd.to_datetime(x),periods=32,freq='1d') for x in ds['init'].values ]
  tempobs=rd.read_ref(pathobs,[var['varname']],ref)
  obs=[]
  for i,per in enumerate(a):
    obs.append(tempobs.sel(time=per).isel(time=slice(19,32)).mean('time'))
  obs=xr.concat(obs,dim=ds.init).regrid.linear(target_grid).compute()
  obs.to_netcdf(pathin+var['varname']+'_'+m+'_'+mod+'_era5.nc',encoding={'init':{'dtype':'double'}})
  ds.to_netcdf(pathin+var['varname']+'_'+m+'_'+mod+'.nc',encoding={'init':{'dtype':'double'}})
 
sys.exit()

