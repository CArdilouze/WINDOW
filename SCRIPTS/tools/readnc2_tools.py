#!/usr/bin/env python

#
# Gildas Dayon's functions to open files and do stuffs with it
#

import os
import re
import sys
import glob
import numpy as np
import pandas as pd
from datetime import timedelta
import datetime
import xarray as xr
import xesmf as xe
#from R2D2 import *

################################################################################
################################################################################


################################################################################
################################################################################
### Open and read OFFLINE variables
def read_offline(idir, experiments, variables, freq = 'mon'):
    # Open files (daily)
    # Convert units if needed (kg.m2.s-1 to mm.day-1)
    # Return a unique Dataset
    v2drop = ['time_bounds', 'depth_bounds', 'time_bnds', 'depth_bnds', 'sdepth_bnds']

    for xp in experiments:
        for var in variables:
            fic = glob.glob(idir+'/sfx'+xp+'_era5/'+var+'_*'+freq+'*.nc')
            print(fic)
            if len(fic) > 1:
                fic.sort()

            ds = xr.open_mfdataset(fic, drop_variables = v2drop,
                                    chunks = {'time': 1000}) #, parallel = True)
            if ds[var].units == 'kg m-2 s-1':
                long_name        = ds[var].attrs['long_name']
                units            = 'mm day-1'
                ds              *= 86400
                ds[var]          = ds[var].assign_attrs({'units': units, 'long_name': long_name})

            ds = ds.rename({var: var+xp})

            try:
                sfx = xr.merge([sfx, ds])
            except NameError:
                sfx = ds.copy()

    return sfx

################################################################################
################################################################################


################################################################################
################################################################################
### Open and read AMIP variables
def read_amip(idir, experiments, variables, freq = 'mon'):
    # Open files (daily)
    # Convert units if needed (kg.m2.s-1 to mm.day-1)
    # Return a unique Dataset
    v2drop = ['time_bounds', 'depth_bounds', 'time_bnds', 'depth_bnds', 'sdepth_bnds']

    for xp in experiments:
        for var in variables:
            fic = glob.glob(idir+'/arp'+xp+'_era5_r1/'+var+'_*'+freq+'*.nc')
            print(fic)
            if len(fic) > 1:
                fic.sort()

            ds = xr.open_mfdataset(fic, drop_variables = v2drop,
                                    chunks = {'time_counter': 1000}) #, parallel = True)
            if ds[var].units == 'kg m-2 s-1':
                long_name        = ds[var].attrs['long_name']
                units            = 'mm day-1'
                ds              *= 86400
                ds[var]          = ds[var].assign_attrs({'units': units, 'long_name': long_name})

            ds = ds.rename({var: var+xp})

            try:
                arp = xr.merge([arp, ds])
            except NameError:
                arp = ds.copy()

    return arp

################################################################################
################################################################################
def read_s2s(idir,variables,season):
    ############################################""
    def prepro(ds):
        ds   = ds.rename({'ensemble': 'member'})
        if var=='z500':
         ds['time'] = ds['time'].get_index('time')-timedelta(hours=12)
        ds   = ds.resample(time='1D').mean('time')
        init = ds.time[0]

        ### Lead coordinate
        lead = range(0, ds.time.size)
        ds   = ds.assign_coords({'time': lead})
        ds   = ds.rename({'time': 'lead'})
        ds['lead'].attrs['units'] = 'days'

        ### Init coordinate
        ds   = ds.assign_coords({'init': init})
        ds   = ds.expand_dims(dim = 'init')

        ### Member coordinate
        ds   = ds.assign_coords({'member': range(1,11)})

        ### Clean
        ds.attrs.clear()
        coords  = list(ds.coords)
        keep    = ['lead', 'lon', 'lat', 'member', 'init','sdepth']
        if 'sdepth' in coords:
            ds   = ds.rename({'sdepth': 'depth'})
        for kp in keep:
            if kp in coords:
              coords.remove(kp)

        out = ds.drop(coords)
        return out
    ############
    # Open files (daily)
    v2drop = ['time_bnds']
    for var in variables:

       fic = (idir+var+'/'+var+'_'+season+'.nc').to_list()
       ds = xr.open_mfdataset(fic, preprocess = prepro, drop_variables=v2drop,
                              chunks = {'member':1})# , parallel = True)
       if var == 'pr':
             units            = 'mm day-1'
             ds              *= 1000
             ds[var]          = ds[var].assign_attrs({'units': units})


                                    #chunks = {'time_counter': 1000}) #, parallel = True) 
    return ds

