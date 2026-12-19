# -*- coding: utf-8 -*-

import glob
import numpy as np
import pandas as pd
import xarray as xr
import xskillscore as xs
import scipy.stats as sct

# import lmoments3 as lm3
# from lmoments3 import distr

################################################
################################################
############ General functions
### Flatten a list
def flatten(l):
    out = []
    for item in l:
        if isinstance(item, (list, tuple)):
            out.extend(flatten(item))
        else:
            out.append(item)
    return out
############ End of General functions
################################################
################################################


################################################
################################################
############ Math functions
# ### Fit a GEV
# def fitgev(data, quantile):
#    dropna     = data[~np.isnan(data)]
#    if dropna.size > 0:
#        pars       = lm3.distr.gev.lmom_fit(dropna)
#        fitted_gev = lm3.distr.gev(**pars)
#        median     = fitted_gev.ppf(quantile)
#    else:
#        median = np.nan
#    return median

### Compute the trends
def trend(x, time):
   idx = np.isfinite(x)
   if idx.sum() != 0:
      coef, _, _, _, _ = np.polyfit( time[idx], x[idx], 1, full = True)
      # coef, _, _, _, _ = np.polyfit( time, x, 1, full = True)
      coef = coef[0]
   else: # Just to manage ocean grid cells
      coef = np.nan
   return coef

### Detrended correlation coef.
def corrcoef_dtrd(x, y, time):
   # Detrending variable x
   idx = np.isfinite(x)
   if idx.sum() != 0:
      coefs, residuals, _, _, _ = np.polyfit( time[idx], x[idx], 1, full = True)
      trd = [coefs[0]*ix + coefs[1] for ix in time]
      x_dtrd = x - trd
   else:
      x_dtrd = np.nan

   # Detrending variable y
   idy = np.isfinite(y)
   if idy.sum() != 0:
      coefs, residuals, _, _, _ = np.polyfit( time[idy], y[idy], 1, full = True)
      trd = [coefs[0]*iy + coefs[1] for iy in time]
      y_dtrd = y - trd
   else:
      y_dtrd = np.nan

   # Coef.
   if (type(x_dtrd) is float) | (type(y_dtrd) is float):
      r = np.nan
   else:
      inds = idx & idy
      r = sct.linregress(x_dtrd[inds], y_dtrd[inds]).rvalue
   return r

### Terciles
def lowtercile(x):
   return x.quantile(q = 0.33, dim = 'time')
def hightercile(x):
   return x.quantile(q = 0.66, dim = 'time')

### Bootstrap

def bootstrap1(ds,var,Niter):
 #works if ds is a dataset with one variable var and a 2-dimension coordinate 'real' named 'previ' and 'obs' 
 test=xr.merge([ds[var].sel(real='previ').rename('prev').drop_vars('real'),ds[var].sel(real='obs').rename('obs').drop_vars('real')])
 f_r = xs.resampling.resample_iterations(test,Niter,'year',replace=True)
 p=xs.pearson_r(f_r['prev'],f_r['obs'],dim='year').chunk(dict(iteration=-1))
 q2=p.quantile(q=0.025,dim='iteration',skipna=False)
 q97=p.quantile(q=0.975,dim='iteration',skipna=False)
 return q2,q97

def bootstrap2(ds1,v1,ds2,v2,Niter):
 #works if obs and prev are in two datasets of the same dimension with variable having different names' 
 test=xr.merge([ds1[v1],ds2[v2]])
 f_r = xs.resampling.resample_iterations_idx(test,Niter,'year',replace=True)
 p=xs.pearson_r(f_r[v1],f_r[v2],dim='year')
 q2=p.quantile(q=0.025,dim='iteration',skipna=True)
 q97=p.quantile(q=0.975,dim='iteration',skipna=True)
 return q2,q97

###### Area under ROC curve
###from sklearn.metrics import roc_auc_score
###def auc_score(cible, proba):
###   idc = np.isfinite(cible)
###   idp = np.isfinite(proba)
###   ratioc = idc.sum() / len(idc)
###   ratiop = idp.sum() / len(idp)
###
###   # if ( np.all(np.isnan(cible)) or np.all(np.isnan(proba)) ):
###   if (ratioc < 0.90) or (ratiop < 0.90):
###      auc = np.nan
###   else:
###      idx = idc & idp # np.isfinite(proba)
###      auc = roc_auc_score(cible[idx], proba[idx], average = None)
###   return(auc)
###
############ End of Math functions
################################################
################################################
