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
#variables=['t2m']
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
threshold=0.4

#number of consecutive weeks with correlation threshold exceedance, and beginning of the sequence
def sequence_info(series, threshold):
    """
    Trouve la plus longue séquence consécutive de corrélations au-dessus d'un seuil,
    en tenant compte du cycle annuel (semaine 48 → semaine 1).

    Args:
        series (xarray.DataArray): Série de corrélations de dimension (48,).
        seuil (float): Seuil de corrélation.

    Returns:
        tuple: (longueur_max, semaine_initiale)
    """
    values = series
    extended_values = np.concatenate([values, values])  # Doubler pour gérer le cycle
    binary_series = (extended_values > threshold).astype(int)

    sequences = []
    current_sequence = 0
    start_week = None

    for i in range(len(binary_series)):
        if binary_series[i] == 1:
            if current_sequence == 0:
                start_week = (i % 48) + 1  # Convertir en semaine 1-48
            current_sequence += 1
        else:
            if current_sequence > 0:
                sequences.append((current_sequence, start_week))
                current_sequence = 0

    if current_sequence > 0:
        sequences.append((current_sequence, start_week))

    if sequences:
        max_length, start_week = max(sequences, key=lambda x: x[0])
        return max_length, start_week
    else:
        return 0, 1
start_week_all=[]
for mod in model:
 ds=xr.open_dataset(pathin+variables[0]+'_corr_'+mod+'.nc').sel(lat=slice(25,90))
 #Maximum annuel de correlation
 ds1=ds.max(dim='init_in_year')[var]
 fig, axis = plt.subplots(1, 1, subplot_kw=dict(projection=ccrs.NorthPolarStereo()))
 p=ds1.plot(ax=axis,x='lon',y='lat',cmap='viridis',robust=True,levels=levels, transform=ccrs.PlateCarree())
 pt.polarCentral_set_latlim(lat_lims,p.axes)
 p.axes.coastlines()
 plt.savefig(pathplot+mod+'_'+var+'_max_annual_correlation.png')
 plt.close()

# Appliquer la fonction à chaque point (lat, lon)
 max_length, start_week = xr.apply_ufunc(
    sequence_info,
    ds[var],
    input_core_dims=[['init_in_year']],
    output_core_dims=[[],[]],
    kwargs={'threshold': threshold},
    vectorize=True,
#    output_dtypes=[int,int]
 )
 levels2=[0,1,2,3,4,5,6]
 q=max_length.plot(x='lon',y='lat',cmap='viridis',robust=True,levels=levels2, transform=ccrs.PlateCarree(),subplot_kws=dict(projection=ccrs.NorthPolarStereo()))
 pt.polarCentral_set_latlim(lat_lims,q.axes)
 q.axes.coastlines()
 plt.savefig(pathplot+mod+'_'+var+'_max_length_corr_above_'+str(threshold)+'.png')
 plt.close()


 levels3=[x for x in range(1,50)]
 start_week=start_week.where(max_length>=3)
 start_week_all.append(start_week)
 r=start_week.plot(x='lon',y='lat',cmap=cmap,robust=True, levels=levels3, transform=ccrs.PlateCarree(),subplot_kws=dict(projection=ccrs.NorthPolarStereo()))
 pt.polarCentral_set_latlim(lat_lims,r.axes)
 r.axes.coastlines()
 plt.savefig(pathplot+mod+'_'+var+'_start_week_corr_above_'+str(threshold)+'.png')
 plt.close()


#maintenant je veux identifier la zone commune où les 4 systemes ont du skill 
#reduce(function, iterable, initializer=None)
#    function prend deux arguments et retourne un résultat.
#        Cette fonction est appliquée de manière cumulative aux éléments de l'itérable.
#        Exemple : lambda x, y: x + y pour une somme cumulative.

mask=reduce(lambda x,y: x & y, [da.notnull() for da in start_week_all])
final=xr.where(mask,1,0)
#land sea mask
lsm=xr.open_dataarray(pathin+'ecmf_lsm.nc').rename({'latitude':'lat','longitude':'lon'}).sel(lat=slice(90,25)).squeeze()
#commenter la ligne qui suit pour conserver les océans
final=final.where(lsm>0.5)

s=final.plot(x='lon',y='lat',robust=True, transform=ccrs.PlateCarree(),subplot_kws=dict(projection=ccrs.NorthPolarStereo()))
pt.polarCentral_set_latlim(lat_lims,s.axes)
s.axes.coastlines()
s.axes.add_patch(mpatches.Rectangle(xy=[105, 35], width=40, height=22,
                                facecolor='none', edgecolor='red',
                                transform=ccrs.PlateCarree()))
plt.savefig(pathplot+var+'common_skillful_area.png')
plt.close()

#maintenant je veux la semaine moyenne (sur les 4 systemes) de début de cette période de skill

def moyenne_cyclique_dataarrays(da_list):
    """
    Calcule la moyenne cyclique (1-48) d'une liste de DataArray.
    Renvoie NaN si un NaN est présent à une position.
    """
    # 1. Empiler les DataArray le long d'une nouvelle dimension
    stacked = xr.concat(da_list, dim='ensemble')

    # 2. Convertir les semaines en angles (en radians)
    thetas = 2 * np.pi * (stacked - 1) / 48

    # 3. Calculer la moyenne des cosinus et sinus le long de 'ensemble'
    mean_cos = np.cos(thetas).mean(dim='ensemble', skipna=False)
    mean_sin = np.sin(thetas).mean(dim='ensemble', skipna=False)

    # 4. Calculer l'angle moyen
    mean_theta = np.arctan2(mean_sin, mean_cos)

    # 5. Reconvertir en semaine (1-48)
    semaine_moyenne = (mean_theta * 48 / (2 * np.pi)) % 48
    semaine_moyenne = xr.where(
        np.isnan(mean_cos) | np.isnan(mean_sin),
        np.nan,
        semaine_moyenne + 1  # +1 pour revenir à 1-48
    )

    return semaine_moyenne
moyenne = moyenne_cyclique_dataarrays(start_week_all).where(lsm>0.5)
t=moyenne.plot(x='lon',y='lat',cmap=cmap,robust=True, levels=levels3, transform=ccrs.PlateCarree(),subplot_kws=dict(projection=ccrs.NorthPolarStereo()))
pt.polarCentral_set_latlim(lat_lims,t.axes)
t.axes.coastlines()
t.axes.add_patch(mpatches.Rectangle(xy=[105, 35], width=40, height=22,
                                facecolor='none', edgecolor='red',
                                transform=ccrs.PlateCarree()))
plt.savefig(pathplot+var+'mean_week_skill_beginning.png')
plt.close()

#pour faire une colorbar circulaire (cyclique) (à améliorer)
azimuths = np.arange(0, 49, 1)
zeniths = np.arange(40, 50, 1)
values = azimuths * np.ones((10, 49))
fig, ax = plt.subplots(subplot_kw=dict(projection='polar'))
ax.pcolormesh(azimuths*np.pi/24.0, zeniths, values,cmap=cmap)
ax.set_thetagrids((0,45,90,135,180,225,270,315),[48,6,12,18,24,30,36,42])
ax.set_yticks([])
#ax.set_xticks([1,12,24,36])
ax.grid(False)

