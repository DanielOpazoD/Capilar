"""Coste descriptivo de la inferencia individual. No incluye arranque ni recorte de auditoría."""
from time import perf_counter
from pathlib import Path
import subprocess,sys
import numpy as np
from banco60 import files,HERE,ROOT,save,pool_init
from candidato59 import run as before
from candidato60 import BASE,run
from examen60 import main,results,sealed
from elegido60 import tag,SELECTED
from verificar60 import equivalent

def describe(a):
    return dict(n=len(a),media=float(np.mean(a)),mediana=float(np.median(a)),p90=float(np.quantile(a,.9)))

def report():
    pool_init()
    h = sealed()
    # Seis SHA mínimos por serie y tipo. Ejecutar los dos motores sobre el mismo archivo.
    selected = []
    for k in main.EXAMS:
        group = results(ROOT,k,h)
        for level in (False,True):
            pick = sorted([r for r in group if bool(r.get('pack'))==level],key=lambda r:r['sha256'])
            selected += [(k,r) for r in pick[:6]]
    assert len(set(r['key'] for _,r in selected))==len(selected)
    methods = {'59':lambda src:before(src,BASE),SELECTED:lambda src:run(src,SELECTED)}
    # Precalentamiento. Los pesos pueden permanecer en memoria entre casos.
    k,sample = next((k,r) for k,r in selected if r.get('pack'))
    for action in methods.values():
        action(files(ROOT/k,sample)[0])
    out = []
    for i,(k,r) in enumerate(selected):
        src = files(ROOT/k,r)[0]
        d = dict(perfil=bool(r.get('pack')))
        for key in list(methods)[::(-1)**i]:
            start = perf_counter()
            e,_ = methods[key](src)
            d[key] = perf_counter()-start
            assert equivalent(e,r['predictions'][key]['value']),(r['key'],key)
        out.append(d)
        if i%12==11:
            print(i+1,flush=True)
    def compact(rows):
        v = {key:describe([r[key] for r in rows]) for key in methods}
        v['diferencia'] = describe([r[SELECTED]-r['59'] for r in rows])
        return v
    cpu = subprocess.check_output(['sysctl','-n','machdep.cpu.brand_string'],text=True).strip()
    res = dict(sello=tag(),cpu=cpu,python=sys.version.split()[0],unidad='segundos',total=compact(out),
               perfil=compact([r for r in out if r['perfil']]),sin_perfil=compact([r for r in out if not r['perfil']]))
    save(HERE/'datos/Coste.json',res)
    print(res)
if __name__=='__main__':
    report()
