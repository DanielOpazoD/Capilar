"""Puntuar una única vez y preservar los dos denominadores."""
import json,csv,sys
from banco58b import BANK,EXAMS,ROOT,HERE,OUT,SPLIT,save
from examen58b import sealed,results,ARMS
from resumen49 import overview,compare

def election(summary,deltas):
    p,q,r = [summary[k] for k in ARMS]
    ok = all(v['newfp']==0 for v in deltas.values())
    return '58B' if (ok and r['ok']>max(p['ok'],q['ok']) and r['hits']>max(p['hits'],q['hits'])
              and r['mae']<p['mae'] and r['mae']<=q['mae']) else 'reloj'

def main():
    h = sealed()
    rows,proof,by = [],[],{}
    for k in EXAMS:
        block = results(k,h)
        assert set(r['seed'] for r in block)==set(BANK[k][1])
        assert len(block)==SPLIT[k][1]*SPLIT[k][2]
        by[k] = overview(block,ARMS)
        rows.extend(block)
        if 'final' in sys.argv:
            test = json.loads((ROOT/f'prueba-{k}.json').read_text())
            assert test['seal']==h
            for r,p in zip(block,test['rows'],strict=True):
                assert r['key']==p['key'] and bool(r['predictions']['58B']['value'])==p['closed']
                assert p['waits']==sum(s['action']=='esperar' for s in r['diag']['trail'])
                proof.append(p)
    assert len(rows)==len(set(r['key'] for r in rows))==1584 and len({r['seed'] for r in rows})==200
    with (OUT/'Por-video.csv').open(encoding='utf-8-sig') as f:
        old = list(csv.DictReader(f))
    for key,name in [('video','key'),('sha256','sha256')]:
        assert not set(r[key] for r in old)&set(r[name] for r in rows)
    assert not set(int(r['mano']) for r in old)&set(r['seed'] for r in rows)
    summary = overview(rows,ARMS)
    more = [r for r in rows if r['diag']['route']=='adicional 58B']
    delta = {k:compare(rows,'58B',k) for k in ARMS[:-1]}
    chosen = election(summary,delta)
    tests = {k:sum(r.get(k,0) for r in proof) for k in ('closed','waits','repeat','veto','separate')}
    package = dict(sello=h,eleccion=chosen,manos=200,resumen=summary,diferencias=delta,
                replica_reloj=compare(rows,'reloj','57'),adicionales=overview(more,ARMS)['58B'],
                pruebas=by,verificacion=tests)
    save(HERE/'datos/Replica.json',package)
    with (OUT/'Replica.csv').open('w',encoding='utf-8-sig',newline='') as dst:
        writer = csv.writer(dst)
        writer.writerow(['banco','mano','video','sha256','variante','guante','dedos','reflejo','T90_simulado_s']+
            [m+'_'+q for m in ARMS for q in ('T90_s','emision_s','valida','error_s','acierto','falso','prematura')]+['ruta'])
        for r in rows:
            row = [r[q] for q in ('bank','seed','key','sha256','variant','glove','n','spec','T')]
            for m in ARMS:
                p = r['predictions'][m]
                e = p['value']
                row += [e['t90'] if e else None,e['at']-r['start'] if e else None,
                        p['ok'],p['error'],p['hit'],p['fp'],p['early']]
            writer.writerow(row+[r['diag']['route']])
    print(chosen,{k:[v[w] for w in ('yes','ok','hits','mae','fp','early')] for k,v in summary.items()})
    print(delta['reloj'])

if __name__=='__main__':
    main()
