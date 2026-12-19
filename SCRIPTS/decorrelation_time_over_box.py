# script fonctionnel, pour décorrélation tas et z500 sur une boîte, plot lineaire y=f(x)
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

pathin="/home/tow/WINDOW/DATA/RAW/"
pathobs="/cnrm/pastel/DATA/REF/era5/ncdf/daily/"
pathplot="/home/tow/WINDOW/PLOTS/"
ref='era5'
z500={'varname':'z500', 'vartodrop':'isobaricInhPa','grib_pattern':'pl' }
t2m={'varname':'t2m', 'vartodrop':'heightAboveGround','grib_pattern':'sfc'}
var=z500
var=t2m

# 1. Charger les données
ds=rd.read_ref(pathobs,[var['varname']],ref)
z=ds[var['varname']].sel(lon=slice(105,146),lat=slice(35,58)).mean(dim=['lat','lon'])
# 2. Calcul de la climatologie quotidienne
climatology = z.groupby('time.dayofyear').mean('time')
# 3. Calcul des anomalies
anomalies = z.groupby('time.dayofyear') - climatology
# 4. Moyenne sur 4 jours et 14 jours ramenées à la date du premier jour de la fenetre
def rolling_mean_wdays(da,w):
    dd=da.rolling(time=w, center=False).mean()
    return dd.shift(time=-w + 1)
anomalies_4d = rolling_mean_wdays(anomalies,4).compute()
anomalies_14d = rolling_mean_wdays(anomalies,14).compute()


######test
#anomalies_4d=anomalies
#####finTest

# 6. Calcul du temps de décorrélation pour chaque jour de l'année
# On va calculer l'autocorrélation entre anomalies_4d et anomalies_14d pour chaque jour de l'année
# puis estimer le temps de décorrélation (par exemple, le lag où la corrélation tombe sous e^-1)
# Initialisation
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


# 8. Tracé
plt.figure(figsize=(12, 6))
plt.plot(range(1, 366), decorrelation_time, label='Z500 Decorrelation time')
plt.xlabel('Day of Year')
plt.ylabel('Decorrelation time(days)')
plt.title(var['varname'])
plt.grid(True)
plt.savefig(pathplot+var['varname']+'_decorrelation_time_over_box_era5.png')
np.save("era5_decorrelation_time_"+var['varname']+".npy", decorrelation_time)
#decorrelation_time.to_netcdf(pathin+'decorrelation_time_'+var+'_era5.nc')
#plt.show()

