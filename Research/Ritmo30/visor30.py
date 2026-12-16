"""Informe autocontenido. Los ejemplos elegidos por resultado nunca se usan para las tasas."""
import base64
import csv
from hashlib import sha256
import json
from pathlib import Path
import sys


def read(out,second):
    names=['29','30']+(['brillo','interseccion'] if second else ['misma_admision','permisivo','compacto'])
    with (out/('Comprobacion.csv' if second else 'Mediciones.csv')).open(encoding='utf-8-sig') as f:
        return [dict(bank=r['banco'],glove=int(r['guante']),neighbor=int(r['vecino']),
                     t=float(r['T90_simulado_s']) if r['T90_simulado_s'] else None,
                     times=[float(r['T90_'+k+'_s']) if r['T90_'+k+'_s'] else None for k in names],
                     key=r['id'],digest=r['sha256']) for r in csv.DictReader(f)]


def generate(b,out,include_second=True):
    main=read(out,False)
    other=read(out,True) if include_second else []
    demo=[]
    for name,select in [
        ('Con guante y dedo vecino',lambda r,t,v:t is not None and t>=6 and v and abs(v-t)<.5 and r['glove'] and r['neighbor']),
        ('Recuperación rápida',lambda r,t,v:t is not None and t<3 and v and abs(v-t)<.5),
        ('Final lento subestimado',lambda r,t,v:t is not None and t>=8 and v and t-v>=2.),
        ('Señal sin cifra',lambda r,t,v:t is not None and v is None),
        ('Falsa alarma por luz',lambda r,t,v:t is None and v and r['bank']=='habitual30'),
        ('Falsa alarma evitada',lambda r,t,v:t is None and v is None and r['times'][0])]:
        r=next(v for v in main if select(v,v['t'],v['times'][1]))
        src=b/r['bank']
        with (src/'truth.jsonl').open() as f:
            truth=next(t for t in map(json.loads,f) if t['key']==r['key'])
        clip=(src/'clips'/(r['key']+'.mp4')).read_bytes()
        if sha256(clip).hexdigest()!=r['digest']:
            raise ValueError('Archivo de otro caso')
        demo.append(dict(name=name,onset=truth['onset'],id=r['key'],t=r['t'],v=r['times'][:2],
                         video=base64.b64encode(clip).decode()))
    costs=json.loads((b/'coste30.json').read_text())
    for r in main+other:
        del r['digest'],r['key']
    perf={k:[costs[k][m]['all']['median'] for m in ('old','main')] for k in ('original','HD')}
    data=json.dumps(dict(exams=[main,other],demo=demo,perf=perf),allow_nan=False,separators=(',',':')).replace('<',r'\u003c')
    template=Path(__file__).with_name('visor30.html').read_text()
    (out/'Capilar.html').write_text(template.replace('@@DATA@@',data))


if __name__=='__main__':
    generate(Path(sys.argv[1]),Path(sys.argv[2]),len(sys.argv)==3)
