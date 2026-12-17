"""Reconstrucción geométrica posterior. La localización simulada nunca entra en los relojes."""
import os,json
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
from sitio51 import audit,geometry
from banco45 import load_track
from banco52 import ROOT,BANK,save
from preparar52 import read,files
from examen52 import EXAMS,sealed,results

def site(job):
    name,rows = job
    folder = BANK[name][0]
    shapes,out = {},{}
    for r in rows:
        if r['variant']=='nulo' or not r['reader']['calls']:
            continue
        packet,d = read(r)
        z = load_track(files(folder,r)[1])
        side = 'b' if 'second' in r['diag'] else 'a'
        t = d[side+'_stamps']
        ids = np.abs(t[:,None]-z['at']).argmin(1)
        assert np.allclose(t,z['at'][ids])
        a = np.deg2rad(packet['m']['pose'][2])
        turn = np.array([[np.cos(a),np.sin(a)],[-np.sin(a),np.cos(a)]])
        info = dict(stamps=t,delta=z['delta'][ids],mat=d[side+'_mat'],r=d['radius'],turn=turn,
                  base=d['base'],shift=d['shift'])
        if r['shift'] not in shapes:
            shapes[r['shift']] = geometry(r,r['shift'])
        out[r['key']] = audit(r,info,shapes[r['shift']])
    return out

def main():
    tag = sealed()
    with ProcessPoolExecutor(int(os.getenv('NCPU','5'))) as pool:
        for name in EXAMS:
            rows = results(name,tag)
            a = {}
            for batch in pool.map(site,[(name,[r for r in rows if r['seed']==s]) for s in BANK[name][1]]):
                a.update(batch)
            save(ROOT/('sitios-'+name+'.json'),a)
            print(name,len(a))

if __name__=='__main__':
    main()
