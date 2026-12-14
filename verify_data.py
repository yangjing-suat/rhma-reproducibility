"""Cross-check the supplied scalar tables using only the Python standard library."""
from collections import defaultdict
from pathlib import Path
from statistics import fmean
import csv
import math

base = Path(__file__).resolve().parent
cases = ('1.1','1.2','2.1','2.2','3.1','3.2')
inputs = ('RHMA','CFP','LEP')
methods = inputs + ('AMR0.5','BAMG2')
runs = [(c,m,str(r)) for c in cases for m in methods
        for r in range(1,3 if m in inputs else 2)]
cuts = {'1':12,'2':6,'3':4}
ends = {'1':16,'2':8,'3':6}

def read(name):
    with (base/(name+'.csv')).open(encoding='utf-8-sig',newline='') as stream:
        return list(csv.DictReader(stream))

def group(name):
    groups = defaultdict(list)
    for s in read(name):
        groups[s['case'],s['method'],s['run']].append(s)
    return groups

def check(tested):
    if not tested:
        raise ValueError('Inconsistent table or sampling grid')

def same(x,y):
    if not math.isclose(float(x),float(y),rel_tol=2e-11,abs_tol=1e-14):
        raise ValueError(f'{x} differs from {y}')

def pct(e,r):
    return 100*math.sqrt(e/r)

def check_pct(e,r,text):
    if r:
        same(pct(e,r),text)
    else:
        check(text=='')

energy = group('velocity_energies')
curves = group('curves_per_run')
totals = group('run_integrals')
segments = group('intervals_per_run')
for table in [energy,curves,totals,segments]:
    check(set(table)==set(runs))

windows = defaultdict(list)
times = {}
for key in runs:
    c,m,r = key
    end,cut = ends[c[0]],cuts[c[0]]
    samples = energy[key]
    check(len(samples)==len(curves[key])==end*20+1)
    check(len(segments[key])==end//2 and len(totals[key])==1)
    times[key]=[float(x['t']) for x in samples if x['adopted_mesh']=='1']
    sums = [(0.,0.)]
    for i,(s,q) in enumerate(zip(samples,curves[key])):
        same(s['t'],i/20)
        same(q['t'],s['t'])
        check(s['adopted_mesh']==q['new_mesh'])
        for side,label in [('minus','pre'),('plus','post')]:
            check_pct(float(s['e2_'+side]),float(s['r2_'+side]),q['e_'+label+'_pct'])
        if i:
            previous=samples[i-1]
            dt=float(s['t'])-float(previous['t'])
            sums.append(tuple(value+0.5*dt*(float(previous[x+'_plus'])+float(s[x+'_minus']))
                              for x,value in zip(('e2','r2'),sums[-1])))
        check_pct(*sums[-1],q['cumulative_pct'])
    for j,s in enumerate(segments[key]):
        same(s['start'],2*j)
        same(s['end'],2*j+2)
        for k,label in enumerate(('error_energy','reference_energy')):
            same(sums[(j+1)*40][k]-sums[j*40][k],s[label])
    for label,value in zip(('error_energy','reference_energy'),sums[-1]):
        same(value,totals[key][0][label])
    same(pct(*sums[-1]),totals[key][0]['error_percent'])
    for a,b in [(0,cut),(cut,end),(0,end)]:
        de,dr=(y-x for x,y in zip(sums[a*20],sums[b*20]))
        windows[c,m,a,b].append(pct(de,dr))

intervals=read('intervals')
check(len(intervals)==12)
for row in intervals:
    for m in methods:
        same(fmean(windows[row['case'],m,int(row['start_s']),int(row['end_s'])]),row[m])
print('Verified all 48 trajectories, 240 two-second segments and 60 interval means.')

adoptions=read('mesh_adoption')
check(tuple(row['case'] for row in adoptions)==cases)
for s in adoptions:
    c=s['case']
    schedules=[]
    error={}
    for m in inputs:
        ts=list(map(float,s[m+'_times_s'].split('/')))
        check(ts==times[c,m,'1']==times[c,m,'2'])
        schedules.append(tuple(ts))
        error[m]=fmean(windows[c,m,0,ends[c[0]]])
        check(f'{error[m]:.8f}'==s[m+'_pct'])
    check(s['repeat_schedules_match']=='yes')
    check((len(set(schedules))==1)==(s['all_schedules_match']=='yes'))
    for m in inputs[1:]:
        reduction=100*(1-error['RHMA']/error[m])
        check(f'{reduction:.2f}'==s['reduction_vs_'+m+'_pct'])
print('Verified six sets of mesh schedules and all twelve relative reductions.')

forces=group('cylinder_force_series')
metrics=group('cylinder_force_metrics')
expected={key for key in runs if key[0].startswith('3.')}|{(c,'Reference','1') for c in cases[-2:]}
check(set(forces)==set(metrics)==expected)
for key, series in forces.items():
    ref=forces[key[0],'Reference','1']
    check(len(series)==120 and len(metrics[key])==1)
    row=metrics[key][0]
    for j,s in enumerate(series):
        same(s['t'],(j+1)/20)
    same(fmean(float(s['CD']) for s in series),row['mean_drag'])
    same(math.sqrt(fmean(float(s['CL'])**2 for s in series)),row['rms_lift'])
    for col,name in [('CD','drag'),('CL','lift')]:
        rmse=math.sqrt(fmean((float(s[col])-float(r[col]))**2 for s,r in zip(series,ref)))
        same(rmse,row['rmse_'+name])
print('Verified 18 cylinder histories and the associated force metrics.')
