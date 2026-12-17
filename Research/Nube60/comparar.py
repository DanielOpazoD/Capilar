"""Comparación de 5 tareas de inferencia con las mismas matrices y los mismos pesos."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from statistics import median
import os,subprocess,time,sys,json,math,hashlib

HERE=Path(__file__).resolve().parent
BASE=HERE if (HERE/'entrada').is_dir() else HERE.parents[1]/'build'/'r60'/'cloud'
FOLDER=BASE/'entrada'

def validate():
    m=json.loads((FOLDER/'manifest.json').read_text())
    names={f'{k}-{i}.npz' for k in ('red','datos') for i in range(5)}
    if names!=set(m['files']) or set(p.name for p in FOLDER.iterdir())!=names|{'capas.py','Dockerfile','manifest.json'}:
        raise ValueError('Se detectó un archivo inesperado. No se permite compartir el directorio.')
    if any(p.is_symlink() or not p.is_file() for p in FOLDER.iterdir()):
        raise ValueError('Enlaces y carpetas no permitidos.')
    for k in ('capas.py','Dockerfile'):
        if (FOLDER/k).read_bytes()!=(HERE/k).read_bytes():
            raise ValueError('Código de ejecución desactualizado.')
    if hashlib.sha256((HERE/'capas.py').read_bytes()).hexdigest()!=m['worker']:
        raise ValueError('Trabajador incorrecto.')
    if any(hashlib.sha256((FOLDER/k).read_bytes()).hexdigest()!=v for k,v in m['files'].items()):
        raise ValueError('Pesos o matrices incorrectos.')
    if sum(f.stat().st_size for f in FOLDER.iterdir())>140_000_000:
        raise ValueError('Se supera el límite de tamaño del piloto.')
    return m

def run(i):
    line=subprocess.check_output([sys.executable,'-B','capas.py',str(i)],cwd=FOLDER,text=True)
    return json.loads(line)['c60']

def summarize(m,rows):
    if len(rows)!=5 or {u['fold'] for u in rows}!=set(range(5)):
        raise ValueError('Faltan tareas o hay duplicados.')
    if any(u['ref']!=m['id'] or u['groups']!=m['hands'][u['fold']] for u in rows):
        raise ValueError('Se mezclaron experimentos.')
    hands=sum(r['groups'] for r in rows)
    n=sum(r['rows'] for r in rows)
    if (hands,n)!=(2276,12587):
        raise ValueError('Cambió el banco.')
    opts=rows[0]['metrics']
    if len(opts)!=10 or not all(set(u['metrics'])==set(opts) for u in rows):
        raise ValueError('Matriz de pruebas incompleta.')
    scores={}
    for k in sorted(opts):
        parts=[r['metrics'][k] for r in rows]
        count=sum(u['ok'] for u in parts)
        if count!=3636:
            raise ValueError('Cohorte inesperada.')
        scores[k]=dict(valid=count,hits=sum(u['hits'] for u in parts),mae=sum(u['ae'] for u in parts)/count,
          brier=sum(u['brier'] for u in parts)/n,delta_max=max(u.get('diff',0.) for u in parts))
    return dict(id=m['id'],hands=hands,samples=n,inferences=n*len(scores),scores=scores)

def equivalent(ref,t):
    if any(t[k]!=ref[k] for k in ('id','samples','hands','inferences')) or set(ref['scores'])!=set(t['scores']):
        raise ValueError('Resultados de otra prueba.')
    for k,p in ref['scores'].items():
        q=t['scores'][k]
        if q['hits']!=p['hits'] or q['valid']!=p['valid']:
            raise ValueError('Cambio de decisiones en '+k)
        if q['delta_max']>2e-5 or any(not math.isclose(q[c],p[c],abs_tol=1e-5) for c in ('mae','brier')):
            raise ValueError('No hay paridad en '+k)
def comparison():
    m=validate()
    timing={1:[],5:[]}
    ref=None
    for n in (1,5,5,1,1,5):
        start=time.perf_counter()
        with ThreadPoolExecutor(n) as pool:
            rows=list(pool.map(run,range(5)))
        timing[n].append(time.perf_counter()-start)
        summary=summarize(m,rows)
        if ref is None:
            ref=summary
        equivalent(ref,summary)
        print(('Serie' if n==1 else 'Paralelo')+f' · {timing[n][-1]:.3f} s',flush=True)
    ref.update(times=timing,series=median(timing[1]),parallel=median(timing[5]))
    if BASE==HERE:
        equivalent(json.loads((HERE/'Mac.json').read_text()),ref)
    else:
        (HERE/'Mac.json').write_text(json.dumps(ref,indent=2,allow_nan=False)+'\n')
    print(f"Medianas de las tres rondas · {ref['series']:.3f} s en serie y {ref['parallel']:.3f} s en paralelo.")
    print(f"Factor de aceleración en este equipo · {ref['series']/ref['parallel']:.2f}×")
    print('125.870 inferencias por ronda. Diferencias verificadas en las diez condiciones.')
    for k,u in ref['scores'].items():
        print(f"{k:<27} {u['hits']:4d} / {u['valid']} aciertos internos · error medio {u['mae']:.3f} s")
if __name__=='__main__':
    comparison()
