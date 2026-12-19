#!/usr/bin/env python

#
# Some functions to open SURFEX OFFLINE files and do stuffs with it
#

import os
import sys
import glob
import re
import numpy as np
import pandas as pd
import xarray as xr
import xarray_regrid
from xarray_regrid import Grid
import xesmf as xe


################################################################################
################################################################################


################################################################################
################################################################################
### Open and read SNow cover fraction observation
def read_snc(idir, variables, freq = 'weekly'):
    # Open files (daily)
    # Convert units if needed (kg.m2.s-1 to mm.day-1)
    # Return a unique Dataset
    v2drop = []

    for var in variables:
        fic = idir+'/'+var+'_'+freq+'_1967-2010_1deg.nc'
        print(fic)

        ds = xr.open_dataset(fic, chunks = {'time': 1000}, engine ='scipy') #, parallel = True)
        if ds[var].units == '%':
            long_name        = ds[var].attrs['long_name']
            units            = '-'
            ds              *= 0.01
            ds[var]          = ds[var].assign_attrs({'units': units, 'long_name': long_name})

        ds = ds.rename({'latitude': 'lat','longitude':'lon'})

        try:
            obs = xr.merge([obs, ds])
        except NameError:
            obs = ds.copy()

    return obs

################################################################################
################################################################################


################################################################################
################################################################################
### Open and read variables
def read_nc(idir, experiments, variables, freq = 'daily'):
    # Open files (daily)
    # Convert units if needed (kg.m2.s-1 to mm.day-1)
    # Return a unique Dataset
    v2drop = ['time_counter_bounds', 'time_centered', 'time_centered_bounds', 'depth_bnds', 'sdepth_bnds']

    for xp in experiments:
        for var in variables:
            fic = glob.glob(idir+'/'+xp[:-1]+'/'+xp+'_'+var+'.nc')
            print(fic)
            if len(fic) > 1:
                fic.sort()

            ds = xr.open_mfdataset(fic, drop_variables = v2drop,
                                    chunks = {'time_counter': 1000}) #, parallel = True)
            if ds[var].units == 'kg m-2 s-1':
                long_name        = ds[var].attrs['long_name']
                units            = 'mm day-1'
                ds[var]         *= 86400.
                ds[var]          = ds[var].assign_attrs({'units': units, 'long_name': long_name})

            ds = ds.rename({'time_counter': 'time', var: var+'_'+xp})

            try:
             arp = xr.merge([arp, ds])
            except NameError:
             arp = ds.copy()

    return arp

################################################################################
################################################################################
### Open and read Snow depth
def read_snd(idir, variables):
    # Open files (daily)
    # Convert units if needed (kg.m2.s-1 to mm.day-1)
    # Return a unique Dataset
    v2drop = []

    for var in variables:
        fic = idir+'/HTN_obs_toutes_stations_18810101_20121231.nc'
        print(fic)

        ds = xr.open_dataset(fic, chunks = {'time': 1000} ) #, parallel = True)

        ds = ds.rename({'lat_obs': 'lat','lon_obs':'lon'})

        try:
            obs = xr.merge([obs, ds])
        except NameError:
            obs = ds.copy()

    return obs

################################################################################
################################################################################
### Open and read tas
def read_tas(idir, variables):
    # Open files (monthly)
    # Return a unique Dataset
    v2drop = ['stn']
    for var in variables:
        fic = idir+'/cru_ts4.05.1901.2020.tmp.dat.nc'
        print(fic)

        ds = xr.open_dataset(fic, chunks = {'time':1,'lat':-1,'lon':-1}, drop_variables = v2drop ) #, parallel = True)
        ds = ds + 273.15  #convert to Kelvin
        ########regridding
        target_dataset = Grid(
         north=89.5,
         east=359.5,
         south=-89.5,
         west=0.5,
         resolution_lat=1,
         resolution_lon=1,
        ).create_regridding_dataset(lat_name='lat',lon_name='lon')

        ds_out = xr.Dataset(
        {
        "lat": (["lat"], np.arange(-89.5, 90.5, 1.0)),
        "lon": (["lon"], np.arange(0.5, 360.5, 1.)),
        })

        #regridder = xe.Regridder(ds, ds_out, "bilinear")
        #ds_out = regridder(ds)
        ds_out=ds.regrid.linear(target_dataset,time_dim='time')
        try:
            obs = xr.merge([obs, ds_out])
        except NameError:
            obs = ds_out.copy()

    return obs
