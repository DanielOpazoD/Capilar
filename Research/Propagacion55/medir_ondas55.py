"""Evaluación pareada. La orientación de referencia solo interviene tras fijar la estimación."""
from collections import defaultdict
import json,numpy as np,csv
from frentes55 import ROOT,BANK,audit
from resumen55 import DATA,dump

def interval(rows,field):
    if not rows:
        return {}
    data = defaultdict(lambda:np.zeros(2))
    for r in rows:
        data[r['hand']] += [r[field],1.]
    n = len(data)
    counts = np.array(list(data.values()))
    rng = np.random.default_rng(55249)
    sums = rng.multinomial(n,np.full(n,1./n),size=5000)@counts
    return dict(hands=n,n=len(rows),score=float(counts[:,0].sum()),mean=float(counts[:,0].sum()/len(rows)),
             ci=np.percentile(sums[:,0]/sums[:,1],[2.5,97.5]).tolist())

def group(rows):
    names = ['vecinos','plano','diferencia','dir_vecinos','dir_plano','amplitud','luz']
    return {f:interval(rows,f) for f in names}

def main():
    audit('ondas')
    values = json.loads((ROOT/'mapas-ondas.json').read_text())
    folder,ids = BANK['ondas']
    pairs = []
    for seed in ids:
        a = json.loads((folder/f'{seed}.json').read_text())
        for i,j in [(0,1),(2,3),(4,3),(5,3)]:
            u,v = a[i],a[j]
            assert u['spec']==v['spec'] and v['variant']=='onda'
            if i in (0,2):
                assert abs(u['T']-v['T'])<1.e-7
            p,q = values[u['key']],values[v['key']]
            row = dict(hand=seed,base=u['key'],other=v['key'],condition=u['variant'],
                 spec=u['spec'],delay=u['delay54'],paired=bool(p and q))
            if p and q:
                axis = np.array([np.cos(v['direction']),np.sin(v['direction'])])
                for name in ['vecinos','plano']:
                    row[name] = int(np.linalg.norm(q[name])>np.linalg.norm(p[name]))
                    row['dir_'+name] = int(axis@q[name]>0.)
                row['diferencia'] = row['plano']-row['vecinos']
                row['amplitud'] = int(q['amplitud']>p['amplitud'])
                row['luz'] = int(q['luz']>p['luz'])
            pairs.append(row)
    valid = [r for r in pairs if r['paired']]
    waves = [r for r in valid if r['condition']=='uniforme']
    report = dict(total=len(values),maps=sum(bool(v) for v in values.values()),posibles=2*len(ids),
        contraste=group(waves),con_brillo=group([r for r in waves if r['spec']]),
        sin_brillo=group([r for r in waves if not r['spec']]),
        nulo=group([r for r in valid if r['condition']=='nulo']),
        parcial=group([r for r in valid if r['condition']=='parcial']),
        demora={str(t):group([r for r in waves if r['delay']==t]) for t in (.3,.75,1.5)})
    dump('Gradientes.json',report)
    with (DATA/'Pares.csv').open('w',encoding='utf-8-sig',newline='') as f:
        w = csv.DictWriter(f,fieldnames=list(waves[0]))
        w.writeheader()
        w.writerows(pairs)
    for k in ('contraste','con_brillo','sin_brillo','nulo','parcial'):
        print(k,[(a,b['score'],b['n']) for a,b in report[k].items()])

if __name__=='__main__':
    main()
