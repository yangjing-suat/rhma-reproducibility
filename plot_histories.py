"""From the scalar tables to the time and force figures (Matplotlib, NumPy)."""
from pathlib import Path
import argparse, csv
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.ticker import NullFormatter, NullLocator
here=Path(__file__).resolve().parent
parser=argparse.ArgumentParser()
parser.add_argument('--out',type=Path,default=here/'figures')
out=parser.parse_args().out
out.mkdir(exist_ok=True,parents=True)
plt.rcParams.update({'font.family':'DejaVu Serif','font.size':8.1,'pdf.fonttype':42,'mathtext.fontset':'dejavuserif','axes.spines.right':False,'axes.spines.top':False,'axes.linewidth':.55,'xtick.major.width':.55,'ytick.major.width':.55,'xtick.major.size':2.8,'ytick.major.size':2.8,'text.color':'#151925','axes.labelcolor':'#151925','axes.titlepad':4,'axes.titlesize':8.9})
methods=['RHMA','CFP','LEP','AMR0.5','BAMG2']
def style(m):
 color,dash,width={'RHMA':('#004BA0','-',1.42),'CFP':('#BD411B',(0,(5,1.8)),1.12),'LEP':('#128065',(0,(2.25,1.35)),1.12),'AMR0.5':('#874A96',(0,(5,1.4,1,1.4)),1.03),'BAMG2':('#76551D',(0,(1,1.4)),1.24),'Reference':('#16191D','-',1.0)}[m]
 return dict(color=color,ls=dash,lw=width)
def legend(f,ms):
 labels={'AMR0.5':'Share-AMR (0.5 s)','BAMG2':'Hessian–BAMG (2 s)'}
 f.legend([Line2D([],[],**style(m)) for m in ms],[labels.get(m,m) for m in ms],loc='upper center',bbox_to_anchor=(.52,1.004),frameon=False,ncol=len(ms),handletextpad=.45,handlelength=2.32,columnspacing=1.08,fontsize=7.8)
def read(p):return list(csv.DictReader((here/p).open(encoding='utf-8-sig')))
data=read('curves_per_run.csv')
def values(c,m,d,fields):
 runs=[]
 for r in ['1','2']:
  rows=[s for s in d if s['case']==c and s['method']==m and s['run']==r]
  if not rows:continue
  val=np.array([[float(s[k] or 'nan') for k in fields] for s in rows])
  if runs:assert np.array_equal(runs[0][:,0],val[:,0])
  runs.append(val)
 return np.mean(runs,axis=0).T
ticks={'1.1':[.02,.05,.1,.3,1,3],'1.2':[.3,.5,1,2,5,10],'2.1':[.005,.01,.02,.05,.1],'2.2':[.05,.1,.2,.5],'3.1':[.1,.3,1,3,10,30],'3.2':[.3,1,3,10,30,100]}
yl={'1.1':(.017,3.5),'1.2':(.24,16),'2.1':(.003,.16),'2.2':(.033,.70),'3.1':(.08,50),'3.2':(.24,110)}
for n in (2,1):
 fig,axes=plt.subplots(3,1,figsize=(6.23,5.80))
 fig.subplots_adjust(left=.114,right=.979,top=.909,bottom=.070,hspace=.42)
 for i,ax in enumerate(axes):
  c=f'{i+1}.{n}';T=[16,8,6][i]
  ax.set_title('('+chr(97+i)+')  Case '+c+'    '+['Jet','Periodic vortices','Cylinder flow'][i],loc='left')
  ax.set_yscale('log'); ax.set_yticks(ticks[c],labels=[f'{e:g}' for e in ticks[c]])
  ax.yaxis.set_minor_locator(NullLocator());ax.set_ylim(*yl[c]);ax.set_xlim(0,T)
  ax.set_xticks(np.arange(0,T+.1,2 if i==0 else 1));ax.grid(axis='y',color='#DDE1E6',lw=.44,zorder=0);ax.set_axisbelow(True)
  ax.set_ylabel(r'$100\,e(t)/r(t)$  (%)',labelpad=3)
  for m in reversed(methods):
   t,pre,post,new=values(c,m,data,['t','e_pre_pct','e_post_pct','new_mesh'])
   if m=='RHMA':
    for k in t[(new>.5)&(t>0)]:ax.axvline(k,c='#707781',lw=.65,ls=(0,(3,2.8)),zorder=1)
   assert np.nanmin([pre,post])>=yl[c][0] and np.nanmax([pre,post])<=yl[c][1],(c,m,np.nanmin([pre,post]),np.nanmax([pre,post]))
   # Each segment starts with the post-transfer value and ends before the next change.
   xx=[];yy=[]
   for j,s in enumerate(t):
    xx.append(s); yy.append(pre[j])
    if j and j<len(t)-1 and (new[j] or not np.isclose(pre[j],post[j],rtol=1e-10,atol=1e-13)):
     xx.extend([np.nan,s]);yy.extend([np.nan,post[j]])
   ax.plot(xx,yy,**style(m),zorder=7-methods.index(m))
  if i==2:ax.set_xlabel('Time (s)',labelpad=2)
 legend(fig,methods);fig.savefig(out/('Figure_4.pdf' if n == 2 else 'Figure_S21.pdf'));plt.close(fig)
data=read('cylinder_force_series.csv')
fig,axes=plt.subplots(4,1,figsize=(6.23,6.0),sharex=True)
fig.subplots_adjust(left=.106,right=.978,top=.91,bottom=.07,hspace=.44)
for i,ax in enumerate(axes):
 c='3.'+str(i//2+1); drag=i%2==0
 ax.set_title('('+chr(97+i)+')  Case '+c+'    '+('Drag' if drag else 'Lift'),loc='left')
 ax.set_ylabel(r'$C_D$' if drag else r'$C_L$',rotation=0,labelpad=10,va='center')
 ax.set_xlim(0,6);ax.set_xticks(range(7));ax.grid(axis='y',color='#DDE1E6',lw=.44);ax.set_axisbelow(True)
 for m in ['AMR0.5','Reference','RHMA']:
  t,y=values(c,m,data,['t','CD' if drag else 'CL'])
  kw=style(m)
  if m=='RHMA':kw.update(marker='o',ms=1.95,markevery=3,mfc='white',mew=.6,lw=.92)
  if m=='Reference':kw.update(lw=1.23)
  ax.plot(t,y,**kw)
 ax.margins(y=.12)
 if i==3:ax.set_xlabel('Time (s)',labelpad=2)
legend(fig,['Reference','RHMA','AMR0.5']);fig.savefig(out/'Figure_S22.pdf');plt.close(fig)
