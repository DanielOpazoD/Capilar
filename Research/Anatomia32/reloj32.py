"""Aprender el contraste de una retirada con otro dedo y con otro T90."""
from collections import defaultdict
from functools import lru_cache
import json
from pathlib import Path
import sys

import numpy as np
import torch

from fisica import remaining
from formar31 import loss
from reloj31 import Clock,encoded,read_clock,normalize
from predecir31 import time_point
from senal30 import AXIS


def read(work,split):
    base = work/split
    with (base/'truth.jsonl').open() as f:
        meta = {r['key']:r for r in map(json.loads,f)}
    with np.load(base/'series.npz') as f:
        rows = [meta[k] for k in f['keys']]
        assert all(r['sha256']==d for r,d in zip(rows,f['digest'],strict=True))
        return f['x'],rows


def train(work,epochs=18):
    x,rows = read(work,'curso')
    assert all(360001<=r['seed']<=360720 and r['kind']=='senal' for r in rows)
    obj = torch.load(work.parent/'r31'/'pareado.pt',map_location='cpu',weights_only=True)
    mu,sd = obj['mu'],obj['sd']
    z = normalize(torch.from_numpy(encoded(x)),mu,sd)
    y = torch.tensor([r['T'] for r in rows],dtype=torch.float32)
    truth = torch.tensor(np.stack([remaining(AXIS,r['T'],r['shape']) for r in rows]),dtype=torch.float32)
    groups = defaultdict(list)
    for i,r in enumerate(rows):
        groups[r['seed']].append(i)
    groups = list(groups.values())
    rng = np.random.default_rng(3233)
    torch.manual_seed(3233)
    dev = 'mps' if torch.backends.mps.is_available() else 'cpu'
    net = Clock(len(mu),'pareado')
    net.load_state_dict(obj['state'])
    net.to(dev)
    opt = torch.optim.AdamW(net.parameters(),lr=.00052,weight_decay=.015)
    sched = torch.optim.lr_scheduler.CosineAnnealingLR(opt,epochs,eta_min=.00004)
    print('curso',len(y),len(groups),dev,flush=True)
    for epoch in range(epochs):
        net.train()
        metrics = []
        for ids in np.array_split(rng.permutation(len(groups)),20):
            batch = [groups[j] for j in ids]
            ix = np.concatenate(batch)
            family = torch.tensor(np.repeat(np.arange(len(batch)),list(map(len,batch))))
            pairs = []
            for j in range(len(batch)):
                i = np.flatnonzero(family.numpy()==j)
                pairs.extend((a,b) for a in i for b in i if a<b and rows[ix[a]]['T']==rows[ix[b]]['T'])
            v = z[ix]
            v = v*(1+.036*torch.randn_like(v[:,:1]))+.015*torch.randn_like(v)
            opt.zero_grad(set_to_none=True)
            raw = net(v.to(dev)).cpu()
            cost,err = loss(raw,y[ix],truth[ix],family,torch.zeros(len(ix)),torch.tensor(pairs),'pareado')
            cost.backward()
            torch.nn.utils.clip_grad_norm_(net.parameters(),2.)
            opt.step()
            metrics.append(float(err))
        sched.step()
        print(epoch+1,round(float(np.mean(metrics)),4),flush=True)
    torch.save(dict(kind='pareado',mu=mu,sd=sd,epochs=epochs,state=net.cpu().state_dict()),work/'reloj32.pt')


def secondary(work,x):
    return time_point(read_clock(work/'reloj32.pt',encoded(x)),'esperanza')


def choose(work):
    x,rows = read(work,'desarrollo')
    with (work/'desarrollo'/'salida.jsonl').open() as f:
        old = {p['key']:p['new'] for p in map(json.loads,f)}
    assert all(330001<=r['seed']<=330080 for r in rows)
    keep = [i for i,r in enumerate(rows) if r['T'] is not None and old[r['key']]['t90'] is not None]
    assert all(not old[rows[i]['key']]['reasons'] for i in keep)
    ref = np.array([rows[i]['T'] for i in keep])
    prior = np.array([old[rows[i]['key']]['t90'] for i in keep])
    extra = secondary(work,x[keep])
    result = []
    for w in [0.,.25,.50,.75,1.]:
        error = abs((1-w)*prior+w*extra-ref)
        result.append(dict(weight=w,n=len(keep),hits=int(sum(error<.50)),mae=float(error.mean())))
    pick = min((r for r in result if r['hits']>=result[0]['hits']),key=lambda r:r['mae'])
    out = dict(weight=pick['weight'],development=result)
    (work/'politica32.json').write_text(json.dumps(out,indent=2)+'\n')
    print(out)


@lru_cache(1)
def policy(work):
    return json.loads((work/'politica32.json').read_text())['weight']


def adapt(work,series,prior):
    w = policy(work)
    return (1.-w)*np.asarray(prior)+w*secondary(work,series)


if __name__=='__main__':
    torch.set_num_threads(2)
    folder = Path(sys.argv[1])
    train(folder)
    choose(folder)
