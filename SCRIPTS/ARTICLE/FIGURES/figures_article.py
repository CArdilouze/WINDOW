# Les 5 figures de l'article, legendees, dans un PDF (une par page) + une image PNG par figure. Sorties : PLOTS/ARTICLE/. Avant : donnees_figures.sh. Usage: figures_article.py
import re,os,textwrap,numpy as np,matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt,cartopy.crs as ccrs
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.colors import LinearSegmentedColormap,BoundaryNorm
from matplotlib.lines import Line2D
A_='/home/tow/WINDOW/DATA/ARTICLE/'; O_='/home/tow/WINDOW/PLOTS/ARTICLE/'; os.makedirs(O_,exist_ok=True)
MOD=('ecmf','lfpw','rums'); NOM={'ecmf':'ECMWF','lfpw':'CNRM','rums':'HMCR'}; COL={'ecmf':'#257de0','lfpw':'#f47230','rums':'#00b894','era':'#191919'}; AN={'ecmf':'2005–2024','lfpw':'1999–2024','rums':'1991–2020'}; SN={'hiver':'Winter','printemps':'Spring'}
G='#666666'; plt.rcParams.update({'font.family':'DejaVu Sans','font.size':8,'axes.edgecolor':'#9c9c9c','axes.linewidth':.6,'axes.spines.top':False,'axes.spines.right':False,'xtick.color':G,'ytick.color':G,'axes.labelcolor':'#191919','axes.titlesize':8.5,'axes.titlelocation':'left','pdf.fonttype':42})
DIV=LinearSegmentedColormap.from_list('d',['#0e3d7e','#257de0','#9dc8f7','#efefef','#f6b3b0','#dc3c3d','#7d1518']); PC=ccrs.PlateCarree(); PJ=ccrs.PlateCarree(central_longitude=100)
BO,SI=(35,58,105,146),(50,65,60,100)
def cadre(ax,b,c,ls='-'): ax.plot([b[2],b[3],b[3],b[2],b[2]],[b[0],b[0],b[1],b[1],b[0]],color=c,lw=1.3,ls=ls,transform=PC,zorder=5)
def carte(ax,ext,g=True,b=True):
    ax.set_extent(ext,PC); ax.coastlines(lw=.4,color='#555555'); ax.spines['geo'].set(lw=.5,color='#9c9c9c'); q=ax.gridlines(draw_labels=True,lw=.3,color='#cccccc',xlocs=range(-180,181,30),ylocs=range(20,81,20)); q.top_labels=q.right_labels=False; q.left_labels=g; q.bottom_labels=b; q.xlabel_style=q.ylabel_style={'size':6.5,'color':G}
pdf=PdfPages(O_+'figures_article.pdf')
def sortir(f,n,leg):
    f.savefig(f'{O_}figure{n}.png',dpi=200,facecolor='w',bbox_inches='tight'); W,H=f.get_size_inches(); t=textwrap.wrap(leg,int(W*14.6)); f.text(.06,.015,'\n'.join(t),fontsize=8,va='bottom',ha='left',linespacing=1.35,color='#191919'); pdf.savefig(f,facecolor='w'); plt.close(f)
# ---- 1
z=np.load(A_+'fig1.npz'); f=plt.figure(figsize=(8.27,6.9)); nv=np.arange(-.8,.81,.1); gs=f.add_gridspec(3,2,left=.07,right=.97,top=.96,bottom=.27,hspace=.02,wspace=.06)
for i,m in enumerate(MOD):
    for j,s in enumerate(SN):
        ax=f.add_subplot(gs[i,j],projection=PJ); r=np.where(z['terre'],z[f'{m}_{s}'],np.nan); im=ax.pcolormesh(z['lon'],z['lat'],r,cmap=DIV,norm=BoundaryNorm(nv,256),transform=PC,rasterized=True); lo,hi=z[f'{m}_{s}_ic']; k=((lo>0)|(hi<0))&z['terre']; X,Y=np.meshgrid(z['lon'],z['lat']); ax.scatter(X[k],Y[k],s=1.2,c='#191919',lw=0,transform=PC)
        carte(ax,(0,180,21,78),j==0,i==2); cadre(ax,BO,'#191919'); cadre(ax,SI,'#191919',(0,(3,1.5))); ax.set_title(f'({"abcdef"[2*i+j]}) {NOM[m]}, {SN[s].lower()}')
