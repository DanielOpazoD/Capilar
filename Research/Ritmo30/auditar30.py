"""Recuentos independientes desde los CSV. Separar la retirada del final estimado."""
from collections import Counter
import csv
import json
from pathlib import Path
import sys
import numpy as np


def audit(out,extra=False):
    src='Comprobacion' if extra else 'Resultados'
    report=json.loads((out/(src+'.json')).read_text())
    table=report['summary']
    name='Comprobacion.csv' if extra else 'Mediciones.csv'
    with (out/name).open(encoding='utf-8-sig') as f:
        rows=list(csv.DictReader(f))
    required=3336 if extra else 5328
    if len(rows)!=required or len({r['sha256'] for r in rows})!=required:
        raise ValueError('Filas incompletas o repetidas')
    methods={'old':'29','main':'30'}
    if extra:
        methods.update(contrast='brillo',joint='interseccion')
    else:
        methods.update(same='misma_admision',linear='lineal',compact='compacto',relaxed='permisivo')
    for k,name in methods.items():
        field='T90_'+name+'_s'
        for label in ['total','slow',*sorted({r['banco'] for r in rows})]:
            v=table[label][k]
            group=[r for r in rows if label in (r['banco'],'total') or
                   (label=='slow' and float(r['T90_simulado_s'] or 0)>=6.)]
            ctrl=[r for r in group if int(r['control'])]
            pos=[r for r in group if not int(r['control'])]
            errors=[abs(float(r[field])-float(r['T90_simulado_s'])) for r in pos if r[field]]
            fp=sum(bool(r[field]) for r in ctrl)
            if any(r['T90_simulado_s'] for r in ctrl):
                raise ValueError('Un control figura con duración')
            if (len(pos),len(errors),sum(e<.50 for e in errors),len(ctrl),fp)!=tuple(
                v[x] for x in ['n','read','hits','controls','fp']):
                raise ValueError('Recuentos inconsistentes '+label+' '+k)
            if errors and abs(sum(errors)/len(errors)-v['mae'])>1.e-10:
                raise ValueError('Error medio inconsistente')
    print('Auditoría del CSV',src,len(rows),'archivos correctos',flush=True)
    return rows


def clock(b,out):
    rows=audit(out)
    truth={}
    for s in sorted({r['banco'] for r in rows}):
        with (b/s/'truth.jsonl').open() as f:
            for r in map(json.loads,f):
                truth[r['key']]=r
    errors=[]
    fp=Counter()
    for r in rows:
        t=truth[r['id']]
        if t['hash']!=r['sha256']:
            raise ValueError('Identificador incorrecto')
        if not r['T90_30_s']:
            continue
        if int(r['control']):
            fp[(r['banco'],t['variant'])]+=1
            continue
        y=float(r['T90_simulado_s'])
        with np.load(b/r['banco']/'cache'/(r['id']+'.npz')) as f:
            errors.append((y,float(r['T90_30_s'])-y,float(f['onset'])-t['onset'],float(f['t'][-1])))
    t,e,d,length=np.array(errors).T
    summary={'fp':{s+'/'+v:n for (s,v),n in sorted(fp.items())}}
    for k,keep in [('total',t>0),('short',t<6.),('slow',t>=6.),('verySlow',t>=8.)]:
        dev=d[keep]
        z=e[keep]
        summary[k]=dict(n=len(dev),onsetMAE=float(abs(dev).mean()),onsetP95=float(np.quantile(abs(dev),.95)),
                        minimumFollow=float(length[keep].min()),hits=int((abs(z)<.5).sum()),
                        hitsKnownOnset=int((abs(z+dev)<.5).sum()),mae=float(abs(z).mean()),
                        maeKnownOnset=float(abs(z+dev).mean()))
    (out/'Retirada.json').write_text(json.dumps(summary,indent=2,allow_nan=False)+'\n')
    print(summary['total'],summary['slow'])


if __name__=='__main__':
    if sys.argv[1]=='segunda':
        audit(Path(sys.argv[2]),True)
    else:
        clock(*map(Path,sys.argv[1:3]))
