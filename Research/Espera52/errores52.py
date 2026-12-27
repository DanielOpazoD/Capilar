"""Análisis descriptivo de desacuerdos sin cambiar el algoritmo, en las mismas tomas."""
import csv,json,itertools
from collections import Counter
import numpy as np
from banco52 import HERE,OUT
from resumen52 import read,dump,compare_pair,latest,overview,EXAMS
from candidato52 import estimate

def errors(rows):
    data = []
    for r in rows:
        a,b = compare_pair(r)
        p = latest(r)
        if not b['ok'] or p is None or 'base' not in r['diag']:
            continue
        data.append([r['diag']['base'],p['continuous'],p['resume'],p['age'],p['net'],p['local'],b['value']['t90'],r['T']])
    if not data:
        return None
    x = np.array(data)
    diff = x[:,:-1]-x[:,[-1]]
    hits = np.abs(diff)<.50
    return dict(n=len(x),mae=abs(diff).mean(0).tolist(),signed=diff.mean(0).tolist(),hits=hits.sum(0).tolist(),
        all_miss=int((~hits[:,:6].any(1)).sum()),joint_miss=int((~hits.any(1)).sum()),
        recoverable=int((hits[:,:6].any(1)&~hits[:,6]).sum()),
        combined_only=int((~hits[:,:6].any(1)&hits[:,6]).sum()),
        all_early=int((diff[:,:6]<=-.5).all(1).sum()),all_late=int((diff[:,:6]>=.5).all(1).sum()),
        corr=np.corrcoef(diff.T).round(5).tolist() if len(x)>6 else None)

def waits(rows):
    part = [r for r in rows if r['diag']['wait']]
    out = {}
    for kind in sorted({r['diag']['wait'] for r in part}):
        a = [r for r in part if r['diag']['wait']==kind]
        out[kind] = overview(a,['relojes','52'])
    return out

def audit(rows):
    groups = {'todas':rows,'continuas':[r for r in rows if r['group']=='normal'],
              'reanudadas':[r for r in rows if r['group']=='retoma'],
              'aplazadas':[r for r in rows if r['diag']['wait']],
              'reloj_pausa':[r for r in rows if r['diag'].get('mix')=='pausa + red'],
              'nuevas':[r for r in rows if r['diag']['route']=='adicional']}
    summary = {k:errors(v) for k,v in groups.items()}
    long = [r for r in rows if (r['T'] or 0.)>=8.]
    missed = [r for r in long if not compare_pair(r)[1]['value']]
    severe = [dict(id=r['key'],variant=r['variant'],real=r['T'],result=compare_pair(r)[1]['value']['t90'],
                   prior=compare_pair(r)[0]['error'],route=r['diag']['route'])
              for r in rows if (compare_pair(r)[1]['error'] or 0.)>=3.]
    issues = []
    for r in rows:
        p = latest(r)
        a,b = compare_pair(r)
        if not (a['fp'] or b['fp']):
            continue
        issues.append(dict(id=r['key'],hand=r['seed'],type=r['variant'],real=r['T'],resume=r['resume'],
            time51=a['value']['at']-r['start'] if a['value'] else None,time52=b['value']['at']-r['start'] if b['value'] else None,
            early51=a['early'],early52=b['early'],false51=a['fp'],false52=b['fp'],reason=r['diag']['why'],
            site=r['reader']['reason'],mode=r['diag']['mode'],wait=r['diag']['wait'],
            checks=[p['veto'],p['p']] if p else None))
    return dict(clocks=summary,waits=waits(rows),large=severe,fp_cases=issues,
        slow=dict(n=len(long),maps=sum(bool(r['reader']['calls']) for r in long),silent=len(missed),
            reasons=dict(Counter(r['diag']['why'] for r in missed)),summary=overview(long,['51','52'])))

def main():
    labels = ['base','continuo','reanudación','red temporal','red espacial','cruce local','combinación 52']
    data = dict(labels=labels,banks={k:audit(read(k)) for k in EXAMS})
    dump(HERE/'datos'/'errores.json',data)
    with (OUT/'Relojes.csv').open('w',encoding='utf-8-sig',newline='') as f:
        w = csv.writer(f)
        w.writerow(['banco','selección','reloj','casos','aciertos','error_absoluto_medio','sesgo'])
        for name,bank in data['banks'].items():
            for group,info in bank['clocks'].items():
                if info:
                    for i,method in enumerate(labels):
                        w.writerow([name,group,method,info['n'],info['hits'][i],info['mae'][i],info['signed'][i]])

if __name__=='__main__':
    main()
