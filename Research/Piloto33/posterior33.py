"""Caracterización descriptiva tras confirmar B. No participa en selección ni calibración."""
import csv
import json
from collections import Counter
from pathlib import Path
import torch
import numpy as np
from contraste33 import NEW,NAME,checksum
from datos33 import ROOT,EXAM,REPLAY,save,report
from red33 import ensemble
from series33 import signals
from evaluar33 import GROUPS,paired


def read_csv(bank):
    with (ROOT/(bank+'.csv')).open(encoding='utf-8-sig') as f:
        rows=list(csv.DictReader(f))
    for r in rows:
        for k in ['T','previo','total','radius','mezcla']:
            if not r[k]:
                del r[k]
            else:
                r[k]=float(r[k])
    return [r for r in rows if r['rep']=='False']


def describe(bank):
    choice=json.loads((ROOT/'politicaB.json').read_text())
    assert checksum()==choice['weights']
    rows=read_csv(bank)
    by={r['key']:r for r in rows if 'total' in r}
    for name in sorted(set(r['bank'] for r in by.values())):
        data=signals(name)
        keys=data['keys'][data['reasons']=='']
        keep=np.array([k in by for k in keys])
        if not keep.any():
            continue
        y=ensemble(ROOT,NAME,data['raw'][keep],NEW)[:,0]
        for k,b in zip(keys[keep],y,strict=True):
            r=by[k]
            a=r['total']
            r['B']=a+choice['selected']*np.clip((a-6.40)/1.60,0.,1.)*(b-a)
    assert all(('total' in r)==('B' in r) for r in rows)
    def stats(subset):
        return {k:report(subset,k) for k in ('previo','total','B')}
    out=dict(overall=stats(rows),details={k:stats([r for r in rows if r['T'] and lo<=r['T']<hi])
                                         for k,(lo,hi) in GROUPS.items()})
    out['difference']=paired([dict(r,previo=r['total'],mezcla=r['B'],total=r['B']) if 'B' in r else r
                              for r in rows])['mezcla']
    if bank=='nuevo':
        lookup=json.loads((ROOT/'examen-audit.json').read_text())['points']
        out['support']={}
        for name,good in [('both',True),('partial',False)]:
            q=[r for r in by.values() if r['T'] and (lookup[r['key']]['support']>=.95)==good]
            out['support'][name]=stats(q)
    return out


if __name__=='__main__':
    torch.set_num_threads(3)
    data={bank:describe(bank) for bank in ('nuevo','hist')}
    save(ROOT/'posterior.json',data)
    print([v['overall']['B'] for v in data.values()])
