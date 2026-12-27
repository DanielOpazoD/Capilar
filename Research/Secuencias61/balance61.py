"""Informe final, regenerable sin reajustar. Incluye tomas sin anclaje y fallos pareados."""
from pathlib import Path
import csv,shutil
from resolver61 import *
from evaluar61 import score
from collections import Counter

OUT=HERE.parents[2]/'outputs/Capilar-61'
BANKS=('examen','estres','replica')

def aggregate():
    policy=json.loads((HERE/'Politica.json').read_text())
    assert (HERE/'candado.sha256').read_text().strip()==seal()
    config=policy['selected']
    allrows=[];allout=[];sets={};audit=[];people=set();sha=set()
    for name in BANKS:
        rows,z=read_bank(name)
        h=set(r['seed'] for r in rows)
        assert not h&people and len(h)*12==len(rows)
        people.update(h)
        sha.update(r['sha'] for r in rows)
        pred=np.load(ROOT/(name+'-salida.npy'))
        methods=families(pred[:12])
        methods['pares']=summary(pred[12:])
        g=optical(**{k:z[k] for k in ('x','q','rest','support')})
        v=methods[config['family']]
        out=combine(rows,z,v,g,config)
        record=json.loads((HERE/(name+'.json')).read_text())
        assert record['candado']==seal()
        assert record['inputs']==dict(meta=digest(ROOT/(name+'0.json')),pixels=digest(ROOT/(name+'0.npz')))
        assert record['total']==joint(rows,out)
        lookup={int(i):j for j,i in enumerate(z['index'])}
        for i,(r,e) in enumerate(zip(rows,out,strict=True)):
            old=score(r,r['base'])
            new=score(r,e)
            j=lookup.get(i)
            time=(e['onset']-r['start']) if e else None
            audit.append(dict(banco=name,mano=r['seed'],video=r['key'],tipo=r['kind'],guante=int(r['glove']),
                reflejo=int(r['spec']),fps=r['fps'],crf=r['crf'],T90_simulado=r['T'],anclaje=r['reason'],
                comprobacion=int(g['ok'][j]) if j is not None else None,motivo60=r['why'],T90_60=old['seconds'],
                T90_61=new['seconds'],nuevo=int(e is not None and r['base'] is None),
                acierto60=int(old['hit']),acierto61=int(new['hit']),error_abs61=new['error'],
                FP60=int(old['fp']),FP61=int(new['fp']),anticipado=int(new['early']),
                error_retirada=time,sha256=r['sha']))
        sets[name]=record
        allrows+=rows;allout+=out
    assert len(people)==284 and len(allrows)==len(sha)==3408
    merged=analyze(allrows,allout)
    for k in ('total','lentos'):
        for a in ('base','candidate','added'):
            for q in ('valid','hit','fp','early'):
                assert merged[k][a][q]==sum(v[k][a][q] for v in sets.values())
    merged['raw']={}
    for method in sets['examen']['raw']:
        vals=[v['raw'][method] for v in sets.values()]
        n=sum(v['slow'] for v in vals)
        merged['raw'][method]=dict(slow=n,hitSlow=sum(v['hitSlow'] for v in vals),
                                    maeSlow=sum(v['maeSlow']*v['slow'] for v in vals)/n)
    added=[r for r in audit if r['nuevo']]
    merged['onsetMAE']=np.mean([abs(r['error_retirada']) for r in added]).item() if added else None
    merged['failureTypes']=dict(Counter(r['tipo'] for r in audit if r['FP61']))
    merged['approved']=bool(policy['viable'] and all(d['pass'] for d in sets.values()))
    OUT.mkdir(exist_ok=True,parents=True)
    with (OUT/'Decisiones.csv').open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,list(audit[0]))
        w.writeheader()
        w.writerows(audit)
    save(HERE/'Balance.json',merged)
    return dict(todos=merged,**sets),added

if __name__=='__main__':
    report,additional=aggregate()
    for k,section in report.items():
        for q in ('total','lentos'):
            print(k,q,[(a['valid'],a['hit'],a['fp'],round(a['mae'] or 0.,3))
                       for a in [section[q][m] for m in ('base','candidate','added')]])
    print('lentos intervalo',report['todos']['intervalo'],'nuevos',report['todos']['falsosNuevos'])
