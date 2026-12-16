"""Ensayo óptico antes del reloj. Ajustar la escala en formación y conservarla."""
import json
import sys
import numpy as np
from campos35 import ROOT,AXIS,read
from optica35 import encode
from laboratorio35 import rows,pairs,save
from simular35 import deficit


def curves(bank):
    keys,_,x=read(bank)
    seq=[encode(g,'tejido',diagnostics=True)[1] for g in np.array_split(x,(len(x)+31)//32)]
    data={k:np.concatenate([s[k] for s in seq]) for k in seq[0]}
    return {key:{k:v[i] for k,v in data.items()} for i,key in enumerate(keys)}


def test(bank,scales=None):
    data=curves(bank)
    allrows=rows(bank)
    def get(kind):
        return [(data[a['key']],data[b['key']]) for a,b in pairs(allrows,kind)
                if a['key'] in data and b['key'] in data]
    def amplitude(name):
        assert bank=='forma'
        a=[u[name][(u['seen']>0)&(AXIS>=.55)&(AXIS<=1.45)].mean() for u,v in get('reflejo')]
        return float(np.nanmedian(a))
    if scales is None:
        scales={k:amplitude(k) for k in ('color','tissue')}
    result={'scales':scales}
    for kind in ('reflejo','ruido','adyacentes'):
        vals={}
        for channel,scale in scales.items():
            scores=[]; late=[]
            for u,v in get(kind):
                seen=(u['seen']*v['seen']>0)&(AXIS>.65)&(AXIS<14.)
                d=(v[channel]-u[channel])/scale
                scores.append(np.mean(abs(d[seen])))
                late.append(np.mean(d[seen&(AXIS>=6.)&(AXIS<=11.8)]))
            vals[channel]=dict(n=len(scores),median=float(np.median(scores)),mean=float(np.mean(scores)),
                               lateOrder=int(sum(t>0 for t in late)),lateDelta=float(np.mean(late)))
        result[kind]=vals
    return result


if __name__=='__main__':
    for name in sys.argv[1:]:
        s=None if name=='forma' else json.loads((ROOT/'optica-forma.json').read_text())['scales']
        d=test(name,s)
        save(ROOT/('optica-'+name+'.json'),d)
        print(name,d['reflejo'],flush=True)
