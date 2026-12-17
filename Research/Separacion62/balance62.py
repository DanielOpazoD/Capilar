"""Resultados nominales por clip y microagregados. Una mano es el bloque de remuestreo."""
import csv,json
import numpy as np
from collections import Counter
from inferir62 import check,ROOT,HERE,OUT,save,read_bank,guard,fields,weights,digest
from decision62 import estimate
from evaluar61 import score
from evaluar62 import evaluate,performance
from banco62 import TEST

def assemble():
    rows=[];batches=[];p=[];prior=[];decisions={}
    hands=set()
    for name in TEST:
        group,z=read_bank(name)
        assert not hands.intersection(r['seed'] for r in group)
        hands.update(r['seed'] for r in group)
        with np.load(ROOT/f'pred-{name}.npz',allow_pickle=False) as f:w=dict(f)
        prior.append(w.pop('old'))
        p.append(w)
        z['index']+=len(rows)
        rows.extend(dict(r,bank=name) for r in group)
        batches.append(z)
        for k,v in json.loads((ROOT/f'out-{name}.json').read_text()).items():decisions.setdefault(k,[]).extend(v)
    assert len(hands)==272 and len({r['sha'] for r in rows})==3264
    z={k:np.concatenate([u[k] for u in batches]) for k in batches[0]}
    pred={k:np.concatenate([u[k] for u in p],1) for k in p[0]}
    return rows,z,pred,np.concatenate(prior,1),decisions

def details(rows,z,raw,decisions,policy):
    idx={i:j for j,i in enumerate(z['index'])}
    pred=estimate(fields(raw,policy['family']))
    g=guard(z)
    for i,r in enumerate(rows):
        entry=dict(banco=r['bank'],mano=r['seed'],clip=r['key'],sha256=r['sha'],tipo=r['kind'],
                   T90_real=r['T'],retirada_real=r['start'],retirada_detectada=r.get('onset'),
                   giro=r['dynamic'],brillo=r['spec'],guante=r['glove'],fps=r['fps'],crf=r['crf'],
                   motivo60=r['why'],decision62=decisions['reason'][i])
        j=idx.get(i)
        entry.update(contraste=float(g['amplitude'][j]) if j is not None else None,
                     puntuacion=float(pred[policy['rule']][j]) if j is not None else None,
                     dispersion_s=float(pred['sd'][j]) if j is not None else None)
        for title,out in [('60',r['base']),('61',decisions['v61'][i]),('62',decisions['direct'][i]),
                          ('acumulada',decisions['combined'][i])]:
            d=score(r,out)
            entry.update({key+'_'+title:v for key,v in zip(['T90','emision','error','acierto','FP','anticipada'],
                [d['seconds'],out['at'] if out else None,d['error'],int(d['hit']),int(d['fp']),int(d['early'])])})
        yield entry

def main():
    check()
    OUT.mkdir(parents=True,exist_ok=True)
    config=json.loads((HERE/'Politica.json').read_text())
    policy=config['selected']
    rows,z,raw,prior,decisions=assemble()
    report,confirmation=evaluate(rows,z,raw,prior,policy)
    assert decisions==confirmation
    report['forced']=performance(rows,z,raw)
    report['selected']=policy
    report['checks']={name:json.loads((HERE/f'{name}.json').read_text())['ok'] for name in TEST}
    report['banks']={name:digest(HERE/f'{name}.json') for name in TEST}
    report['eligible']=int(guard(z)['ok'].sum())
    report['visible']=len(z['index'])
    report['seal']=(HERE/'candado.sha256').read_text().strip()
    report['directPass']=report['ok'] and all(report['checks'].values())
    report['combinedPass']=all(json.loads((HERE/f'{n}.json').read_text())['combined']['pass'] for n in TEST)
    data=list(details(rows,z,raw,decisions,policy))
    report['extraByKind']=dict(Counter(d['tipo'] for d in data if d['decision62']=='adicional'))
    report['fpByKind']=dict(Counter(d['tipo'] for d in data if d['FP_62']))
    with (OUT/'Decisiones.csv').open('w',encoding='utf-8-sig',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=list(data[0]))
        writer.writeheader();writer.writerows(data)
    save(HERE/'Balance.json',report)
    for k in ['total','lentos','rapidos','6-7','7-8','8-9','9+','reflejo','sinReflejo','conGiro','ambos']:
        d=report['direct'][k]
        print(k,[(a['valid'],a['hit'],a['fp'],round(a['mae'] or 0.,3)) for a in
             (d['base'],report['v61'][k]['candidate'],d['candidate'],d['added'])])
    print(report['checks'],report['direct']['intervalo'],report['extraByKind'],report['fpByKind'])
if __name__=='__main__':main()
