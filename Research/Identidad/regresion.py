"""Recrear cinco casos de desarrollo de 2.1.9 con sus semillas originales."""
import json
import os
from pathlib import Path
import subprocess
import sys

sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from Research.Cobertura.generar import design, render
from Research.Identidad.evaluar import PRESERVED, require


def verify(before, after):
    require(before.keys()==after.keys(), 'IDs incompatibles')
    require('seconds' in before['0312'] and 'seconds' not in after['0312'], 'Doble retirada')
    require('ambos lados' in after['0312']['reason'],'Motivo de abstención')
    require(after['1078']['neighbors']>=1,'Falta la pista vecina')
    for k in ['1078','0226','0258','0955']:
        a,b=before[k],after[k]
        require('seconds' in a and 'seconds' in b and
                all(a.get(field)==b.get(field) for field in PRESERVED), 'Cambió '+k)
        if k in ('0226','0258'):
            require(not a['point'] and b['point'] and b['context']=='ritmo_concordante',
                    'Contraste desigual '+k)
        else:
            require(not b['point'],'Se ocultó un límite en '+k)


if __name__=='__main__':
    root=Path(sys.argv[1]).resolve()
    os.chdir(root)
    folder='casos_anatomia'
    (Path('build')/folder).mkdir(parents=True,exist_ok=False)
    cases=design('prueba')
    paths=[]
    for idx in [312,1078,226,258,955]:
        task=cases[idx]
        require(task[1]==idx,'Orden del simulador')
        row=render((folder,*task[1:]))
        paths.append(Path('build')/folder/(row['id']+'.mp4'))
    results=[]
    for version in ('antes','cierre'):
        exe=root/'src'/version/'build/Pulp.app/Contents/MacOS/Pulp'
        raw=subprocess.check_output([exe,*paths],text=True,env=dict(os.environ,CAPILAR_AUDIT='1'))
        results.append({v['id']:v for v in map(json.loads,raw.splitlines())})
    verify(*results)
    print('Verificadas doble retirada, deriva del vecino, diferencias de contraste e intervalo tras posible reflejo.')
