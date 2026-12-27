"""Releer ejemplos desde los MP4 y comparar con los lotes de 26C, 27 y 27B."""
from pathlib import Path
import csv
import json
import math
import sys
import torch
from analizar27 import analyze
from combinar27 import bounds


def verify(z,w,out):
    torch.set_num_threads(3)
    with (out/'Focos.csv').open(encoding='utf-8-sig') as f:
        rows=list(csv.DictReader(f))
    params=json.loads((z/'mezcla.json').read_text())
    cases=[]
    for split in ['examen','interferencia','reto']:
        with (z/split/'pred27.jsonl').open() as f:
            pred={p['key']:p for p in map(json.loads,f)}
        with (z/split/'truth.jsonl').open() as f:
            meta={r['key']:r['cfg'] for r in map(json.loads,f)}
        bank=[r for r in rows if r['serie']==split]
        for check in [lambda r:r['control']=='1' and r['tiempo27_s'],
                      lambda r:r['control']=='1' and not r['tiempo27_s'],
                      lambda r:r['control']=='0' and not r['tiempo27_s'],
                      lambda r:r['tiempo27_s'] and not r['tiempo27B_s'],
                      lambda r:r['tiempo27B_s'] and meta[r['id']]['glove'] and meta[r['id']]['neighbor'],
                      lambda r:r['tiempo27B_s'] and not meta[r['id']]['glove']]:
            match=next((r for r in bank if check(r) and r['id'] not in cases),None)
            if match is None:
                continue
            k=match['id']
            cases.append(k)
            result=analyze(z/split/'clips'/(k+'.mp4'),w.parent,z,True)
            expected={'tiempo26C_s':pred[k].get('dual'),'tiempo27_s':pred[k].get('combined'),
                      'tiempo27B_s':float(match['tiempo27B_s']) if match['tiempo27B_s'] else None}
            for name,value in expected.items():
                seen=result[name]
                if (value is None)!=(seen is None) or (value is not None and not math.isclose(value,seen,abs_tol=.0001)):
                    raise ValueError((k,name,value,seen))
            if expected['tiempo27_s'] is not None:
                for a,b in zip(result['intervalo27_s'],bounds(pred[k],params),strict=True):
                    if not math.isclose(a,b,abs_tol=.0001):
                        raise ValueError((k,a,b))
                if not math.isclose(result['indice27B'],float(match['indice']),abs_tol=.0001):
                    raise ValueError('Índice de luz distinto')
            elif result['intervalo27_s'] is not None:
                raise ValueError('Intervalo inesperado')
    if len(cases)<15:
        raise ValueError('Muy pocos casos de prueba')
    print(len(cases),'MP4 directos coinciden con los lotes de 26C, 27 y 27B')


if __name__=='__main__':
    verify(*map(Path,sys.argv[1:4]))