################################################################################
### Open and read C3S variables for comparison with S2S
def read_hindc3s_s2s(idir, variables,season, prepro):
    ##################################################
#    def seas(x):
#     return {
#        'winter': 'ABL',
#        'spring': 'CDE',    
#        'summer': 'FGH',
#        'fall'  : 'IJK',
#     }[x]
#    ##### Define a preprocess function
#    def prepro(ds):
#        ds   = ds.rename({'time_counter': 'time'})
#        if var=='z500':
#            ds         = ds.sel({'plev':50000}).drop('plev')
#            ds         = ds.sel(time=datetime.time(12))
#        st = ds.attrs['name']
#        run  = int(st[st.find("arpsfx")-3:st.find("arpsfx")-1])
#        if run<12:
#            run=run-1
#        else:
#            run=run-13
#        init = ds.time[0]
#
#        ### Member coordinate
#        ds   = ds.assign_coords({'member': run})
#        ds   = ds.expand_dims(dim = 'member')
#
#        ### Lead coordinate
#        ds   = ds.resample(time='1D').mean('time')
#        lead = range(0, ds.time.size)
#        ds   = ds.assign_coords({'time': lead})
#        ds   = ds.rename({'time': 'lead'})
#        ds['lead'].attrs['units'] = 'days'
#
#        ### Init coordinate
#        ds   = ds.assign_coords({'init': init})
#        ds   = ds.expand_dims(dim = 'init')
#        ds['init']=ds['init'].dt.floor("D")    #pour mettre l'indice "heure" à OOz
#
#        ### Clean
#        ds.attrs.clear()
#        coords  = list(ds.coords)
#        keep    = ['lead', 'lon', 'lat', 'member', 'init','sdepth']
#        if 'sdepth' in coords:
#            ds   = ds.rename({'sdepth': 'depth'})
#        for kp in keep:
#            if kp in coords:
#              coords.remove(kp)
#
#        out = ds.drop(coords)
#        return out.isel(lead=slice(0,47))
    #####
    ##################################################

    # Open files (monthly)
    # Convert units if needed (kg.m2.s-1 to mm.day-1)
    # Return a unique Dataset
    v2drop = ['time_bounds', 'time_counter_bnds', 'depth_bnds', 'sdepth_bnds','time_instant','time_instant_bounds','time_counter_bounds']
    for var in variables:
         var2=var
         if var == 'pr':
             var2 = 'lwepr'
         if var == 'z500':
             var2 = 'zg'
         fic=[f for f in glob.glob(idir+var2+'/H*/H*nc') if (re.match(r'.*(['+re.escape(seas(season))+']00[2-9])',f) or re.match(r'.*(['+re.escape(seas(season))+']01[0-1])',f) or re.match(r'.*(['+re.escape(seas(season))+']01[4-9])',f) or re.match(r'.*(['+re.escape(seas(season))+']02[0-3])',f))]
         print(len(fic))
         if len(fic) > 1:
             fic.sort()
         
         ds = xr.open_mfdataset(fic, preprocess = prepro, drop_variables = v2drop,
                 chunks = {'member':1})#, parallel = True)

         if var == 'pr':
             ds = ds.rename({var2:var})
         #   long_name        = ds[var].attrs['long_name']
             units            = 'mm day-1'
             ds              *= 1000.
             ds[var]          = ds[var].assign_attrs({'units': units})

         if var == 'z500':
             ds = ds.rename({var2:var})

         #ds_out = xr.Dataset(
         #{
         #"lat": (["lat"], np.arange(-90, 91.5, 1.5)),
         #"lon": (["lon"], np.arange(0, 360, 1.5)),
         #}) # résolution de S2S
         #regridder = xe.Regridder(ds, ds_out, "bilinear",periodic=True)
         #ds_out = regridder(ds)

         #try:
         #    hdc = xr.merge([hdc, ds_out])
         #except NameError:
         hdc = ds.copy()

    return hdc

################################################################################
################################################################################

################################################################################
################################################################################
### Open and read HINDCAST variables
def read_hindcast(idir, experiments, variables, season, prepro, freq = 'monthly'):
    ##################################################
    def seas(x):
     return {
        'winter': 'K',
        'spring': 'B',    
        'summer': 'E',
        'fall'  : 'H',
     }[x]

    ##### Define a preprocess function
