"""Comprobar candidatos, fijar el intervalo y escribir la política antes de puntuar."""
import json
import numpy as np
from datos34 import ROOT,gather,arrays,DEV,metadata,save
from recuperar34 import attach
from elegir34 import gate
from decidir34 import predict


def confirm(rows,renewed,policy):
    need=[r for r in rows if not r['rep'] and 'q' in r]
    q,x,t=arrays(need)
    original=q['timing']
    q['timing']=np.ones(len(t),bool)
    raw=predict(q,x,policy,renewed=renewed)['added']
    q['timing']=original
    safe=predict(q,x,policy,renewed=renewed)['added']
    def stats(mask):
        return dict(added=int(mask.sum()),fp=int((mask&(t==0.)).sum()))
    return dict(before=stats(raw),after=stats(safe))


def calibrate(p):
    dev=[]
    for bank in ('elige','seleccion'):
        dev+=attach(metadata(bank),bank)
    dev=[r for r in dev if not r['rep']]
    ordinary=[r for r in gather('calibracion') if not r['reason']]
    recovered=attach(metadata('calibracion'),'calibracion')
    dev_stats=gate(dev,p,'edgeCut',True)
    plain_stats=gate(ordinary,p,'threshold',False)
    recovered_stats=gate(recovered,p,'edgeCut',True)
    p['contour']=bool(dev_stats['added'] and not dev_stats['fp'] and not recovered_stats['fp'])
    data=dict(dev=dev_stats,standard=plain_stats,edge=recovered_stats,
              guard=confirm(recovered,True,p),screen=confirm(ordinary,False,p))
    # Para el intervalo, una maniobra designada por familia antes de mirar errores.
    errors=[]
    for cohort,new in [(ordinary,False),(recovered,True)]:
        q,x,t=arrays(cohort)
        ans=predict(q,x,p,renewed=new)
        for i,r in enumerate(cohort):
            if r['kind']==f"t{r['group']%6}" and ans['admit'][i]:
                errors.append(abs(ans['value'][i]-t[i])/ans['radius'][i])
    rank=int(np.ceil(.90*(len(errors)+1)))
    if rank>len(errors):
        raise ValueError('Sin soporte para el intervalo')
    p['factor']=float(np.sort(errors)[rank-1])
    p['families']=len(errors)
    print(data,'familias',len(errors),flush=True)
    return data


if __name__=='__main__':
    policy=json.loads((ROOT/'preliminar.json').read_text())
    result=calibrate(policy)
    save(ROOT/'calibracion.json',result)
    save(ROOT/'politica.json',policy)
