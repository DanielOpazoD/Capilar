"""Evaluar pesos ya elegidos en las mismas visitas del banco nuevo de MP4."""
from hashlib import sha256
import json
from pathlib import Path
import numpy as np
from acelerador import BANK, HERE, fixed_model, STEPS
from comparar import BASE


def verified(path):
    result = json.loads((path/'entrenamiento.json').read_text())
    if result['script'] != sha256((HERE/'acelerador.py').read_bytes()).hexdigest():
        raise ValueError('Programa diferente.')
    if result['weights'] != sha256((path/'red.npz').read_bytes()).hexdigest():
        raise ValueError('Pesos diferentes.')
    if (result['bank'],result['epochs'],result['models']) != (BANK,STEPS,960):
        raise ValueError('Trabajo incompleto.')
    folds = result['folds']
    if [r['test'] for r in folds] != [4,0,1,2,3]:
        raise ValueError('Faltan pliegues.')
    for r in folds:
        if sorted(r['train']+[r['selection'],r['test']])!=[0,1,2,3,4]:
            raise ValueError('Fuga entre grupos.')
        if r['selection']!=(r['test']-1)%5 or r['prior']['n'] != r['trained']['n']:
            raise ValueError('Cambió el conjunto de evaluación.')
        if r['trained']['fp'] != r['prior']['fp']:
            raise ValueError('Cambió el conjunto de emisiones.')
        if [c['width'] for c in r['timings']] != [96,192,384]:
            raise ValueError('Anchos incorrectos.')
        if any(t['epochs_s'][-1][0]!=STEPS for t in r['timings']):
            raise ValueError('Épocas incompletas.')
    if sum(r['trained']['n'] for r in folds)!=3636:
        raise ValueError('Cohorte equivocada.')
    return result


def replace(previous, base, change, limit):
    if not (np.isfinite(change) and np.isfinite(limit) and np.isfinite(base)):
        raise ValueError('Medición inválida.')
    if previous is None or not 0. < base+change <= min(10.,limit):
        return previous
    return float(base+change)


def summary(rows):
    valid = [r for r in rows if r['valid']]
    def metric(key):
        error = np.array([abs(r[key]-r['goal']) for r in valid])
        return dict(hits=int((error<.5).sum()),mae=float(error.mean()) if len(error) else None)
    return dict(n=len(rows),events=sum(bool(r['goal']) for r in rows),valid=len(valid),
                changed=sum(r['changed'] for r in rows),fp=sum(r['false'] for r in rows),
                early=sum(r['early'] for r in rows),original=metric('before'),candidate=metric('after'))


def bootstrap(rows):
    # Cada extracción conserva las 20 condiciones de la mano.
    hands = {}
    for r in rows:
        a = hands.setdefault(r['seed'],np.zeros(3))
        if r['valid']:
            x, y = (abs(r[k]-r['goal']) for k in ('before','after'))
            a += np.array([1,int(y<.50)-int(x<.50),y-x])
    data = np.array(list(hands.values()))
    idx = np.random.default_rng(606718).integers(0,len(data),size=(10000,len(data)))
    sample = data[idx].sum(1)
    sample = sample[sample[:,0]>0]
    if not len(sample):
        return None
    pct = lambda x: np.quantile(x,[.025,.975]).tolist()
    return dict(hands=len(data),hands_with_times=int((data[:,0]>0).sum()),
                hit_pp=pct(100*sample[:,1]/sample[:,0]),mae_s=pct(sample[:,2]/sample[:,0]))


def assess(path, source):
    result = verified(path)
    with np.load(path/'red.npz',allow_pickle=False) as f:
        bundle = dict(f)
    with np.load(source/'lecturas.npz',allow_pickle=False) as f:
        data = dict(f)
    # Calcular primero. No se entrega ningún tiempo objetivo a la red.
    delta = fixed_model(data['a'],data['f'],bundle)
    lookup = {int(ix):i for i,ix in enumerate(data['index'])}
    record = json.loads((source/'registro.json').read_text())
    entries = record['rows']
    if len(entries)!=1600 or len({x['sha'] for x in entries}) != 1600:
        raise ValueError('Faltan videos o hay duplicados.')
    expected = {(s,k,t) for s in range(1697001,1697081) for k in ('simple','doble','nulo','parcial')
                for t in (range(1,10) if k in ('simple','doble') else [None])}
    if {(r['seed'],r['kind'],r['goal']) for r in entries}!=expected:
        raise ValueError('Diseño incompleto.')
    if len(lookup)!=len(delta) or not set(lookup)<=set(range(1600)):
        raise ValueError('Índice duplicado o inválido.')
    rows = []
    for i,r in enumerate(entries):
        u = r['arms']['60']
        before = after = u['time']
        if i in lookup and float(bundle['fraction'])>0.:
            j = lookup[i]
            if before is None:
                raise ValueError('Intento de modificar un rechazo.')
            after = replace(before,data['base'][j],delta[j],data['limit'][j])
        if u['valid'] and u['hit']!=(abs(before-r['goal'])<.50):
            raise ValueError('Discrepancia con Capilar 60.')
        if (before is None)!=(after is None):
            raise ValueError('Cambio de emisión.')
        rows.append(dict(seed=r['seed'],kind=r['kind'],goal=r['goal'],glove=r['glove'],
                         spec=r['spec'],valid=u['valid'],false=u['false'],early=u['early'],
                         before=before,after=after,changed=before!=after))
    table = dict(global_stats=summary(rows),ci95=bootstrap(rows),matched_visits=len(lookup),
                 by_time={str(t):summary([r for r in rows if r['goal']==t]) for t in range(1,10)},
                 by_form={k:summary([r for r in rows if r['kind']==k]) for k in ('simple','doble','nulo','parcial')},
                 by_glove={str(g):summary([r for r in rows if r['glove']==g]) for g in (True,False)},
                 inputs_sha256=sha256((source/'lecturas.npz').read_bytes()).hexdigest(),
                 manifest_sha256=sha256((source/'registro.json').read_bytes()).hexdigest(),
                 seal=record['seal'],weights=result['weights'])
    (path/'auditoria.json').write_text(json.dumps(rows,allow_nan=False))
    (path/'independiente.json').write_text(json.dumps(table,allow_nan=False,indent=2)+'\n')
    return table


if __name__ == '__main__':
    report = assess(BASE/'cuda',BASE/'independiente')
    print(report['global_stats'],report['ci95'])
