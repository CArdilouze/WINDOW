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
import matplotlib.colors as mcolors
import matplotlib.cm as cm
import matplotlib.patches as mpatches
import cartopy.crs as ccrs
import xarray_regrid
import xarray as xr
import xesmf as xe
import sys; sys.path.insert(0, "/home/tow/WINDOW/SCRIPTS/tools")
import readnc_tools as rd
import readnc2_tools as rd2
import plot_tools as pt
from functools import reduce

pathin="/home/tow/WINDOW/DATA/RAW/"
pathplot="/home/tow/WINDOW/PLOTS/"
ref='era5'
variables=['z500']
variables=['t2m']
var=variables[0]
model=['lfpw','ecmf','ammc','rums']
levels = [-1, 0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1]
colors = [
    "#003366", "#1a759f", "#3399cc",  # Hiver (bleu foncé → bleu moyen → bleu clair)
    "#a8ddb5", "#74c476", "#d9f0a3",  # Printemps (vert clair → vert moyen → jaune clair)
    "#ffcc66", "#ff9900", "#ff6600",  # Été (jaune → orange → rouge)
    "#cc6633", "#993300", "#663300",  # Automne (brun clair → brun moyen → brun foncé)
    "#331a4d", #transition cyclique
    "#003366" #retour au bleu foncé
]
cmap=mcolors.LinearSegmentedColormap.from_list("seasons",colors,N=48)
lat_lims = [25,90]

#for init in [8,9] :
for init in [10,11] :

 fig, axis = plt.subplots(2, 2, subplot_kw=dict(projection=ccrs.PlateCarree()))
 for i,ax in enumerate(axis.flatten()):
 # pt.polarCentral_set_latlim(lat_lims,ax)
 # ds=xr.open_dataset(pathin+variables[0]+'_corr_'+model[i]+'.nc').sel(lat=slice(25,90),init_in_year=9)[var]
  ds=xr.open_dataset(pathin+variables[0]+'_corr_'+model[i]+'.nc').sel(lat=slice(25,90),lon=slice(70,180),init_in_year=init)[var]
  dsig=xr.open_dataset(pathin+variables[0]+'_statsig_'+model[i]+'.nc').sel(lat=slice(25,90),lon=slice(70,180),init_in_year=init)[var]
  mask=dsig.notnull().astype(int)
  p=ds.plot(ax=ax,x='lon',y='lat',cmap='viridis',robust=True,levels=levels, transform=ccrs.PlateCarree(),cbar_kwargs={'label':''})
  c=ax.contourf(mask.lon,mask.lat,mask,colors='None',levels=[0.5,1.5],hatches=['////'])  # pas d'alpha=0: depuis matplotlib 3.10 il masque aussi les hachures
  ax.set_extent([70,180,25,90],crs=ccrs.PlateCarree())
  ax.coastlines()
  ax.set_title(model[i])
 plt.savefig(pathplot+var+'_skill_maps_init_in_year_'+str(init)+'.png')

#reste a travailler sur la significativité de la correlation (stippling) et l'extraction d'un sous domaine geographique (asie)
