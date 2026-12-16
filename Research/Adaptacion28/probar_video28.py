"""Comparación del comando para archivos sueltos con las predicciones masivas."""
from pathlib import Path
import sys
import json
import math
import torch
from analizar28 import analyze
from contexto28 import bounds as boundsB,predict
from selector28 import bounds
from evaluar26 import read
from replica28 import FRESH
from recuperacion28 import register
from datos28 import TOTAL
import joblib


def verify(h,z):
    torch.set_num_threads(3)
    register()
    params=json.loads((h/'modelo.json').read_text())
    paramsB=json.loads((h/'modeloB.json').read_text())
    seen=set()
    checked=0
    for s in ['ciego','cambio','general',*FRESH,'repuntes','limpieza']:
        truth=read(h/s/'truth.jsonl',TOTAL[s])
        if s in (*FRESH,'repuntes','limpieza'):
            method={'repuntes':'pred28C.jsonl','limpieza':'pred28D.jsonl'}.get(s,'pred28B.jsonl')
            bank=read(h/s/method,TOTAL[s])
        else:
            bank=predict(h,z,s,joblib.load(h/'contexto.joblib'))
        for find in [lambda r,p:'context' in p and r['cfg']['glove'] and r['cfg']['neighbor'],
                     lambda r,p:'context' in p and r['control'],
                     lambda r,p:'context' not in p and not r['control'],
                     lambda r,p:'context' in p and 'strictB' not in p,
                     lambda r,p:'strictB' in p and not r['cfg']['glove']]:
            k=next((k for k,r in truth.items() if k not in seen and find(r,bank[k])),None)
            if k is None:
                continue
            seen.add(k)
            p=bank[k]
            a=analyze(h/s/'clips'/(k+'.mp4'),z.parent,h)
            def compare(x,y):
                nonlocal checked
                if x!=y and (x is None or y is None or not math.isclose(x,y,abs_tol=.0001)):
                    raise AssertionError((s,k,x,y,a))
                checked+=1
            for name,field in [('tiempo27_s','combined'),('tiempo28_s','adapted'),('tiempo28B_s','context'),
                               ('tiempo28B_con_veto_s','guardB'),('tiempo28B_estricto_s','strictB'),('tiempo28B_doble_veto_s','doubleB')]:
                compare(a[name],p.get(field))
            if s in ('repuntes','limpieza'):
                compare(a['tiempo28C_s'],p.get('transient'))
            if s=='limpieza':
                for key,column in [('tiempo28D_s','clean'),('tiempo28D_con_veto_s','guardD'),
                                   ('tiempo28D_estricto_s','strictD'),('tiempo28D_doble_veto_s','doubleD')]:
                    compare(a[key],p.get(column))
            if 'context' in p:
                if s in ('repuntes','limpieza'):
                    compare(a['indice_de_destello'],p['flash'])
                    compare(a['coincidencia_con_destellos'],p['sharedC'])
                    compare(a['pesos28D']['asistido'],p['shaftC'])
                for left,right in [(a['intervalo28_s'],bounds(p,params)),(a['intervalo28B_s'],boundsB(p,paramsB))]:
                    for x,y in zip(left,right,strict=True):
                        compare(x,y)
                compare(a['indice_de_coincidencia'],p['shared'])
                compare(a['indice_de_foco'],p['focus'])
                for name,key in [('lector27','baseWeight'),('pulpejo','pulpWeight'),('asistido','shaftWeight')]:
                    compare(a['pesos28B'][name],p[key])
        print(s,len(seen),checked,flush=True)
    if len(seen)<28:
        raise AssertionError('Muy pocos videos para comprobar la lectura de archivos individuales')


if __name__=='__main__':
    verify(*map(Path,sys.argv[1:3]))
