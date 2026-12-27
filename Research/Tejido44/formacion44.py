"""Supervisión por muestra y por video. La verdad del render solo se lee aquí y en la auditoría."""
import numpy as np
from banco44 import ROOT,samples,curve,save
from estable44 import load
from optica44 import packet,N


def generate():
    target = ROOT/'formacion.npz'
    if target.exists():
        raise FileExistsError(target)
    trajectory = []
    checks = []
    for r in samples('escuela'):
        p = packet(load('escuela',r))
        if p is None:
            continue
        dt = p['m']['onset']-r['start']
        if abs(dt)>.20:
            continue
        times = p['at']-r['start']
        target_d = curve(times,r)
        t = r['T'] or 0.
        group = {'normal':0,'parcial':1,'control':2}[r['group']]
        trajectory.append((p['f'],p['mask'],times,target_d,t,group,r['seed']))
        if 'veto' in p:
            v = p['absolute']-r['start']
            q = p['visible']&(v>=.50)
            checks.append(np.column_stack((p['veto'][q],curve(v[q],r),np.full(q.sum(),r['seed']))))
    f,m,at,d,t,g,h = map(np.array,zip(*trajectory))
    a = np.concatenate(checks)
    print('post',f.shape,'reposo',a.shape,flush=True)
    save(ROOT/'formacion.json',dict(clips=len(f),hands=len(set(h)),normal=int((g==0).sum()),
            partial=int((g==1).sum()),control=int((g==2).sum()),points=int(m.sum()),
            veto=len(a),veto_hands=len(set(a[:,-1]))))
    np.savez(target,f=f,m=m,at=at,d=d,t=t,g=g,h=h,v=a[:,:-2],u=a[:,-2],seed=a[:,-1])


if __name__=='__main__':
    generate()