#    def prepro(ds):
#        ds   = ds.rename({'time_counter': 'time'})
#        st = ds.attrs['name']
#        run  = int(st[st.find("arpsfx")-3:st.find("arpsfx")-1])
#        #init = ds.time[0].dt.strftime('%Y-%m')
#        init = ds.time[0]
#
#        ### Member coordinate
#        ds   = ds.assign_coords({'member': run})
#        ds   = ds.expand_dims(dim = 'member')
#
#        ### Lead coordinate
#        lead = range(0, ds.time.size)
#        ds   = ds.assign_coords({'time': lead})
#        ds   = ds.rename({'time': 'lead'})
#        ds['lead'].attrs['units'] = 'days'
#
#        ### Init coordinate
#        ds   = ds.assign_coords({'init': init})
#        ds   = ds.expand_dims(dim = 'init')
#
#        ### Clean
#        coords  = list(ds.coords)
#        keep    = ['lead', 'lon', 'lat', 'member', 'init','sdepth','pstd']
#        if 'sdepth' in coords:
#            ds   = ds.rename({'sdepth': 'depth'})
#        for kp in keep:
#            if kp in coords:
#              coords.remove(kp)
#
#        out = ds.drop(coords)
#        return out
    #####
    ##################################################

    # Open files (monthly)
    # Convert units if needed (kg.m2.s-1 to mm.day-1)
    # Return a unique Dataset
    v2drop = ['time_bounds', 'time_counter_bnds', 'depth_bnds', 'sdepth_bnds']
    for xp in experiments:
        for var in variables:
            fic = glob.glob(idir+xp+'/'+xp+'*'+seas(season)+'*_arpsfx_'+freq+'_'+var+'_*.nc')
            print(len(fic))
            if len(fic) > 1:
                fic.sort()

            ds = xr.open_mfdataset(fic, preprocess = prepro, drop_variables = v2drop, data_vars='all',
                                    chunks = {'time_counter': 1000} , join = 'outer')
            if ds[var].units == 'kg m-2 s-1':
                long_name        = ds[var].attrs['long_name']
                units            = 'mm day-1'
                ds              *= 86400
                ds[var]          = ds[var].assign_attrs({'units': units, 'long_name': long_name})

            ds_out = xr.Dataset(
            {
            "lat": (["lat"], np.arange(-89.5, 90.5, 1.0)),
            "lon": (["lon"], np.arange(0.5, 360.5, 1.)),
            })

            regridder = xe.Regridder(ds, ds_out, "bilinear",periodic=True)
            ds_out = regridder(ds,keep_attrs=True)
            
            try:
                toto = xr.merge([toto, ds_out])
            except NameError:
                toto = ds_out.copy()
        
        toto = toto.expand_dims('exp').assign_coords(exp=('exp',[xp]))
        try:        
            hdc = xr.concat([hdc,toto],dim='exp')
        except NameError:
            hdc = toto.copy()
        del toto
    return hdc

################################################################################
################################################################################



################################################################################
################################################################################
### Open and read streamflow R2D2 observations
watershed = ['Congo', 'Orange', 'Niger', 'Lena', 'Ob', 'Amazon', 'Mississippi', 'Danube', 'Parana']
IdStats   = [39, 45, 22, 1191, 1256, 1622, 2568, 5453, 29336]

#def read_Qobs(r2d2_file, yStart, yEnd, Id = IdStats):
#    # Read R2D2 observations data and create an associated file
#    # Return a R2D2 Catalog
#    if not os.path.isfile(r2d2_file):
#        ct = Catalog(R2D2_Station.default_station_file, db = 'R2D2')
#        ct.trip('2D')
#        ct = ct.select_stations(Ist = IdStats)
#        ct.read_data(yStart+'-01-01', yEnd+'-12-31')
#        ct.create_nc(r2d2_file,
#                    trip_lon=('f4',{},ct.trip_lon()),
#                    trip_lat=('f4',{},ct.trip_lat()),
#                    trip_area=('f4',{},ct.trip_area()))
#    else:
#        ct = Catalog(r2d2_file)
#        ct.read_data(yStart+'-01-01', yEnd+'-12-31')

#    return ct

################################################################################

def load_npy(dirfile,filename):
    file = os.path.join(dirfile,filename)
    if not os.path.exists(file):
        return None
    logger.info(f'Loading NPY file: {file}.')
    return np.load(file) 

