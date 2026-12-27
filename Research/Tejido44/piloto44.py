"""Exploración sobre desarrollo. Jamás se carga aquí una cohorte del examen."""
import json
from collections import Counter
import numpy as np
from banco44 import ROOT,samples
from ventanas44 import read
from comparar44 import prior
from politica43 import config,aligned,visit,decision,timeline
from salvaguarda41 import timeline as old


def develop(name='desarrollo'):
    if name not in ('desarrollo','calibracion'):
        raise ValueError(name)
    for r in samples(name):
        v = json.loads((ROOT/name/'reposo'/(r['key']+'.json')).read_text())
        yield r,read(name,r),prior(name,r),v


def initial(rows,arm,limit=.008):
    n = fail = good = early = 0
    errors = []
    for r,z,seq,tr in rows:
        if not z:
            continue
        for k,f in z['clock'].items():
            if k not in z['guard'] or k not in tr:
                continue
            tick = int(k)
            g,v = z['guard'][k],tr[k]
            if not (f['end']>=4.5 and f['end']-f['t']>=1. and f['t']<=4.5 and f['passage']>.4 and
                    f['normal']>.44 and f['empty']<.18 and f['support']>.75 and f['early']>.22 and
                    min(f['all']-.022,f['contact']-.02)>0. and f['maxgap']<.65):
                continue
            if not (v['field']<limit and v['core']<1.5*limit and g['doubt']<.85):
                continue
            seen = [x for x in seq if 'net' in x and x['m']['tick']<=tick]
            if not seen:
                continue
            x = seen[-1]
            c,s = x['color'],x['net']
            t = f['t']
            t0 = .5*(c['t']+s['tt'])
            if arm and not (f['sd']<.38 and f['cross']>0. and f['normal']>.63 and
                            min(c['done'],s['done'])>.4 and abs(t-t0)<1.4):
                continue
            if arm==2 and not (min(c['done'],s['done'])>.66 and g['upper']<.08 and abs(t-t0)<1.):
                continue
            if not r['T'] or tick<r['start']+r['T']-1.e-7:
                fail += 1
            else:
                errors.append(np.array([t,c['t'],s['tt'],f['cross'],.55*t+.45*t0,t0])-r['T'])
                early += int(tick<=r['start']+r['T']+4.5)
            break
    diff = np.abs(errors)
    return dict(rule=arm,limit=limit,fp=fail,valid=len(diff),early=early,
                mae=diff.mean(0).tolist(),hits=(diff<.5).sum(0).tolist())


def legacy(rows):
    cfg = config()
    for name in ('41C','43'):
        values = []
        for r,z,seq,tr in rows:
            result = list(old(seq,cfg['prior']) if name=='41C' else timeline(seq,cfg))[-1]
            e = result['event']
            if e is None:
                continue
            tick = str(e['at'])
            k = next(x for x in seq if str(x['m']['tick'])==tick)
            if z and tick in z['guard'] and tick in tr:
                g,v = z['guard'][tick],tr[tick]
                t = [v['field'],v['core'],g['d'],g['upper'],g['doubt'],k['rest']/k['light']['exc'],
                     k['signal']['passage'],e['t90']]
            else:
                t = [-1.]*8
            if not r['T'] or e['at']<r['start']+r['T']-1.e-7:
                print('FP',name,r['seed'],r['group'],e['at'],np.round(t,3))
            else:
                values.append(t)
        print(name,'valid',len(values),np.quantile(values,[.5,.8,.95],axis=0).round(3))


if __name__=='__main__':
    rows = list(develop())
    legacy(rows)
    for limit in (.005,.008,.010,.015):
        for i in range(3):
            z = initial(rows,i,limit)
            print(limit,i,z['fp'],z['valid'],z['early'],round(z['mae'][0],3),z['hits'][0])
