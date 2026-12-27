import numpy as np
import torch
from base49 import ROOT
from aprender49 import data
from luz49 import network
from reloj49 import summarize,channels,clock
from distribucion49 import train,nets,posterior

def run():
    params = dict(np.load(ROOT/'luz.npz'))
    d,r = data('ajuste')
    times = np.array([s['T'] or 0 for s in r])
    mask = times>0
    for ex in ('reloj','bruto'):
        if ex=='reloj':
            with np.load(ROOT/'cruzada.npz',allow_pickle=False) as u:
                assert list(u['keys'])==[s['key'] for s in r]
                x = summarize(d['x'],u['y'],d['q'])
        else:
            x = channels(d,None,None,False)[0]
        m = train(x[mask],times[mask])
        np.savez(ROOT/(ex+'-dist.npz'),**m)
        print(ex,flush=True)
        for name in ('desarrollo','piloto'):
            a,v = data(name)
            t = np.array([s['T'] or 0 for s in v])
            spec = np.array([s['spec'] for s in v])
            old = np.array([bool(s['cuts']['10']['47']) for s in v])
            f,_ = channels(a,network(params),params,ex=='reloj')
            est,sd,p = clock(f,a['g'],dict(np.load(ROOT/(ex+'.npz'))))
            y,lo,hi = posterior(f,nets(m),m)
            for scope in ((t>0)&spec,(t>0)&~old&(p>=.98)&(sd<1.4),(t>0)&~old&(p>=.99)&(sd<1.32)):
                print(name,scope.sum(),[(round(abs(e[scope]-t[scope]).mean(),3),int((abs(e[scope]-t[scope])<.5).sum())) for e in (est,.5*(y+est),y)],flush=True)
            np.savez(ROOT/(name+'-'+ex+'-dist.npz'),y=y,lo=lo,hi=hi)

if __name__=='__main__':
    torch.set_num_threads(1)
    run()
