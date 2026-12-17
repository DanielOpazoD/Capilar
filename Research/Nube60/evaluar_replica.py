"""Contraste externo al ajuste, con una mitad en rejilla y otra entre fotogramas elegibles."""
from hashlib import sha256
import json
from pathlib import Path
import numpy as np
from comparar import BASE
from contraste_gpu import bootstrap, summary, replace
from traslado import predict


def validate_rule(folder, source):
    d=json.loads((folder/'ajuste.json').read_text())
    for k,p in [('input',source/'ajuste.npz'),('script',Path(__file__).with_name('traslado.py')),
                ('weights',folder/'regla.npz')]:
        if sha256(p.read_bytes()).hexdigest()!=d[k]:
            raise ValueError('Cambió el ajuste o los datos de desarrollo.')
    if d['rows']!=348 or d['candidates']!=5880:
        raise ValueError('Selección incompleta.')
    return d


def evaluate(folder, source, data):
    report=validate_rule(folder,source)
    cpu=validate_rule(source,source)
    fields=lambda r:[(x['name'],x['index'],x['weight']) for x in r['selected']]
    if fields(report)!=fields(cpu):
        raise ValueError('Las dos implementaciones no seleccionaron la misma solución.')
    with np.load(data/'lecturas.npz',allow_pickle=False) as z:
        h=dict(z)
    records=json.loads((data/'registro.json').read_text())
    raw=records['rows']
    expected={(i,k,t) for i in range(1698001,1698097) for k in ('simple','doble','nulo','parcial')
              for t in (range(1,10) if k in ('simple','doble') else [None])}
    if len(raw)!=1920 or len({x['sha'] for x in raw})!=1920 or {(x['seed'],x['kind'],x['nominal']) for x in raw}!=expected:
        raise ValueError('Banco incompleto.')
    if any(x['flexible']!=(x['seed']>=1698049) or
           (x['nominal'] is not None and (x['goal']!=x['nominal'])!=x['flexible']) for x in raw):
        raise ValueError('Cambio de rejilla no comprobado.')
    ix={int(j):k for k,j in enumerate(h['index'])}
    if len(ix)!=len(h['index']) or not set(ix)<=set(range(1920)):
        raise ValueError('Visitas duplicadas.')
    # No hay metas, identificadores de caso ni clase de simulación en predict.
    t=np.asarray([raw[j]['arms']['60']['time'] for j in h['index']],float)
    def calculate(model):
        with np.load(model/'regla.npz',allow_pickle=False) as z:
            return predict(h['a'],h['f'],t,z)
    proposal=calculate(folder)
    difference=float(np.max(np.abs(proposal-calculate(source))))
    if difference>1.e-5:
        raise ValueError('Los tiempos calculados con CPU y CUDA no concuerdan.')
    rows=[]
    for i,r in enumerate(raw):
        u=r['arms']['60']
        before=after=u['time']
        if i in ix:
            k=ix[i]
            if before is None:
                raise ValueError('No se puede dar una cifra a un rechazo.')
            after=replace(before,proposal[k],0.,h['limit'][k])
        if u['valid'] and u['hit']!=(abs(before-r['goal'])<.50):
            raise ValueError('Etiqueta incorrecta.')
        if (before is None)!=(after is None):
            raise ValueError('Cambio de cobertura.')
        rows.append(dict(seed=r['seed'],goal=r['goal'],nominal=r['nominal'],flexible=r['flexible'],
                         kind=r['kind'],valid=u['valid'],false=u['false'],early=u['early'],glove=r['glove'],
                         spec=r['spec'],before=before,after=after,changed=before!=after))
    result = dict(global_stats=summary(rows),ci95=bootstrap(rows),matched=len(ix),max_diff_s=difference,
                  by_form={k:summary([r for r in rows if r['kind']==k]) for k in ('simple','doble','nulo','parcial')},
                  by_time={str(k):summary([r for r in rows if r['nominal']==k]) for k in range(1,10)},
                  by_grid={k:summary([r for r in rows if r['flexible']==b]) for b,k in [(False,'fija'),(True,'variable')]},
                  by_glove={str(g):summary([r for r in rows if r['glove']==g]) for g in (True,False)},
                  weights=report['weights'],seal=records['seal'],
                  manifest=sha256((data/'registro.json').read_bytes()).hexdigest(),
                  matrix=sha256((data/'lecturas.npz').read_bytes()).hexdigest())
    (folder/'replica.json').write_text(json.dumps(result,indent=2,allow_nan=False)+'\n')
    (folder/'auditoria.json').write_text(json.dumps(rows,allow_nan=False))
    return result


if __name__=='__main__':
    d=evaluate(BASE/'lote-cuda',BASE/'transferencia',BASE/'replica')
    print(d['global_stats'],d['ci95'])
