"""Visor local con dos videos sincronizados por escena y exportación de resultados."""
from pathlib import Path
import base64
import sys
import json
import csv
import numpy as np
from confirmar25 import read
from evaluar25 import load


def movie(w,row):
    path = w/'confirmar/clips'/(row['key']+'.mp4')
    p = row['p']
    data = dict(src='data:video/mp4;base64,'+base64.b64encode(path.read_bytes()).decode('ascii'),
                old=p['old'],new=p.get('value'),reason=p['reason'])
    if 'curves' in p:
        c = p['curves']
        position = np.array(c['xy'])
        distance = np.linalg.norm(position-np.median(position[-10:],axis=0),axis=1)
        data.update(t=np.round(np.array(c['t'])+p['onset']-row['onset'],3).tolist()[::2],
                    b=c['b'][::2],g=c['g'][::2],light=c['light'][::2],pos=distance.round(3).tolist()[::2])
    return data


def assemble(w):
    groups = {}
    for r in read(w,'confirmar'):
        if r['variant'] not in ('rapido','lento'):
            continue
        group = groups.setdefault(r['group'],dict(t90=r['cfg']['t90'],release=r['onset'],
                camera=r['camera'],glove=r['cfg']['glove'],neighbor=r['cfg']['neighbor']))
        group[r['variant']] = movie(w,r)
    return [groups[i] for i in range(len(groups))]


def export(w,path):
    def num(x):
        return '' if x is None else f'{x:.5f}'.replace('.',',')
    with path.open('w',newline='',encoding='utf-8-sig') as f:
        out = csv.writer(f,delimiter=';')
        out.writerow(['banco','escena','condicion','camara','guante','vecino','control',
                   'T90_sangre_s','Capilar24_s','candidato_inicial_s','conservador_s',
                   'motivo_lector_del_banco','archivo'])
        for split in ['prueba','replica','confirmar','desafio']:
            first = split in ('prueba','replica')
            for r in (load(w,split) if first else read(w,split)):
                p,c = r['p'],r['cfg']
                out.writerow([split,r['group']+1,r['variant']+' '+r.get('stress',''),r['camera'],
                              int(c['glove']),int(c['neighbor']),int(r['control']),
                              '' if r['control'] else num(c['t90']),num(p['old']),
                              num(p.get('value' if first else 'first')),'' if first else num(p.get('value')),
                              p['reason'],r['key']+'.mp4'])


if __name__=='__main__':
    w,o = map(Path,sys.argv[1:])
    o.mkdir(parents=True,exist_ok=True)
    here = Path(__file__).parent
    result = json.loads((here/'confirmacion.json').read_text())
    data = json.dumps(dict(scenes=assemble(w),result=result),ensure_ascii=False,allow_nan=False)
    (o/'Laboratorio.html').write_text((here/'visor25.html').read_text().replace('/*DATA*/',data))
    export(w,o/'Resultados.csv')
