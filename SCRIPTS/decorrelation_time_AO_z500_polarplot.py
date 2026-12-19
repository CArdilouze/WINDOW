# script fonctionnel décorrelation AO et z500 (ou tas) superposés sur graphe polaire circulaire 
#!/usr/bin/env python
import os
import sys
import gc
import glob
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
from scipy.signal import correlate

pathin="/cnrm/pastel/USERS/ardilouzec/obs/NOAA_INDICES/"
pathobs="/cnrm/pastel/DATA/REF/era5/ncdf/daily/"
pathin2="/home/tow/WINDOW/DATA/RAW/"
pathplot="/home/tow/WINDOW/PLOTS/"
ref='era5'
z500={'varname':'z500', 'vartodrop':'isobaricInhPa','grib_pattern':'pl' }
t2m={'varname':'t2m', 'vartodrop':'heightAboveGround','grib_pattern':'sfc'}
var=z500
#var=t2m

def rolling_mean_wdays_dataframe(da,w):
    dd=da.rolling(window=w, min_periods=w).mean()
    return dd.shift(-w + 1)
def rolling_mean_wdays_dataarray(da,w):
    dd=da.rolling(time=w, center=False).mean()
    return dd.shift(time=-w + 1)

# 1. Charger les données
df=pd.read_csv(pathin+'NOAA_AO_index_1950_2023.txt', sep=' ',names=['date','AO index'],parse_dates=[0])
ds1=rd.read_ref(pathobs,[var['varname']],ref)
z=ds1[var['varname']].sel(lon=slice(105,146),lat=slice(35,58)).mean(dim=['lat','lon']) # sensitivity to the box
# 2. Calcul de la climatologie quotidienne
climatology = z.groupby('time.dayofyear').mean('time')
# 3. Calcul des anomalies
anomalies = z.groupby('time.dayofyear') - climatology
# 4. Moyenne sur 4 jours et 14 jours ramenées à la date du premier jour de la fenetre
df['AO_index_4drolling'] = rolling_mean_wdays_dataframe(df['AO index'],4)
df['AO_index_14drolling'] = rolling_mean_wdays_dataframe(df['AO index'],14)
df_rolling=df[['date', 'AO_index_4drolling','AO_index_14drolling']].dropna()

# Convertir le DataFrame en Dataset xarray
ds = xr.Dataset(
    {
        'AO_4d': (['time'], df_rolling['AO_index_4drolling'].values),
        'AO_14d': (['time'], df_rolling['AO_index_14drolling'].values), 
    },
    coords={
        'time': df_rolling['date'],
    }
)
ds=ds.where(ds['time.year'] != 2023, drop=True) #Pour supprimer 2023 qui n'est pas complète
varis=[var,'AO']
a_4d=[rolling_mean_wdays_dataarray(anomalies,4).compute(),ds["AO_4d"]]
a_14d=[rolling_mean_wdays_dataarray(anomalies,14).compute(),ds["AO_14d"]]

# 6. Calcul du temps de décorrélation pour chaque jour de l'année
# On va calculer l'autocorrélation entre anomalies_4d et anomalies_14d pour chaque jour de l'année
# puis estimer le temps de décorrélation (par exemple, le lag où la corrélation tombe sous e^-1)
# Initialisation
decorr_time=[]
for v, anomalies_4d, anomalies_14d in zip(varis,a_4d,a_14d):
 decorrelation_time = np.full(365, np.nan)

# 7. Boucle sur chaque DOY
 for doy in range(1, 366):
    print(doy)
    # Sélection des a4 pour ce DOY (tous les ans)
    a4 = anomalies_4d.where(anomalies_4d['time.dayofyear'] == doy, drop=True)

    # Calcul de la corrélation croisée pour des lags de 0 à 364
    # On utilise la cyclicité : on décale a14_flat de 0 à 364 et on calcule la corrélation
    max_lag = 364
    corr = np.zeros(max_lag + 1)
    for lag in range(max_lag + 1):
        DOY=doy+lag
        shift=0
        if DOY>365: 
            DOY = DOY-365
            shift=1
        # Sélection des a14 pour ce DOY (tous les ans)
        a14 = anomalies_14d.where(anomalies_14d['time.dayofyear'] == DOY, drop=True)
        a14_flat,a4_flat = a14.values, a4.values
        if shift == 1:
            a14_flat,a4_flat=a14_flat[1:],a4_flat[:-1]
        corr[lag] = np.corrcoef(a4_flat, a14_flat)[0, 1]
        #print(corr[lag])
        if corr[lag] < 1/np.e:
          decorrelation_time[doy-1]=lag
          break
 decorr_time.append(decorrelation_time) 

# 8. Tracé
fig= plt.figure(figsize=(8,8))
ax = fig.add_subplot(111, projection='polar',facecolor="lightgoldenrodyellow")
x = np.arange(1, 366)
theta = 2 * np.pi * (x - 1) / 365
#plt.plot(range(1, 366), decorrelation_time, label='AO Decorrelation time')
ax.plot(theta, decorr_time[1], label='AO')
ax.plot(theta, decorr_time[0], color='red', label=var['varname'])
ax.set_theta_zero_location('N') # to put the first day of year at the top of the circle
ax.set_theta_direction(-1) # clockwise
months = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec' ]
month_ticks = 2 * np.pi * np.linspace(0, 1, 12, endpoint=False)
ax.set_xticks(month_ticks)
ax.set_xticklabels(months)
#ax.tick_params(grid_color="palegoldenrod")
ax.set_rticks([10,20,30])
ax.set_rlabel_position(300) #angle en degrés
#legend
angle = np.deg2rad(67.5)
angle = np.deg2rad(315)
#ax.legend(loc="lower left", bbox_to_anchor=(.5 + np.cos(angle)/2, .5 + np.sin(angle)/2))
ax.legend(loc="upper left", bbox_to_anchor=(.5 + np.cos(angle)/2, .5 + np.sin(angle)/2))

plt.title('decorrelation time(days)')
plt.savefig(pathplot+'polar_decorrelation_time_over_box_obs.png')
#np.save("obs_decorrelation_time_AO.npy", decorrelation_time)
#decorrelation_time.to_netcdf(pathin+'decorrelation_time_'+var+'_era5.nc')
#plt.show()

