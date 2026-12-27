"""Contrastar cámaras y motores, con la mano como unidad de incertidumbre."""
import json,csv
from collections import Counter
import numpy as np
from replica49 import check,PATHS,HANDS,SCENES
from base49 import ROOT,HERE,OUT,TEST,FIT,VALID,PILOT,records
from resumen49 import overview,compare
from verificar_compresion49 import measure
from compresion49 import HIGH,SENSOR

def full():
    return [pair for seed in HANDS for pair in json.loads((PATHS[0]/f'{seed}.json').read_text())]

def summary(pairs):
    q = measure(pairs)
    first,second = zip(*pairs,strict=True)
    for name,rows in [('original',first),('detalle',second)]:
        q[name] = dict(summary=overview(rows,('48T','49')),delta=compare(rows,'49','48T'),
                     total_bytes=sum(r['size'] for r in rows),checked=sum(bool(r['checked']) for r in rows),
                     median_bytes=float(np.median([r['size'] for r in rows])),
                     false_by=dict(Counter(r['variant'] for r in rows if r['predictions']['49']['fp'])))
    return q

def verify(pairs):
    assert len(pairs)==720 and len({a['seed'] for a,b in pairs})==144
    for a,b in pairs:
        assert a['seed']==b['seed'] and a['T']==b['T'] and a['variant']==b['variant']
        assert a['crf'] in (18,22,26,28) and b['crf']==12
        assert a['key']==b['key'] and a['sha256']!=b['sha256']
        for r in (a,b):
            assert bool(r['predictions']['49']['value'])==bool(r['checked'])
    former = FIT+VALID+(PILOT,)+sum(TEST.values(),())+((HIGH,SENSOR[1]),)
    hashes = {r['sha256'] for _,r in records(former)}
    this = {r['sha256'] for p in pairs for r in p}
    assert not hashes&this
    return len(this)

def export(blocks):
    with (OUT/'Camara.csv').open('w',encoding='utf-8-sig',newline='') as stream:
        f = csv.writer(stream)
        f.writerow(['prueba','mano','escena','nivel','crf','sha256','bytes','T90_simulado_s']+
                   [arm+'_'+k for arm in ('48T','49') for k in ['T90_s','emision_s','error_s','acierto','falso']])
        for group,pairs in blocks:
            for a,b in pairs:
                for name,r in [('original',a),('detalle',b)]:
                    path = ROOT/r['source']/'clips'/(r['key']+'.mp4')
                    row = [group,r['seed'],r['variant'],name,r['crf'],r['sha256'],path.stat().st_size,r['T']]
                    for m in ('48T','49'):
                        p = r['predictions'][m]
                        e = p['value'] or {}
                        row.extend([e.get('t90'),e['at']-r['start'] if e else None,p['error'],p['hit'],p['fp']])
                    f.writerow(row)

def main():
    check()
    pairs = full()
    distinct = verify(pairs)
    result = dict(unique_files=distinct,total=summary(pairs),
                  by={k:summary([(a,b) for a,b in pairs if a['variant']==k]) for k in SCENES})
    before = [r for _,r in records((SENSOR,)) if r['variant'] in SCENES]
    # Cargar los resultados verificados en lugar de recalcular sobre el original.
    src = json.loads((ROOT/'sensor-resultado.json').read_text())
    originals = [r for r in src if r['variant'] in SCENES]
    after = [r for _,r in records(((HIGH,SENSOR[1]),))]
    assert [x['key'] for x in originals]==[r['key'] for r in before]==[r['key'] for r in after]
    export([('exploracion',list(zip(originals,after,strict=True))),('replica',pairs)])
    for folder in (OUT,HERE/'datos'):
        (folder/'Replica49.json').write_text(json.dumps(result,indent=1,ensure_ascii=False,allow_nan=False)+'\n')
    print(distinct,result['total']['difference'])
    for k in ('original','detalle'):
        a = result['total'][k]
        print(k,a['false_by'],a['total_bytes'],a['delta']['newfp'],a['checked'])
        for arm,v in a['summary'].items():
            print(arm,v['ok'],v['hits'],v['fp'],v['early'],v['mae'],v['windows']['5'])
    for k,r in result['by'].items():
        print(k,[(v['ok'],v['hits'],v['fp']) for v in r['summary'].values()])

if __name__=='__main__':
    main()