cb=f.colorbar(im,cax=f.add_axes([.3,.215,.42,.014]),orientation='horizontal',ticks=np.arange(-.8,.81,.4)); cb.outline.set_visible(False); cb.set_label('Anomaly correlation (weeks 3+4)',size=7.5)
sortir(f,1,'Figure 1. Skill of 2 m temperature re-forecasts at weeks 3+4 (days 19–31) over land. Anomaly correlation between the 11-member ensemble mean and ERA5 for forecasts started in winter (10 January–10 March; a, c, e) and spring (1 April–20 May; b, d, f), for ECMWF (2005–2024), CNRM (1999–2024) and HMCR (1991–2020), on 3° grid cells. Linear trends are removed. Dots: 95 % confidence interval (bootstrap over years) excludes zero, without correction for multiple testing. Solid box: Northeast Asia (35–58°N, 105–146°E); dashed box: western Siberia (50–65°N, 60–100°E).')
# ---- 2
z=np.load(A_+'fig2.npz'); f,ax=plt.subplots(2,3,figsize=(8.27,6.6),sharey=True,sharex=True); f.subplots_adjust(left=.08,right=.97,top=.9,bottom=.27,hspace=.2,wspace=.08); doy=lambda md:np.array([(np.datetime64(f'2001-{x[:2]}-{x[2:]}')-np.datetime64('2001-01-01')).astype(int) for x in md])
for j,m in enumerate(MOD):
    x=doy(z[f'{m}_md'])
    for i,k in enumerate(('Eurasie','boite')):
        a,R=ax[i,j],z[f'{m}_{k}']; a.axhline(0,color='#9c9c9c',lw=.7)
        for d0,d1 in (('0110','0310'),('0401','0520')): a.axvspan(*doy([d0,d1]),color='#f2f2f2',lw=0,zorder=0)
        a.fill_between(x,R[:,1],R[:,2],color=COL[m],alpha=.2,lw=0); a.plot(x,R[:,0],color=COL[m],lw=2); a.plot(x,R[:,3],color='#191919',lw=1.4,ls=(0,(4,2)))
        a.set(ylim=(-.45,1),xlim=(3,143),xticks=doy(['0101','0201','0301','0401','0501']),xticklabels=['Jan','Feb','Mar','Apr','May']); a.set_title(f'({"abcdef"[3*i+j]}) {NOM[m]}, {["Eurasia","Northeast Asia"][i]}'); a.grid(axis='y',color='#ececec',lw=.5); a.set_axisbelow(True)
        if i==0: a.text(37,.93,'winter',ha='center',size=7,color=G); a.text(114,.93,'spring',ha='center',size=7,color=G)
    ax[0,j].set_ylabel('Correlation' if j==0 else ''); ax[1,j].set_ylabel('Correlation' if j==0 else ''); ax[1,j].set_xlabel('Forecast start date')
f.legend(handles=[Line2D([],[],color=COL[m],lw=2,label=f'{NOM[m]} skill') for m in MOD]+[Line2D([],[],color='#191919',lw=1.4,ls=(0,(4,2)),label='Potential predictability')],loc='upper center',ncol=4,frameon=False,fontsize=8)
sortir(f,2,'Figure 2. Actual skill and potential predictability of regional-mean 2 m temperature at weeks 3+4, from January to May, for Eurasia (40–70°N, 40–150°E; a–c) and Northeast Asia (d–f). Coloured lines: correlation of the mean of 10 members with ERA5, with 95 % confidence interval (shading, bootstrap over years). Dashed lines: correlation of the same mean with the withheld member, averaged over the 11 members. Each value pools three consecutive start dates, so neighbouring values are not independent. Grey bands: start dates used as winter and spring. Over Northeast Asia in spring, potential predictability clearly exceeds actual skill, which suggests overconfident forecasts.')
# ---- 3
z=np.load(A_+'fig3.npz'); f=plt.figure(figsize=(8.27,8.9)); nh=np.arange(-3,3.01,.5); lon,lag=z['lon'],z['lag']; gs=f.add_gridspec(3,2,left=.08,right=.97,top=.96,bottom=.3,hspace=.3,wspace=.1,height_ratios=(1.35,1,1)); X,Y=np.meshgrid(lon,z['lat'])
for j,s in enumerate(SN):
    a=f.add_subplot(gs[0,j]); H=z[s+'_H']; im=a.contourf(lon,lag,H,nh,cmap=DIV,extend='both'); lo,hi=z[s+'_Hic']; a.contourf(lon,lag,((lo>0)|(hi<0)).astype(float),[-.5,.5,1.5],colors=['w','w'],alpha=0,hatches=['','..']); [setattr(p,'_hatch_color',matplotlib.colors.to_rgba('#555555')) for p in a.collections[-1:]]; a.axhline(0,color=G,lw=.6)
    for b,l,ls in ((SI,'W Siberia',(0,(3,1.5))),(BO,'NE Asia','-')):
        [a.axvline(v,color='#191919',lw=1,ls=ls) for v in b[2:]]; a.text((b[2]+b[3])/2,18.2,l,ha='center',size=7.5,bbox=dict(fc='w',ec='none',pad=1.5),zorder=6)
    a.set(xlim=(45,160),ylim=(-10,20),xticks=range(60,161,20),xticklabels=[f'{v}°E' for v in range(60,161,20)]); a.set_title(f'({"ab"[j]}) {SN[s]}: 40–60°N mean'); a.set_ylabel('Lag (days)' if j==0 else '')
    if j: a.set_yticklabels([])
    for i,l in enumerate(('days −3 to +3','days +4 to +10')):
        ax=f.add_subplot(gs[1+i,j],projection=PJ); ax.contourf(lon,z['lat'],z[s+'_T'][i],nh,cmap=DIV,extend='both',transform=PC); k=np.s_[1::4,1::5]; u,v=np.where(z['z']>1300,np.nan,z[s+'_u'])[k],np.where(z['z']>1300,np.nan,z[s+'_v'])[k]; Q=ax.quiver(X[k],Y[k],u,v,transform=PC,scale=190,width=.0032,color='#191919',zorder=4); carte(ax,(42,160,32,71),j==0,i==1); cadre(ax,BO,'#191919'); cadre(ax,SI,'#191919',(0,(3,1.5))); ax.set_title(f'({"cdef"[2*i+j]}) {SN[s]}: {l}')
        if i==1 and j==1: ax.quiverkey(Q,.93,-.27,10,'10 m s$^{-1}$',labelpos='W',coordinates='axes',fontproperties={'size':7})
