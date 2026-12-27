"""Verificar que la inferencia usa únicamente el código y pesos extraídos y las bibliotecas instaladas."""
import json,sys,subprocess,tempfile,os
from pathlib import Path
from zipfile import ZipFile
from hashlib import sha256

def exercise(cache):
    from preparar51 import pool_init
    from candidato50 import models
    from candidato52 import run
    from verificar52 import equivalent
    from placebo52 import freeze
    from probar52 import checked
    pool_init()
    models()
    base = Path.cwd().parents[1]
    example = base.parent/'outputs/Capilar-52/Ejemplo-simulado.mp4'
    message = checked(example)
    assert '4,41 s' in message and '9,80 s' in message,message
    cases = json.loads((cache/'resultados-examen.json').read_text())
    selected = {}
    for r in cases:
        e = r['predictions']['52']['value']
        if e:
            selected.setdefault((r['diag']['route'],e['branch']),r)
        elif r['diag']['wait']:
            selected.setdefault(('espera',r['diag']['why']),r)
    for r in selected.values():
        e,d = run(cache/'examen/clips'/(r['key']+'.mp4'))
        assert equivalent(r['predictions']['52']['value'],e)
    trials = json.loads((cache/'placebo.json').read_text())
    k = next(x['key'] for x in trials if x['name']=='examen' and x['frozen'] and x['no_cross'])
    case = next(x for x in cases if x['key']==k)
    with tempfile.TemporaryDirectory() as td:
        p = Path(td)/'repetido.avi'
        freeze(cache/'examen/clips'/(k+'.mp4'),p,case['diag']['start'],case['fps'])
        assert 'fotogramas distintos' in checked(p)
    for m in list(sys.modules.values()):
        if getattr(m,'__file__',None):
            assert not Path(m.__file__).resolve().is_relative_to(cache.parents[1]/'Research')
    print(len(selected),'rutas, ejemplo y copia congelada comprobados')

def verify():
    from banco52 import OUT,ROOT
    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)
        with ZipFile(OUT/'Capilar-52.zip') as src:
            src.extractall(tmp)
        for row in (tmp/'archivos.sha256').read_text().splitlines():
            digest,name = row.split('  ',1)
            assert sha256((tmp/name).read_bytes()).hexdigest()==digest
        env = dict(os.environ,PYTHON=sys.executable,PYTHONPATH=str(ROOT.parent/'r26/py'))
        subprocess.run(['zsh','-c','source ./entorno.sh && "$PYTHON" comprobar_entrega52.py "$1"',
                        'verificar',str(ROOT)],cwd=tmp/'Capilar/Research/Espera52',env=env,check=True)

if __name__=='__main__':
    if len(sys.argv)>1:
        exercise(Path(sys.argv[1]))
    else:
        verify()
