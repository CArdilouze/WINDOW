#!/usr/bin/env python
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

pathin="/home/tow/WINDOW/DATA/RAW/"
pathplot="/home/tow/WINDOW/PLOTS/"
ref='era5'
variables=['z500']
variables=['t2m']
var=variables[0]
model=['lfpw','ecmf','ammc','rums']
levels = [-1, 0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1]

#WARNING: ce skill moyenne les corrélations calculées en point de grille. C'est utilisable mais pas génial. Le second plot plus bas reprend le calcul en moyennant les t2m prévu et obs sur la région d'intérêt
skill=[]
for mod in model:
 ds=xr.open_dataset(pathin+variables[0]+'_corr_'+mod+'.nc').sel(lon=slice(105,146),lat=slice(35,58))[var].mean(["lat","lon"])
 skill.append(ds)

dst=xr.concat(skill,dim='mod').assign_coords(mod=model)
a=dst.groupby('init_in_year').mean('mod').assign_coords({'mod':'model_mean'})
dst=xr.concat([dst,a],dim='mod')
fig, ax = plt.subplots(figsize=(10, 6))
for mod in model:
 ax.plot(dst.sel(mod=mod),label=mod)
ax.plot(dst.sel(mod='model_mean'),color="black",marker="o",label='model_mean')
ax.legend()
plt.xlabel("initial week")
plt.savefig(pathplot+var+'_year_round_gridpoints_averaged_ACC.png')

#plus clean:
skill2=[]
for mod in model:
 ds=xr.open_dataset(pathin+variables[0]+'_corr_'+mod+'_regional.nc')[var]
 skill2.append(ds)
dst=xr.concat(skill2,dim='mod').assign_coords(mod=model)
a=dst.groupby('init_in_year').mean('mod').assign_coords({'mod':'model_mean'})
dst=xr.concat([dst,a],dim='mod')
fig, ax = plt.subplots(figsize=(10, 6))
for mod in model:
 ax.plot(dst.sel(mod=mod),label=mod)
ax.plot(dst.sel(mod='model_mean'),color="black",marker="o",label='model_mean')
ax.legend()
plt.xlabel("initial week")
plt.savefig(pathplot+var+'_year_round_ACC.png')
