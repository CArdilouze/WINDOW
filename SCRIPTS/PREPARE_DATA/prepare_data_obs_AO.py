import pandas as pd
import xarray as xr

dirin='/cnrm/pastel/USERS/ardilouzec/obs/NOAA_INDICES/'
dirout='/cnrm/pastel/USERS/ardilouzec/ncdf/S2S/'

df=pd.read_csv(dirin+'NOAA_AO_index_1950_2023.txt', sep=' ',names=['date','AO index'],parse_dates=[0])
# Calculer la moyenne glissante sur 14 jours
df['AO_index_rolling'] = df['AO index'].rolling(window=14, min_periods=14).mean()

# Décaler les moyennes pour qu'elles correspondent au premier jour de la fenêtre
#df['AO_index_rolling'] = df['AO_index_rolling'].shift(-13)

# Créer un DataFrame avec la date et la moyenne glissante
df_rolling = df[['date', 'AO_index_rolling']].dropna()

# Afficher le résultat
print(df_rolling.head())

# Convertir le DataFrame en Dataset xarray
ds = xr.Dataset(
    {
        'AO_index_rolling': (['time'], df_rolling['AO_index_rolling'].values),
    },
    coords={
        'time': df_rolling['date'],
    }
)

# Ajouter des attributs pour documenter le fichier
ds.attrs = {
    'title': '14-day rolling mean of the AO index',
    'source': 'Computed from NOAA daily AO values.',
}
ds['AO_index_rolling'].attrs = {
    'units': '-',
    'long_name': '14-day rolling mean of the AO index',
}
# Sauvegarder dans un fichier NetCDF
ds.to_netcdf(dirout+'14daymean_rolling_AO.nc', format='NETCDF4',encoding={'time':{'dtype':'double'}})
