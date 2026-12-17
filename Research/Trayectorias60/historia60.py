"""Datos de desarrollo. Los casos 55 a 58 usan salidas históricas fuera de pliegue."""
from concurrent.futures import ProcessPoolExecutor
import json,os,time
import numpy as np
from banco60 import ROOT,files,pool_init,save
from banco59 import ROOT as LAST
from historico59 import read
from causas59 import blocks
from candidato59 import decide as earlier,candidate,EPS
from lectura59 import SELECTED
from ajustar58 import vector

def old():
    with np.load(LAST/'pliegues.npz') as z:
        lookup = {k:(a,l,float(y[-1])) for k,a,l,y in zip(z['keys'],z['cal'],z['limits'],z['y'],strict=True)}
    for k in ['55','56','57','58']:
        output = []
        points = json.loads((LAST/f'campo-{k}.json').read_text())
        with np.load(LAST/f'trazas-{k}.npz') as z:
            for r,w,key in zip(read(k),points,z['keys'],strict=True):
                assert r['key']==key
                if key in lookup:
                    a,l,t = lookup[key]
                    w.update(cal=a.tolist(),limits=l.tolist(),t=t)
                    r['w'] = w
                    output.append(r)
        yield k,output
    for seq in blocks():
        yield '59',[r for r in seq if r.get('w',{} ) and 'cal' in r['w']]

def eligible(m,d,w):
    return bool(candidate(m,d) and (not m['calls'] or abs(m['calls'][0]['at']-w['at'])<EPS)
                and 9.8-EPS<=w['at']-w['onset']<=10.+EPS)

def proxies(m,e,v,l,x,w):
    clocks = [e['t90'] if e else w['t'],w['t'],w['post'][0],x['campo']['time'],x['media']['time'],
              l['clean']['time'],l['raw']['time'],v['memoria']['time'],v['testigo']['time']]
    _,f,_,check = vector(m,e,v,l,x)
    return (clocks,np.r_[f,x['local'],x['cal'][:10],w['cal'][:9],w['post']],
           np.r_[w['pre'],w['cal'][9:],x['pre'],x['cal'][10:],check,w['limits']])

def location(r):
    s = r['seed']
    k = s//10000-101
    folder = str(k)+('b' if (k==58 and s>=1598001) or (k==59 and s>=1609001) else '')
    return files(ROOT.parent/('r'+folder)/r['bank'],r)[:2]

def build():
    pool_init()
    rows = []
    for k,seq in old():
        first = len(rows)
        for r in seq:
            m,v,l,x,w = (r[u] for u in ('reader','obs56','obs57','x','w'))
            e,d = earlier(m,v,l,x,w,SELECTED)
            if k=='59':
                assert e==r['predictions'][SELECTED]['value']
            if not e and not eligible(m,d,w):
                continue
            path,p = location(r)
            assert path.is_file() and p.is_file(),path
            times,f,g = proxies(m,e,v,l,x,w)
            valid = bool(r['T'] and w['at']+EPS>=r['start']+r['T'])
            y = [r['seed'],float(r['T'] or 0),valid,bool(e),r['spec'],w['at'],w['onset']]
            rows.append((r['key'],r['bank'],r['variant'],y,times,f,g,w['origin']))
        print(k,len(seq),len(rows)-first,flush=True)
    arrays = dict(zip('key bank variant y times f g origin'.split(),map(np.stack,zip(*rows))))
    assert len(set(arrays['key']))==len(rows) and arrays['y'][:,0].max()<1610001
    np.savez(ROOT/'anterior.npz',**arrays)
    print(arrays['y'].shape,arrays['f'].shape,arrays['g'].shape,flush=True)

if __name__=='__main__':
    build()
