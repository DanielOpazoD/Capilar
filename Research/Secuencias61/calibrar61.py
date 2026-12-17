"""Decisión de desarrollo. Esta función no abre las manos de los tres exámenes."""
import sys
from resolver61 import *

def inspect(rows,z,options,g,verbose=False,limits=None):
    reports=[]
    for label,one in options.items():
        cross=[i for i in z['index'] if rows[i]['T']]
        eligible=candidates(rows,z,one,g,dict(threshold=0.))
        negative=[(i,j) for i,j in eligible if not rows[i]['T'] or rows[i]['start']+rows[i]['T']>rows[i]['at']+1.e-7]
        local=max([float(one['score'][j]) for i,j in negative]+[0.])
        limit=max(local,(limits or {}).get(label,0.))
        # Margen positivo sobre el peor control, redondeado hacia arriba. No es una garantía de riesgo.
        threshold=float(np.ceil((limit+.015)*100.)/100.)
        pol=dict(family=label,threshold=threshold)
        out=combine(rows,z,one,g,pol)
        a=joint(rows,out)
        slow=[i for i,r in enumerate(rows) if (r['T'] or 0)>=6]
        b=joint([rows[i] for i in slow],[out[i] for i in slow])
        item=dict(policy=pol,negative=limit,local=local,eligible=len(eligible),available=len(cross),controls=len(negative),
                  total=a,lentos=b,viable=passes(a) and passes(b))
        if verbose:
            print(label,'margen',round(limit,3),threshold,'n',len(eligible),'fp',a['newfp'],
                  'rescate',a['added']['valid'],a['added']['hit'],a['added']['mae'],
                  'lentos',b['added']['valid'],b['added']['hit'],item['viable'],flush=True)
        reports.append(item)
    return reports

def select(rows,z,opts,g,pred,verbose=False,limits=None):
    reports=inspect(rows,z,opts,g,verbose,limits)
    # La prioridad es ganar aciertos lentos bajo las restricciones de precisión y seguridad.
    def rank(item):
        a=item['lentos']['added']
        return (int(item['viable']),a['hit'],a['precision'] or 0.,-float(a['mae'] or 999),
                int(item['policy']['family']=='conjunto'))
    best=max(reports,key=rank)
    return dict(selected=best['policy'],viable=best['viable'],families=reports,
                ablacion=groups(rows,z,pred),huella=falsify(z,rows),
                videos=len(rows),hands=len(set(r['seed'] for r in rows)),observed=len(z['index']),
                eligible=int(g['ok'].sum()))

def run(keep=False):
    if (HERE/'candado.sha256').exists():raise ValueError('Política ya congelada')
    t=time.monotonic()
    rows,z=read_bank('ajuste')
    assert len(rows)==960 and set(r['seed'] for r in rows)==set(range(1712001,1712081))
    cache=ROOT/'pred-ajuste.npy'
    if keep:
        pred=np.load(cache)
        assert pred.shape==(18,len(z['index']),100)
        opts=families(pred[:12])
        opts['pares']=summary(pred[12:])
        g=optical(**{k:z[k] for k in ('x','q','rest','support')})
    else:
        pred,opts,g=observe_set(z,weights())
        np.save(cache,pred)
    other,nz=read_bank('seguridad')
    assert len(other)==640 and all(a['T'] is None for a in other)
    assert set(r['seed'] for r in other)==set(range(1716001,1716321))
    nc=ROOT/'pred-seguridad.npy'
    if keep:
        neg=np.load(nc)
        assert neg.shape==(18,len(nz['index']),100)
        checks=families(neg[:12])
        checks['pares']=summary(neg[12:])
        gg=optical(**{k:nz[k] for k in ('x','q','rest','support')})
    else:
        neg,checks,gg=observe_set(nz,weights())
        np.save(nc,neg)
    limits={k:float(v['score'][choose(v,gg,dict(threshold=0.))].max(initial=0.)) for k,v in checks.items()}
    result=select(rows,z,opts,g,pred,True,limits)
    result['external']=dict(maximum=limits,n=len(other),hands=320,observed=len(nz['index']),eligible=int(gg['ok'].sum()))
    policy=result['selected']
    result['controles']=challenge(rows,z,policy,opts,g)
    print('Selección',policy,result['controles'],'en',round(time.monotonic()-t,2),flush=True)
    save(ROOT/'desarrollo.json',result)

if __name__=='__main__':
    torch.set_num_threads(2)
    run('--cache' in sys.argv)
