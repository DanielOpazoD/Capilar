"""Confirmar el reloj corto de 44 con evidencia espacial y temporal independiente."""
import json
import numpy as np
from politica44 import match,fast_time
from politica45 import config
from pronostico47 import signed

def brief(seq,inp):
    w = inp['w']
    if not w:
        return []
    m = w['m']
    out = []
    for k,f in w['clock'].items():
        at = int(k)
        if not (4.0<=at-m['onset']<=11. and at>=m['at']):
            continue
        x = next((u for u in reversed(seq) if u['m']['tick']<=at and u.get('net') and u.get('color')),None)
        if not match(m,x,at):
            continue
        u = x['m']
        d = np.linalg.norm(np.subtract(m['contact'],u['contact']))/min(m['radius'],u['radius_px'])
        if d>.35 or abs(u['onset']-m['onset'])>.18:
            continue
        c,n = x['color'],x['net']
        t = fast_time(f,x,config()['previous']['weight'])
        out.append(dict(at=at,t=float(t),other=[c['t'],n['tt']],done=min(c['done'],n['done']),
                     f=f,guard=w['guard'].get(k),rest=inp['rest'].get(k)))
    return sorted(out,key=lambda v:v['at'])

def fast(items,s,p,blind=False):
    if not s or not s['has']:
        return
    for v in items:
        k,t,f = v['at'],v['t'],v['f']
        i = 2*k-1
        if not s['issued'][i] or not all(s['issued'][i-2:i+1]):
            continue
        z = p['mean'][i-2:i+1].mean(0)
        a = signed(s,p,i)
        r,g = v['rest'],v['guard']
        if not (a and r and g and (blind or (a['err']<1.6 and a['maximum']<5.))):
            continue
        if not (f['end']-t>1.0 and .7<t<=4.5 and min(f['cross'],t)>f['first']+.2
            and f['normal']>.52 and f['passage']>.36 and f['empty']<.12 and f['sd']<.50
            and f['early']>.25 and f['support']>.70 and f['maxgap']<.65
            and f['contact']>.026 and f['all']>.026 and v['done']>.55
            and max(abs(q-t) for q in v['other'])<1.4):
            continue
        if not (-.025<r['field']<.012 and r['core']<.020 and g['upper']<.12 and
                z[2]>.54 and z[3]<.05 and z[8]>.90 and z[9]<.065):
            continue
        m = s['m']
        sd = max(.35,f['sd'],f['scale'],.5*abs(v['other'][0]-v['other'][1]))
        return dict(at=k,t90=t,onset=m['onset'],instant=m['onset']+t,contact=m['contact'],
             radius=m['radius'],branch='rápido verificado',clock47='corto',spread=sd,interval=sd*3.2)

if __name__=='__main__':
    from datos47 import development
    from banco47 import ROOT,save
    from evaluar_dev47 import source
    out = {}
    for folder,r,_ in development():
        k = r['key']
        seq,inp = [json.loads((folder/q/(k+'.json')).read_text()) for q in ('lectores','entradas')]
        out[k] = brief(seq,inp)
    save(ROOT/'cortos.json',out)
    for h,s,p,ph in source():
        r=h['r']
        e=fast(out[r['key']],s,p)
        if e:
            print(bool(h['base']),r['group'],r['T'],e['t90'],e['at']-r['start'])
