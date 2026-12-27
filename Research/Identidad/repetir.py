"""Reprocesar cada cifra añadida por la segunda iteración y el fallo de la primera."""
from pathlib import Path
import json
import os
import sys

sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from Research.Identidad.evaluar import PRESERVED, load, predictions, require, compare
from Research.Pulp import run


def repeat(root,group):
    rows,_=predictions(root,group)
    selected={r[0]['id']:r for r in rows if r[4].get('point') and not r[3].get('point')}
    require(selected,'Sin casos para comparar')
    name='repetir_'+group
    names=[str(Path('build')/group/(k+'.mp4')) for k in selected]
    (root/'build'/(name+'.list')).write_text('\n'.join(names)+'\n')
    run.main(name)
    cases=load(root/'entrega26'/(name+'.jsonl'))
    require(cases.keys()==selected.keys(),'Repetición incompleta')
    results=[]
    for k,b in cases.items():
        label,ref,onset,a,second=selected[k]
        require('seconds' in b and all(a.get(q)==b.get(q) for q in PRESERVED),'Cambio de lectura '+k)
        if b['point']:
            require(b['context']=='ritmo_concordante' and b['locked'],'Sin respaldo '+k)
        results.append((label,ref,onset,second,b))
    kept=[r for r in results if r[4]['point']]
    errors=sum(abs(float(format(b['seconds'],'.2f'))-ref)>max(.15,.05*ref)
               for _,ref,_,_,b in kept)
    return dict(comparacion=compare(results),fuera_visibles=errors,
                conservadas=[r[0]['id'] for r in kept])


if __name__=='__main__':
    root=Path(sys.argv[1]).resolve()
    os.chdir(root)
    run.binary=os.environ['BENCH']
    os.environ.update(CAPILAR_AUDIT='1',DEST=str(root/'entrega26'))
    for key in ('EXPORT','SUBSET','CAPILAR_REFERENCE_215','PULP_DIAG'):
        os.environ.pop(key,None)
    groups=['prueba','replica','contraste']+[k for k in ['historico','dirigida'] if '--'+k in sys.argv]
    report={k:repeat(root,k) for k in groups}
    (root/'resultados').mkdir(exist_ok=True)
    (root/'resultados/repeticion26.json').write_text(json.dumps(report,sort_keys=True,indent=2,
        ensure_ascii=False,allow_nan=False)+'\n')
    for group,out in report.items():
        current=out['comparacion']['despues']
        print(group,current['cifras'],current['cifras_en_margen'],out['fuera_visibles'])
        require(current['cifras']==current['cifras_en_margen'] and not out['fuera_visibles'],
                'Nueva cifra imprecisa en '+group)
