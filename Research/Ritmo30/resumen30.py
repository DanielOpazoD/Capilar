"""Resumen meramente descriptivo de los dos lectores sin cambios entre exámenes."""
from pathlib import Path
import csv
import json
import sys
from evaluar30 import describe,transitions


def combine(out):
    rows=[]
    ids=set()
    for name in ('Mediciones','Comprobacion'):
        with (out/(name+'.csv')).open(encoding='utf-8-sig') as f:
            for r in csv.DictReader(f):
                if r['sha256'] in ids:
                    raise ValueError('Exámenes solapados')
                ids.add(r['sha256'])
                rows.append(dict(key=r['id'],group=(name,r['banco'],r['escena']),bank=r['banco'],
                                 T=float(r['T90_simulado_s']) if r['T90_simulado_s'] else None,
                                 tracked=bool(int(r['seguimiento30'])),control=bool(int(r['control'])),
                                 old=float(r['T90_29_s']) if r['T90_29_s'] else None,
                                 main=float(r['T90_30_s']) if r['T90_30_s'] else None))
    groups={'total':rows,'slow':[r for r in rows if not r['control'] and r['T']>=6.]}
    groups.update({s:[r for r in rows if r['bank']==s] for s in sorted({r['bank'] for r in rows})})
    report=dict(summary={s:{k:describe(g,k) for k in ('old','main')} for s,g in groups.items()},
                changes=transitions(rows))
    (out/'Resumen.json').write_text(json.dumps(report,allow_nan=False,indent=2)+'\n')


if __name__=='__main__':
    combine(Path(sys.argv[1]))
