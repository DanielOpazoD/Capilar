"""Reproducir dos falsos intervalos y tres cruces lentos ya usados en desarrollo."""
import json
import os
from pathlib import Path
import subprocess
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from Research.Identidad import confirmacion, dirigida
from Research.Identidad.evaluar import PRESERVED, require
from Research.Seguimiento import escenas as earlier


def recreate():
    for name in ('confirmacion','dirigida','anteriores'):
        Path('build',name).mkdir(parents=True,exist_ok=False)
    prior=earlier.series('prueba')[402]
    require(prior[1:4]==(402,703091129,'doble_flash'),'Cambió el simulador')
    earlier.render(('anteriores',*prior[1:]))
    confirm=confirmacion.design()
    directed=dirigida.design()
    paths=[Path('build/anteriores/0402.mp4')]
    for design,render,folder,indices in [
        (confirm,confirmacion.render,'confirmacion',[15,122]),
        (directed,dirigida.render,'dirigida',[13,25])]:
        for i in indices:
            row=render(design[i])
            paths.append(Path('build',folder,row['id']+'.mp4'))
    return paths


def run(root,version,paths):
    exe=root/'src'/version/'build/Pulp.app/Contents/MacOS/Pulp'
    data=subprocess.check_output([exe,*paths],text=True,env=dict(os.environ,CAPILAR_AUDIT='1'))
    rows={r['id']:r for r in map(json.loads,data.splitlines())}
    require(list(rows)==[p.stem for p in paths],'Identificadores')
    return rows


def verify(before,after,release=False):
    for idx in ('0402','0015'):
        require(before[idx].get('point') is False and 'seconds' in before[idx],idx)
        require('seconds' not in after[idx] and 'reflejo' in after[idx]['reason'],idx)
    for idx in ('0013','0025','0122'):
        a,b=before[idx],after[idx]
        require(a.get('point') is False and a['context']=='resolucion_temporal',idx)
        require(all(a.get(k)==b.get(k) for k in PRESERVED),'Cambió el cruce '+idx)
        # El 0025 tiene una recuperación válida y tres sectores compatibles
        # con luz aditiva. En el cierre se sacrifica esa promoción.
        expected=idx=='0122' or (idx=='0025' and not release)
        if release and idx=='0025':
            require(b['glareVotes']>=3,'Falta el aviso óptico del 0025')
        require(b['point']==expected and b['context']==(
            'bloques_concordantes' if expected else 'resolucion_temporal'),idx)


if __name__=='__main__':
    root=Path(sys.argv[1]).resolve()
    os.chdir(root)
    paths=recreate()
    results={v:run(root,v,paths) for v in ('antes','nuevo','final','cierre')}
    for key in ('nuevo','final','cierre'):
        verify(results['antes'],results[key],release=key=='cierre')
    keep=('reason','seconds','point','limits','context','timeCost','allowance','glareVotes')
    report={k:{i:{q:r[q] for q in keep if q in r} for i,r in cases.items()}
            for k,cases in results.items()}
    Path('resultados').mkdir(exist_ok=True)
    Path('resultados/regresion.json').write_text(json.dumps(report,ensure_ascii=False,
        sort_keys=True,indent=2,allow_nan=False)+'\n')
    print('Cierre con dos reflejos rechazados, un cruce confirmado y dos intervalos conservados.')
