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
from matplotlib.colors import BoundaryNorm
from matplotlib import colormaps
import cartopy.crs as ccrs
import xarray_regrid
import xarray as xr
import xeofs as xe
import xskillscore as xs
import sys; sys.path.insert(0, "/home/tow/WINDOW/SCRIPTS/tools")
import readnc_tools as rd
import readnc2_tools as rd2
import plot_tools as pt
from myfunc import bootstrap1

pathin="/home/tow/WINDOW/DATA/RAW/"
pathplot="/home/tow/WINDOW/PLOTS/"
ref='era5'
variables=['z500']
variables=['t2m']
var=variables[0]
model=['lfpw','ecmf','ammc','rums']
#model=['ecmf']
for mod in model:
 print(mod)
 ficp=glob.glob(pathin+variables[0]+'_??_'+mod+'.nc'); ficp.sort()
 fico=glob.glob(pathin+variables[0]+'_??_'+mod+'_era5.nc'); fico.sort()
 dsp=xr.open_mfdataset(ficp,combine='nested',concat_dim='init').expand_dims(real=['previ'])
 dso=xr.open_mfdataset(fico,combine='nested',concat_dim='init').expand_dims(real=['obs'])
 ds=xr.concat([dsp,dso],dim='real')
 # Extraire l'année pour chaque timestep
 years = ds.init.dt.year
 unique_years=np.unique(years)
 nyears=len(unique_years)


 start_idx=3 #
 end_idx=9 # je garde les start dates de chaque annee comprise entre start_idx+1 et end_idx+1 
 n_init_in_year=end_idx - start_idx +1
 #n_init_in_month=4
 selected_time = []
 for year in unique_years:
    # Filtrer les timesteps de l'année en cours
    time_in_year = ds.init.where(years == year, drop=True)
    # Sélectionner les indices 3 à 9 (0-based) = 4 à 10 (1-based)
    selected_time.extend(time_in_year.isel(init=slice(start_idx, end_idx + 1)).values)

 ds = ds.sel(init=selected_time,lat=slice(25,90),lon=slice(70,180))
 #je stocke les dates de chaque init pour reconstituer l'index plus tard
 init_index=ds['init'].values
 
 ds.coords['year']=('init',np.tile(np.repeat(np.arange(1,nyears+1),n_init_in_year),1))
 ds.coords['init_in_year']=('init',np.tile(np.arange(1,n_init_in_year+1),nyears))

 #ds.coords['year']=('init',np.tile(np.repeat(np.arange(1,nyears+1),n_init_in_month),12))
 #ds.coords['init_in_year']=('init',np.concatenate([np.tile(np.arange(1,n_init_in_month+1),nyears) + 4*i for i in range(12)]))
 ds=ds.set_index(init=['year','init_in_year']).unstack('init')
 climatology=ds.groupby('init_in_year').mean(dim='year')
 anom=ds.groupby('init_in_year')-climatology
 
 anom=anom.stack(init=('year', 'init_in_year')).drop_vars(['year','init_in_year','init']).assign_coords(init=init_index)

 data_list=[anom.sel(real='obs').compute(),anom.sel(real='previ').compute()]
 
 model = xe.cross.CCA(
     n_modes=2,
     use_coslat=True,
     n_pca_modes=0.95,
     check_nans=False
 )
 model.fit(data_list[0],data_list[1], dim="init")
 components = model.components(normalized=False)
 scores = model.scores()
 #corr_x = model.correlation_coefficients_X()
 #corr_y = model.correlation_coefficients_Y()
 cross_corr= model.cross_correlation_coefficients() # donne les coeffs de correlation canoniques
 levels=np.arange(-15,16,2).tolist()
 cmap = 'RdBu_r'
 norm = BoundaryNorm(levels, ncolors=256)
 fig, axis = plt.subplots(2, 2, subplot_kw=dict(projection=ccrs.PlateCarree()))
 components[0]['t2m'].sel(mode=1).plot(ax=axis[0,0],x='lon',y='lat',robust=True,levels=levels, cmap=cmap, norm=norm, transform=ccrs.PlateCarree(),add_colorbar=False)
 components[1]['t2m'].sel(mode=1).plot(ax=axis[0,1],x='lon',y='lat',robust=True,levels=levels, cmap=cmap, norm=norm, transform=ccrs.PlateCarree(),add_colorbar=False)
 components[0]['t2m'].sel(mode=2).plot(ax=axis[1,0],x='lon',y='lat',robust=True,levels=levels, cmap=cmap, norm=norm, transform=ccrs.PlateCarree(),add_colorbar=False)
 c=components[1]['t2m'].sel(mode=2).plot(ax=axis[1,1],x='lon',y='lat',robust=True,levels=levels, cmap=cmap, norm=norm, transform=ccrs.PlateCarree(),add_colorbar=False)
 [ax.set_extent([70,180,25,90],crs=ccrs.PlateCarree()) for ax in axis.flatten()]
 [ax.coastlines() for ax in axis.flatten()]
 cbar = plt.colorbar(c,  ax=axis, orientation='horizontal', extend='both',
    fraction=0.05, # Ajustez la taille de la colorbar
    pad=0.1,        # Espace entre les subplots et la colorbar
    label='K.sigma-1'        # Label vide (ou ajoutez un label si nécessaire)
)
 plt.savefig(pathplot+mod+'_CCA_loading_patterns_'+var+'.png')
