"""Análisis exploratorio posterior a la observación del control lenta_a/0264.

Probar el veto de intervalos si las cuatro zonas avisan. Dos lotes independientes
de la observación, uno normal y otro perturbado. Exigir los mismos CSV en la
relectura instrumentada. No intervenir en la decisión del motor.
"""
import json
import os
import subprocess
import sys
from collections import Counter
from evaluar import load

def examine(binary, name):
    rows,_ = load([name])
    selected = [r for r in rows if r['kind']=='intervalo']
    alerts = Counter()
    for i in range(0,len(selected),20):
        batch = selected[i:i+20]
        files = ["build/"+name+"/"+r['id']+".mp4" for r in batch]
        env = dict(os.environ,CAPILAR_AUDIT='1',CAPILAR_TIMING='0')
        for key in ['CAPILAR_REFERENCE_215','PULP_DIAG','CAPILAR_PAUSAS']:
            env.pop(key,None)
        lines = subprocess.check_output([binary,*files],env=env,text=True)
        for r,a in zip(batch,map(json.loads,lines.splitlines()),strict=True):
            if any(r[k]!=a.get(k) for k in ['id','sha','kind','lo','hi','t']):
                raise ValueError('Discrepancia de la auditoría '+r['id'])
            if a.get('glareVotes') == 4:
                alerts[r['registro']] += 1
                if r['registro']=='completo' and round(r['lo'],2)<=float(r['t90_visible'])<=round(r['hi'],2):
                    alerts['incluye_objetivo'] += 1
    return dict(lote=name,intervalos=Counter(r['registro'] for r in selected),ocultos=alerts)

if __name__=='__main__':
    if sys.argv[2] not in ('lenta_d','lenta_g'):
        raise ValueError('Lote fuera de la comparación')
    print(json.dumps(examine(sys.argv[1],sys.argv[2]),ensure_ascii=False))
