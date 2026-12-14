"""Figure 3. Times include initialization.
The end times follow Table S28. Each CSV reduction is calculated before
rounding the per-method errors. Re-run with matplotlib >= 3.7.
"""
from pathlib import Path
import csv
import matplotlib as mpl
mpl.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Patch
base = Path(__file__).resolve().parent
with (base/'mesh_adoption.csv').open(encoding='utf-8-sig',newline='') as f:
    data=list(csv.reader(f))[1:]
mpl.rcParams.update({'font.family':'DejaVu Sans','font.size':9,'pdf.fonttype':42,
                     'axes.spines.top':False,'axes.spines.right':False,
                     'axes.spines.left':False,'axes.spines.bottom':False})
ink='#172B40'
colors=[ink,'#146BA0','#B35012']
fig,(a,b)=plt.subplots(1,2,figsize=(8.05,4.35),gridspec_kw={'width_ratios':[1.04,1.1]})
fig.subplots_adjust(left=.112,right=.976,top=.822,bottom=.137,wspace=.11)
for ax, title, ticks, xlim, xlabel in [
    (a,'(a)  Reduction in trajectory error',[0,10,20,30,40,50],(-.3,54),'Relative reduction (%)'),
    (b,'(b)  Mesh adoption times',list(range(0,17,2)),(-.5,16.45),'Time (s)')]:
    ax.set(ylim=(5.49,-.52),yticks=[],xticks=ticks,xlim=xlim)
    ax.set_xlabel(xlabel,color=ink,labelpad=5)
    ax.tick_params(axis='x',length=0,pad=4,colors=ink,labelsize=8.3)
    ax.text(0,1.166,title,transform=ax.transAxes,fontsize=10,fontweight='bold',color=ink,va='bottom')
    for j in range(7): ax.axhline(j-.5,color='#C9D4DE',lw=.55,zorder=-1)
    for t in ticks: ax.axvline(t,color='#E1E7EE',lw=.5,zorder=-2)
for i,r in enumerate(data):
    name=r[0]
    end={'1':16,'2':8,'3':6}[name[0]]
    a.text(-.052,i,'Case '+name,va='center',ha='right',fontsize=8.5,color=ink,transform=a.get_yaxis_transform())
    for j in range(2):
        v=float(r[9+j]); y=i+(j-.5)*.37
        a.barh(y,v,.235,color=colors[j+1],zorder=2)
        a.text(v+.9,y,'%.2f'%v,va='center',ha='left',fontsize=8.1,color=ink)
    for j,m in enumerate('os^'):
        x=[float(s.strip()) for s in r[1+j].split('/')]
        y=i+(j-1)*.263
        b.plot([0,end],[y,y],color='#AEBAC5',lw=.68)
        b.plot(x,[y]*len(x),ls='',marker=m,markersize=4.4 if j!=2 else 5,
               color=colors[j],mew=.25,markeredgecolor=colors[j])
    b.plot([end,end],[i-.3,i+.3],lw=1.15,color='#6A7783')
kw={'frameon':False,'bbox_to_anchor':(-.004,1.017),'loc':'lower left','fontsize':8.4,
    'borderaxespad':0,'handlelength':1.1,'handletextpad':.45,'columnspacing':1.45,'labelcolor':ink}
a.legend(handles=[Patch(facecolor=c,label=s) for c,s in zip(colors[1:],['RHMA vs CFP','RHMA vs LEP'])],ncol=2,**kw)
b.legend(handles=[Line2D([],[],marker=m,markersize=4.6,ls='',color=c,label=s)
        for m,c,s in zip('os^',colors,['RHMA','CFP','LEP'])],ncol=3,**kw)
out = base/'figures'
out.mkdir(exist_ok=True)
fig.savefig(out/'Figure_3.pdf',dpi=200,facecolor='white')
plt.close(fig)