################################################################################
def read_hindc3s(idir, variables,season,prepro):
    ##################################################
    def seas(x):
     return {
        'winter': 'K',
        'spring': 'B',    
        'summer': 'E',
        'fall'  : 'H',
     }[x]
    ##### Define a preprocess function
#    def prepro(ds):
#        ds   = ds.rename({'time_counter': 'time'})
#        if var=='z500':
#            ds         = ds.sel({'plev':50000}).drop('plev')
#            ds         = ds.sel(time=datetime.time(12))
#        st = ds.attrs['name']
#        run  = int(st[st.find("arpsfx")-3:st.find("arpsfx")-1])
#        init = ds.time[0]
#        if init.dt.is_month_start != True :   #gestion du lagged average
#            newini=pd.Timestamp(f"{init.dt.month.values+1}/{init.dt.year.values}")
#            init.values=newini
#            init['time']=newini
#        ds=ds.where(ds.time>=init.time,drop=True) #supprime jours avant l'init officielle
#        ### Member (number) coordinate
#        ds   = ds.assign_coords({'number': run})
#        ds   = ds.expand_dims(dim = 'number')
#
#        ### forecastMonth coordinate
#        #month_length = ds.time.dt.days_in_month
#        #weights = (month_length.groupby("time.season") / month_length.groupby("time.season").sum())
#        ds   = ds.resample(time='1M').mean('time')
#        #ds   = ds.assign_coords({'valid_time': ds.time})
#        lead = range(1, ds.time.size + 1)
#        ds   = ds.assign_coords({'time': lead})
#        ds   = ds.rename({'time': 'forecastMonth'})
#
#        ### Start_date coordinate
#        ds   = ds.assign_coords({'start_date': init})
#        ds   = ds.expand_dims(dim = 'start_date')
#        ds['start_date']=ds['start_date'].dt.floor("D")    #pour mettre l'indice "heure" à OOz
#        
#        ### Add other coordinates
#        #ds=ds.assign_coords({'start_month':int(ds['start_date'].dt.month)})
#        
#        ### Clean
#        ds.attrs.clear()
#        ds['forecastMonth'].attrs['units'] = 'months'
#        coords  = list(ds.coords)
#        keep    = ['forecastMonth', 'lon', 'lat', 'number', 'start_date','sdepth','valid_time','start_month']
#        if 'sdepth' in coords:
#            ds   = ds.rename({'sdepth': 'depth'})
#        for kp in keep:
#            if kp in coords:
#              coords.remove(kp)
#
#        out = ds.drop(coords)
#        #out = ds
#        #return out.isel(lead=slice(0,4))
#        return out

    #####
    ##################################################

    # Open files (monthly)
    # Convert units if needed (kg.m2.s-1 to mm.day-1)
    # Return a unique Dataset
    v2drop = ['time_bounds', 'time_counter_bnds', 'depth_bnds', 'sdepth_bnds','time_instant','time_instant_bounds','time_counter_bounds']
    for var in variables:
         var2=var
         if var2 == 'pr':
             var2 = 'lwepr'
         if var2 == 'z500':
             var2 = 'zg'
         fic=[f for f in glob.glob(idir+'/H*/H*ly_'+var2+'*nc') if (re.match(r'.*(['+re.escape(seas(season))+']00[0-9])',f) or re.match(r'.*(['+re.escape(seas(season))+']01[0-9])',f) or re.match(r'.*(['+re.escape(seas(season))+']02[0-5])',f))]
         print(len(fic))
         if len(fic) > 1:
             fic.sort()
         
         ds = xr.open_mfdataset(fic, preprocess = prepro, drop_variables = v2drop,
                 chunks = {'time_counter':1000}, join='outer')#, parallel = True)

         if var == 'pr':
             ds = ds.rename({var2:var})
         #   long_name        = ds[var].attrs['long_name']
             units            = 'mm day-1'
             ds              *= 1000.
             ds[var]          = ds[var].assign_attrs({'units': units})

         if var == 'z500':
             ds = ds.rename({var2:var})

         ds_out = xr.Dataset(
         {
         "lat": (["lat"], np.arange(-90, 91.5, 1.5)),
         "lon": (["lon"], np.arange(0, 360, 1.5)),
         }) # résolution de S2S
         regridder = xe.Regridder(ds, ds_out, "bilinear",periodic=True)
         ds_out = regridder(ds)

         try:
             hdc = xr.merge([hdc, ds_out])
         except NameError:
             hdc = ds_out.copy()

    return hdc

################################################################################

