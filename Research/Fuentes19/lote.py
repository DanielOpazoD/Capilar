"""Procesar cada archivo una vez, con ambas decisiones sobre el mismo cruce."""
import json, os, subprocess, sys
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from generar import SEEDS, FORMATS

def process(files):
    output = subprocess.check_output([exe,*files],text=True)
    if [json.loads(l)['id'] for l in output.splitlines()] != [f.stem for f in files]:
        raise ValueError('Lote incompleto')
    return output

if __name__=='__main__':
    exe=Path.cwd()/'Fuentes.app/Contents/MacOS/Fuentes'
    for key in ('CAPILAR_REFERENCE_215','PULP_DIAG','CAPILAR_PAUSAS'):
        os.environ.pop(key,None)
    Path('salida').mkdir(exist_ok=True)
    sizes={n+s:c//(4 if s else 1) for n,c in zip(SEEDS,[800,400])
           for s in ('',*['_'+f for f in FORMATS])}
    if sys.argv[1:]==['alta']:
        sizes={'alta':280}
        os.environ['FUENTES_ALTA']='1'
    else:
        os.environ.pop('FUENTES_ALTA',None)
    for name in sys.argv[1:] or sizes:
        files=sorted(Path('build',name).glob('*.mp4'))
        if len(files)!=sizes[name]:
            raise ValueError('Cantidad incorrecta '+name)
        out=Path('salida',name+'.jsonl')
        with ThreadPoolExecutor(int(os.getenv('THREADS','5'))) as pool, out.with_suffix('.tmp').open('w') as f:
            for data in pool.map(process,[files[i:i+20] for i in range(0,len(files),20)]):
                f.write(data)
                f.flush()
        out.with_suffix('.tmp').replace(out)
        print(name,len(files),flush=True)