cb=f.colorbar(im,cax=f.add_axes([.26,.235,.42,.012]),orientation='horizontal'); cb.outline.set_visible(False); cb.set_label('850 hPa temperature anomaly (K per s.d. of the western Siberian index)',size=7.5)
sortir(f,3,'Figure 3. Eastward progression of the western Siberian temperature anomaly in ERA5 (1979–2024). Daily 850 hPa temperature anomalies are regressed on the standardised 7-day mean 2 m temperature of western Siberia, centred on lag 0, for index dates from 25 January to 25 March (winter) and 16 April to 4 June (spring). (a, b) Mean over 40–60°N as a function of longitude and lag; dots: 95 % confidence interval (bootstrap over years) excludes zero; solid and dashed vertical lines: longitudes of Northeast Asia and western Siberia. (c–f) Maps averaged over two lag windows, with the climatological 850 hPa wind (arrows, not shown above 1300 m). One standard deviation of the index is computed separately for each season.')
# ---- 4
def lire(p,src):
    d={}
    for l in open(p):
        if 'autour d une boite' in l: break
        m=re.match(r"\s+(T'|[a-z][a-z .']+?)\s+(?:\| )?(-10|-3)\.\.",l)
        if not m: continue
        n=r'([+-][\d.]+) \[([+-][\d.]+) ([+-][\d.]+)\]'; q=re.search((r'-3\.\.\+3 mod ' if src=='mod' else r'-3\.\.\+3: ')+n,l)
        if q: d[m[1].strip()]=tuple(map(float,q.groups()))
    return d
TR=(('adv vent moyen','Mean wind ×\nT anomaly'),(('adv vent anormal','vent anormal'),'Anomalous wind ×\nmean T gradient'),('non lineaire','Non-linear'),('tendance','Net\ntendency')); f,ax=plt.subplots(2,1,figsize=(8.27,6.6),sharex=True,sharey=True); f.subplots_adjust(left=.1,right=.97,top=.9,bottom=.27,hspace=.42)
for i,s in enumerate(SN):
    a=ax[i]; a.axhline(0,color='#9c9c9c',lw=.8); a.grid(axis='y',color='#ececec',lw=.5); a.set_axisbelow(True)
    for k,src in enumerate(('era',)+MOD):
        d=lire(f'{A_}RESULTATS/bilan_era5_{s}.txt' if src=='era' else f'{A_}RESULTATS/bilan_modeles_{src}_{s}.txt','era' if src=='era' else 'mod')
        for x,(n,_) in enumerate(TR):
            v=d[n if isinstance(n,str) else n[src!='era']]; X=x+(k-1.5)*.18; a.bar(X,v[0],.155,color=COL[src]); a.plot([X,X],v[1:],color='#191919' if src!='era' else '#9c9c9c',lw=1.1)
            if x==0: a.text(X,v[2]+.02,f'{v[0]:.2f}',ha='center',size=7.5)
    a.set(ylim=(-.32,.56),xticks=range(4),xticklabels=[t for _,t in TR]); a.tick_params(axis='x',length=0,labelbottom=True,labelcolor='#191919'); a.set_ylabel('K day$^{-1}$ per s.d.'); a.set_title(f'({"ab"[i]}) {SN[s]}')
