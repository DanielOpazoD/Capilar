"""Reabre MP4 de ambos exámenes y compara el modo individual con los lotes."""
from pathlib import Path
import csv
import sys
import torch
from analizar30 import analyze


def check(value,text):
    if text=='':
        if value is not None:
            raise ValueError('Se emitió una cifra al reabrir')
    elif value is None or abs(value-float(text))>.0001:
        raise ValueError(f'Salida individual diferente de la fila guardada {value}, {text}')


def audit(b,v,out):
    n=0
    for src,file in [(b,'Mediciones.csv'),(v,'Comprobacion.csv')]:
        with (out/file).open(encoding='utf-8-sig') as f:
            rows=list(csv.DictReader(f))
        for s in sorted({r['banco'] for r in rows}):
            seen=set()
            for r in rows:
                if r['banco']!=s:
                    continue
                state=(int(r['control']),int(r['seguimiento30']),bool(r['T90_30_s']),
                       float(r['T90_simulado_s'] or 0.)>=6.)
                if state in seen:
                    continue
                seen.add(state)
                path=src/s/'clips'/(r['id']+'.mp4')
                a=analyze(path,b,'ambas')
                check(a['t90_s'],r['T90_30_s'])
                if src==b:
                    check(a['compacta_s'],r['T90_compacto_s'])
                    lo,hi=a['intervalo_s'] or [None,None]
                    check(lo,r['inferior30_s'])
                    check(hi,r['superior30_s'])
                n+=1
    print('Análisis individual verificado',n,'MP4')


if __name__=='__main__':
    torch.set_num_threads(2)
    audit(*map(Path,sys.argv[1:4]))
