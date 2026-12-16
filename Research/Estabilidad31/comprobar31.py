"""Pruebas por archivo y auditoría independiente de los denominadores."""
import csv
from pathlib import Path
import sys
import json
import torch
import numpy as np
from time import perf_counter
import analizar31
import analizar30
import analizar_adaptativo31 as dual


def check(expected,actual):
    if expected in ('',None):
        if actual is not None:
            raise ValueError('Cifra inesperada')
    elif actual is None or abs(float(expected)-actual)>.0001:
        raise ValueError(f'Archivo y lote distintos {expected}, {actual}')


def read(out,name):
    with (out/(name+'.csv')).open(encoding='utf-8-sig') as f:
        return list(csv.DictReader(f))


def audit(b,d,out):
    main=read(out,'Mediciones')
    copies=read(out,'Repeticiones')
    extra=read(out,'Ventanas')
    final=read(out,'Adaptacion')
    all_rows=main+copies+extra+final
    if len({r['sha256'] for r in all_rows})!=len(all_rows) or len(all_rows)!=7520:
        raise ValueError('Se solapan los exámenes o faltan archivos')
    for rows,name,keys in [(main,'Resultados',dict(old='T90_30_s',main='T90_31_s')),
                           (extra,'Ventanas',dict(r31_14='r31_14',r31_24='r31_24',r30_14='r30_14',r30_24='r30_24')),
                           (final,'Adaptacion',dict(old='T30_14',short='T31_14',long='T31_24',main='T_adaptado',fixed='T_fijo'))]:
        table=json.loads((out/(name+'.json')).read_text())['summary']['total']
        for k,col in keys.items():
            if any(len({bool(r[c]) for c in keys.values()})!=1 for r in rows):
                raise ValueError('Cambios en la admisión')
            ctrl=[r for r in rows if int(r['control'])]
            pos=[r for r in rows if not int(r['control'])]
            errors=[abs(float(r[col])-float(r['T90_simulado_s'])) for r in pos if r[col]]
            counts=(len(pos),len(errors),sum(e<.50 for e in errors),len(ctrl),sum(bool(r[col]) for r in ctrl))
            if counts!=tuple(table[k][v] for v in ('n','read','hits','controls','fp')):
                raise ValueError('Recuentos incorrectos')
            if abs(sum(errors)/len(errors)-table[k]['mae'])>1.e-8:
                raise ValueError('Error medio incorrecto')
    src={r['id']:r for r in main}
    report=json.loads((out/'Resultados.json').read_text())
    for field,arm in [('T90_30_s','old'),('T90_31_s','main')]:
        diff=[abs(float(r[field])-float(src[r['original']][field])) for r in copies if
              not int(r['control']) and r[field] and src[r['original']][field]]
        if abs(np.quantile(diff,.95)-report['repeat']['estimates'][arm]['q95'])>1.e-8:
            raise ValueError('Repeticiones incorrectas')
    seen=set()
    for r in main+copies:
        flag=(r['banco'],r['control'],r['seguimiento'],bool(r['T90_31_s']),bool(r['original']),
              float(r['T90_simulado_s'] or 0.)>=6.)
        if flag in seen:
            continue
        seen.add(flag)
        path=d/r['banco']/'clips'/(r['id']+'.mp4')
        result=analizar31.analyze(path,b,d)
        check(r['T90_31_s'],result['t90_s'])
        check(r['T90_30_s'],analizar30.analyze(path,b)['t90_s'])
        lo,hi=result['intervalo_s'] or [None,None]
        check(r['inferior31_s'],lo)
        check(r['superior31_s'],hi)
    tested=set()
    for r in final:
        flag=(r['variante'],r['control'],r['seguimiento'],bool(r['T_adaptado']))
        if flag in tested:
            continue
        tested.add(flag)
        path=d/'examenL'/'clips'/(r['id']+'.mp4')
        result=dual.analyze(path,b,d)
        check(r['T_adaptado'],result['t90_s'])
        check(r['peso_tardio'],result.get('peso_tardio'))
        if r['T_adaptado']:
            check(r['T31_14'],result['t90_corto_s'])
            if result['referencia_larga']:
                check(r['T31_24'],result['t90_largo_s'])
    print('Archivos reabiertos',len(seen),len(tested),'filas verificadas',len(all_rows),flush=True)


def benchmark(b,d,out):
    clips=sorted((b/'elige30/clips').glob('*.mp4'))[:24]
    extended=sorted((d/'entrenaL/clips').glob('*.mp4'))[:24]
    methods=[lambda f:analizar30.analyze(f,b),lambda f:analizar31.analyze(f,b,d)]
    dual.analyze(extended[-1],b,d)
    for fn in methods:
        fn(clips[-1])
    stats=[]
    for i,(path,other) in enumerate(zip(clips,extended,strict=True)):
        r=[None]*3
        timing=[0.]*3
        for step in range(2):
            j=(i+step)%2
            start=perf_counter()
            r[j]=methods[j](path)['t90_s']
            timing[j]=perf_counter()-start
        if (r[0] is None)!=(r[1] is None):
            raise ValueError('Decisión diferente')
        start=perf_counter()
        r[2]=dual.analyze(other,b,d)['t90_s']
        timing[2]=perf_counter()-start
        stats.append(dict(id=path.stem,extended=other.stem,times=timing,values=r))
    durations=np.array([row['times'] for row in stats])
    report=dict(clips=stats,median=np.median(durations,axis=0).tolist(),p90=np.quantile(durations,.9,axis=0).tolist())
    (out/'Coste.json').write_text(json.dumps(report,allow_nan=False,indent=2)+'\n')
    print(report['median'])


if __name__=='__main__':
    torch.set_num_threads(2)
    fn=benchmark if sys.argv[1]=='coste' else audit
    fn(*map(Path,sys.argv[2:5]))
