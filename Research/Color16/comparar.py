"""Repetición en vídeo con el mismo binario con y sin modelo en el paquete."""
import os
import sys
import json
import subprocess
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor

sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from Research.Cobertura.evaluar import require,load
from evaluar import verify_swift,versions

EXTRA={'learnedLo','learnedHi','learnedLight','learnedScore'}


def complete(root,name,n,models):
    base=load(root/'base'/(name+'.jsonl'))
    # Muestreo sistemático por el orden aleatorio de los identificadores.
    byclass=[[k for k in sorted(base) if ('seconds' in base[k])==hit] for hit in (True,False)]
    ids=[k for group in byclass for k in group[:n]]
    records={k:base[k] for k in ids}
    expected=verify_swift(root,records,models['color'])
    def run(batch):
        paths=[root/'build'/name/(k+'.mp4') for k in batch]
        def measure(exe):
            binary=root/(exe+'.app')/'Contents/MacOS/Pulp'
            return list(map(json.loads,subprocess.run([binary,*paths],capture_output=True,
                                  text=True,check=True).stdout.splitlines()))
        old,new=measure('Sin'),measure('Con')
        require(len(new)==len(old)==len(batch),'Tamaño de la repetición')
        for k,a,b in zip(batch,old,new):
            require(a==records[k]=={f:v for f,v in b.items() if f not in EXTRA},'Cambió la medición '+name+'/'+k)
            check=expected.get(k)
            if check:
                require(b['learnedLight']==check['light'] and abs(b['learnedScore']-check['score'])<1e-9,'Alerta')
                for key,test in [('lo','learnedLo'),('hi','learnedHi')]:
                    if key in check:require(abs(b[test]-check[key])<1e-8,'Intervalo distinto')
                    else:require(test not in b,'Intervalo inesperado')
            else:require(not EXTRA.intersection(b),'Sonda inesperada')
    with ThreadPoolExecutor(int(os.getenv('THREADS','4'))) as pool:
        list(pool.map(run,[ids[j:j+4] for j in range(0,len(ids),4)]))
    return dict(archivos=len(ids),lecturas=len(expected),estimaciones=sum(v is not None for v in expected.values()),
                alertas=sum(bool(v and v['light']) for v in expected.values()))


if __name__=='__main__':
    root=Path(sys.argv[1])
    sys.path.insert(0,str(Path(__file__).resolve().parent))
    os.environ.update(CAPILAR_COLOR='1',CAPILAR_AUDIT='1')
    for key in ['CAPILAR_PAUSAS','CAPILAR_REFERENCE_215','PULP_DIAG','EXPORT','SUBSET']:
        os.environ.pop(key,None)
    models=versions(root)
    print(json.dumps({name:complete(root,name,12,models) for name in sys.argv[2:]}))