################################################################################

### Open and read pr
def read_pr(idir, variables):
    # Open files (monthly)
    # Return a unique Dataset
    v2drop = ['weight_total']

    for var in variables:
        #MSWEPV1
        #fic = idir+'/pr_MSWEP_V1.2_197901-201512.nc' 
        #print(fic)
        #ds = xr.open_dataset(fic, chunks = {'time': 1000}, drop_variables = v2drop ) #, parallel = True)
        #ds = ds.sortby('lon') 

        #MSWEPV2
        files = os.listdir(idir)
        years = [x for x in range(1993,2019)]
        fic= [idir+fi for fi in files for yr in years if str(yr) in fi[0:4]]
        fic.sort()
        #ds= xr.open_mfdataset(fic, parallel=True)
        ds= xr.open_mfdataset(fic,chunks={'time':1,'lat':-1,'lon':-1})
        ds = ds.sortby('lat')/ds.time.dt.days_in_month  #pour ramener en mm/jour
        ds = ds.assign_coords(lon=(ds.lon + 180) % 360).roll(lon=(ds.sizes['lon'] // 2))
        ds = ds.rename({'precipitation':var})

        ########regridding 
        target_dataset = Grid(
         north=89.5,
         east=359.5,
         south=-89.5,
         west=0.5,
         resolution_lat=1,
         resolution_lon=1,
        ).create_regridding_dataset(lat_name='lat',lon_name='lon')

        ds_out = xr.Dataset(
        {
        "lat": (["lat"], np.arange(-89.5, 90.5, 1.0)),
        "lon": (["lon"], np.arange(0.5, 360.5, 1.)),
        })

        #regridder = xe.Regridder(ds, ds_out, "bilinear")
        #ds_out = regridder(ds)
        ds_out=ds.regrid.linear(target_dataset,time_dim='time')
        try:
            obs = xr.merge([obs, ds_out])
        except NameError:
            obs = ds_out.copy()

    return obs

### Open and read hfls
def read_hfls(idir, variables):
    # Open files (monthly)
    # Return a unique Dataset
    v2drop = ['hfls_sd']

    for var in variables:
        fic = idir+'/DOLCE_v2_1980-2018.nc'
        print(fic)

        ds = xr.open_dataset(fic, chunks = {'time': 234}, drop_variables = v2drop ) #, parallel = True)
        ds = ds.sortby('lon') 
        ########regridding
        ds_out = xr.Dataset(
        {
        "lat": (["lat"], np.arange(-89.5, 90.5, 1.0)),
        "lon": (["lon"], np.arange(0.5, 360.5, 1.)),
        })

        regridder = xe.Regridder(ds, ds_out, "bilinear")
        ds_out = regridder(ds)
        try:
            obs = xr.merge([obs, ds_out])
        except NameError:
            obs = ds_out.copy()

    return obs

### Open and read reference
def read_ref(idir,variables,ref):

  for var in variables:
   if ref[0:4]=='era5' : 
    # Return a unique Dataset
    v2drop = ['time_bnds']
    years1 = [x for x in range(1979,1993)]
    years = [x for x in range(1993,2019)]
    var2=var
    if var=='tas':
       var2='t2m'
    
    #print(idir+var2+'/')
    files = os.listdir(idir+var2+'/')
    fic1= [idir+var2+'/'+fi for fi in files for yr in years1 if '_'+str(yr) in fi]
    fic= [idir+var2+'/'+fi for fi in files for yr in years if '_'+str(yr) in fi]
    fic.sort(); fic1.sort()
    
    ds1 = xr.open_mfdataset(fic1, chunks = {'time': 1000}, drop_variables = v2drop ) #, parallel = True)
    ds = xr.open_mfdataset(fic, chunks = {'time': 1000}, drop_variables = v2drop ) #, parallel = True)
    ds=xr.concat([ds1,ds.interp(latitude=ds1.latitude,longitude=ds1.longitude)],dim='time')

    if var!='pr':
      ds               = ds.rename({'latitude': 'lat','longitude':'lon'})
    if var=='tas':
      ds               = ds.rename({'t2m':'tas'})
    if var=='z500':
      ds               = ds.rename({'z':'z500'})
      ds               *= 1/9.81
    if var=='pr':
      ds               = ds.rename({'tprate':'pr'})
      units            = 'mm day-1'
      ds              *= 86400000.
      ds[var]          = ds[var].assign_attrs({'units': units})
      ds               = ds.squeeze('realization',drop=True)
      
   elif ref=='merra2':
    if var!='sd':
       var2=var
       fic = idir+var+'/'+var+'_MERRA2_19930101_20181231.nc'
       ds = xr.open_dataset(fic, chunks = {'time': 100})
       
    if var=='sd':
       var2='SNOMAS'
       idir='/cnrm/pastel/USERS/ardilouzec/obs/merra2/daily/snow/'
       fic=glob.glob(idir+var2+'*')
       fic.sort()
       ds = xr.open_mfdataset(fic, chunks = {'time': 1000})
       #ds = xr.open_mfdataset(fic, chunks = 'auto')

    ds = ds.resample(time='1D').mean('time')
    ds = ds.rename({var2:var}).chunk({'time':1000})

    #if ds[var].units == 'kg m-2 s-1':
    #   long_name        = ds[var].attrs['long_name']
    #   units            = 'mm day-1'
    #   ds[var]         *= 86400.
    #   ds[var]          = ds[var].assign_attrs({'units': units, 'long_name': long_name})
    
   elif ref=='JRA55':
     if var=='sd':
        var2='SnWe_GDS0_SFC'
        idir='/cnrm/pastel/USERS/ardilouzec/obs/JRA55/'
        fic=glob.glob(idir+'anl_land125.065_snwe.*.nc')
        fic.sort()
        ds = xr.open_mfdataset(fic, chunks = {'initial_time0_hours': 1000}, drop_variables =['initial_time0_encoded'])
        #ds = xr.open_mfdataset(fic, chunks = 'auto', drop_variables =['initial_time0_encoded'])
        ds = ds.rename({'g0_lat_1': 'lat','g0_lon_2':'lon','initial_time0_hours':'time',var2:var})
        ds = ds.resample(time='1D').mean('time').chunk({'time':1000})
    ########regridding
   ds_out = xr.Dataset(
   {
   #"lat": (["lat"], np.arange(-90, 91.5, 1.5)),
   #"lon": (["lon"], np.arange(0, 360, 1.5)),
   "lat": (["lat"], np.arange(-89.5, 90.5, 1.0)),
   "lon": (["lon"], np.arange(0.5, 360.5, 1.)),
   })

   regridder = xe.Regridder(ds, ds_out, "bilinear",periodic=True)
   ds_out = regridder(ds)
   try:
      obs = xr.merge([obs, ds_out])
   except NameError:
      obs = ds_out.copy()

  return obs
#############################
def read2_ref(idir,variables,ref):

  for var in variables:
   if ref[0:4]=='era5' : 
    # Return a unique Dataset
    years = [x for x in range(1993,2019)]
    var2=var
    if var=='tas':
       var2='t2m'
    
    #print(idir+var2+'/')
    files = os.listdir(idir+var2+'/')
    fic= [idir+var2+'/'+fi for fi in files for yr in years if '_'+str(yr) in fi]
    fic.sort()

    ds = xr.open_mfdataset(fic, chunks = {'time': 1000} ) #, parallel = True)
    if var!='pr':
      ds               = ds.rename({'latitude': 'lat','longitude':'lon'})
    if var=='tas':
      ds               = ds.rename({'t2m':'tas'})
    if var=='z500':
      ds               = ds.rename({'z':'z500'})
      ds               *= 1/9.81
    ds = ds.rename({var2:var}).chunk({'time':1000})

    #if ds[var].units == 'kg m-2 s-1':
    #   long_name        = ds[var].attrs['long_name']
    #   units            = 'mm day-1'
    #   ds[var]         *= 86400.
    #   ds[var]          = ds[var].assign_attrs({'units': units, 'long_name': long_name})
    
    ########regridding
   ds_out = xr.Dataset(
   {
   #"lat": (["lat"], np.arange(-90, 91.5, 1.5)),
   #"lon": (["lon"], np.arange(0, 360, 1.5)),
   "lat": (["lat"], np.arange(-89.5, 90.5, 1.0)),
   "lon": (["lon"], np.arange(0.5, 360.5, 1.)),
   })

   regridder = xe.Regridder(ds, ds_out, "bilinear",periodic=True)
   ds_out = regridder(ds)
   try:
      obs = xr.merge([obs, ds_out])
   except NameError:
      obs = ds_out.copy()

  return obs

