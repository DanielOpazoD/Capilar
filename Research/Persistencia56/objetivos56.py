"""Supervisión auxiliar sobre datos históricos. Nunca se llama al inferir."""
from collections import defaultdict
import numpy as np
import json,sys
from banco56 import ROOT,verify,BANK
from datos55 import videos,ROOT as OLD
from muestras54 import goals

SETS = ('curso','anteriores','base','frentes','desarrollo')

def targets(k):
    with np.load(OLD/(k+'.npz')) as a:
        rows = json.loads(str(a['labels']))
        aux = a['aux']
    assert all(not {q[0] for q in rows}.intersection(ids) for _,ids in BANK.values())
    clips = {r['key']:r for _,r,_ in videos(k)}
    y,signals = [],[]
    pairs = defaultdict(list)
    for j,(seed,key,at,ix,dur,ok,restart,light,fam,offset,n) in enumerate(rows):
        r = clips[key]
        t = aux[j,:,0]+offset
        debt,known = goals(r,t)
        if fam=='nulo':
            debt,known = np.zeros_like(t),1.
        pulse = np.zeros_like(t)
        timed = 'light_seconds' in r and 'peak' in r
        if timed and light:
            pulse = np.exp(-.5*((t-r['peak'])/r['light_seconds'])**2)
            if r.get('profile')=='variable':
                pulse += .43*np.exp(-.5*((t-5.4)/1.17)**2)
        signals.append(np.stack([debt,pulse.clip(0.,1.)],1))
        y.append([dur,ok,restart,light,known,timed,1/n,float(fam=='nulo')])
        if dur and ok and aux[j,-1,0]>=9.65:
            pairs[seed,round(dur,6),fam if fam not in ('base','ambos','camara','brillo') else 'base',r.get('auto')].append(j)
    link = np.full(len(y),-1)
    for group in pairs.values():
        anchors = [j for j in group if not y[j][3]]
        if len(anchors)==1:
            for j in group:
                if y[j][3]:
                    link[j] = anchors[0]
    y = np.array(y,'f')
    np.savez(ROOT/f'etiquetas-{k}.npz',y=y,signals=np.array(signals,'f'),link=link,
             hand=np.array([q[0] for q in rows]))
    print(k,len(y),y[:,4:6].sum(0),int((link>=0).sum()),flush=True)

if __name__=='__main__':
    verify()
    for k in sys.argv[1:] or SETS:
        targets(k)
