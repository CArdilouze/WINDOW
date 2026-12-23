#!/bin/bash
# Orographie et masque terre-mer ERA5 (1,5 deg) -> DATA/ARTICLE/
cd /home/tow/WINDOW/DATA/ARTICLE && mars <<'R'
retrieve, class=ea, expver=1, stream=oper, type=an, levtype=sfc, param=129, date=2010-01-01, time=00, grid=1.5/1.5, area=80/0/15/200, target="orog.grib"
retrieve, class=ea, expver=1, stream=oper, type=an, levtype=sfc, param=172, date=2010-01-01, time=00, grid=1.5/1.5, target="lsm.grib"
R
