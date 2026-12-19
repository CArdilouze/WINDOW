#!/usr/bin/env python
# Le script type qui a prepare les donnees de prevision et d'obs (echeance semaines 3+4)  au format netcdf  est: /home/ardilouzec/SCRIPTS/WINDOW/PREPARE_DATA/prepare_data_model_era5.py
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
import sys; sys.path.insert(0, "/home/tow/WINDOW/SCRIPTS/tools")
import readnc_tools as rd
import readnc2_tools as rd2
import plot_tools as pt

pathin="/home/tow/WINDOW/DATA/RAW/"
pathplot="/home/tow/WINDOW/PLOTS/"
ref='era5'
variables=['t2m']
var=variables[0]
model=['lfpw','ecmf','ammc','rums']
lat_lims = [25,90]

ao=xr.open_dataset(pathin+'14daymean_rolling_AO.nc')

for mod in model:
 ficp=glob.glob(pathin+variables[0]+'_??_'+mod+'.nc'); ficp.sort()
 fico=glob.glob(pathin+variables[0]+'_??_'+mod+'_era5.nc'); fico.sort()
 dsp=xr.open_mfdataset(ficp,combine='nested',concat_dim='init').expand_dims(real=['previ'])
 dso=xr.open_mfdataset(fico,combine='nested',concat_dim='init').expand_dims(real=['obs'])
 #Subsample ao time series to keep the relevant dates corresponding to initial forecast dates and rename dimension
 aom=ao.where(ao['time']==dsp['init'].rename({'init':'time'})).rename({'time':'init'}).expand_dims(real=['AO'])
 ds=xr.concat([dsp,dso,aom],dim='real',coords='minimal',join='outer')
 n_init_in_month=4
 n_init_in_year=48
 unique_years=np.unique(ds['init'].dt.year.values)
 nyears=len(unique_years)
# ds.coords['year']=('init',np.tile(np.repeat(np.arange(1,nyears+1),n_init_in_month),12))
# ds.coords['init_in_year']=('init',np.concatenate([np.tile(np.arange(1,n_init_in_month+1),nyears) + 4*i for i in range(12)]))
 ds.coords['year']=('init',np.repeat(np.arange(1,nyears+1),n_init_in_year))
 ds.coords['init_in_year']=('init',np.tile(np.arange(1,n_init_in_year+1),reps=nyears))
 ds=ds.set_index(init=['year','init_in_year']).unstack('init')
# Un peu alambiqué ci-dessous mais on ne calcule les anomalies que pour les températures, pas pour les indices NAO qui sont déjà des anomalies en soi 
 climatology=ds['t2m'].groupby('init_in_year').mean(dim='year')
 anom=ds['t2m'].groupby('init_in_year')-climatology
 # xr.concat de deux DataArray renvoie un DataArray (dd['t2m'] impossible): on garde les deux series separees
 anom_t2m=anom.sel(real=['previ','obs'])
 ao_da=ds['AO_index_rolling'].sel(real='AO')

#Ci dessous on correle les anom de temperatures en semaines 3+4 avec l'indice AO moyenné sur les semaines (-1 et -2), pour les 48 dates initiales. Pas ouf

 cor=[]
 for i in range(0,n_init_in_year):
     cor.append(xr.corr(anom_t2m.isel(init_in_year=i).sel(real='obs'), ao_da.isel(init_in_year=i),dim='year').rename(var))
     #cor.append(xr.corr(anom_t2m.isel(init_in_year=i).sel(real='obs'), np.abs(ao_da.isel(init_in_year=i)),dim='year').rename(var))
 cor=xr.concat(cor,dim='init_in_year')
 cor.to_netcdf(pathin+variables[0]+mod+'_corr_obs_AO.nc')
 #cor.to_netcdf(pathin+variables[0]+mod+'_corr_obs_absoluAO.nc')


 

