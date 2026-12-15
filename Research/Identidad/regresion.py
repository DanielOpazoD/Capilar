"""Recrear cinco casos de 2.1.9 y el doble destello histórico de 2.1.8."""
import json
import os
from pathlib import Path
import subprocess
import sys

sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from Research.Cobertura.generar import design, render
from Research.Seguimiento import escenas as earlier
from Research.Identidad.evaluar import PRESERVED, require


def verify(before, after, current=False):
    require(before.keys()==after.keys(), 'IDs incompatibles')
    require('seconds' in before['0312'] and 'seconds' not in after['0312'], 'Doble retirada')
    require('ambos lados' in after['0312']['reason'],'Motivo de abstención')
    require('seconds' in before['0402'] and not before['0402']['point'],'Control previo de destello')
    require(not after['0402'].get('point'),'Cifra en doble destello')
    print('Doble destello 0402 de 2.1.8, resultado actual:',
          'falso positivo en forma de intervalo' if 'seconds' in after['0402'] else 'rechazo')
    require(after['1078']['neighbors']>=1,'Falta la pista vecina')
    for k in ['1078','0226','0258','0955']:
        a,b=before[k],after[k]
        require('seconds' in a and 'seconds' in b and
                all(a.get(field)==b.get(field) for field in PRESERVED), 'Cambió '+k)
        if current and k=='0258':
            require(not b['point'] and b['context']=='resolucion_temporal','Falta de resolución')
        elif k in ('0226','0258'):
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
    flash=earlier.series('prueba')[402]
    require(flash[1:4]==(402,703091129,'doble_flash'),'Orden del simulador anterior')
    row=earlier.render((folder,*flash[1:]))
    paths.append(Path('build')/folder/(row['id']+'.mp4'))
    results=[]
    for version in ('antes','final','entrega26'):
        exe=root/'src'/version/'build/Pulp.app/Contents/MacOS/Pulp'
        raw=subprocess.check_output([exe,*paths],text=True,env=dict(os.environ,CAPILAR_AUDIT='1'))
        results.append({v['id']:v for v in map(json.loads,raw.splitlines())})
    verify(results[0],results[1])
    verify(results[0],results[2],current=True)
    print('Verificadas doble retirada, deriva del vecino, diferencias de contraste e intervalo tras posible reflejo.')