f.legend(handles=[plt.Rectangle((0,0),1,1,color=COL[k],label='ERA5' if k=='era' else NOM[k]) for k in ('era',)+MOD],loc='upper center',ncol=4,frameon=False,fontsize=8)
sortir(f,4,'Figure 4. 850 hPa temperature budget over Northeast Asia around the time of a western Siberian warm anomaly (lags −3 to +3 days), in ERA5 (1979–2024) and in the individual members of the three re-forecast systems, in (a) winter and (b) spring. Terms are regressed on the standardised western Siberian index, which is centred on forecast day 15 in the re-forecasts. Bars: regression coefficient; vertical lines: 95 % confidence interval (bootstrap over years). Grid points above 1300 m are excluded. Vertical and residual terms are not shown, as they are available for ERA5 only (winter: 0.00 and −0.07 K per day). ERA5 uses daily means, the re-forecasts 00 UTC fields.')
# ---- 5
z=np.load(A_+'fig5.npz'); f,ax=plt.subplots(1,2,figsize=(8.27,6),sharey=True,gridspec_kw={'width_ratios':(1.45,1)}); f.subplots_adjust(left=.08,right=.97,top=.86,bottom=.38,wspace=.08)
def pt(a,x,v,m,s): a.plot([x,x],v[1:],color=COL[m],lw=1.6,zorder=2); a.plot(x,v[0],'o',ms=6.5,mfc=COL[m] if s=='hiver' else 'w',mec=COL[m],mew=1.6,zorder=3)
for a in ax: a.axhline(0,color='#9c9c9c',lw=.8); a.grid(axis='y',color='#ececec',lw=.5); a.set_axisbelow(True); a.tick_params(axis='x',length=0,labelcolor='#191919')
for l in range(3):
    for i,s in enumerate(SN):
        for k,m in enumerate(MOD): pt(ax[0],l+(i-.5)*.42+(k-1)*.11,z[f'{m}_{s}_liens'][l],m,s)
ax[0].set(xticks=range(3),xticklabels=['Observed Siberia →\nobserved NE Asia','Forecast Siberia →\nforecast NE Asia','Forecast Siberia →\nobserved NE Asia'],ylim=(-.45,1),ylabel='Correlation'); ax[0].set_title('(a) Link from western Siberia (days 12–18)\nto Northeast Asia (days 19–31)')
for i,s in enumerate(SN):
    for g in range(2):
        for k,m in enumerate(MOD): pt(ax[1],i+(g-.5)*.46+(k-1)*.12,z[f'{m}_{s}_force'][g],m,s)
ax[1].set(xticks=[-.23,.23,.77,1.23],xticklabels=['strong','weak','strong','weak']); ax[1].set_title('(b) Skill over Northeast Asia, by strength of\nthe forecast Siberian anomaly'); [ax[1].text(i,-.41,SN[s],ha='center',color='#191919') for i,s in enumerate(SN)]
f.legend(handles=[Line2D([],[],color=COL[m],lw=1.6,marker='o',ms=6.5,label=NOM[m]) for m in MOD]+[Line2D([],[],color=G,lw=0,marker='o',ms=6.5,mfc=c,mew=1.6,label=l) for c,l in ((G,'winter'),('w','spring'))],loc='upper center',ncol=5,frameon=False,fontsize=8)
dif=lambda s:'; '.join(f"{NOM[m]} {z[f'{m}_{s}_force'][2][0]:+.2f} [{z[f'{m}_{s}_force'][2][1]:+.2f}, {z[f'{m}_{s}_force'][2][2]:+.2f}]".replace('-','−') for m in MOD)
sortir(f,5,f'Figure 5. Western Siberia as a source of winter predictability for Northeast Asia. (a) Correlation between 2 m temperature anomalies over western Siberia at days 12–18 and over Northeast Asia at days 19–31: both observed (ERA5, at the start dates and years of each system), both forecast, and forecast Siberia against observed Northeast Asia. (b) Weeks 3+4 skill over Northeast Asia when the forecast Siberian anomaly is strong or weak (above or below its median magnitude for each start date). Strong minus weak in winter: {dif("hiver")}; no significant difference in spring. A stronger forecast signal partly raises the correlation by construction. Forecasts are ensemble means, which raises forecast–forecast correlations. Vertical lines: 95 % confidence interval (bootstrap over years).')
pdf.close(); print('ok')
