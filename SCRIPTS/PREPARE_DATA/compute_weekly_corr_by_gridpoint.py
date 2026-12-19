#!/usr/bin/env python
# Le script type qui a prepare les donnees de prevision et d'obs (echeance semaines 3+4)  au format netcdf  est: /home/ardilouzec/SCRIPTS/WINDOW/prepare_data.py
import os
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
import xskillscore as xs
import sys; sys.path.insert(0, "/home/tow/WINDOW/SCRIPTS/tools")
import readnc_tools as rd
import readnc2_tools as rd2
import plot_tools as pt
from myfunc import bootstrap1

pathin="/home/tow/WINDOW/DATA/RAW/"
ref='era5'
variables=['z500']
variables=['t2m']
var=variables[0]
model=['lfpw','ecmf','ammc','rums']
for mod in model:
 print(mod)
 ficp=glob.glob(pathin+variables[0]+'_??_'+mod+'.nc'); ficp.sort()
 fico=glob.glob(pathin+variables[0]+'_??_'+mod+'_era5.nc'); fico.sort()
 dsp=xr.open_mfdataset(ficp,combine='nested',concat_dim='init').expand_dims(real=['previ'])
 dso=xr.open_mfdataset(fico,combine='nested',concat_dim='init').expand_dims(real=['obs'])
 ds=xr.concat([dsp,dso],dim='real')
 n_init_in_month=4
 n_init_in_year=48
 unique_years=np.unique(ds['init'].dt.year.values)
 nyears=len(unique_years)
 ds.coords['year']=('init',np.tile(np.repeat(np.arange(1,nyears+1),n_init_in_month),12))
 ds.coords['init_in_year']=('init',np.concatenate([np.tile(np.arange(1,n_init_in_month+1),nyears) + 4*i for i in range(12)]))
 ds=ds.set_index(init=['year','init_in_year']).unstack('init')
 climatology=ds.groupby('init_in_year').mean(dim='year')
 anom=ds.groupby('init_in_year')-climatology

 cor=[]
 sig=[]
 for i in range(0,n_init_in_year):
     dd=anom.isel(init_in_year=i).chunk({'year':-1})
     rr=xr.corr(dd[var].sel(real='previ'), dd[var].sel(real='obs'),dim='year').load()
     cor.append(rr)
     q2,q97=bootstrap1(dd,var,500)
     # .load() calcule chaque date tout de suite: sinon dask calcule les 48 bootstraps d'un coup a l'ecriture (> 50 Go)
     sig.append(rr.where((q2>0)|(q97<0)).load())
 cor=xr.concat(cor,dim='init_in_year').compute()
 sig=xr.concat(sig,dim='init_in_year')
 cor.to_netcdf(pathin+variables[0]+'_corr_'+mod+'.nc')
 print('I am there')
 sig.to_netcdf(pathin+variables[0]+'_statsig_'+mod+'.nc')
